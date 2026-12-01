import json
import os
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "catalog", "model-reviews.json")
API = "https://benchgecko.ai/api/v1/models/"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36"

MANUAL = {
    "openai/gpt-6.2-astra": {
        "slug": "gpt-6-2-astra",
        "name": "GPT-6.2 Astra",
        "aliases": ["openai/gpt-6.2-astra-pro"],
        "verdict": "跑分顶级，但首批用户嫌它过度简洁、写作退步、长程 Agent 容易提前停。",
        "summary": "数学、推理和专业任务接近满分，成本比上一代低；实际体验争议集中在“太省字”和 Agent 可靠性。",
        "pros": ["AIME、FrontierMath 等数学项接近或达到 100%", "GPQA 99.78%、ARC-AGI 98.5%", "1.1M 上下文，多模态"],
        "cons": ["回答过度简洁，写作被指退步", "长程 Agent 会提前停止、不主动报告问题", "首发口碑两极"],
        "extras": [
            {"name": "LMArena", "value": "1467 Elo", "source": "https://www.respan.ai/models/compare/gpt-6-2-astra-vs-gpt-6-astra", "date": "2026-11-22"},
            {"name": "AA 智能指数", "value": "总榜第 2", "source": "https://artificialanalysis.ai/articles/openai-has-the-2-model-in-the-intelligence-index-with-the-release-of-gpt-6-2-astra-and-gpt-6-2-sol", "date": "2026-11-17"},
        ],
        "feedback": [
            {"source": "CNET", "text": "早期测试者认为日常使用没问题，但专业工作会遇到不习惯的磕碰。", "url": "https://www.cnet.com/tech/openais-gpt-6-2-sol-backlash-early-testers/"},
            {"source": "爱范儿", "text": "官方跑分更强、成本更低，但发布后差评集中在实际体验。", "url": "https://www.ifanr.com/1690103"},
            {"source": "搜狐实测", "text": "“强是真强，难用也是真难用。”", "url": "https://m.sohu.com/a/1103277222_413981/"},
        ],
    },
    "openai/gpt-6.2-sol": {
        "slug": "gpt-6-2-sol",
        "name": "GPT-6.2 Sol",
        "aliases": ["openai/gpt-6.2-sol-pro"],
        "verdict": "性价比款：AA 55.7、综合 85.4；日常够用，专业任务与 Astra 有差距。",
        "summary": "价格约为 Astra 的四分之一，ARC-AGI 仍有 97.5%；复杂专业任务是主要短板。",
        "pros": ["$2 / $10 每百万 tokens，明显便宜", "ARC-AGI 97.5%", "1.1M 上下文"],
        "cons": ["AA 智能指数 55.7，低于 Astra", "首批测试者同样反馈可用性问题", "复杂任务容易露怯"],
        "extras": [
            {"name": "AA 智能指数", "value": "55.74", "source": "https://benchmarks.chatbench.org/models/openai-gpt-6-2-sol-xhigh", "date": "2026-11-21"},
        ],
        "feedback": [
            {"source": "CNET", "text": "Sol 和 Astra 日常够用，但专业用户会遇到不熟悉的磕碰。", "url": "https://www.cnet.com/tech/openais-gpt-6-2-sol-backlash-early-testers/"},
        ],
    },
    "google/gemini-4-neon": {
        "slug": "gemini-4-neon",
        "name": "Gemini 4 Neon",
        "aliases": ["~google/gemini-neon-latest"],
        "verdict": "本代最强之一：综合 93.9、LMArena 1512 第 3，Reddit 罕见好评“便宜得离谱又强得可怕”。",
        "summary": "综合分和 LMArena 都排进前三，WebDev 也强；社区对规划、速度、UX 判断评价高。",
        "pros": ["BenchGecko 93.9，总榜第 3", "LMArena 1512 Elo，第 3 / 192", "WebDev 1765 Elo，第 5", "规划、速度、UX 判断获好评"],
        "cons": ["有 coding 场景误报率高的个案", "输出上限 65K tokens", "官方与社区口径不完全一致"],
        "extras": [
            {"name": "LMArena", "value": "1512 Elo", "source": "https://www.respan.ai/models/gemini-4-neon", "date": "2026-11-22"},
            {"name": "LMArena WebDev", "value": "1765 Elo", "source": "https://www.respan.ai/models/gemini-4-neon", "date": "2026-11-23"},
            {"name": "AA 智能指数", "value": "61", "source": "https://blog.google/intl/ko-kr/company-news/technology/introducing-gemini-4-neon-kr/", "date": "2026-11"},
        ],
        "feedback": [
            {"source": "极客公园", "text": "Reddit 开发者给出少见的一边倒好评，称它“便宜得离谱又强得可怕”。", "url": "https://w.geekpark.net/news/374196"},
            {"source": "Google 官方", "text": "AA 智能指数 61 分（xhigh），总榜第 3；Vals Index 第 2。", "url": "https://blog.google/intl/ko-kr/company-news/technology/introducing-gemini-4-neon-kr/"},
            {"source": "Reddit 讨论汇总", "text": "有人称赞规划与速度；也有人报告 69 个“关键 bug”里 67 个是误报（个案）。", "url": "https://genisisiq.com/zh/reddit/ai-coding/2026-11-22/"},
        ],
    },
    "google/gemini-4-hydrogen": {
        "slug": "gemini-4-hydrogen",
        "name": "Gemini 4 Hydrogen",
        "aliases": ["~google/gemini-hydrogen-latest"],
        "verdict": "中等思考档的性价比型号：综合 80.6，Agent 任务 62 分，价格 $1.5 / $7.5。",
        "summary": "数学和知识项很高，但综合分低于 Neon / Carbon；更适合成本敏感的大批量任务。",
        "pros": ["$1.5 / $7.5 每百万 tokens", "GPQA 99.69%、ARC-AGI 98.5%", "1M 上下文"],
        "cons": ["综合 80.6，低于 Neon 93.9 / Carbon 88.2", "Agent 任务排名 #39", "公开实测反馈少"],
        "extras": [
            {"name": "Agent 任务", "value": "62.0（#39）", "source": "https://benchmarks.chatbench.org/models/google-gemini-4-hydrogen-medium", "date": "2026-11-27"},
        ],
        "feedback": [
            {"source": "ChatBench", "text": "从 AA 公开榜同步；Agent 任务 62 分、排名第 39。", "url": "https://benchmarks.chatbench.org/models/google-gemini-4-hydrogen-medium"},
        ],
    },
    "google/gemini-4-carbon": {
        "slug": "gemini-4-carbon",
        "name": "Gemini 4 Carbon",
        "aliases": ["~google/gemini-carbon-latest"],
        "verdict": "编码与安全强：WebDev Arena 1768 第 4，SEC-bench Pro 88.2%。",
        "summary": "综合 88.2 排第 8，WebDev 和安全测试是亮点；公开社区反馈相对少。",
        "pros": ["WebDev 1768 Elo，第 4", "SEC-bench Pro 88.2%", "综合 88.2，总榜第 8"],
        "cons": ["综合低于 Neon", "公开社区实测少", "价格 / 速度本次未单列"],
        "extras": [
            {"name": "WebDev Arena", "value": "1768 Elo（#4）", "source": "https://blog.google/intl/pl-pl/nowosci-produktowe/sztuczna-inteligencja/introducing-gemini-4-carbon/", "date": "2026-11"},
            {"name": "SEC-bench Pro", "value": "88.2%", "source": "https://blog.google/intl/pl-pl/nowosci-produktowe/sztuczna-inteligencja/introducing-gemini-4-carbon/", "date": "2026-11"},
        ],
        "feedback": [
            {"source": "Google 官方", "text": "Carbon 在 WebDev Arena 提升 89 分、以 1768 分排第 4；SEC-bench Pro 88.2%。", "url": "https://blog.google/intl/pl-pl/nowosci-produktowe/sztuczna-inteligencja/introducing-gemini-4-carbon/"},
        ],
    },
    "moonshotai/kimi-k3": {
        "slug": "kimi-k3",
        "name": "Kimi K3",
        "aliases": [],
        "verdict": "开源权重里的强手：AA 57、LMArena 1488，但贵且慢。",
        "summary": "2.8T 参数、开源权重；agentic 任务成本高，社区反馈“思考多、速度慢”。",
        "pros": ["AA 智能指数 57", "LMArena 1488 Elo", "2.8T 参数，开源权重"],
        "cons": ["AA-Briefcase 单任务约 $10.57，偏贵", "社区反馈速度慢、思考多", "agentic 任务成本高"],
        "extras": [
            {"name": "LMArena", "value": "1488 Elo", "source": "https://www.respan.ai/models/compare/kimi-k2-5-vs-kimi-k3", "date": "2026-11"},
            {"name": "AA-Briefcase 单任务成本", "value": "$10.57", "source": "https://artificialanalysis.ai/articles/kimi-k3-agentic-knowledge-benchmark", "date": "2026-07-21"},
        ],
        "feedback": [
            {"source": "Artificial Analysis", "text": "AA 智能指数 57，接近 Opus 4.8 / GPT-5.5；AA-Briefcase 单任务成本约 $10.57。", "url": "https://artificialanalysis.ai/articles/kimi-k3-agentic-knowledge-benchmark"},
            {"source": "Reddit 讨论汇总", "text": "从业者认为它比 Claude / GPT 更贵、更慢，而且“想得很多”。", "url": "https://engineeringsignals.com/item/2026-W43/reddit-openai-006.md"},
        ],
    },
    "moonshotai/kimi-k3.1-pro": {
        "slug": "kimi-k3-1-pro",
        "name": "Kimi K3.1 Pro",
        "aliases": [],
        "verdict": "Terminal-Bench 65.7%，距前沿 3 分；私测迁移后的分数争议是主要槽点。",
        "summary": "终端编码强、价格约为 Opus 5.5 的一半；但独立复测和私测迁移后的表现仍有争议。",
        "pros": ["Terminal-Bench 4.0 65.7%，高于 GPT-6 Astra 58.2%", "$2 / $10，约为 Opus 5.5 的一半", "开源权重"],
        "cons": ["BenchGecko 综合 61.1，排名 87", "有人称私测迁移后分数下降、差距扩大", "独立复测仍少"],
        "extras": [
            {"name": "Terminal-Bench 4.0", "value": "65.7%", "source": "https://news.cgtn.com/news/2026-10-24/Kimi-K3-1-Pro-an-open-weight-model-within-3-points-of-the-frontier-1Rvpycrxw2s/share_amp.html", "date": "2026-10-24"},
        ],
        "feedback": [
            {"source": "CGTN", "text": "Terminal-Bench 4.0 65.7%，超过 GPT-6 Astra 的 58.2%，接近 Opus 5.5 的 66.4%。", "url": "https://news.cgtn.com/news/2026-10-24/Kimi-K3-1-Pro-an-open-weight-model-within-3-points-of-the-frontier-1Rvpycrxw2s/share_amp.html"},
            {"source": "llms.blog", "text": "有人转述：测试集私有化后 K3.1 Pro 只拿 46 分，开源与前沿差距从 3 分扩大到 12 分（二手说法）。", "url": "https://www.llms.blog/posts/kimi-k3-1-pro-weights-reactions"},
        ],
    },
    "deepseek/deepseek-v4.1-flash": {
        "slug": "deepseek-v4-1-flash",
        "name": "DeepSeek V4.1 Flash",
        "aliases": ["deepseek/deepseek-v4.1-flash-1017"],
        "verdict": "便宜但吃 token：HLE 36.8 / 42.6，Terminal 31.2 / 42.3，社区反馈 token 消耗是 K3 的 5–10 倍。",
        "summary": "数学和知识项不弱，但 token 效率低，长任务的实际成本可能反超；1017 版本提升明显。",
        "pros": ["HLE 42.6（1017，带工具 44.0）", "Terminal-Bench 4.0 42.3", "推理 / 数学分数不弱"],
        "cons": ["token 效率低，长任务成本可能反超", "综合 55.7，排名 123", "MGSM 80.2 偏弱"],
        "extras": [
            {"name": "HLE w/o tools", "value": "36.8 → 42.6", "source": "https://api-docs.deepseek.com/zh-cn/news/news261017/", "date": "2026-10-17"},
            {"name": "Terminal-Bench 4.0", "value": "31.2 → 42.3", "source": "https://api-docs.deepseek.com/zh-cn/news/news261017/", "date": "2026-10-17"},
        ],
        "feedback": [
            {"source": "DeepSeek 官方", "text": "1017 版 HLE 42.6（带工具 44.0），Terminal-Bench 4.0 42.3。", "url": "https://api-docs.deepseek.com/zh-cn/news/news261017/"},
            {"source": "llms.blog 转述", "text": "有开发者称它做同一任务消耗的 token 是 K3 的 5–10 倍，还漏细节。", "url": "https://www.llms.blog/posts/kimi-k3-1-pro-weights-reactions"},
        ],
    },
    "stepfun/step-5": {
        "slug": "step-5-preview",
        "name": "Step 5",
        "aliases": [],
        "verdict": "600B/27B 稀疏 MoE、1M 上下文；官方称代码 / 深度研究接近 Opus 5，但最难任务仍有差距。",
        "summary": "参数效率高、上下文长；StepCodeBench 接近 Opus 5，最难的长任务仍是短板。",
        "pros": ["600B 总参 / 27B 激活", "1M 上下文，文本 + 视觉", "StepCodeBench 接近 Opus 5"],
        "cons": ["官方未给统一综合分", "最难 / 长任务仍有提升空间", "第三方独立测评少"],
        "feedback": [
            {"source": "StepFun 官方", "text": "StepCodeBench 在低 / 中难度接近 Opus 5，最具挑战的长任务仍有提升空间。", "url": "https://www.stepfun.com/news/step-5-preview"},
        ],
    },
    "xiaomi/mimo-v2.6-flash": {
        "slug": "mimo-v2-6-flash",
        "name": "MiMo-V2.6-Flash",
        "aliases": [],
        "verdict": "轻量模型：LMArena 1451.78，AA 质量指数 37.88，适合端侧 / 低成本场景。",
        "summary": "有 Arena 和长上下文分数，但缺少统一综合分；推理上限有限。",
        "pros": ["LMArena 1451.78 Elo", "AA 长上下文 74.3%", "轻量，适合端侧"],
        "cons": ["没有统一综合评分", "HLE 35.1%", "复杂推理上限有限"],
        "extras": [
            {"name": "LMArena", "value": "1451.78 Elo", "source": "https://benchgecko.ai/model/mimo-v2-6-flash", "date": "2026-11"},
        ],
        "feedback": [
            {"source": "BenchGecko", "text": "收录 Arena、AA 长上下文、MMMU、GDPval 等 8 项，但暂未给综合分。", "url": "https://benchgecko.ai/model/mimo-v2-6-flash"},
        ],
    },
    "meta/muse-spark-open": {
        "slug": "muse-spark-open",
        "name": "Muse Spark Open",
        "aliases": [],
        "verdict": "开源中量级：综合 67.3，数学强、Agent 弱。",
        "summary": "数学和知识项不错，但 APEX-Agents 只有 33.4%，复杂 Agent 任务是明显短板。",
        "pros": ["AIME 98.05%", "ARC-AGI 89%", "综合 67.3，总榜第 56"],
        "cons": ["APEX-Agents 33.4%", "ARC-AGI-2 57.5% 偏低", "复杂 Agent 能力弱"],
        "feedback": [
            {"source": "BenchGecko", "text": "综合 67.3，数学强但 Agent 任务仅 33.4%。", "url": "https://benchgecko.ai/model/muse-spark-open"},
        ],
    },
}


def fetch(slug):
    req = urllib.request.Request(API + slug, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=15) as response:
        return json.loads(response.read())


def main():
    models = {}
    for model_id, meta in MANUAL.items():
        benchmarks = []
        sources = []
        overall = None
        rank = None
        of = None
        as_of = None
        try:
            data = fetch(meta["slug"])
            score = data.get("benchgecko_score") or {}
            overall = score.get("value")
            rank = score.get("rank")
            of = score.get("of")
            as_of = data.get("as_of")
            page = (data.get("links") or {}).get("page") or "https://benchgecko.ai/model/" + meta["slug"]
            sources.append(page)
            for item in (data.get("scores") or [])[:6]:
                benchmarks.append({
                    "name": item.get("benchmark"),
                    "value": "%.2f%s" % (item.get("score"), item.get("unit") or ""),
                    "category": item.get("category") or "",
                    "source": item.get("benchmark_url") or page,
                    "date": as_of or "",
                })
        except Exception as exc:  # noqa: BLE001
            print("benchgecko failed", meta["slug"], exc)

        for extra in meta.get("extras") or []:
            benchmarks.append({
                "name": extra["name"],
                "value": extra["value"],
                "category": "外部",
                "source": extra["source"],
                "date": extra.get("date", ""),
            })
            sources.append(extra["source"])

        feedback = []
        for item in meta.get("feedback") or []:
            feedback.append(item)
            sources.append(item["url"])

        unique_sources = []
        for url in sources:
            if url and url not in unique_sources:
                unique_sources.append(url)

        models[model_id] = {
            "id": model_id,
            "name": meta["name"],
            "aliases": meta.get("aliases") or [],
            "overall": overall,
            "rank": rank,
            "of": of,
            "asOf": as_of or "2026-11-30",
            "verdict": meta["verdict"],
            "summary": meta["summary"],
            "pros": meta["pros"],
            "cons": meta["cons"],
            "benchmarks": benchmarks,
            "feedback": feedback,
            "sources": unique_sources,
        }

    payload = {
        "generatedAt": "2026-12-01",
        "note": "测评分数来自 BenchGecko 聚合的公开榜单与厂商/第三方页面；评价为公开报道与社区讨论的转述，链接见来源。未收录的型号表示暂无可靠公开测评。",
        "models": models,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
    print("wrote", OUT, "models", len(models))


if __name__ == "__main__":
    main()
