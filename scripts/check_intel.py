"""Run against a single file. Pass the browser channel as argument two."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys

def check(b, width):
    p=b.new_page(viewport={"width":width,"height":860})
    p.route("https://**/*",lambda r:r.abort())
    errors=[]
    p.on("pageerror",lambda e:errors.append(str(e)))
    p.set_default_timeout(4500)
    p.goto(Path(sys.argv[1]).resolve().as_uri()+"?role=fde&section=fit#desk")
    loc=p.locator
    loc("#compat summary").click()
    def select(name,v):
        loc(f"[name=g-{name}]").select_option(v)
    def body():
        return loc("#edgeRows").inner_text()
    for query,expected in [("DS1214 950DT 大 EP","Wide EP"), ("DS1214 950DT PD 分离","DP16"),
                           ("Qwen4 A2 BF16","BF16"), ("GLM-5.3-Flash 950PR FP8","原生 FP8"),
                           ("Qwen4 torch-npu 2.10.0.post7","Qwen4"), ("GLM CANN 9.2.0","GLM-5.4")]:
        loc("#edgeQuery").fill(query)
        assert expected in body(),(query,body()[:120])
        if query.endswith(" FP8"):
            assert "MXFP8" not in body()
    for query in ("DS1214 A2 950DT","DS1214 框架 0.35.0","Qwen4 A3 BF16","Qwen4 torch 2.10.0.post7"):
        loc("#edgeQuery").fill(query)
        assert not loc("#edgeRows article").count(),query
    loc("#edgeQuery").fill("Qwen4 950DT vLLM Ascend PD 分离")
    assert "MTP 草稿 P、D 各 2" in body() and "MTP 草稿 3" not in body()
    loc("#edgeQuery").fill("Qwen4 950DT vLLM Ascend 混部")
    assert "MTP 草稿 3" in body()
    select("device","950DT")
    loc("#edgeQuery").fill("DS1214")
    assert "Wide EP" in body()
    loc("[data-clear-edge]").click()
    select("npu","2.10.0.post7")
    assert "Qwen4" in body() and "GLM" not in body()
    loc("[data-clear-edge]").click()
    select("cann","9.2.0")
    assert "GLM-5.4" in body()
    loc("[data-clear-edge]").click()
    select("device","A2")
    select("model","Kimi-K3.1-Pro")
    assert "明确不支持" in body()
    select("model","Qwen4-35B-A3B")
    select("device","950PR")
    select("engine","vLLM Ascend")
    assert "未知" in body()
    select("device","A2")
    loc("#edgeQuery").fill("nightly-main")
    loc("[data-edge]").first.click()
    assert "W4A8 MTP" in loc("#fitResult").inner_text()
    loc("#costPanel summary").click()
    for k,v in dict(params=8,bits=16,kv=1024,cap=16,reserve=2,price=10,date="2026-12-30").items():
        loc(f"[data-val={k}]").fill(str(v))
    assert "下限 · 2 卡" in loc("#estimateOut").inner_text()
    loc("#basis").select_option("1")
    assert "34.945" in loc("#estimateOut").inner_text()
    assert "79.48999" in loc("#estimateOut").inner_text(),loc("#estimateOut").inner_text()
    assert loc("[data-val=rate]").is_disabled()
    loc("#basis").select_option("")
    assert "平均输出 未知" in loc("#estimateOut").inner_text()
    assert p.evaluate("document.documentElement.scrollWidth")<=width
    assert not errors,errors
    print(width,"PASS compatibility, explicit exclusions, unknown, evidence routing, capacity and token price")
    p.close()

with sync_playwright() as pw:
    b=pw.chromium.launch(channel=sys.argv[2] if len(sys.argv)>2 else None)
    for width in [1350,390,320]:
        check(b,width)
    b.close()
