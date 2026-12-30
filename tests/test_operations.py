import json
from datetime import datetime, timezone
from pathlib import Path
import unittest
from scripts.upstream import collect, changes
from scripts.field_health import records
from scripts.performance import extract


class Operations(unittest.TestCase):
    def test_fixed_sample(self):
        plans = records()["plans"]
        keys = {(p["model"],p["device"]) for p in plans if p["id"].startswith("cook-")}
        self.assertEqual(keys, {("Kimi-K3.1-Pro","A3")} |
                         {(m,d) for m in ["Kimi-K3","Qwen4-35B-A3B"] for d in ["950DT","950PR"]})
        for p in plans:
            if p["id"].startswith("cook-"):
                self.assertEqual(p["engine"],"SGLang")
                self.assertIn("snippets/configs/",p["url"])

    def test_pinned_benchmarks(self):
        js=Path("catalog/performance.js").read_text(encoding="utf8")
        rows=json.loads(js.split(" = ")[1].strip().removesuffix(";"))
        self.assertEqual(len({r["url"] for r in rows}),23)
        for r in rows:
            self.assertRegex(r["url"],r"^https://github.com/sgl-project/sglang/blob/[0-9a-f]{40}/.*#L\d+$")
            self.assertTrue(r["tpot"] or r["throughput"] or r["ttft"])
            self.assertTrue(all(r[k] > 0 for k in ["cards","input","output","concurrency"]))
            self.assertIsNone(r["percentile"])
            if r["model"]=="DeepSeek-V4.1-Flash":
                self.assertIn("1017",r["weight"])
        self.assertEqual([r["throughput"] for r in rows if r["throughput"]],["4459 tok/s"])

    def test_benchmark_isolation(self):
        chunk = "### Test\n**Model**: M\n**Hardware**: A3\n**Cards**: 4\n**Deploy Mode**: Mixed\n**Dataset**: random\n**Quantization**: BF16\n"
        a,b = extract(chunk+"**TTFT**: 20s\n"+chunk+"**TPOT**: 30ms\n","a.mdx")
        self.assertIsNone(a["tpot"])
        self.assertIsNone(b["ttft"])
        self.assertIsNone(b["version"])

    def test_partial_failures_rc_and_dedup(self):
        def fetch(url):
            if "vllm-project" not in url:
                raise OSError("unavailable")
            if "/pulls?" in url:
                return json.dumps([dict(merged_at=None),dict(merged_at="2026-09-09T01:00:00Z",
                    title="NPU graph change",html_url="https://github.com/org/repo/pull/2")])
            return json.dumps([dict(published_at=f"2026-09-0{i}T02:00:00Z",tag_name=tag,
                                    html_url="https://github.com/org/repo/releases/"+tag)
                               for i,tag in enumerate(["v1","v2rc1","v2"],1)])
        now = datetime.now(timezone.utc)
        first=collect(fetch,{}, {},{},now)
        again=collect(fetch,first,{},{},now)
        self.assertEqual(again,first)
        self.assertTrue(first["errors"])
        self.assertEqual(len(first["rows"]),4)
        self.assertEqual(first["rows"][1]["title"],"v1 → v2")
        self.assertEqual(first["rows"][2]["kind"],"RC")
        self.assertIn("发布待核",first["rows"][0]["kind"])

    def test_diff_from_same_file_only(self):
        from scripts.upstream import enrich
        base="https://github.com/sgl-project/sglang"
        a,b="a"*40,"b"*40
        row=dict(org="SGLang", prior=base+"/blob/"+a+"/x", url=base+"/blob/"+b+"/x",
                 compare=base+"/compare/"+a+"..."+b, key="original", time="first")
        enrich([row],lambda _:json.dumps(dict(files=[
            dict(filename="y",patch="+ wrong model"),dict(filename="x",patch="- --tp 1\n+ --tp 2",additions=1,deletions=1)])))
        self.assertEqual(row["patch"],"- --tp 1\n+ --tp 2")
        self.assertEqual((row["key"],row["time"]),("original","first"))

    def test_document_changed_once(self):
        def doc(blob,size):
            return {"library":{"docs":[dict(path="recipe.md",name="A",url="https://example.org",
                       blob=blob,examples=[dict(tab="A3",flags={"tp":size})])]}}
        a,b=doc("a",1),doc("b",2)
        change,=list(changes(a,b,"2026-12-30"))
        self.assertEqual(change["key"],"vLLM Ascend|recipe.md|b")
        self.assertIn("1 → 2",change["note"])
        self.assertEqual(list(changes(b,b,"2026-12-30")),[])
