import unittest
from urllib.error import HTTPError
from scripts.field_health import records, check, urls
from scripts.knowledge import release_changes
import collector


class FieldTests(unittest.TestCase):
    def test_reviewed_data(self):
        data = records()
        plans = data["plans"]
        keys = {(r["model"], r["device"], r["engine"]) for r in plans}
        self.assertEqual(len(keys), len(plans))
        self.assertEqual(len(keys), 22)
        self.assertEqual(len(data["topics"]), 8)
        ids = {r["id"] for r in plans + data["refs"]} | {"ds1214"}
        for topic in data["topics"]:
            self.assertFalse(set(topic["links"]) - ids)
        for plan in plans:
            self.assertRegex(plan["url"], r"/blob/[a-f0-9]{40}/.+#L[0-9]+$")
            if plan["model"] in ("Qwen4-35B-A3B", "GLM-5.4") and plan["engine"]=="vLLM Ascend":
                self.assertEqual(plan["status"], "实验性")
        self.assertNotIn(("HY4.1-Flash","A3","vLLM Ascend"), keys)
        self.assertNotIn(("Kimi-K3.1-Pro","950PR","vLLM Ascend"), keys)

    def test_link_health(self):
        data = records()
        targets = urls(data)
        def fetch(url, **kwargs):
            if url in targets[:2]:
                raise HTTPError(url,404 if url==targets[0] else 429,"",{},None)
            return b"doc",url,"text/html"
        results=check(fetch,data,"2026-12-30",{})["results"]
        self.assertEqual(results[targets[0]],"gone")
        self.assertEqual(results[targets[1]],"unknown")
        self.assertEqual(results[targets[2]],"ok")
        self.assertEqual(len(results),len(set(targets)))

    def test_release_diff(self):
        previous={"url":"prev","tag":"v1"}
        self.assertFalse(release_changes(previous,"v1","prev","day"))
        changes=release_changes(previous,"v2","next","day")
        self.assertEqual(changes[0]["before"],"v1")
        self.assertEqual(release_changes({"tag":"v2","changes":changes},"v2","next","day2"),changes)

    def test_quantized_variants(self):
        def key(precision):
            return collector.product_event("GLM-5.3-Flash "+precision+" 发布")
        self.assertNotEqual(key("W8A8"),key("W8A8C8"))
        self.assertNotEqual(key("W8A8-MXFP8"),key("W8A8"))
        self.assertEqual(key("W8A8"),key("w8a8"))
