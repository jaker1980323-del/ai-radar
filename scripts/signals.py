"""Public tenders and upstream compatibility. Keep each source independently recoverable."""
import json
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from html import unescape
from scripts.cadence import failure_reason
from pathlib import Path
from urllib.parse import urljoin, urlsplit

PORTALS = [
    ("北京", "北京市公共资源交易服务平台", "https://ggzyfw.beijing.gov.cn/jyxxcggg/index.html", r"/jyxxcggg/\d{8}/\d+\.html"),
    ("山西", "太原理工大学", "https://cgzb.tyut.edu.cn/xxgk/zfcg.htm", r"/info/\d+/\d+\.htm"),
    ("河南", "郑州大学", "https://www7.zzu.edu.cn/ztb/gsgg.htm", r"/ztb/info/\d+/\d+\.htm"),
]
KEY = re.compile(r"算力|智算|大模型|GPU|推理服务器|训练服务器|人工智能计算|昇腾|NPU服务器", re.I)
CHANGE = re.compile("更正|变更|延期|终止|暂停|废标|取消|中止|澄清|流标")
RESULT = re.compile("成交|结果公告|中标|合同公告|意向公示")
DOC = "docs/source/user_guide/support_matrix/supported_models.md"
REPO = "vllm-project/vllm-ascend"
STATES = dict(zip("✅🔵🟡🔴❌", ["上游支持", "实验性", "未验证", "停止维护", "不支持"]))


def matrix(text, sha, date):
    rows = []
    enabled = False
    for num, line in enumerate(text.splitlines(), 1):
        cells = [x.strip() for x in line.strip().strip("|").split("|")]
        if line.startswith("#") or line.startswith("==="):
            enabled = False
        if cells[0] == "Model":
            enabled = cells[1:3] == ["Support", "Hardware"]
        if not enabled or len(cells) < 3 or cells[1] not in STATES:
            continue
        name = re.sub(r"\[([^\]]+)\]\(.*?\)", r"\1", cells[0]).strip(" *\x60")
        if not re.match("DeepSeek|Qwen|GLM|Kimi|MiniMax|Hunyuan", name, re.I):
            continue
        if not re.fullmatch(r"[\w .+&/-]{1,50}", cells[2]):
            continue
        rows.append(dict(model=name, device=cells[2], status=STATES[cells[1]], line=num))
    if not rows or not re.fullmatch("[0-9a-f]{40}", sha):
        raise ValueError("Unrecognized compatibility table")
    return dict(rows=rows, date=date, url=f"https://github.com/{REPO}/blob/{sha}/{DOC}")


def listing(raw, portal):
    base = portal[2]
    links = {}
    for tag, inner in re.findall(r"<a\b([^>]*)>(.*?)</a>", raw, re.S | re.I):
        href = re.search(r"""href\s*=\s*["']([^"']+)""", tag, re.I)
        if not href:
            continue
        url = urljoin(base, href[1])
        part = urlsplit(url)
        if part.scheme != "https" or part.netloc != urlsplit(base).netloc or not re.fullmatch(portal[3], part.path):
            continue
        label = unescape(re.sub("<[^>]*>", "", inner)).strip()
        title = re.search(r"""title=["']([^"']+)""", tag)
        if title and len(title[1]) > len(label):
            label = unescape(title[1])
        if label:
            links[url] = label
    if not links:
        raise ValueError("No notice links")
    return {u: t for u, t in links.items() if KEY.search(t) and not RESULT.search(t)}


def field(pattern, text):
    match = re.search(pattern, text)
    return match[1].strip() if match else ""


def notice(text, url, portal):
    t = re.sub(r"\s+", "", text)
    name = field(r"项目名称[:：](.{3,110}?)(?=(?:\d+[、.])?(?:预算金额|采购方式|最高限价|采购需求))", t)
    posted = field(r"(?:发布时间|时间|发布日期)[:：](20\d\d-\d\d-\d\d)", t)
    if not KEY.search(name) or not posted or CHANGE.search(t[:t.find("项目名称")].split("正文")[-1][-180:]):
        raise ValueError("Unclear procurement notice")
    datetime.fromisoformat(posted)
    buyer = field(r"采购人信息[：:、.0-9]*名称[:：](.{2,55}?)(?:地址|联系方式|联系地址)", t)
    budget = re.search(r"预算金额(?:[（(](万元|元)[）)])?[:：]([0-9,]+(?:\.\d+)?)(万元|元)?(?=[^\d.,]|$)", t)
    amount = ""
    if budget and (budget[1] or budget[3]) and not (budget[1] and budget[3] and budget[1] != budget[3]):
        amount = budget[2] + (budget[3] or budget[1])
    end = re.search(r"(?:提交投标文件截止时间|投标截止时间|响应文件提交.{0,9}?截止时间|响应文件递交截止时间)[^0-9]{0,15}(20\d\d)[年-](\d{1,2})[月-](\d{1,2})日?(\d{1,2})[:：时](\d\d)", t)
    deadline = ""
    if end:
        stamp = datetime(*map(int, end.groups()))
        if stamp.date() >= datetime.fromisoformat(posted).date():
            deadline = stamp.isoformat(timespec="minutes") + "+08:00"
    terms = re.findall(r"(?:BF16|FP16|FP8|INT8)(?:算力)?(?:不低于|≥)?\d+(?:\.\d+)?[PT]FLOPS|(?:GPU计算|高性能推理|具身智能训练|推理|训练)服务器\d*套?|算力(?:设备)?租赁|租期\d+个月", t, re.I)
    return dict(name=name, url=url, buyer=buyer, region=portal[0], source=portal[1], posted=posted,
                budget=amount, deadline=deadline, terms=list(dict.fromkeys(terms))[:6])


def compare_support(old, current, now):
    """Only compare exact model/device pairs observed in two successful snapshots."""
    cutoff = (now.date() - timedelta(days=29)).isoformat()
    changes = [c for c in old.get("changes", []) if c["seen"] >= cutoff]
    def mapping(table):
        result = {}
        for row in table.get("rows", []):
            key = (row["model"], row["device"])
            if key in result:
                result[key] = None
            else:
                result[key] = row
        return result

    before = mapping(old)
    for key, row in mapping(current).items():
        prior = before.get(key)
        if not prior or not row:
            continue
        if prior["status"] == row["status"]:
            if prior.get("revision"):
                row["revision"] = prior["revision"]
            continue
        row["revision"] = current["url"].split("/blob/")[-1].split("/")[0]
        changes.insert(0, dict(model=row["model"], device=row["device"],
                               seen=now.date().isoformat(), prior=prior["status"], status=row["status"],
                               oldUrl=old["url"] + "#L" + str(prior["line"]),
                               url=current["url"] + "#L" + str(row["line"])))
    return dict(current, changes=changes[:200], cached=False)


def collect(fetch, strip, previous, now):
    seed = json.loads(Path(__file__).with_name("signals_seed.json").read_text(encoding="utf8"))
    rows = {r["url"]: r for r in seed["notices"] + previous.get("notices", [])}
    support = previous.get("matrix") or seed["matrix"]
    health = []
    day = now.date().isoformat()

    def scan(portal):
        result = dict(name=portal[1], url=portal[2], ok=False, missed=0)
        found, updates = [], []
        try:
            links = listing(fetch(portal[2]), portal)
            result["ok"] = True
            for url, title in links.items():
                if CHANGE.search(title):
                    updates.append((url, re.sub(r"\s+", "", title)))
                    continue
                if url in rows:
                    continue
                if len(found) + result["missed"] >= 4:
                    result["missed"] += 1
                    continue
                try:
                    found.append(notice(strip(fetch(url)), url, portal))
                except Exception as error:
                    result["missed"] += 1
                    result["reason"] = "公告详情 · " + failure_reason(error)
            if result["missed"] and not result.get("reason"):
                result["reason"] = "本轮详情抓取达到上限"
        except Exception as error:
            result["reason"] = "公告列表 · " + failure_reason(error)
            result["ok"] = False
        return result, found, updates

    def upstream():
        try:
            api = f"https://api.github.com/repos/{REPO}/commits?path={DOC}&per_page=1"
            sha = json.loads(fetch(api))[0]["sha"]
            if not re.fullmatch("[0-9a-f]{40}", sha):
                raise ValueError
            raw = fetch(f"https://raw.githubusercontent.com/{REPO}/{sha}/{DOC}")
            return compare_support(support, matrix(raw, sha, day), now)
        except Exception:
            return dict(support, cached=True)

    with ThreadPoolExecutor(max_workers=4) as pool:
        job = pool.submit(upstream)
        for result, found, updates in pool.map(scan, PORTALS):
            health.append(result)
            rows.update({r["url"]: r for r in found})
            for url, title in updates:
                for r in rows.values():
                    if r["source"] == result["name"] and r["name"] in title:
                        r["change"] = url
        table = job.result()
    cutoff = (now.date() - timedelta(days=120)).isoformat()
    notices = [r for r in rows.values() if cutoff <= r["posted"] <= day or r["posted"] <= day < r["deadline"][:10]]
    return dict(notices=sorted(notices, key=lambda r: r["posted"], reverse=True), matrix=table, health=health)
