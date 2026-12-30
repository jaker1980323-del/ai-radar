import os
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import collector as C  # noqa: E402


def make_item(item_id, title, source, source_id="test", minutes=0, **extra):
    published = (datetime.now(timezone.utc) - timedelta(minutes=minutes)).isoformat()
    item = {
        "id": item_id,
        "title": title,
        "url": "https://example.com/" + item_id,
        "source": source,
        "sourceId": source_id,
        "publishedAt": published,
        "category": "hardware",
        "kind": "news",
        "score": 1.0,
        "pack": "",
        "summary": "",
    }
    item.update(extra)
    return item


class ClassifyTests(unittest.TestCase):
    def test_model_release(self):
        self.assertEqual(C.classify("OpenAI 发布 GPT-6.2 Astra"), "model")

    def test_hardware_memory(self):
        self.assertEqual(C.classify("NVIDIA H200 192GB HBM3e 带宽升级"), "hardware")

    def test_framework_release(self):
        self.assertEqual(C.classify("vLLM 0.9 发布，支持新的推理调度"), "framework")

    def test_kind_release(self):
        self.assertEqual(C.kind_for("OpenAI 发布 GPT-6.2 Astra"), "release")

    def test_kind_leak(self):
        self.assertEqual(C.kind_for("曝英伟达 Rubin 推迟，供应链称未证实"), "leak")

    def test_alias_boundary(self):
        self.assertFalse(C.alias_in_title("H100", "H200 来了"))
        self.assertTrue(C.alias_in_title("H100", "H100 降价"))


class StoryTests(unittest.TestCase):
    def test_two_sources_cluster(self):
        items = [
            make_item("a", "NVIDIA H200 供货紧张，云厂商加价采购", "Source A", "a"),
            make_item("b", "NVIDIA H200 供货紧张 云厂商加价采购", "Source B", "b", minutes=30),
        ]
        stories = C.build_stories(items, {"models": [], "hardware": []})
        self.assertEqual(len(stories), 1)
        self.assertGreaterEqual(stories[0]["count"], 2)

    def test_unrelated_stays_separate(self):
        items = [
            make_item("a", "NVIDIA H200 供货紧张", "Source A", "a"),
            make_item("b", "苹果发布 macOS 27.3 开发者预览版", "Source B", "b", minutes=20),
        ]
        stories = C.build_stories(items, {"models": [], "hardware": []})
        self.assertEqual(stories, [])


class EventTests(unittest.TestCase):
    def test_all_items_get_an_event(self):
        items = [
            make_item("a", "NVIDIA H200 供货紧张，云厂商加价采购", "Source A", "a"),
            make_item("b", "苹果发布 macOS 27.3 开发者预览版", "Source B", "b", minutes=20),
        ]
        events = C.build_events(items, {"models": [], "hardware": []})
        self.assertEqual(len(events), 2)
        self.assertEqual(sum(event["count"] for event in events), 2)
        self.assertTrue(all(item.get("eventId") for item in items))
        self.assertEqual({event["sourceCount"] for event in events}, {1})

    def test_single_source_event_is_kept(self):
        items = [make_item("a", "一条暂时没有同题报道的消息", "Only Source", "a")]
        events = C.build_events(items, {"models": [], "hardware": []})
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["count"], 1)
        self.assertEqual(events[0]["sourceCount"], 1)
        self.assertEqual(events[0]["itemIds"], ["a"])

    def test_related_story_is_not_an_event_source(self):
        first = make_item("a", "AMD GPU 内核索引性能调优", "Source A", "a")
        second = make_item("b", "AMD 推出新款游戏显卡", "Source B", "b")
        first["impact"] = {"related": [{"url": second["url"]}]}
        events = C.build_events([first, second], {"models": [], "hardware": []})
        self.assertEqual(len(events), 2)

    def test_same_event_merges_sources(self):
        items = [
            make_item("a", "NVIDIA H200 供货紧张，云厂商加价采购", "Source A", "a"),
            make_item("b", "NVIDIA H200 供货紧张 云厂商加价采购", "Source B", "b", minutes=30),
        ]
        events = C.build_events(items, {"models": [], "hardware": []})
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["count"], 2)
        self.assertEqual(events[0]["sourceCount"], 2)
        self.assertEqual(len(set(events[0]["itemIds"])), 2)
        self.assertTrue(events[0].get("summary") is not None)

    def test_file_override_splits_item(self):
        items = [
            make_item("a", "NVIDIA H200 供货紧张，云厂商加价采购", "Source A", "a"),
            make_item("b", "NVIDIA H200 供货紧张 云厂商加价采购", "Source B", "b", minutes=30),
        ]
        events = C.build_events(items, {"models": [], "hardware": []}, {"splitItems": ["b"]})
        self.assertEqual(len(events), 2)
        self.assertEqual(sorted(event["count"] for event in events), [1, 1])

    def test_file_override_merges_items(self):
        items = [
            make_item("a", "NVIDIA H200 供货紧张", "Source A", "a"),
            make_item("b", "苹果发布 macOS 27.3 开发者预览版", "Source B", "b", minutes=20),
        ]
        events = C.build_events(items, {"models": [], "hardware": []}, {"mergeGroups": [["a", "b"]]})
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["count"], 2)


class TitleTokenTests(unittest.TestCase):
    def test_chinese_bigrams(self):
        tokens = C.title_tokens("英伟达 H200 供货紧张")
        self.assertIn("供货", tokens)
        self.assertIn("h200", tokens)


class FocusTests(unittest.TestCase):
    def test_ascend_and_domestic(self):
        focus = C.focus_for("DeepSeek 开源生产级昇腾推理代码")
        self.assertIn("ascend", focus)
        self.assertIn("domestic", focus)

    def test_english_spark_is_not_domestic(self):
        self.assertEqual(C.focus_for("NVIDIA RTX Spark systems"), [])

    def test_qwen_is_domestic(self):
        self.assertIn("domestic", C.focus_for("Qwen4 Max 发布"))

    def test_foreign_subject_comparing_kimi_is_not_domestic(self):
        self.assertNotIn(
            "domestic",
            C.focus_for("亚马逊发布开放权重 AI 模型 Ergo，宣称比 Kimi K3.1 Pro 更快更便宜"),
        )

    def test_foreign_subject_comparing_ascend_is_not_ascend(self):
        self.assertNotIn("ascend", C.focus_for("NVIDIA 新芯片对比华为昇腾"))

    def test_official_summary_can_add_ascend(self):
        self.assertIn("ascend", C.focus_for("DeepSeek 代码更新", "Update Ascend inference paths", True))


class EventIdentityTests(unittest.TestCase):
    def pair(self, a, b):
        return [make_item("a", a, "A", "a"), make_item("b", b, "B", "b", minutes=10)]

    def test_framework_update(self):
        pair = self.pair("vLLM Ascend 版本更新：v0.35.0", "vLLM-Ascend 0.35.0 released")
        self.assertEqual(len(C.build_events(pair, {})), 1)

    def test_revision_and_product_boundaries(self):
        for left, right in [
            ("DeepSeek-V4.1-Flash-1214 发布", "DeepSeek-V4.1-Flash-1017 发布"),
            ("vLLM Ascend 版本更新：v0.30.0.post1", "vLLM Ascend 版本更新：v0.30.0.post2"),
            ("vLLM Ascend 0.35.0 发布", "vLLM 0.35.0 发布"),
            ("DeepSeek V4.1 Flash 发布", "DeepSeek V4.1 Flash 实测"),
            ("DeepSeek V4.1 Flash 价格调整", "DeepSeek V4.1 Flash 部署教程"),
        ]:
            with self.subTest(title=left):
                pair = self.pair(left, right)
                self.assertEqual(len(C.build_events(C.dedupe(pair), {})), 2)

    def test_hosted_endpoints_are_not_weight_announcements(self):
        rows = self.pair("Qwen4-35B-A3B 开源", "Qwen4 35B A3B 上线 OpenRouter")
        rows[1]["sourceId"] = "openrouter"
        rows.append(dict(rows[1], id="tee", title="Qwen4 35B A3B (TEE) 上线 OpenRouter", url="https://example.com/tee"))
        self.assertEqual(len(C.build_events(C.dedupe(rows), {})), 3)

    def test_model_reports_share_one_release(self):
        rows = self.pair("Qwen4-35B-A3B，开源！", "千问Qwen4-35B-A3B正式开源")
        self.assertEqual(len(C.build_events(rows, {})), 1)

    def test_original_and_reprint_metadata(self):
        pair = self.pair("同一模型正式发布", "同一模型正式发布")
        pair[1]["official"] = True
        kept = C.dedupe(pair)[0]
        self.assertEqual(kept["source"], "B")
        self.assertEqual(kept["also"][0]["publishedAt"], pair[0]["publishedAt"])


class DedupeTests(unittest.TestCase):
    def test_official_wins_same_title(self):
        media = make_item("m", "DeepSeek 开源昇腾推理代码", "媒体", "media")
        official = make_item("o", "DeepSeek 开源昇腾推理代码", "DeepSeek", "deepseek-wechat")
        official["official"] = True
        official["score"] = 0.5
        media["score"] = 0.99
        result = C.dedupe([media, official])
        self.assertEqual(len(result), 1)
        self.assertTrue(result[0]["official"])
        self.assertEqual(result[0]["sourceId"], "deepseek-wechat")

    def test_official_absorbs_reordered_media_title(self):
        media = make_item(
            "m",
            "国产算力换挡提速：DeepSeek 开源生产级昇腾推理代码，实现全球第一梯队低延迟和经济性",
            "媒体",
            "media",
        )
        official = make_item(
            "o",
            "DeepSeek 开源生产级昇腾推理代码：国产算力换挡提速",
            "DeepSeek",
            "deepseek-wechat",
        )
        official["official"] = True
        result = C.dedupe([media, official])
        self.assertEqual(len(result), 1)
        self.assertTrue(result[0]["official"])
        self.assertEqual(result[0]["also"][0]["source"], "媒体")


class RoundupTests(unittest.TestCase):
    def test_roundup_extracts_ai_section(self):
        raw = (
            "<h2>1. 苹果发布新款显示器</h2><p>这是一条与 AI 无关的普通产品新闻。</p>"
            "<h2>8. 国产算力换挡提速：DeepSeek 开源生产级昇腾推理代码</h2>"
            "<p>DeepSeek 12 月 1 日宣布正式开源 DeepInfer 在华为昇腾平台上的生产级推理代码。</p>"
            '<p><a href="https://example.com/deepinfer">查看详情</a></p>'
        )
        entry = {
            "title": "IT早报 1202：今日重要科技资讯",
            "url": "https://example.com/roundup",
            "summary": "",
            "rawSummary": raw,
            "published": datetime.now(timezone.utc),
        }
        result = C.expand_roundups(
            {"id": "ithome", "name": "IT之家", "url": "https://example.com/rss", "roundup": True},
            [entry],
        )
        self.assertEqual(len(result), 1)
        self.assertIn("DeepSeek", result[0]["title"])
        self.assertEqual(result[0]["url"], "https://example.com/deepinfer")

    def test_roundup_off_keeps_entry(self):
        entry = {"title": "IT早报", "url": "https://example.com/a", "summary": "", "rawSummary": ""}
        result = C.expand_roundups({"id": "test", "url": "https://example.com/rss"}, [entry])
        self.assertEqual(result, [entry])


class CuratedModelTests(unittest.TestCase):
    def test_deepseek_is_always_in_catalog(self):
        item = make_item("ds", "DeepSeek V4.1 Flash release", "DeepSeek 公众号")
        merged = C.merge_curated_models([], [item])
        deepseek = [model for model in merged if model["id"] == "deepseek/deepseek-v4.1-flash-1017"]
        self.assertEqual(len(deepseek), 1)
        self.assertEqual(deepseek[0]["org"], "DeepSeek")
        self.assertEqual(deepseek[0]["newsCount"], 1)
        self.assertEqual(deepseek[0]["news"][0]["id"], "ds")

    def test_curated_model_does_not_duplicate(self):
        existing = [{"id": "deepseek/deepseek-v4.1-flash-1017", "name": "DeepSeek", "newsCount": 0}]
        merged = C.merge_curated_models(existing, [])
        matches = [model for model in merged if model["id"] == "deepseek/deepseek-v4.1-flash-1017"]
        self.assertEqual(len(matches), 1)


if __name__ == "__main__":
    unittest.main()
