import unittest
from datetime import datetime

from scripts.knowledge import collect, examples, index, install, sglang_index


class KnowledgeTests(unittest.TestCase):
    def test_guide(self):
        keys = ["vLLM", "vLLM Ascend", "CANN Toolkit + Ops", "TorchNPU", "PyTorch"]
        rows = "".join(f"<tr><td>stack</td><td>{k}</td><td>1.0</td><td>test</td></tr>" for k in keys)
        html = "<table>Validated version" + rows + "</table>"
        with self.assertRaises(ValueError):
            install(html, "2026-12-30")
        html += "<table><tr><td>vllm-ascend:v1-a5</td><td>950DT</td><td>Ubuntu</td></tr></table>"
        result = install(html, "2026-12-30")
        self.assertEqual(result["images"][0]["device"], "950DT")
        self.assertEqual(len(result["versions"]), 5)

    def test_examples_are_separate(self):
        text = ('=== "A3"\nvllm serve model \\\n --tensor-parallel-size 4 \\\n --max-num-seqs $N\n'
                '=== "A2"\nvllm serve model --max-model-len=8192\n')
        a, b = examples(text)
        self.assertEqual(a["flags"], {"tensor-parallel-size": "4"})
        self.assertEqual(b["tab"], "A2")
        self.assertEqual(b["flags"], {"max-model-len": "8192"})

    def test_no_first_run_changes(self):
        obj = dict(path="docs/source/tutorials/models/ABC.md", type="blob", sha="1")
        tree = dict(sha="a"*40, tree=[obj])
        docs = index(tree, {}, "2026-12-29")
        self.assertFalse(docs[0]["observed"])
        obj["sha"] = "2"
        updated = index(tree, dict(docs=docs), "2026-12-30")
        self.assertEqual(updated[0]["event"], "更新")
        self.assertEqual(updated[0]["observed"], "2026-12-30")

    def test_sglang_scoped_to_ascend(self):
        paths = ["docs/docs/hardware-platforms/ascend-npus/model-deployment/tutorials/qwen.mdx",
                 "docs/docs/hardware-platforms/other/model-deployment/tutorials/qwen.mdx"]
        tree = dict(sha="a"*40, tree=[dict(path=p, sha="1") for p in paths])
        self.assertEqual(len(sglang_index(tree, {}, "2026-12-30")["docs"]), 1)
        tree["truncated"] = True
        with self.assertRaises(ValueError):
            sglang_index(tree, {}, "2026-12-30")

    def test_failure_retains_last_snapshot(self):
        def fail(_):
            raise TimeoutError()
        data = collect(fail, {"stack": {"date": "2026-12-29"}}, datetime(2026, 12, 30))
        self.assertEqual(data["stack"], {"date": "2026-12-29", "cached": True})
        self.assertTrue(data["library"]["cached"])
        self.assertTrue(data["sg"]["cached"])
