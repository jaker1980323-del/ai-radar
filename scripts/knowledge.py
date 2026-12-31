"""Read-only snapshots of upstream installation tables, model examples and operator docs."""
import json
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from html import unescape

REPO = "vllm-project/vllm-ascend"
GUIDE = "https://docs.vllm.ai/projects/ascend/en/main/getting_started/installation.html"
PROJECTS = {"vLLM Ascend": REPO, "vLLM": "vllm-project/vllm", "SGLang": "sgl-project/sglang",
            "Transformers": "huggingface/transformers"}
FEATURES = {
    "graph_mode": ("图模式与编译", "对比预热耗时、稳定阶段时延和显存占用，关注动态形状的回退条件。"),
    "quantization": ("量化部署", "先确认权重格式和硬件支持，再核对量化后精度与吞吐。"),
    "context_parallel": ("上下文并行", "长输入优先看首字时延，同时核对切分粒度和通信开销。"),
    "speculative_decoding": ("投机解码", "结合草稿接受率、每步耗时和并发量判断是否有收益。"),
    "expert_parallelism_load_balancer": ("MoE 专家负载均衡", "排查专家热点，比较各卡 token 分布和跨卡通信时间。"),
    "kv_cache_cpu_offload": ("KV Cache 卸载", "留意主机内存与搬运带宽，分别测量缓存命中及未命中时延。"),
    "flash_attention": ("Flash Attention", "对照输入布局、掩码和精度要求，检查长序列的注意力开销。"),
    "pipeline_parallel": ("流水线并行", "查看分层方式，以实际批次观察流水线空闲和跨节点通信。"),
}
OPERATORS = {
    "grouped_matmul_swiglu_quant": ("MoE · 矩阵乘与激活量化", "关注专家分组、量化尺度及中间张量读写。"),
    "sparse_flash_attention_vllm": ("稀疏注意力", "核对稀疏索引、有效序列长度和 KV 布局。"),
    "transpose_kv_cache_by_block": ("KV Cache 块转置", "定位缓存布局转换的带宽开销，核查块大小和地址映射。"),
    "fused_transpose_gated_rmsnorm": ("门控 RMSNorm 融合", "检查转置前后的轴顺序、归一化维度与中间精度。"),
    "quant_lightning_indexer_v2": ("量化稀疏索引", "核对索引选择范围、量化输入及后续注意力算子的接口。"),
    "fast_concat_qkv_beta": ("QKV 拼接", "关注输入张量连续性、拼接维度和结果布局。"),
}
GUIDES = {"add_custom_aclnn_op": "接入自定义 aclnn 算子", "triton_operators": "Triton 算子开发",
          "contributing_tilelang_operators": "TileLang 算子开发", "operator_quality_bar": "算子质量要求"}
EXAMPLES = ("DeepSeek-V4-Flash", "DeepSeek-V4.1-Flash", "DeepSeek-V4-Pro", "Qwen3-Dense",
            "Qwen4-35B-A3B", "Qwen3.5-27B-Qwen3.6-27B", "GLM5.4", "Kimi-K3.1-Pro",
            "MiniMax-M3.1-Flash", "HY4.1-Flash")
PARAMS = ("tensor-parallel-size", "data-parallel-size", "pipeline-parallel-size", "max-model-len",
          "max-num-batched-tokens", "max-num-seqs", "gpu-memory-utilization", "kv-cache-dtype",
          "quantization", "block-size", "enable-expert-parallel", "enable-chunked-prefill")


def install(html, day):
    versions, images = {}, []
    for table in re.findall(r"<table\b.*?</table>", html, re.S):
        stack = "Validated version" in table
        for line in re.findall(r"<tr\b.*?</tr>", table, re.S):
            cells = [unescape(re.sub("<[^>]+>", "", c)).strip()
                     for c in re.findall(r"<td\b[^>]*>(.*?)</td>", line, re.S)]
            if stack and len(cells) == 4 and re.fullmatch(r"[\w.+-]{1,65}", cells[2]):
                key = cells[1]
                if key == "Ascend HDK":
                    key += " · " + cells[3].split(" for ")[-1]
                versions[key] = cells[2]
            elif stack and len(cells) == 2 and "Driver and firmware for " in cells[1]:
                versions["Ascend HDK · " + cells[1].split(" for ")[-1]] = cells[0]
            elif len(cells) == 3 and re.fullmatch(r"vllm-ascend:v[\w.-]+", cells[0]):
                images.append(dict(image=cells[0], device=cells[1], os=cells[2]))
    if not images or not {"vLLM", "vLLM Ascend", "CANN Toolkit + Ops", "TorchNPU", "PyTorch"} <= versions.keys():
        raise ValueError("Incomplete upstream guide")
    return dict(versions=versions, images=images, url=GUIDE, date=day)


def examples(text):
    """Keep allowlisted literal flags together per command, never execute shell or expand variables."""
    results, tab, section = [], "", ""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line.startswith("### "):
            section = line[4:].split("{")[0].strip()[:95]
            tab = ""
        if line.startswith('=== "'):
            tab = line.split('"')[1][:65]
        if not re.match(r"^\s*(?:exec )?vllm serve\s", line):
            continue
        flags = {}
        for part in lines[i:i+80]:
            for key, value in re.findall(r"--([\w-]+)(?:[= ]+([^\s\\]+))?", part):
                if key not in PARAMS:
                    continue
                if key.startswith("enable-") and not value:
                    flags[key] = "开启"
                elif re.fullmatch(r"[a-zA-Z0-9_.+-]{1,32}", value):
                    flags[key] = value
            if not part.rstrip().endswith("\\"):
                break
        if flags and len(results) < 8:
            results.append(dict(section=section, tab=tab, line=i+1, flags=flags))
    return results


def index(tree, previous, day):
    sha = tree["sha"]
    if tree.get("truncated") or not re.fullmatch("[0-9a-f]{40}", sha):
        raise ValueError("Incomplete tree")
    old = {r["path"]: r for r in previous.get("docs", [])}
    docs = []
    for obj in tree["tree"]:
        path = obj["path"]
        if obj["type"] != "blob" or not path.endswith(".md"):
            continue
        name = path.split("/")[-1][:-3]
        tip = ""
        if path.startswith("docs/source/tutorials/models/") and name != "index" and ".inc" not in name:
            kind, title = "模型", name
        elif path.startswith("docs/source/user_guide/feature_guide/") and name in FEATURES:
            kind = "技术"
            title, tip = FEATURES[name]
        elif path.startswith("docs/source/developer_guide/") and name in GUIDES:
            kind, title = "算子", GUIDES[name]
        elif path.startswith("csrc/") and name == "README" and path.split("/")[-2] in OPERATORS:
            kind, name = "算子", path.split("/")[-2]
            title, tip = OPERATORS[name]
        else:
            continue
        prior = old.get(path, {})
        modified = prior.get("blob") != obj["sha"]
        observed = (day if old else "") if modified else prior.get("observed", "")
        docs.append(dict(path=path, kind=kind, title=title, name=name, tip=tip, blob=obj["sha"],
                         observed=observed, event=("更新" if prior else "新增") if modified else prior.get("event", ""),
                         url=(prior.get("url") if not modified else None) or f"https://github.com/{REPO}/blob/{sha}/{path}"))
    if not any(r["kind"] == "模型" for r in docs):
        raise ValueError("Missing model guides")
    return docs


def sglang_index(tree, previous, day):
    sha = tree["sha"]
    if tree.get("truncated") or not re.fullmatch("[0-9a-f]{40}", sha):
        raise ValueError("Incomplete SGLang tree")
    prefix = "docs/docs/hardware-platforms/ascend-npus/"
    old = {r["path"]: r for r in previous.get("docs", [])}
    titles = {"operator_development": "算子开发", "operator_performance_optimizing": "算子性能优化",
              "parameter_tuning": "推理参数调优", "profiling": "性能分析", "quantization": "量化部署",
              "accuracy_evaluation": "精度评测", "performance_testing": "推理性能测试",
              "environment_variables": "环境变量", "installation": "安装与环境搭建", "quick_start": "快速启动"}
    docs = []
    for obj in tree["tree"]:
        path = obj["path"]
        if not path.startswith(prefix) or not path.endswith(".mdx"):
            continue
        slug = path[len(prefix):-4]
        name = slug.split("/")[-1]
        if slug.startswith(("model-deployment/tutorials/", "model-deployment/best-practices/")):
            kind = "模型"
            title = name.replace("_", "-") + (" · 最佳实践" if "best-practices/" in slug else " · 部署教程")
        elif name in titles:
            kind = "算子" if name.startswith("operator_") else "技术"
            title = titles[name]
        else:
            continue
        prior = old.get(path, {})
        modified = prior.get("blob") != obj["sha"]
        observed = (day if old else "") if modified else prior.get("observed", "")
        docs.append(dict(path=path, kind=kind, title=title, name=name, framework="SGLang", blob=obj["sha"],
                         observed=observed, event=("更新" if prior else "新增") if modified else prior.get("event", ""),
                         url="https://docs.sglang.io/docs/hardware-platforms/ascend-npus/" + slug,
                         source=(prior.get("source") if not modified else None) or f"https://github.com/sgl-project/sglang/blob/{sha}/{path}"))
    if not docs:
        raise ValueError("Missing SGLang docs")
    return dict(docs=docs, date=day)


def release_changes(old, tag, url, day):
    """Keep transitions only when the monitored stable tag actually changes."""
    history = list(old.get("changes", []))
    if old.get("tag") and old["tag"] != tag:
        history.insert(0, dict(before=old["tag"], after=tag, date=day,
                               oldUrl=old.get("url", ""), url=url))
    return history[:16]


def collect(fetch, previous, now, *, documents=True, releases=True, stack_check=True, force=False, diagnostics=None):
    day = now.date().isoformat()
    def guarded(job, fallback):
        try:
            return job()
        except Exception as error:
            if job is stack and diagnostics is not None:
                from scripts.cadence import failure_reason
                diagnostics["CANN 配套"] = failure_reason(error)
            return dict(fallback, cached=True)

    def release(name, repo):
        data = json.loads(fetch(f"https://api.github.com/repos/{repo}/releases/latest"))
        if data.get("prerelease") or data.get("draft") or not data["html_url"].startswith(f"https://github.com/{repo}/releases/"):
            raise ValueError("Invalid release")
        old = previous.get("releases", {}).get(name, {})
        changes = release_changes(old, data["tag_name"], data["html_url"], day)
        return dict(name=name, tag=data["tag_name"], url=data["html_url"], changes=changes,
                    published=datetime.fromisoformat(data["published_at"].replace("Z", "+00:00")).date().isoformat(), date=day)

    def library():
        tree = json.loads(fetch(f"https://api.github.com/repos/{REPO}/git/trees/main?recursive=1"))
        old = previous.get("library", {})
        docs = index(tree, old, day)
        existing = {r["blob"]: r for r in old.get("docs", []) if r.get("examples")}
        def read(row):
            if row["name"] not in EXAMPLES:
                return
            if not force and row["blob"] in existing:
                row["examples"] = existing[row["blob"]]["examples"]
                row["weights"] = existing[row["blob"]].get("weights", [])
                return
            try:
                raw = fetch(f"https://raw.githubusercontent.com/{REPO}/{tree['sha']}/{row['path']}")
                row["examples"] = examples(raw)
                row["weights"] = list(dict.fromkeys(re.findall(
                    r"https://huggingface\.co/(?:deepseek-ai|Qwen|moonshotai|MiniMaxAI|zai-org|tencent)/[\w.-]+", raw)))[:8]
            except Exception:
                row["unavailable"] = True
        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(read, docs))
        if not docs or any(d.get("unavailable") for d in docs):
            raise ValueError("Incomplete vLLM index")
        return dict(docs=docs, date=day)

    def stack():
        current = install(fetch(GUIDE), day)
        old = previous.get("stack", {})
        cutoff = (now.date() - timedelta(days=29)).isoformat()
        changes = [r for r in old.get("changes", []) if r["date"] >= cutoff]
        for key, value in current["versions"].items():
            prior = old.get("versions", {}).get(key)
            if prior and prior != value:
                changes.insert(0, dict(date=day, name=key, before=prior, after=value))
        current["changes"] = changes[:80]
        return current

    def sg():
        tree = json.loads(fetch("https://api.github.com/repos/sgl-project/sglang/git/trees/main?recursive=1"))
        return sglang_index(tree, previous.get("sg", {}), day)

    from scripts.motor import collect as motor
    with ThreadPoolExecutor(max_workers=8) as pool:
        def templates():
            result=motor(fetch,previous.get("motor",{}),now,force=force)
            if result.get("skipped"):
                raise ValueError("Incomplete Motor configs")
            return result

        def schedule(key, job, enabled):
            if enabled:
                return pool.submit(guarded,job,previous.get(key,{}))
            return pool.submit(previous.get,key,{})
        motor_job = schedule("motor", templates, documents)
        second = schedule("sg", sg, documents)
        docs = schedule("library", library, documents)
        config = schedule("stack", stack, stack_check)
        jobs = {k: pool.submit(guarded, lambda k=k, repo=repo: release(k, repo),
                               previous.get("releases", {}).get(k, {"name": k})) for k, repo in PROJECTS.items() if releases}
        return dict(motor=motor_job.result(), stack=config.result(), library=docs.result(), sg=second.result(), releases={k: v.result() for k, v in jobs.items()} if releases else previous.get("releases",{}))
