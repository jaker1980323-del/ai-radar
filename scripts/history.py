"""Append verified source observations to the affected calendar months only."""
from pathlib import Path
from datetime import datetime, timezone, timedelta
from hashlib import sha256
from urllib.parse import urlsplit
import json
import re
import subprocess

def encode(data):
    return json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(",",":"))

def digest(value):
    return sha256(value.encode()).hexdigest()[:24]

def records(data):
    def row(time,org,kind,title,url,identity):
        if not url.startswith("https://") or not time:
            return
        dt=datetime.fromisoformat(time.replace("Z","+00:00"))
        if dt.tzinfo is None:
            return
        entity=re.sub(r"[^a-z0-9一-龥]+","",org.lower()) or urlsplit(url).netloc
        return dict(id=digest(identity),entity=digest(entity),org=org,kind=kind,
                    date=dt.astimezone(timezone(timedelta(hours=8))).date().isoformat(),
                    title=title[:230],url=url)
    for r in data.get("upstream",{}).get("rows",[]):
        url=r["url"]
        key=r["key"] if "/blob/" in url else url.split("#")[0]
        result=row(r["time"],r["org"],r["kind"],r["title"],url,key)
        if result:
            result["note"]=re.sub(r"\[([^\]]+)\]\([^)]+\)",r"\1",r.get("note") or "")[:280]
            result["compare"]=r.get("compare") or ""
            yield result
    for i in data["items"]:
        if not i.get("official") or i.get("dateUnknown") or i.get("rumor") or i.get("cautions"):
            continue
        kind={"hardware":"硬件","model":"模型","framework":"框架","tech":"技术"}.get(i.get("category"))
        if not kind or not (i.get("kind") in ("release","hardware") or i.get("codeUpdate") or
                            re.search("发布|适配|部署|开源|支持|上线|release|introduc",i["title"],re.I)):
            continue
        url=i["url"].split("#")[0]
        yield row(i["publishedAt"],i["source"],kind,i["title"],url,url)

def update(data,folder,prior=None):
    folder=Path(folder)
    folder.mkdir(exist_ok=True,parents=True)
    def old(name,default):
        if prior:
            raw=subprocess.check_output(["git","show",prior+":"+name])
            return json.loads(raw)
        path=folder/name
        return json.loads(path.read_bytes()) if path.exists() else default
    name="history-index.json"
    index=old(name,{}) if not prior or subprocess.run(["git","cat-file","-e",prior+":"+name],stderr=subprocess.DEVNULL).returncode==0 else {}
    keys=old("history-keys.json",{}) if index else {}
    active={}
    for r in records(data):
        if r and keys.setdefault(r["id"],r["date"][:7])==r["date"][:7]:
            active.setdefault(r["date"][:7],{}).setdefault(r["id"],r)
    for month,incoming in active.items():
        key="history-"+month+".json"
        previous=old(key,[]) if month in index else []
        if month in index and digest(encode(previous))!=index[month]["rev"]:
            raise ValueError("History checksum mismatch")
        merged={r["id"]:r for r in previous}
        for uid,r in incoming.items():
            merged.setdefault(uid,r)
        rows=sorted(merged.values(),key=lambda r:(r["date"],r["id"]),reverse=True)
        raw=encode(rows)
        kinds={}
        for r in rows:
            kinds[r["kind"]]=kinds.get(r["kind"],0)+1
        index[month]=dict(rev=digest(raw),count=len(rows),kinds=kinds,first=rows[-1]["date"],last=rows[0]["date"])
        if rows!=previous or not prior:
            (folder/key).write_bytes(raw.encode())
    (folder/"history-keys.json").write_bytes(encode(keys).encode())
    (folder/name).write_bytes(encode(index).encode())
    return index

def compact(payload):
    """Lossless event representation. Keep nonidentical fields and row order."""
    items={r["id"]:r for r in payload["items"]}
    out=dict(payload)
    if len(payload["items"]) >= 50:
        # One ordered field list per shape preserves absent vs null and optional keys.
        shapes = {}
        rows = []
        for item in payload["items"]:
            shape = tuple(item)
            rows.append([shapes.setdefault(shape, len(shapes)), *item.values()])
        if len(shapes) <= 32 and all("__proto__" not in keys for keys in shapes):
            out["itemShapes"] = [list(keys) for keys in shapes]
            out["items"] = rows
    packed=[]
    for event in out.pop("events",[]):
        ids=event.get("itemIds",[])
        if len(ids)!=1 or ids[0] not in items:
            packed.append(event)
            continue
        base=single(items[ids[0]])
        if base.keys()!=event.keys():
            packed.append(event)
            continue
        delta={k:v for k,v in event.items() if v!=base[k]}
        packed.append([ids[0],delta] if delta else ids[0])
    if "events" in payload:
        out["packedEvents"]=packed
    return out

def single(i):
    return dict(id="event-"+i["id"],title=i["title"],summary=i.get("summary",""),
                category=i["category"],kind=i["kind"],count=1,sourceCount=1,
                sources=[i["source"]],first=i["publishedAt"],last=i["publishedAt"],itemIds=[i["id"]])

def expand(data):
    if "itemShapes" in data:
        shapes = data.pop("itemShapes")
        rows = []
        for row in data["items"]:
            if not row or type(row[0]) is not int or not 0 <= row[0] < len(shapes):
                raise ValueError("Invalid item shape")
            keys = shapes[row[0]]
            if len(keys) != len(row)-1 or len(set(keys)) != len(keys):
                raise ValueError("Invalid item length")
            rows.append(dict(zip(keys, row[1:])))
        data["items"] = rows
    if "packedEvents" in data:
        items={r["id"]:r for r in data["items"]}
        data["events"]=[r if isinstance(r,dict) else single(items[r]) if isinstance(r,str)
                        else dict(single(items[r[0]]),**r[1]) for r in data.pop("packedEvents")]
    return data
