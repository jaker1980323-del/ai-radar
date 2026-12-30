import unittest
from datetime import datetime

from scripts.signals import PORTALS, collect, compare_support, listing, matrix, notice


class PublicSignals(unittest.TestCase):
    def parse(self, budget, suffix=""):
        text = "发布时间：2026-12-01 项目名称：AI算力租赁项目 预算金额" + budget + suffix
        return notice(text, "https://example.org", PORTALS[0])

    def test_budget_and_time(self):
        row = self.parse("：7.25 万元", "提交投标文件截止时间：2026年 12 月 18 日 09时00分")
        self.assertEqual(row["budget"], "7.25万元")
        self.assertEqual(row["deadline"], "2026-12-18T09:00+08:00")
        self.assertEqual(row["name"], "AI算力租赁项目")
        self.assertEqual(self.parse("（元）：830000")["budget"], "830000元")

    def test_no_guessing(self):
        row = self.parse("：88", "获取文件截止时间：2026-12-01 18:00")
        self.assertFalse(row["deadline"])
        self.assertFalse(row["budget"])

    def test_listing(self):
        path = "/jyxxcggg/20261210/1234.html"
        raw = f'<a href="{path}">智算平台采购</a><a href="https://example.org{path}">算力</a>'
        self.assertEqual(list(listing(raw, PORTALS[0])), ["https://ggzyfw.beijing.gov.cn"+path])

    def test_fallback(self):
        def failure(_):
            raise TimeoutError
        data = collect(failure, str, {}, datetime(2026, 12, 30))
        self.assertTrue(data["matrix"]["cached"])
        self.assertFalse(any(h["ok"] for h in data["health"]))
        self.assertTrue(all(r["deadline"][:10] < "2026-12-30" for r in data["notices"]))

    def test_matrix_change_history(self):
        now = datetime(2026, 12, 30)
        row = dict(model="Example", device="A", status="上游支持", line=1)
        old = dict(url="a", rows=[row])
        new = dict(url="b", rows=[dict(row, status="停止维护", line=3)])
        data = compare_support(old, new, now)
        self.assertEqual(data["changes"][0]["oldUrl"], "a#L1")
        self.assertEqual(data["changes"][0]["url"], "b#L3")
        self.assertEqual(len(compare_support(data, new, now)["changes"]), 1)
        self.assertFalse(compare_support(data, new, datetime(2027, 2, 1))["changes"])
        self.assertFalse(compare_support({}, new, now)["changes"])
        self.assertFalse(compare_support(dict(old, rows=[dict(row, device="B")]), new, now)["changes"])
        self.assertFalse(compare_support(dict(old, rows=[row, row]), new, now)["changes"])

    def test_support_column(self):
        text = "| Model | Support | Hardware |\n| [Qwen3](doc) | 🔴 | A2/A3 | ✅ |\n| Model | Support | Note |\n| GLM | ✅ | Other |"
        result = matrix(text, "a"*40, "2026-12-20")
        self.assertEqual(len(result["rows"]), 1)
        self.assertEqual(result["rows"][0]["status"], "停止维护")
