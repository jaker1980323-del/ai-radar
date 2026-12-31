"""Compare two builds from identical data. No network or external services."""
from statistics import median
from pathlib import Path
import sys
import gzip
from history import expand
import json
from playwright.sync_api import sync_playwright

paths=[Path(x).resolve() for x in sys.argv[1:3]]
results=[[],[]]
def stamp(path):
    raw=path.read_bytes()
    payload=json.JSONDecoder().raw_decode(raw.decode().split("window.NEWS_DATA = ",1)[1])[0]
    expand(payload)
    print(path.name,len(raw),len(gzip.compress(raw)),len(payload["items"]))
    return payload["items"],payload.get("runState")
assert stamp(paths[0])==stamp(paths[1])
with sync_playwright() as pw:
    b=pw.chromium.launch(channel=sys.argv[3] if len(sys.argv)>3 else None)
    for turn in range(6):
        for j in [turn%2,1-turn%2]:
            p=b.new_page(viewport=dict(width=1350,height=900))
            p.route("https://**/*",lambda r:r.abort())
            p.goto(paths[j].as_uri()+"?role=lead#desk")
            assert p.locator(".ds-story").count()
            p.keyboard.press("Control+k")
            values=p.evaluate("""()=>{
              const input=document.querySelector('#cmdkInput'),out=[];
              for(const q of ['DS1214','Qwen','GLM','PD 分离','大 EP','MTP','950']){
                const t=performance.now();
                input.value=q;input.dispatchEvent(new Event('input',{bubbles:true}));
                document.querySelector('#cmdkResults').getBoundingClientRect();
                out.push(performance.now()-t);
              }
              return [performance.getEntriesByType('navigation')[0].domContentLoadedEventEnd,...out]
            }""")
            if turn:results[j].append(values)
            p.close()
    b.close()
for path,rows in zip(paths,results):
    print(path.parent.parent.name,"DCL ms",median(r[0] for r in rows),"search ms",round(median(t for r in rows for t in r[1:]),2))
