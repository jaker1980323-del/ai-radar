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


class TitleTokenTests(unittest.TestCase):
    def test_chinese_bigrams(self):
        tokens = C.title_tokens("英伟达 H200 供货紧张")
        self.assertIn("供货", tokens)
        self.assertIn("h200", tokens)


if __name__ == "__main__":
    unittest.main()
