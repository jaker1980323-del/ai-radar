import json
from pathlib import Path
import subprocess
import unittest
from itertools import product

ROOT = Path(__file__).resolve().parents[1]


def data(name):
    source = (ROOT / "catalog" / (name + ".js")).read_text(encoding="utf8")
    return json.JSONDecoder().raw_decode(source.split("=", 1)[1].strip())[0]


class Engineering(unittest.TestCase):
    def test_audit_partition(self):
        known = {(x["model"], x["device"], x["engine"]) for x in data("field")["plans"]}
        known.update(("GLM-5.3-Flash", h, "MindIE Motor") for h in ("A2", "A3"))
        gaps = data("gaps")
        missing = {tuple(g[:3]) for g in gaps}
        universe = set(product({m for m, _, _ in known}, ["A2", "A3", "950DT", "950PR"],
                               ["MindIE Motor", "vLLM Ascend", "SGLang"]))
        self.assertEqual((len(known), len(gaps), len(missing)), (29, 43, 43))
        self.assertEqual(universe - known, missing)
        self.assertEqual([g[1] for g in gaps if g[3] == "negative"], ["A2", "950PR"])

    def test_accuracy_scope(self):
        from scripts.accuracy import ROOT as upstream
        rows = data("accuracy")
        self.assertEqual(len({x["url"] for x in rows}), 17)
        self.assertTrue(all(x["url"].startswith(upstream) and "throughput" not in x for x in rows))
        self.assertEqual(sum(x["unit"] == "%" for x in rows), 9)
        self.assertEqual(sum(x["batch"] is not None for x in rows), 3)
        self.assertTrue(all("旧版" in x["mode"] for x in rows if x["model"].startswith("GLM") and x["hardware"] == "A3"))

    def test_pairs(self):
        pairs = data("stack")
        self.assertEqual(len(set(tuple(r[:3]) for r in pairs)), 22)
        for npu, torch, cann, line in pairs:
            self.assertGreater(line, 0)
            for version in (npu, torch, cann):
                self.assertRegex(version, r"^\d+\.\d+\.\d+(\.post\d+)?$")

    def test_static_inputs(self):
        subprocess.run(["node", "-e", r"""
global.window=global;
require("./catalog/local.js");
require("./catalog/stack.js");
const a=require("assert");
const p={model:"GLM-5.3-Flash",device:"950PR",engine:"vLLM Ascend",weight:"原生 FP8",mode:"混部",version:"0.35.0rc2",cards:8,nodes:1};
const test=(s,key,opts={})=>a(radarLocal.check(s,{...p,...opts}).flat().join(" ").includes(key),key);
test("vllm serve GLM-5.3-Flash --tp 8 --block-size 128","预设冲突");
test("vllm serve Qwen4-35B-A3B --quantization ascend --tp 2","BF16",{device:"A2",model:"Qwen4-35B-A3B",weight:"BF16"});
const qdt={model:"Qwen4-35B-A3B",device:"950DT",weight:"W4A8C8-MXFP",mode:"PD 分离"};
const roles="prefill:\n  tp: 1\n  mtp: true\n  num_speculative_tokens: 3\n  kv_cache_dtype: mxfp8\ndecode:\n  tp: 1\n  kv_cache_dtype: fp8";
test(roles,"PD 两侧各 2",qdt);
test(roles,"KV 数据类型声明不同",qdt);
test('export VLLM_KV_CACHE_LAYOUT=LBHNC\nvllm serve Qwen4-35B-A3B --role prefill --tp 1\nexport VLLM_KV_CACHE_LAYOUT=BLHNC\nvllm serve Qwen4-35B-A3B --role decode --tp 1',"KV 布局声明不同",qdt);
a(!radarLocal.check(roles.replace("tokens: 3","tokens: 2").replace("dtype: fp8","dtype: mxfp8"),{...p,...qdt}).flat().includes("qdt"));
test("version: 0.35.0rc1","声明版本不同");
test("torch_npu_version: 2.14.0\ntorch: 2.14.0\ncann: 9.2.0","命中配套表");
test("torch_npu: 2.14.0\ntorch: 2.14.0\ncann: 9.3.0","配套不同");
test('{"tp":8,"dp":2,"pp":2,"ep":8}',"32 卡");
test("vllm serve x --tp 2 --tensor-parallel-size 4","不同取值");
test("vllm serve x --tp $(bad)","未知");
for(const raw of ["tp: 4\ndp: $N","vllm serve a --tp 8 --tp 1",'{"tp":1,"tp":2}', '{"tp":4,"dp":null}']){
 const result=radarLocal.check(raw,p).flat().join(" ");
 a(result.includes("无法唯一确定拓扑")&&!result.includes("独占合计"));
}
test("tp: 4\nnodes: 3","超过可用");
test("prefill:\n  dp: 8\n  nodes: 1\ndecode:\n  dp: 8\n  nodes: 1","共需 2 台");
test("prefill:\n  tp: 1\ndecode:\n  tp: 1","折合 2 卡",{device:"A3"});
test("{invalid","未知");
test("a".repeat(65537),"未知");
a(!radarLocal.parse("unknown:\n  tp: 99").active.length);
a(!radarLocal.check("vllm serve unknown --block-size 128",p).flat().includes("glm"));
"""], cwd=ROOT, check=True)

    def test_read_merge(self):
        subprocess.run(["node", "-e", r"""
global.window=global;
require("./catalog/subscriptions.js");
const a=require("assert");
const s=radarSubscriptions({storeGet:()=>null,storeSet:()=>{},watchOption:()=>{},followSet:new Set()});
const rows=[{key:"a"},{key:"b"}], unread=new Set(), ack=new Set(["a"]);
const file={size:1,text:async()=>JSON.stringify({schema:"radar.follow/1",mode:"fix",follow:[],read:[],unread:["a","b","missing"]})};
(async()=>{
 await s.merge(file,rows,unread,new Set(),ack);
 a.deepStrictEqual([...unread],["b"]);
 a(s.accepts({title:"fix HCCL hang"}));
 a(!s.accepts({title:"new model"}));
 await a.rejects(s.merge({size:2000000},rows,unread,new Set(),ack));
})().catch(e=>{console.error(e);process.exitCode=1});
"""], cwd=ROOT, check=True)
