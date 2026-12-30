"""Index official MindIE Motor templates by their actual engine roles."""
import json
import re
from concurrent.futures import ThreadPoolExecutor

REPO = "Ascend/MindIE-Motor"
ROOT = f"https://github.com/{REPO}/blob/"
TREE = f"https://api.github.com/repos/{REPO}/git/trees/master?recursive=1"
PATH = re.compile(r"model_configs/(vllm|sglang)/(models|pd_hybrid)/([\w.-]+)/(?:long_context/)?(A[235])/user_config\.json")
PARALLEL = {
    "TP": ("tensor_parallel_size", "tp-size", "tp_size"),
    "DP": ("data_parallel_size", "dp-size", "dp_size"),
    "PP": ("pipeline_parallel_size", "pp-size", "pp_size"),
}


def parse_config(raw, path):
    match = PATH.fullmatch(path)
    if not match:
        raise ValueError("Unknown template")
    engine, _, name, device = match.groups()
    data = json.loads(raw)
    spec = data["motor_deploy_config"]
    actual = {k[13:-7] for k in data if k.startswith("motor_engine_") and k.endswith("_config")}
    if actual == {"union"}:
        mode, roles = "mixed", [("union", "hybrid")]
    elif actual == {"prefill", "decode"}:
        mode, roles = "split", [("prefill", "p"), ("decode", "d")]
    else:
        raise ValueError("Ambiguous deployment roles")

    def positive(v):
        return v if type(v) is int and 0 < v < 1000000 else None

    rows = []
    for role, key in roles:
        part = data["motor_engine_" + role + "_config"]
        if part.get("engine_type", "").lower() != engine:
            raise ValueError("Template engine mismatch")
        conf = part["engine_config"]
        parallel = {}
        for label, keys in PARALLEL.items():
            for field in keys:
                if positive(conf.get(field)):
                    parallel[label] = conf[field]
                    break
        rows.append(dict(role=role, instances=positive(spec.get(key+"_instances_num")),
                         pods=positive(spec.get("single_"+key+"_instance_pod_num")),
                         npu=positive(spec.get(key+"_pod_npu_num")), parallel=parallel))
    return dict(mode=mode, roles=rows, device=device, hardware=str(spec.get("hardware_type") or "")[:50],
                engine="vLLM" if engine == "vllm" else "SGLang", name=name,
                variant="长上下文" if "/long_context/" in path else "标准目录")


def collect(fetch, previous, now, *, force=False):
    tree = json.loads(fetch(TREE))
    sha = tree["sha"]
    if tree.get("truncated") or not re.fullmatch("[a-f0-9]{40}", sha):
        raise ValueError("Incomplete Motor tree")
    nodes = {x["path"]: x["sha"] for x in tree["tree"] if x["type"] == "blob"}
    old = {x["path"]: x for x in previous.get("rows", [])}
    base = ROOT + sha + "/"
    day = now.date().isoformat()

    def template(path):
        prev = old.get(path)
        try:
            if not force and prev and prev["blob"] == nodes[path]:
                row = {k: prev[k] for k in ("mode", "roles", "device", "hardware", "engine", "name", "variant")}
                observed = prev.get("observed", "")
            else:
                row = parse_config(fetch(f"https://raw.githubusercontent.com/{REPO}/{sha}/{path}"), path)
                observed = prev.get("observed","") if prev and prev.get("blob")==nodes[path] else day if old else ""
            env = path.rsplit("/", 1)[0] + "/env.json"
            if prev and prev.get("blob")==nodes[path] and bool(prev.get("env"))==(env in nodes):
                return dict(row,url=prev["url"],path=path,env=prev.get("env",""),blob=nodes[path],observed=observed)
            return dict(row, url=base+path, path=path, env=base+env if env in nodes else "",
                        blob=nodes[path], observed=observed)
        except (KeyError, ValueError, TypeError, AttributeError, OSError, RuntimeError):
            return None

    paths = sorted(p for p in nodes if PATH.fullmatch(p))
    if not paths or len(paths) > 160:
        raise ValueError("Unexpected template index")
    with ThreadPoolExecutor(max_workers=5) as pool:
        rows = [r for r in pool.map(template, paths) if r]
    if not rows:
        raise ValueError("No validated templates")
    return dict(rows=rows, date=day, base=base, skipped=len(paths)-len(rows))
