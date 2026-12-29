import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import collector as c
from scripts.restore_snapshot import restore


class SourceTests(unittest.TestCase):
    def setUp(self):
        self.sources = {s["id"]: s for s in c.load_config()["sources"]}
        self.wx = self.sources["qwen-wechat"]
        self.url = "https://mp.weixin.qq.com/s?__biz=" + self.wx["wechatBiz"] + "&mid=18"

    def article(self, key="infoq", title="推理加速实测"):
        src = self.sources[key]
        item = c.build_item(src, title, self.url if src.get("wechatBiz") else src["url"],
                            "同一设备的吞吐对比", c.now_tz())
        item.update(category="tech", kind="benchmark", pack=src["pack"])
        c.assess(item, src)
        item["score"] = c.score_item(item, 1.0)
        return item

    def test_account_and_domain(self):
        self.assertTrue(c.origin_matches(self.wx, self.url))
        self.assertFalse(c.origin_matches(self.sources["seed-wechat"], self.url))
        self.assertFalse(c.origin_matches(self.wx, self.url.replace("qq.com", "qq.com.example.org")))
        self.assertFalse(c.origin_matches(self.wx, self.url + "&__biz=other"))
        self.assertTrue(c.origin_matches(self.sources["ascend-release"], "https://github.com/Ascend/pytorch/releases/tag/v1"))
        self.assertFalse(c.origin_matches(self.sources["ascend-release"], "https://github.com/Ascend/other/releases/tag/v1"))

    def test_invalid_relay(self):
        with patch.object(c, "http_get", return_value=(b"data", "", "")), patch.object(
                c, "parse_feed", return_value=[{"url": "https://example.com/"}]):
            with self.assertRaises(ValueError):
                c.collect_rss(self.wx, 5)

    def test_labels(self):
        self.assertEqual(self.article("qwen-wechat")["channel"], "wechat")
        self.assertEqual(self.article("semi-wechat")["channel"], "specialist")
        self.assertFalse(self.article("semi-wechat")["official"])
        self.assertIn("快讯", self.article("ithome", "深度 deepin 27 系统前瞻")["cautions"])
        self.assertNotIn("快讯", self.article("ithome", "手机端推理实测")["cautions"])

    def test_ranking_and_totals(self):
        clean = self.article()
        rumor = self.article(title="曝推理加速性能炸裂")
        self.assertLess(rumor["score"], clean["score"])
        self.assertIn("预测待核", self.article(title="Nvidia to launch new GPUs")["cautions"])
        day = c.build_days([clean, rumor], c.now_tz().date())[0]
        self.assertEqual(len(day["picks"]), 1)
        self.assertIn("共 2 条", day["overview"])
        self.assertFalse(c.build_days([rumor], c.now_tz().date())[0]["picks"])

    def test_advertising(self):
        items = [self.article(title="赞助内容 GPU 新品")]
        self.assertEqual(c.process_source(self.sources["infoq"], items, re.compile("never"), 45), [])

    def test_archive_cannot_inherit_official_badge(self):
        article = self.article("qwen-wechat")
        c.refresh_items([article], {"sources": []})
        self.assertFalse(article["official"])
        self.assertEqual(article["channel"], "archive")

    def test_restoration_only_advances(self):
        with tempfile.TemporaryDirectory() as temp:
            page = Path(temp) / "page"
            data = Path(temp) / "data"
            data.write_text('{"generatedAt":"2026-01-01T00:00:00+08:00"}', encoding="utf-8")
            for day in ("03", "02"):
                payload = dict(schema=1, generatedAt="2026-01-" + day + "T00:00:00+08:00", items=[day])
                page.write_text("<script>window.NEWS_DATA = " + json.dumps(payload) + ";</script>", encoding="utf-8")
                restore(page, data)
            self.assertEqual(json.loads(data.read_text(encoding="utf-8"))["items"], ["03"])
