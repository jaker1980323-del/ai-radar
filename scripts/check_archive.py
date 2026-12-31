"""Verify on-demand shards, repeat visits, and portable file."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from urllib.parse import urlsplit
import json
import sys

folder=Path(sys.argv[1]).resolve()
with sync_playwright() as pw:
    b=pw.chromium.launch(channel=sys.argv[2] if len(sys.argv)>2 else None)
    for online in (True,False):
        p=b.new_page(viewport={"width":390,"height":890})
        p.set_default_timeout(6000)
        hits=[]
        errors=[]
        p.on("pageerror",lambda e:errors.append(str(e)))
        latest_key=sorted(json.loads((folder/"history-index.json").read_text(encoding="utf8")))[-1]
        broken="history-"+latest_key+".json"
        def serve(route):
            name=Path(urlsplit(route.request.url).path).name
            if name.startswith("history-") or name=="index.html":
                hits.append(name)
                if name==broken and hits.count(name)==1:
                    rows=json.loads((folder/name).read_text(encoding="utf8"))
                    rows[0]["title"]="SIMULATED_OLD_REV"
                    route.fulfill(json=rows)
                else:
                    route.fulfill(path=folder/name)
            else:route.abort()
        p.route("https://**/*",serve)
        p.goto("https://example.org/index.html" if online else (folder.parent/"AI雷达-单文件.html").as_uri())
        assert not any(x.startswith("history") for x in hits)
        p.locator("button:visible[data-view=board]").first.click()
        p.locator("#historyPanel summary").click()
        p.wait_for_function("document.querySelector('#histStats')?.textContent.includes('所选范围')")
        if online:
            assert "版本不一致" in p.locator("#histStats").inner_text()
            assert "SIMULATED_OLD_REV" not in p.locator("#histRows").inner_text()
            p.locator("#histRetry").click()
            p.wait_for_function("document.querySelector('#histStats').textContent.includes('所选范围')")
            assert "版本不一致" not in p.locator("#histStats").inner_text()
        assert p.locator("#histRows a").count()
        period=p.locator("#histPeriod")
        month=period.locator("option").all_text_contents()
        latest=next(x for x in month if "-" in x)
        for v in (latest,month[0]):
            period.select_option(v)
            p.wait_for_function("document.querySelector('#histStats').textContent.includes('所选范围')")
        p.locator("#histQuery").fill("not-a-real-version-xxxx")
        assert "所选范围 0 条" in p.locator("#histStats").inner_text()
        assert hits.count("history-"+latest+".json")==2*int(online)
        assert not errors,errors
        assert p.evaluate("document.documentElement.scrollWidth")<=390
        print("PASS archive",online,hits)
        p.close()
    b.close()
