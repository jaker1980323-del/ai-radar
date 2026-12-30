"""Bounded GitHub monitor. Keep prior evidence across partial API failures."""
import json
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

REPOS = {"vLLM Ascend": "vllm-project/vllm-ascend", "SGLang": "sgl-project/sglang",
         "MindIE Motor": "Ascend/MindIE-Motor", "CANN ops-transformer": "hicann/ops-transformer"}
SCOPE = re.compile(r"ascend|npu|950|a[23]\b|cann|hccl|quant|graph|mtp|kv.?cache|pd\b|qwen|deepseek|glm|kimi|moe|attention|deploy", re.I)


def brief(text):
    lines = [s.strip(" #*-") for s in (text or "").splitlines()]
    return " · ".join(s[:160] for s in lines if SCOPE.search(s))[:450]


def stream(fetch, org, api):
    repo = REPOS[org]
    base = "https://github.com/"+repo
    result = []
    entries = json.loads(fetch("https://api.github.com/repos/"+repo+"/"+api))
    if not isinstance(entries, list):
        raise ValueError("unexpected API")
    if api.startswith("commits"):
        for c in entries:
            info=c["commit"]
            result.append(dict(key=c["html_url"], org=org, kind="开发分支 · 提交",
                               time=info["committer"]["date"], title=info["message"].splitlines()[0][:180],
                               url=c["html_url"], note="检查提交中的文件差异，发布版本未知。"))
        return result
    if api.startswith("releases"):
        prior = {}
        for item in reversed(sorted((i for i in entries if not i.get("draft") and i.get("published_at")),
                                    key=lambda i:i["published_at"], reverse=True)):
            tag = item["tag_name"]
            kind = ("RC" if re.search(r"rc[.-]?\d*", tag, re.I) else
                    "预发布" if item.get("prerelease") or re.search("dev|beta|nightly|alpha", tag, re.I) else "发布版")
            prev = prior.get(kind)
            prior[kind] = tag
            url = item["html_url"]
            result.append(dict(key=url, org=org, kind=kind, time=item["published_at"],
                               title=(prev+" → " if prev else "")+tag, url=url,
                               compare=base+"/compare/"+prev+"..."+tag if prev else "",
                               note=brief(item.get("body")) or "版本说明未提取到相关条目"))
        return result[-6:]
    for p in entries:
        if not p.get("merged_at") or not SCOPE.search(p["title"]):
            continue
        if org=="SGLang" and not re.search("ascend|npu|cann|950|hccl", p["title"], re.I):
            continue
        result.append(dict(key=p["html_url"], org=org, kind="PR 已合并 · 发布待核",
                           time=p["merged_at"], title=p["title"][:190], url=p["html_url"],
                           compare=p["html_url"]+"/files", note=brief(p.get("body"))))
    return sorted(result, key=lambda i:i["time"])[-8:]


def signature(row):
    flat = {}
    for i, ex in enumerate(row.get("examples", [])):
        for key, val in ex.get("flags", {}).items():
            flat[f'{ex.get("tab","")} 示例{i+1} --{key}'] = str(val)
    for role in row.get("roles", []):
        for k,v in role.items():
            if k != "role":
                flat[role["role"]+" "+k] = str(v)
    return flat


def changes(old, new, stamp):
    for key, org in zip(("library","sg","motor"), REPOS):
        group = "rows" if key=="motor" else "docs"
        before = {r["path"]:r for r in old.get(key,{}).get(group,[])}
        for row in new.get(key,{}).get(group,[]):
            prev = before.get(row["path"])
            if not prev or not row.get("blob") or row["blob"]==prev.get("blob"):
                continue
            a,b = signature(prev),signature(row)
            diff = [k+" "+a.get(k,"未提取")+" → "+b.get(k,"未提取") for k in sorted(a.keys()|b.keys()) if a.get(k)!=b.get(k)]
            source = row.get("source") or row["url"]
            prev_source = prev.get("source") or prev["url"]
            pins = [re.search(r"/blob/([a-f0-9]{40})/", link) for link in [prev_source,source]]
            compare = "https://github.com/"+REPOS[org]+"/commits/HEAD/"+row["path"]
            if all(pins):
                compare = "https://github.com/"+REPOS[org]+"/compare/"+pins[0][1]+"..."+pins[1][1]
            yield dict(key=org+"|"+row["path"]+"|"+row["blob"], org=org, kind="开发分支 · 文档观测",
                       time=stamp, title=row["name"]+" "+row.get("device","")+" "+prev["blob"][:8]+" → "+row["blob"][:8],
                       url=source, compare=compare, prior=prev_source if all(pins) else "",
                       note="按原文顺序对照，示例可能重排 · "+" / ".join(diff)[:420] if diff else "文件内容变化，未提取到参数差异，查看文件历史确认范围。")
    name = "CANN Toolkit + Ops"
    a,b = [r.get("stack",{}).get("versions",{}).get(name) for r in (old,new)]
    if a and b and a!=b:
        yield dict(key=name+"|"+a+"|"+b, org=name, kind="开发分支 · 依赖观测", time=stamp,
                   title=a+" → "+b, url=new["stack"]["url"],note="vLLM Ascend 安装依赖变化，升级前核对驱动与镜像配套。")


def enrich(rows, fetch):
    """Read bounded public compare responses, retaining the original observation key/time."""
    groups = {}
    for r in rows:
        if not r.get("prior") or "patch" in r or r.get("org") not in REPOS:
            continue
        repo = REPOS[r["org"]]
        base = "https://github.com/"+repo
        pair = r.get("compare","").removeprefix(base+"/compare/")
        if not re.fullmatch(r"[a-f0-9]{40}\.\.\.[a-f0-9]{40}", pair):
            continue
        prefix = base+"/blob/"+pair.split("...")[1]+"/"
        if r["url"].startswith(prefix):
            groups.setdefault((repo,pair),{})[r["url"][len(prefix):]] = r
    for (repo,pair), paths in list(groups.items())[:4]:
        try:
            data = json.loads(fetch(f"https://api.github.com/repos/{repo}/compare/{pair}"))
            for f in data.get("files", []):
                r = paths.get(f["filename"])
                if not r or not f.get("patch"):
                    continue
                lines = [s[0]+" "+s[1:].strip()[:130] for s in f["patch"].splitlines()
                         if s.startswith(("+","-")) and s[1:].strip()]
                params = [s for s in lines if re.search(r"--[a-z]|[A-Z_]{4,}=|[AT]P\d|950[PD]|A[23]\b",s)]
                if not lines:
                    continue
                r["patch"] = "\n".join((params or lines)[:12])
                r["note"] = f'文件共新增 {f["additions"]} 行、删除 {f["deletions"]} 行。节选可能跨多个示例，按原文核对角色与设备。'
                if pair=="392c0963a2fae1a4fa7b920afeb63abda0d27b8f...7f5fda55d6132c8f57d707e49125e869ea51be29" and f["filename"].endswith("/DeepSeek-V4.1-Flash.md"):
                    r["note"] = ("A2 · Memcache KV 池化 §5.4.3：D 侧开启前缀缓存，P/D 移除显式 KV 预算，"
                                 "显存利用率参数 0.97 → 0.96。迁移前复核两侧 KV 容量和 HCCL 配置，不外推 950DT。")
        except (OSError,ValueError,KeyError,TypeError):
            continue


def collect(fetch, previous, old, new, now, *, poll=True):
    stamp = now.isoformat(timespec="seconds")
    rows = {i["key"]:i for i in previous.get("rows",[])}
    errors, stats = ([], {}) if poll else (previous.get('errors',[]), previous.get('stats',{}))
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs = {pool.submit(stream,fetch,org,api):org+" "+api.split("?")[0]
                for org in REPOS if poll for api in (["releases?per_page=15","pulls?state=closed&sort=updated&direction=desc&per_page=50"]
                + (["commits?per_page=4"] if org.startswith("CANN") or org=="MindIE Motor" else []))}
        for job,label in jobs.items():
            try:
                result=job.result()
                stats[label]=len(result)
                for item in result:
                    if item["key"] not in rows or " → " in item["title"]:
                        rows[item["key"]]=item
            except Exception:
                errors.append(label)
    for item in changes(old,new,stamp):
        rows.setdefault(item["key"],item)
    current = sorted(rows.values(),key=lambda i:datetime.fromisoformat(i["time"].replace("Z","+00:00")).timestamp(),reverse=True)[:180]
    if poll or old!=new:
        enrich(current, fetch)
    return dict(rows=current, checked=stamp if poll else previous.get('checked'), errors=errors, stats=stats)
