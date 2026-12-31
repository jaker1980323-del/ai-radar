"""Run with a local offline artifact, using synthetic non-sensitive inputs only."""
import sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright

def check(browser,w):
    ctx=browser.new_context(viewport={"width":w,"height":880},offline=True)
    p=ctx.new_page()
    p.set_default_timeout(5800)
    errors=[];outgoing=[]
    p.on("pageerror",lambda e:errors.append(str(e)))
    p.on("request",lambda r:outgoing.append(r.url+(r.post_data or "")))
    url=Path(sys.argv[1]).resolve().as_uri()
    p.goto(url+"?role=fde&section=fit#desk")
    loc=p.locator
    def tab(k):
        loc('.kb-nav [data-value="'+k+'"]').click()
    def run(kind,s,*wanted):
        loc("#"+kind+"Text").fill(s)
        loc(f'[data-local={kind}][data-do=run]').click()
        a=loc("#"+kind+"Report")
        assert not loc("#"+kind+"Text").input_value()
        assert not a.locator("img,script,iframe").count()
        assert all(v in a.inner_text() for v in wanted),(wanted,a.inner_text()[:520])
        assert p.evaluate("document.documentElement.scrollWidth")<=w
    for k,v in [("cards","24"),("nodes","3")]:loc("#fitFields [name="+k+"]").fill(v)
    run("cfg","prefill:\n  tp: 1\n  dp: 8\n  ep: 8\ndecode:\n  dp: 16\n  ep: 16\n  tp: 1","24 卡","Prefill","Decode")
    run("cfg","vllm serve DeepSeek-V4.1-Flash-1214 --role prefill --tp 1 --dp 8 --ep 8\nvllm serve DeepSeek-V4.1-Flash-1214 --role decode --tp 2 --dp 16 --ep 16","错误","Wide EP","40 卡")
    run("cfg","vllm serve x --tp 0 --pp 2 --foo foo","错误","未知")
    run("cfg",'''vllm serve x --speculative-config '{"method":"mtp","num_speculative_tokens":3}' --thinking-token-budget 128''',"风险","thinking_token_budget")
    run("cfg",'{"motor_deploy_config":{"p_instances_num":2,"single_p_instance_pod_num":1,"p_pod_npu_num":4},"motor_engine_prefill_config":{"engine_type":"vllm","engine_config":{"tensor_parallel_size":8}}}',"错误","Pod")
    run("cfg","vllm serve x --tp 8 --dp $N","无法唯一确定拓扑")
    assert "独占合计" not in loc("#cfgReport").inner_text()
    run("cfg",'{"tp":8,"tp":1}',"无法唯一确定拓扑")
    run("cfg","tp: 8\nnodes: 4","超过可用")
    marker="NO_SEND_98ZZ"
    attack='<img src="https://invalid.example/'+marker+'" onerror="window.injection=1">'
    run("cfg",json.dumps({"new_key":attack}),"未知")
    tab("models")
    loc("#gapPanel summary").click()
    assert "43 个" in loc("#gapsFound").inner_text()
    loc("#ga0").select_option("Kimi-K3.1-Pro")
    assert "明确不支持" in loc("#gapsFound").inner_text()
    tab("faults")
    run("log","NPU out of memory HCCL_CONNECT_TIMEOUT KV Cache graph capture failed "+attack,"图编译","KV Cache","HCCL","显存分配")
    run("log","MTP enabled thinking_token_budget=64 ignored","特征命中","Runner","修复发行版本未知")
    run("log","MTP disabled thinking_token_budget=64","待核实")
    run("log","MTP enabled\nother request thinking_token_budget ignored","待核实")
    run("log","NotImplementedError _detect_quant_type W8A16","特征命中","W8A16")
    run("log","export HCCL_CONNECT_TIMEOUT=1200","未知")
    run("log","MMC_NOT_ENOUGH_MEMORY (-3016)","外部池","MetaService")
    run("log","TransferEngine initialization previously failed","首次初始化异常")
    run("log","HIXL timeout error 507046","PFC")
    run("log","vllm:external_prefix_cache_hits_total 0","待核实","PYTHONHASHSEED")
    run("log","MMC_LOCAL_CONFIG_PATH is not set","mmc-local.conf")
    run("log","HIXL No endpoint edges generated","/etc/hixlep","950DT")
    run("log",attack,"未知")
    assert not p.evaluate("window.injection")
    assert marker not in str(outgoing)+p.url+p.content()+p.evaluate("JSON.stringify([localStorage,sessionStorage])")
    assert not errors,errors
    print(w,"PASS local Bash YAML JSON, Motor, DS1214 PD, log candidates, HTML isolation, gaps")
    tab("ops")
    assert loc('[data-share-hit^="lab-"]').count()==8
    p.keyboard.press("Control+k")
    loc("#cmdkInput").fill("MatmulAllReduce")
    loc('[data-id="lab-gemm"]').first.click()
    assert "A3 标为不支持" in loc(".rad-hit").inner_text()
    tab("stack")
    loc("#upDemo").click()
    assert "Qwen4" in loc("#upResult").inner_text()
    loc("#up11").fill("9.2.0")
    loc("#upRun").click()
    assert "风险" in loc("#upResult").inner_text()
    loc("#up10").fill("9.99.0")
    loc("#upRun").click()
    assert "未定位" in loc("#upResult").inner_text()
    loc("#up10").fill("0.35.0rc1")
    loc("#up00").fill("0.34.0rc1")
    loc("#upRun").click()
    assert "LocalService" in loc("#upResult").inner_text()
    loc("button:visible[data-view=feed]").first.click()
    loc("#radWatch summary").first.click()
    for word in ("0.35.0rc2","MTP","MTP"):
        loc("#subWord").fill(word)
        loc("#subAdd").click()
    assert loc("[data-unsubscribe]").count()==2
    with p.expect_download() as down:
        loc("#subSave").click()
    content=down.value.path().read_bytes()
    data=json.loads(content)
    assert marker.encode() not in content and len(data["follow"])==2 and data["read"]
    for _ in range(2):
        loc("#subFile").set_input_files(dict(name="subscriptions.json",mimeType="application/json",buffer=content))
        p.wait_for_timeout(100)
    assert loc("[data-unsubscribe]").count()==2 and not loc("[data-ack]").count()
    loc("#subMode").select_option("fix")
    p.reload()
    assert loc("#subMode").input_value()=="fix"
    assert loc("[data-unsubscribe]").count()==2
    loc("#radWatch summary").first.click()
    assert p.evaluate("document.documentElement.scrollWidth")<=w
    assert not errors,errors
    print(w,"PASS operator search, upgrade, exact subscriptions and export/import")
    ctx.close()

with sync_playwright() as pw:
    b=pw.chromium.launch(channel=sys.argv[2] if len(sys.argv)>2 else None)
    for width in [1350,390,320]:
        check(b,width)
    b.close()
