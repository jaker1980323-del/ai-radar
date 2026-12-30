import json
import unittest
from datetime import datetime

from scripts.motor import collect, parse_config

PATH = "model_configs/vllm/pd_hybrid/qwen3_8b/A3/user_config.json"


def engine(tp):
    return dict(engine_type="vllm", engine_config={"tensor_parallel_size": tp, "model": "/local"})


class MotorTests(unittest.TestCase):
    def test_hybrid(self):
        raw = json.dumps(dict(motor_engine_union_config=engine(2),
                              motor_deploy_config=dict(hybrid_instances_num=2, hybrid_pod_npu_num=8)))
        row = parse_config(raw, PATH)
        self.assertEqual(row["mode"], "mixed")
        self.assertEqual(row["roles"][0]["instances"], 2)
        self.assertNotIn("/local", str(row))
        self.assertIsNone(row["roles"][0]["pods"])

    def test_roles_take_precedence_over_directory(self):
        data = dict(motor_deploy_config=dict(p_instances_num=1, d_instances_num=3),
                    motor_engine_prefill_config=engine(2), motor_engine_decode_config=engine(8))
        row = parse_config(json.dumps(data), PATH)
        self.assertEqual(row["mode"], "split")
        self.assertEqual([x["parallel"]["TP"] for x in row["roles"]], [2, 8])
        self.assertEqual([x["instances"] for x in row["roles"]], [1, 3])
        data["motor_engine_union_config"] = engine(1)
        with self.assertRaises(ValueError):
            parse_config(json.dumps(data), PATH)

    def test_unchanged_examples_use_cache(self):
        requests = []

        def fetch(url):
            if "trees/" in url:
                return json.dumps(dict(sha="a"*40, tree=[dict(path=PATH, sha="b", type="blob")]))
            requests.append(url)
            return json.dumps(dict(motor_engine_union_config=engine(1), motor_deploy_config={}))

        old = collect(fetch, {}, datetime(2026, 12, 30))
        new = collect(fetch, old, datetime(2026, 12, 31))
        self.assertEqual(len(requests), 1)
        self.assertEqual(new["rows"][0]["observed"], "")
        self.assertFalse(new["rows"][0]["env"])
