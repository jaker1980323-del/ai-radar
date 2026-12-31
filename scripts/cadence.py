"""Per-source checkpoints. Wall time never doubles as evidence of changed content."""
from datetime import datetime, timedelta
from email.utils import parsedate_to_datetime
from pathlib import Path
import hashlib
import os
import json
import threading
import time

RECOVERY_GRACE = 45
INTERVALS = dict(news=1, signals=1, upstream=1, releases=1, models=3, usage=3,
                 docs=6, performance=6, hardware=6, links=6)


def elapsed(stamp, now):
    try:
        return (now - datetime.fromisoformat(stamp)).total_seconds()
    except (TypeError, ValueError):
        return float("inf")


def slot(dt):
    return int(dt.timestamp()-17*60)//3600


def missing(rows, target):
    """Only completely overdue tiers. Partial checks keep individual failure flags."""
    due=[]
    for key,hours in INTERVALS.items():
        stamp=rows.get(key,{}).get("success")
        if not stamp or target-slot(datetime.fromisoformat(stamp))>=hours:
            due.append(key)
    return due


def recovery_work(target, now, rows):
    if not target.isdecimal() or not slot(now)-2 <= int(target) <= slot(now-timedelta(minutes=RECOVERY_GRACE)):
        raise ValueError("Recovery slot expired or invalid")
    return set(missing(rows,int(target)))


class Clock:
    def __init__(self, now, prior=None, force=False, scheduled=False):
        self.scheduled=scheduled
        self.now = now
        self.stamp = now.isoformat(timespec="seconds")
        self.force = force
        self.rows = dict((prior or {}).get("rows", {}))
        self.work = [k for k in INTERVALS if self.due(k)]

    def due(self, key):
        row = self.rows.get(key, {})
        age = elapsed(row.get("success"), self.now)
        # A late run at :52 followed by an on-time :17 still covers two slots.
        # Only schedule events may advance on a slot boundary. Other triggers
        # keep the elapsed-time gate unless explicitly forced.
        if self.scheduled and 0 <= age < INTERVALS[key]*3600:
            if slot(self.now)-slot(datetime.fromisoformat(row["success"]))>=INTERVALS[key]:
                return True
        return (self.force or row.get("status") == "failed"
                or age < 0 or age >= INTERVALS[key]*3600)

    def mark(self, key, status, detail=""):
        old = self.rows.get(key, {})
        if isinstance(status, bool):
            status = "ok" if status else "failed"
        self.rows[key] = dict(attempt=self.stamp, status=status, detail=detail,
                              success=self.stamp if status in ("ok","review","partial") else old.get("success"))

    def group(self, key, checks, reasons=None):
        for name, ok in checks.items():
            self.mark(key+"/"+name, ok, "" if ok else (reasons or {}).get(name, ""))
        good = sum(bool(v) for v in checks.values())
        self.mark(key, "failed" if not good else "ok" if good == len(checks) else "partial",
                  f"{good}/{len(checks)}")

    def snapshot(self):
        return dict(rows=self.rows, intervals=INTERVALS, checked=self.stamp)


def failure_reason(error):
    """Only expose a fixed classification. Exception messages can contain private URLs."""
    from urllib.error import HTTPError, URLError
    from http.client import IncompleteRead
    import socket, ssl
    if isinstance(error, HTTPError):
        return "HTTP 429 限流" if error.code == 429 else "HTTP 请求失败 " + str(int(error.code))
    if isinstance(error, URLError):
        error = error.reason
    if isinstance(error, IncompleteRead):
        return "响应内容不完整"
    if isinstance(error, socket.gaierror):
        return "域名解析异常"
    if isinstance(error, ssl.SSLError):
        return "TLS 连接异常"
    if isinstance(error, ConnectionError):
        return "对端拒绝或中断连接"
    if isinstance(error, TimeoutError):
        return "限流冷却中" if str(error) == "Source cooling down" else "请求超时"
    if isinstance(error, ValueError):
        return "原文结构或字段校验未通过"
    return "网络或读取异常"


class Limits:
    def __init__(self):
        self.until = {}
        self.lock = threading.Lock()

    def allow(self, host):
        with self.lock:
            if self.until.get(host, 0) > time.time():
                raise TimeoutError("Source cooling down")

    def defer(self, host, headers, attempt=0):
        now = time.time()
        raw = headers.get("Retry-After", "")
        try:
            deadline = now + max(1, int(raw))
        except ValueError:
            try:
                deadline = parsedate_to_datetime(raw).timestamp()
            except (TypeError,ValueError,OverflowError):
                deadline = now + 60*2**min(attempt, 6)
        reset = headers.get("X-RateLimit-Reset","")
        if headers.get("X-RateLimit-Remaining")=="0" and reset.isdigit():
            deadline = max(deadline, int(reset))
        with self.lock:
            self.until[host] = max(deadline, self.until.get(host,0))

    def active(self):
        return {h: t for h,t in self.until.items() if t > time.time()}


limits = Limits()


def digest(obj):
    return hashlib.sha256(json.dumps(obj,ensure_ascii=False,sort_keys=True,
                                     separators=(",",":")).encode()).hexdigest()


def fingerprint(data):
    # Compare news and derived output as well as evidence/status transitions.
    # Successful polling, request latency and unchanged observations are not updates.
    def stable(obj, path=()):
        if isinstance(obj,list):
            values=[stable(x,path) for x in obj]
            if path in (("items",),("catalog","models"),("health",)):
                values.sort(key=lambda r:r["id"])
            return values
        if not isinstance(obj,dict):
            return obj
        out={}
        for k,v in obj.items():
            # These are projections of the same articles. Age-based scoring alone
            # must not trigger a publication. The calendar day is tracked separately.
            if not path and k in ("days","weeks","events","stories","stats"):
                continue
            if path==("items",) and k in ("score","eventId"):
                continue
            if path and path[0]=="catalog" and k in ("news","newsCount"):
                continue
            if path==("knowledge","motor") and k=="base":
                continue
            if k in ("generatedAt","enrichedAt","elapsedMs","checked","ms","runState"):
                continue
            if k=="date" and path and path[0] in ("knowledge","signals","linkHealth") and "changes" not in path:
                continue
            if k in ("error","count","latest") and path==("health",):
                continue
            if k=="refresh":
                out[k]={name:(r["status"],r.get("detail","")) for name,r in v["rows"].items()}
                continue
            out[k]=stable(v,path+(k,))
        return out
    return digest(stable(data))


def site_hash(root):
    names=["index.html","catalog/operations.js","catalog/compat.js","catalog/estimate.js","catalog/performance.js","catalog/accuracy.js","catalog/field.js",
           "scripts/build_singlefile.py","catalog/stack.js","catalog/subscriptions.js","catalog/local.js","catalog/gaps.js","catalog/engineering.js","catalog/status.js","catalog/history.js","scripts/history.py"]
    return digest([(p,(root/p).read_text(encoding="utf8")) for p in names])


def checkpoint(previous, data, statefile, work=(), started=None):
    current = fingerprint(data)
    changed = not previous or current != fingerprint(previous)
    data["runState"]=current
    result = dict(refresh=data["refresh"], backoff=limits.active(), signature=current)
    if statefile:
        path=Path(statefile)
        history=json.loads(path.read_text(encoding="utf8")).get("runs",[]) if path.is_file() else []
        if started and os.getenv("GITHUB_RUN_ID"):
            run={"id":os.environ["GITHUB_RUN_ID"],"attempt":os.getenv("GITHUB_RUN_ATTEMPT","1"),
                 "event":"recovery" if os.getenv("RADAR_RECOVERY_SLOT") else os.getenv("GITHUB_EVENT_NAME"),"start":started,"tasks":sorted(work),
                 "status":{k:data["refresh"]["rows"][k]["status"] for k in work},
                 "changed":changed,"signature":current}
            history=[x for x in history if (x["id"],x["attempt"])!=(run["id"],run["attempt"])]
            history.append(run)
        result["runs"]=history[-96:]
        Path(statefile).write_text(json.dumps(result,ensure_ascii=False,sort_keys=True),encoding="utf8")
    return changed


def restore(previous, statefile):
    prior = previous.get("refresh",{})
    if statefile and Path(statefile).exists():
        state=json.loads(Path(statefile).read_text(encoding="utf8"))
        limits.until.update(state.get("backoff",{}))
        if state.get("signature")==fingerprint(previous):
            prior=state["refresh"]
    return prior
