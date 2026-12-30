"""Offline search and share-link regression. python scripts/check_search.py dist/index.html msedge"""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright

queries = {"DS1214":"ds1214","Qwen":"q4-a2","GLM":"g53-a2","950":"q4-950dt",
           "PD 分离":"pd","大 EP":"wide","MTP":"mtp","HCCL_EXEC_TIMEOUT":"hccl",
           "W4A8":"q4-a2","GLM5.3 Flash A2":"g53-a2","v0.35.0rc1":"rc35",
           "grouped_matmul":"opref","notify wait":"hccl"}


def check(browser, path, w):
    page = browser.new_page(viewport={"width":w,"height":870})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.route("https://**/*",lambda route:route.abort())
    page.set_default_timeout(3000)
    page.goto(path.as_uri())
    loc=page.locator
    page.keyboard.press("Control+k")
    costs=[]
    for term,key in queries.items():
        cost=page.evaluate("""q=>{
          const input=document.querySelector('#cmdkInput');
          const t=performance.now();
          input.value=q;
          input.dispatchEvent(new Event('input',{bubbles:true}));
          document.querySelector('#cmdkResults').getBoundingClientRect();
          return performance.now()-t;
        }""",term)
        costs.append(cost)
        first=loc("#cmdkResults .cmdk-item").first.inner_text()
        assert "筛选" not in first,(term,first)
        if term=="PD 分离":
            assert "Snapdragon" not in loc("#cmdkResults").inner_text()
        if term=="grouped_matmul":
            assert "grouped_matmul" in first
            continue
        selector='#cmdkResults [data-id="'+key+'"]'
        if not loc(selector).count():
            for kind in ("plan","doc","topic"):
                button=loc(f"[data-more-kind={kind}]")
                if button.count():button.click()
        assert loc(selector).count(),(term,key,first)
        assert page.evaluate("document.documentElement.scrollWidth")<=w
    print(w,len(costs),"search ms median/max",round(sorted(costs)[len(costs)//2],1),round(max(costs),1))
    loc("#cmdkInput").fill("MTP")
    page.keyboard.press("Enter")
    assert "ref=mtp" in page.url and "num_speculative_tokens" in loc(".rad-hit").inner_text()
    loc("[data-locate=q4-a2]").first.click()
    page.reload()
    assert "实验性" in loc(".rad-hit").inner_text()
    assert page.evaluate("document.documentElement.scrollWidth")<=w
    loc(".rad-hit [data-job=learn]").click()
    print(loc(".rad-plan summary").first.inner_text())
    loc(".rad-plan summary").first.click()
    assert page.evaluate("document.documentElement.scrollWidth")<=w
    loc("#search").fill("大 EP")
    loc("#cmdkInput").wait_for(state="visible")
    page.keyboard.press("Enter")
    assert "DP16" in loc(".rad-hit").inner_text() or "--dp-size 16" in loc(".rad-hit").inner_text()
    assert not errors,errors
    page.close()


if __name__=="__main__":
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel=sys.argv[2] if len(sys.argv)>2 else None)
        for width in (1350,390):
            check(browser,Path(sys.argv[1]).resolve(),width)
        browser.close()
