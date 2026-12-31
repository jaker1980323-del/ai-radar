"""Run on the built single file via Playwright, no external requests needed."""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright


def check(browser, path, width):
    page = browser.new_page(viewport={"width": width, "height": 870})
    page.route("https://**/*", lambda route: route.abort())
    page.set_default_timeout(3500)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(path.as_uri()+"?role=fde&section=fit#desk")
    loc = page.locator

    def size():
        assert page.evaluate("document.documentElement.scrollWidth") <= width, (page.url,width)

    def choose(name,value):
        loc("#fitFields [name="+name+"]").select_option(value)

    def result(*words):
        body = loc("#fitResult").inner_text()
        assert all(word in body for word in words), (words, body[:420])
        size()

    result("1 项","缺 8 卡","缺 1 台","DP8/TP1/EP8")
    loc("[name=cards]").fill("24")
    result("1 项","缺 1 台")
    loc("[name=nodes]").fill("3")
    result("2 项","DP16/TP1/EP16")
    assert loc('#fitResult a[href$="#L1260"]').count()
    choose("device","950PR")
    result("1 项")
    assert "Wide EP" not in loc("#fitResult").inner_text()
    choose("model","Qwen4-35B-A3B")
    choose("mode","混部")
    result("0 项","暂无对应证据")
    choose("engine","SGLang")
    result("2 项","BF16","FP8")
    loc("#fitFields [name=weight]").select_option(index=4)
    result("1 项")
    loc("[name=version]").fill("999")
    result("0 项","精确版本")
    loc("[name=version]").fill("")
    choose("model","GLM-5.3-Flash")
    choose("mode","PD 分离")
    result("TP8/PP1/DP2","1 项")
    choose("engine","vLLM Ascend")
    loc("[name=version]").fill("v0.34.0")
    result("PCP8","1 项")
    choose("device","A2")
    choose("engine","MindIE Motor")
    if loc('#fitResult .kb-card').count():
        result("0 项","Pod","人工核对")
    loc('.kb-nav [data-value=bench]').click()
    loc('#benchMetric').select_option("精度")
    assert loc("#benchRows article").count()==17
    loc("#benchModel").select_option("DeepSeek-V4.1-Flash-1214")
    loc("#benchChip").select_option("950DT")
    assert "91.92" in loc("#benchRows").inner_text() and loc("#benchRows article").count()==1
    assert "131072" not in loc("#benchRows").inner_text()
    size()
    loc("#benchModel").select_option("不限")
    loc("#benchChip").select_option("不限")
    loc('#benchMetric').select_option("Throughput")
    assert "4459 tok/s" in loc("#benchRows").inner_text()
    loc('#benchModel').select_option("Kimi-K3")
    assert "未披露" in loc("#benchRows").inner_text()
    loc('#benchMetric').select_option("TTFT")
    assert "20s" in loc("#benchRows").inner_text()
    size()
    loc('.kb-nav [data-value=updates]').click()
    if loc("#feedKind option").count()>1:
        loc("#feedKind").select_option("PR 已合并 · 发布待核")
        assert "发布待核" in loc("#feedRows").inner_text()
        loc("#feedRows summary").first.click()
        assert "迁移建议" in loc("#feedRows").inner_text()
    size()
    loc('.kb-nav [data-value=faults]').click()
    loc('#faultFilter').fill("KeyError")
    assert loc('.radar-tool details:visible').count()==1
    page.keyboard.press("Control+k")
    loc("#cmdkInput").fill("model.layers.92.head.weight")
    loc('#cmdkResults [data-id="fix-quant"]').first.click()
    assert "ref=fix-quant" in page.url
    page.reload()
    assert "Issue 开放" in loc(".rad-hit").inner_text()
    size()
    page.goto(path.as_uri()+"?role=lead&panel=rivals#desk")
    assert loc(".radar-tool details").count()==4
    size()
    assert not errors,errors
    print(width,"PASS DS1214, Qwen, GLM, versions, benchmarks, upstream, fault deep link, rivals")
    page.close()


if __name__=="__main__":
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel=sys.argv[2] if len(sys.argv)>2 else None)
        for width in [1350,390,320]:
            check(browser,Path(sys.argv[1]).resolve(),width)
        browser.close()
