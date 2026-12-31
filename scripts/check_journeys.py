"""Offline acceptance checks for an AI Radar production snapshot with recent data.

Run python scripts/check_journeys.py dist/index.html [msedge]
Requires Playwright and a local browser. No network or existing profile used.
"""
from pathlib import Path
import sys
import json
from history import expand
from time import monotonic

from playwright.sync_api import sync_playwright


def run(browser, path, width):
    page = browser.new_page(viewport={"width": width, "height": 900})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.route("https://**/*", lambda r: r.abort())
    page.set_default_timeout(4500)
    loc = page.locator

    def click(selector):
        loc(selector).first.click()

    def go(view):
        click(f"button:visible[data-view={view}]")

    def check_width():
        assert page.evaluate("document.documentElement.scrollWidth") <= width

    start = monotonic()
    page.goto(path.as_uri() + "?role=lead#desk")
    raw = path.read_text(encoding="utf8").split("window.NEWS_DATA = ",1)[1]
    payload = expand(json.JSONDecoder().raw_decode(raw)[0])
    assert page.evaluate("NEWS_DATA.items.map(i=>[i.id,i.title,i.url,i.sourceId,i.publishedAt])")==[
        [i["id"],i["title"],i["url"],i["sourceId"],i["publishedAt"]] for i in payload["items"]]
    story = loc(".ds-story").first
    if "Qwen-Image-3.5" in story.inner_text():
        assert "分辨率" in story.inner_text()
        assert loc(".ds-story").filter(has_text="Qwen-Image-3.5").count()==1
    assert "下一步关注" in story.inner_text()
    assert "昇腾影响" in story.inner_text()
    assert story.locator('a[href^="https://"]').count()
    check_width()
    print(width, "management", round(monotonic()-start, 2), story.inner_text()[:52])
    with page.expect_download() as md:
        click('[data-job="export"]')
    assert "产业观察" in md.value.path().read_text(encoding="utf8")
    go("feed")
    assert "管理重点" in loc(".rad-events h2").inner_text()
    assert 5 <= loc(".rad-event").count() <= 10
    check_width()
    go("desk")
    start = monotonic()
    click("[data-job=role][data-value=fde]")
    click("[data-job=learn][data-value=models]")
    loc("#kbSearch").fill("DS1214")
    box = loc("#kbResults .rad-plan")
    text = box.inner_text()
    for phrase in ("DP8/TP1/EP8", "DP16/TP1/EP16", "2 台 × 8 卡", "本站未实测"):
        assert phrase in text, phrase
    assert text.count("DP8/TP1/EP8") >= 3
    assert box.locator('a[href*="DeepSeek-V4.1-Flash.md#L1260"]').count()
    check_width()
    print(width, "DS1214", round(monotonic()-start, 2))
    for device in ("A2", "A3", "950PR", "950DT"):
        box.locator("select").select_option(device)
        assert ("Wide EP" in box.inner_text()) == (device == "950DT")
    go("feed")
    assert "工程重点" in loc(".rad-events h2").inner_text()
    go("desk")
    click("[data-job=role][data-value=lead]")
    go("feed")
    assert "管理重点" in loc(".rad-events h2").inner_text()
    click("#radWatch summary")
    loc("#radObject").select_option("stack:vLLM Ascend")
    click("[data-subscribe]")
    assert not loc("[data-ack]").count()
    # Simulate a previous visit which did not include one current upstream update.
    changed = page.evaluate("""() => {
        const key="airadar:updates-v1", w=JSON.parse(localStorage.getItem(key));
        const i=w.known.findIndex(x=>x.startsWith("vLLM Ascend|"));
        if(i<0)return false;
        w.known.splice(i,1);
        localStorage.setItem(key,JSON.stringify(w));
        return true;
    }""")
    page.reload()
    assert loc("[data-unsubscribe]").count() == 1
    if changed:
        click("#radWatch summary")
        click("[data-ack]")
        page.reload()
        assert not loc("[data-ack]").count()
    click(".rad-event [data-act=read]")
    page.reload()
    assert loc(".rad-event").first.evaluate("el=>el.classList.contains('is-read')")
    for mode in ("score", "hot", "time", "smart"):
        click(f"[data-mode={mode}]")
        assert loc("#feedView .card").count()
    go("board")
    assert "不计算整周环比" in loc("#radHistory").inner_text() or "有日期记录" in loc("#radHistory").inner_text()
    click("[data-track='3']")
    check_width()
    with page.expect_download() as md:
        click(".week-card:visible [data-act=export-week]")
    assert "变化时间线" in md.value.path().read_text(encoding="utf8")
    go("catalog")
    loc("#catalogSearch").fill("DS1214")
    click("#catalogGrid .cat-row")
    assert "Wide EP" in loc("#catalogDetail").inner_text()
    check_width()
    page.keyboard.press("Escape")
    click("#catalogReset")
    click("#catalogGrid .ct-compare")
    loc("#catalogGrid .ct-compare").nth(1).click()
    click("#compareRun")
    assert "TTFT" in loc("#catModalBody").inner_text()
    if page.evaluate("NEWS_DATA.items.some(x=>x.id==='2758e729c78a' && x.eventId && x.eventId!=='event-2758e729c78a')"):
        page.goto(path.as_uri()+"?legacy=1#event/event-2758e729c78a")
        target=loc('#boardStories [data-event-id="event-50f258c05174"]')
        target.first.wait_for(state="visible")
    page.goto(path.as_uri()+"?invalid=1#event/%ZZ")
    loc("#boardStories").wait_for(state="visible")
    assert not errors, errors
    print(width, "PASS", "change simulation", changed)
    page.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=sys.argv[2] if len(sys.argv)>2 else None)
        for width in (1350, 390):
            run(browser, Path(sys.argv[1]).resolve(), width)
        browser.close()
