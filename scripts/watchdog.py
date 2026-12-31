"""Independent rolling production checks. Never mutate a collector checkpoint."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
import json
import os
import subprocess

from scripts.cadence import INTERVALS, slot, missing, RECOVERY_GRACE as GRACE

HOUR = ("news", "upstream", "signals", "releases")


def ts(value):
    dt=datetime.fromisoformat(value.replace("Z","+00:00"))
    if dt.tzinfo is None:
        raise ValueError("missing timezone")
    return dt.timestamp()


def report(now, state, actions, previous, run_id, outcome="", published=None):
    """A scheduled run and actual collection coverage are separate measures."""
    stamp=now.isoformat(timespec="seconds")
    cutoff=now.timestamp()-86400
    observed=state["runs"]
    rows=state["refresh"]["rows"]
    target=slot(now-timedelta(minutes=GRACE))
    if not observed or not all(k in rows for k in INTERVALS):
        raise ValueError("Incomplete checkpoint")
    if any(ts(r["start"])>now.timestamp()+120 for r in observed):
        raise ValueError("Unexpected clock skew")
    history=[r for r in observed if ts(r["start"])>=cutoff]
    start=max(target-23,slot(datetime.fromtimestamp(ts(observed[0]["start"]),timezone.utc)))
    slots={n:set() for n in range(start,target+1)}
    for r in observed:
        n=slot(datetime.fromtimestamp(ts(r["start"]),timezone.utc))
        if n in slots:
            slots[n].update(k for k,status in r["status"].items() if status in ("ok","partial","review"))
    gaps=[{"time":datetime.fromtimestamp(n*3600+1020,timezone.utc).isoformat(),
           "missing":[k for k in HOUR if k not in tasks]}
          for n,tasks in slots.items() if not set(HOUR)<=tasks]
    scheduled=[r for r in history if r["event"]=="schedule"]
    offsets=[int((ts(r["start"])-1020)%3600//60) for r in scheduled]
    duplicates=sum(bool(b["changed"] and a["signature"]==b["signature"])
                   for a,b in zip(observed,observed[1:]) if ts(b["start"])>=cutoff)
    jobs=[j for j in actions if j.get("name")=="Update AI Radar" and j.get("head_branch")=="main"]
    active=any(j["status"]!="completed" for j in jobs)
    failures=[str(j["id"]) for j in jobs if j["status"]=="completed" and j["conclusion"]!="success"
              and ts(j["created_at"])>=cutoff]
    pages=[j for j in actions if j["name"]=="pages build and deployment" and ts(j["created_at"])>=cutoff]
    pages.sort(key=lambda j:j["created_at"],reverse=True)
    page_status="unknown"
    if pages:
        page_status=pages[0]["conclusion"] or pages[0]["status"]
    due=missing(rows,target)
    attempts=[dict(a) for a in previous.get("attempts",[]) if ts(a["time"])>=cutoff]
    for a in attempts:
        if a["id"]==run_id and outcome:
            a["result"]=outcome
        if a["result"]=="pending" and now.timestamp()-ts(a["time"])>3600:
            a["result"]="unconfirmed"
    issue=""
    request=""
    if published is not None and published!=state["signature"]:
        issue="mismatch"
    elif active:
        issue="busy"
    elif due:
        if any(a["slot"]==target or now.timestamp()-ts(a["time"])<2700 for a in attempts):
            issue="cooldown"
        elif not outcome:
            request=str(target)
            issue="recovering"
            attempts.append(dict(time=stamp,id=run_id,slot=target,tasks=due,result="pending"))
        else:
            issue="remaining"
    if outcome and attempts and attempts[-1]["id"]==run_id and outcome=="success":
        applied=next((r for r in reversed(history) if r["id"]==run_id and r["event"]=="recovery"),None)
        if not applied:
            attempts[-1]["result"]="unconfirmed"
        elif not applied["tasks"]:
            attempts[-1]["result"]="superseded"
        elif any(v=="failed" for v in applied["status"].values()):
            attempts[-1]["result"]="incomplete"
        elif any(v=="partial" for v in applied["status"].values()):
            attempts[-1]["result"]="partial"
    # A run can deploy code without contacting any sources. Keep these axes separate.
    actual=[r for r in observed if r["status"]]
    # GitHub queues and reorders workflows. Match only the explicit publisher run ID.
    bindings={}
    for page in pages:
        message=(page.get("head_commit") or {}).get("message","").strip()
        key=message.removeprefix("Radar gh-pages ")
        if (page.get("head_branch")=="gh-pages" and key!=message and key.isdigit()
                and str(page.get("id","")).isdigit()):
            bindings.setdefault(key,[]).append(page)
    timeline=[]
    for r in reversed(history):
        tasks=list(r["status"])
        degraded=[k for k in tasks if r["status"][k] in ("partial","failed","review")]
        timeline.append(dict(id=r["id"],event=r["event"],start=r["start"],tasks=tasks,
                             degraded=degraded,changed=bool(r["changed"])))
        linked=bindings.get(str(r["id"]),[])
        if r["changed"] and len(linked)==1:
            page=linked[0]
            deployment=dict(id=str(page["id"]),result=page.get("conclusion") or page.get("status","unknown"))
            timeline[-1]["deployment"]=deployment
            if deployment["result"]=="success" and page.get("updated_at"):
                try:
                    start,created,end=map(ts,(r["start"],page["created_at"],page["updated_at"]))
                    if start<=created<=end:
                        deployment.update(toPages=int(created-start),pages=int(end-created),elapsed=int(end-start))
                except (TypeError,ValueError,AttributeError):
                    pass
    return dict(checked=stamp,issue=issue,grace=GRACE,scheduled=len(scheduled),
                latestScheduled=scheduled[-1]["start"] if scheduled else None,
                maxOffset=max(offsets,default=None),late=sum(x>=30 for x in offsets),
                checkedSlots=len(slots),gaps=gaps,due=due,attempts=attempts,
                failedRuns=failures,pageStatus=page_status,duplicates=duplicates,
                timeline=timeline,signature=state["signature"],
                lastRun=observed[-1]["start"],
                lastCollection=actual[-1]["start"] if actual else None,
                idle=sum(not r["status"] for r in history),
                skipped=sum(bool(r["status"]) and not r["changed"] for r in history),
                changed=sum(bool(r["changed"]) for r in history),
                sourceErrors=[k for k,v in rows.items() if v["status"]=="failed"],
                lastCheck=state["refresh"]["checked"],run=run_id),request


def cmd(*args, data=None):
    return subprocess.run(args,input=data,capture_output=True,text=True,check=True,timeout=55).stdout.strip()


def recent_jobs(now):
    result=[]
    for page in range(1,5):
        url=f"repos/{os.environ['GITHUB_REPOSITORY']}/actions/runs?per_page=100&page={page}"
        batch=json.loads(cmd("gh","api",url))["workflow_runs"]
        result.extend(batch)
        if len(batch)<100 or ts(batch[-1]["created_at"])<now.timestamp()-86400:
            break
    if not any(j.get("name")=="Update AI Radar" for j in result):
        raise ValueError("No collector runs")
    return result


def branch(name):
    cmd("git","fetch","--no-tags","--depth=1","origin","refs/heads/"+name)
    return cmd("git","rev-parse","FETCH_HEAD")


def main():
    ref="refs/heads/radar-monitor"
    parent=branch("radar-monitor") if cmd("git","ls-remote","origin",ref) else ""
    prior=json.loads(cmd("git","show",parent+":status.json")) if parent else {}
    now=datetime.now(timezone.utc)
    current=os.environ["GITHUB_RUN_ID"]
    outcome=os.getenv("RECOVERY_OUTCOME","")
    try:
        jobs=recent_jobs(now)
        state=json.loads(cmd("git","show",branch("radar-state")+":checkpoint.json"))
        html=cmd("git","show",branch("gh-pages")+":index.html")
        payload=json.JSONDecoder().raw_decode(html.split("window.NEWS_DATA = ",1)[1])[0]
        public,request=report(now,state,jobs,prior,current,outcome,payload["runState"])
    except (ValueError,KeyError,IndexError,TypeError,OSError,subprocess.SubprocessError) as err:
        print("Monitor input unavailable:",type(err).__name__)
        public=dict(prior,issue="unavailable",checked=now.isoformat(timespec="seconds"),run=current)
        request=""
    # This separate ref remains writable even when tests or Pages publication fail.
    text=json.dumps(public,ensure_ascii=False,sort_keys=True)
    cmd("git","config","user.name","github-actions[bot]")
    cmd("git","config","user.email","41898282+github-actions[bot]@users.noreply.github.com")
    blob=cmd("git","hash-object","-w","--stdin",data=text)
    tree=cmd("git","mktree",data=f"100644 blob {blob}\tstatus.json\n")
    parents=["-p",parent] if parent else []
    commit=cmd("git","commit-tree",tree,*parents,"-m","Radar monitor "+current)
    cmd("git","push","origin",commit+":"+ref)
    print("Monitor",public["issue"] or "current","due",public.get("due"),"recovery",request or "none")
    with Path(os.environ["GITHUB_OUTPUT"]).open("a",encoding="utf8") as output:
        output.write("target="+request+"\n")
    if public["issue"] in ("unavailable","mismatch"):
        raise SystemExit("Unsafe to recover without consistent inputs")


if __name__=="__main__":
    main()
