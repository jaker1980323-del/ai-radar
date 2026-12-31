"""Offline long-lived tab and update regression, using only mocked network responses."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit,parse_qs
import json
import sys
from playwright.sync_api import sync_playwright


def check(browser, path):
    html = path.read_text(encoding="utf8")
    data = json.JSONDecoder().raw_decode(html.split("window.NEWS_DATA = ", 1)[1])[0]
    base = datetime.fromisoformat(data["refresh"]["checked"])
    later = (base + timedelta(hours=1)).isoformat()
    now = datetime.now(timezone.utc)
    monitor = dict(checked=now.isoformat(), signature=data["runState"], lastCheck=later,
                   lastRun=later, lastCollection=base.isoformat(), pageStatus="success", run="123",
                   idle=1, timeline=[dict(id="456", event="push", start=later,
                                          tasks=[], degraded=[], changed=True, deployment=dict(id='789',result='success',toPages=19,pages=47,elapsed=66))])
    snapshot = data["refresh"]
    snapshot["checked"] = later
    snapshot["rows"]["hardware"]["detail"] = "TEST-18/18"
    page = browser.new_page(viewport={"width":390, "height":880})
    errors, reads = [], []
    page.set_default_timeout(7000)
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.route("**/*", lambda route: route.abort())
    page.route("https://jaker1980323-del.github.io/ai-radar/**", lambda r: r.fulfill(body=html, content_type="text/html"))
    def respond(route):
        u=urlsplit(route.request.url)
        args=parse_qs(u.query)
        assert set(args)=={"v"} and args["v"][0].startswith(data["runState"][:12]+"-")
        reads.append(u.path)
        if not monitor:
            return route.abort()
        payload = monitor if reads[-1].endswith("status.json") else dict(signature=data["runState"], refresh=snapshot)
        route.fulfill(json=payload, headers={"access-control-allow-origin":"*"})
    page.route("https://raw.githubusercontent.com/**", respond)
    page.goto("https://jaker1980323-del.github.io/ai-radar/?role=fde#desk",wait_until="domcontentloaded")
    loc = page.locator
    page.wait_for_function("document.querySelector('#refreshInfo').textContent.includes('TEST-18/18')")
    loc("#dataBtn").click()
    assert not loc("#reloadRadar").is_visible()
    loc("#openRefresh").click()
    loc("#monitorDetail summary").click()
    loc("#refreshInfo [data-group=hardware] summary").click()
    assert "仅发布 · 未采集" in loc("#monitorDetail").inner_text()
    assert "共 66 秒" in loc("#monitorDetail").inner_text()
    assert loc('#monitorDetail a[href$="/runs/789"]').count()==1
    for width in (1350,390,320):
        page.set_viewport_size({"width":width,"height":860})
        assert page.evaluate("document.documentElement.scrollWidth") <= width
    def tick():
        page.evaluate("() => {const t=Date.now()+310000;Date.now=()=>t;document.dispatchEvent(new Event('visibilitychange'))}")
    monitor.update(signature="abcd"*16, checked=(now+timedelta(minutes=5)).isoformat(), pageStatus="in_progress")
    tick()
    page.wait_for_function("document.querySelector('#monitorDetail').textContent.includes('发布状态待确认')")
    assert loc("#refreshInfo [data-group=hardware][open]").count()
    assert loc("#monitorDetail details[open]").count()
    monitor.update(pageStatus="success")
    tick()
    page.wait_for_function("!document.querySelector('#reloadRadar').hidden")
    assert len([u for u in reads if u.endswith("checkpoint.json")]) == 1
    monitor.clear()
    tick()
    page.wait_for_function("document.querySelector('#monitorBrief').textContent.includes('刷新失败')")
    loc("#dataBtn").click()
    with page.expect_request(lambda req: req.is_navigation_request() and "rev=abcdabcdabcd" in req.url) as reload_request:
        loc("#reloadRadar").click()
    assert "role=fde" in reload_request.value.url
    page.wait_for_load_state("domcontentloaded")
    assert "#desk" in page.url, page.url
    assert not errors, errors
    page.close()
    print("PASS live checkpoint, idle run, deployment pending, update, offline fallback, 1350/390/320")


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=sys.argv[2] if len(sys.argv)>2 else None)
        check(browser, Path(sys.argv[1]))
        browser.close()
