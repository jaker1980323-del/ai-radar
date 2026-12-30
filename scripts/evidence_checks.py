"""Monitor sources without silently replacing reviewed hardware or test results."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import re
from scripts.cadence import digest
from scripts.performance import BASE, FILES, extract
from scripts.hardware_sources import RULES, document, verify


def hardware(rows, old, fetch, strip, clock):
    def probe(url):
        try:
            page=strip(fetch(url))
            if len(page)<200:
                return None
            specs=re.findall(r"\b\d+(?:[.,]\d+)?\s*(?:[KMGT]B(?:/s)?|[TP]FLOPS|TOPS|W|瓦)\b",page,re.I)
            return digest(sorted(set(specs))) if specs else ""
        except Exception:
            return None

    targeted=[r for r in rows if r["id"] in RULES]
    urls=sorted({r["sources"][0] for r in rows if r.get("sources") and r["id"] not in RULES})
    if not rows:
        raise ValueError("Missing hardware sources")
    with ThreadPoolExecutor(max_workers=4) as pool:
        values=dict(zip(urls,pool.map(probe,urls)))
        def probe_exact(r):
            return verify(r["id"],r["sources"],lambda url:document(url,fetch,strip))
        exact=dict(zip([r["id"] for r in targeted],pool.map(probe_exact,targeted)))
    results={}
    ok={}
    for r in rows:
        key=r["id"]
        prior=old.get(key,{})
        if key in exact:
            ok[key]=exact[key] is not None
            results[key]=exact[key] or prior
            continue
        value=values.get((r.get("sources") or [""])[0])
        ok[key]=value is not None
        ref=digest({k:v for k,v in r.items() if k not in ("news","newsCount")})
        if value is None:
            results[key]=prior
            continue
        baseline=prior.get("baseline") if prior.get("card")==ref else None
        results[key]=dict(card=ref,baseline=baseline or value,current=value,
                          review=not value or bool(baseline and baseline!=value))
    clock.group("hardware",ok)
    for key,r in results.items():
        if r.get("review") and clock.rows["hardware/"+key]["status"]=="ok":
            clock.mark("hardware/"+key,"review","未提取规格或原文变动")
    return results


def performance(sg, old, fetch, clock):
    if sg.get("cached") or not sg.get("docs"):
        raise ValueError("No fresh SGLang index")
    docs={d["path"]:d for d in sg["docs"]}
    text=Path("catalog/performance.js").read_text(encoding="utf8")
    base=json.loads(text.split(" = ")[1].strip().removesuffix(";"))

    def comparable(rows):
        return digest([{k:v for k,v in r.items() if k!="url"} for r in rows])

    def probe(name):
        file=name+".mdx"
        prev=old.get(name,{})
        try:
            d=docs[BASE+file]
            pinned=comparable([r for r in base if "/"+file+"#" in r["url"]])
            if not clock.force and prev.get("blob")==d["blob"] and prev.get("pinned")==pinned:
                return prev,True
            source=d["source"]
            if not re.fullmatch(r"https://github.com/sgl-project/sglang/blob/[0-9a-f]{40}/"+re.escape(BASE+file),source):
                raise ValueError("Unexpected benchmark path")
            raw=fetch(source.replace("github.com/sgl-project/sglang/blob/","raw.githubusercontent.com/sgl-project/sglang/"))
            rows=list(extract(raw,file))
            if not rows:
                raise ValueError("No benchmark cases")
            return dict(blob=d["blob"],pinned=pinned,source=source,cases=len(rows),
                        review=comparable(rows)!=pinned),True
        except Exception:
            return prev,False

    with ThreadPoolExecutor(max_workers=3) as pool:
        pairs=dict(zip(FILES,pool.map(probe,FILES)))
    clock.group("performance",{k:v[1] for k,v in pairs.items()})
    for k,(r,ok) in pairs.items():
        if ok and r.get("review"):
            clock.mark("performance/"+k,"review","基准内容已变，沿用已核版本")
    return {k:v[0] for k,v in pairs.items()}
