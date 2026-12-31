import html as html_lib
import json
import os
from pathlib import Path
if __package__:
    from . import history
else:
    import history
from datetime import datetime
from email.utils import format_datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML = os.path.join(ROOT, "index.html")
DATA = os.path.join(ROOT, "data.json")
DIST = os.path.join(ROOT, "dist")
SITE_URL = "https://jaker1980323-del.github.io/ai-radar/"


def feed_xml(payload):
    items = sorted(
        payload.get("items") or [],
        key=lambda entry: entry.get("publishedAt") or "",
        reverse=True,
    )[:60]
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<rss version="2.0">',
        "<channel>",
        "<title>AI 雷达 · 每日 AI 资讯</title>",
        "<link>%s</link>" % html_lib.escape(SITE_URL),
        "<description>模型 / 硬件 / 技术 / 实践 / 框架，含官方源与国产模型焦点。</description>",
        "<language>zh-cn</language>",
    ]
    if items:
        latest = items[0].get("publishedAt")
        try:
            stamp = datetime.fromisoformat(latest)
            lines.append("<lastBuildDate>%s</lastBuildDate>" % format_datetime(stamp))
        except (TypeError, ValueError):
            pass
    for item in items:
        title = html_lib.escape(item.get("title") or "")
        link = html_lib.escape(item.get("url") or SITE_URL)
        summary = html_lib.escape(item.get("summary") or "")
        lines.append("<item>")
        lines.append("<title>%s</title>" % title)
        lines.append("<link>%s</link>" % link)
        lines.append('<guid isPermaLink="true">%s</guid>' % link)
        if summary:
            lines.append("<description>%s</description>" % summary)
        published = item.get("publishedAt")
        if published:
            try:
                stamp = datetime.fromisoformat(published)
                lines.append("<pubDate>%s</pubDate>" % format_datetime(stamp))
            except ValueError:
                pass
        lines.append("</item>")
    lines.extend(["</channel>", "</rss>"])
    return "\n".join(lines) + "\n"


def main():
    with open(HTML, "r", encoding="utf-8") as handle:
        html = handle.read()
    with open(DATA, "r", encoding="utf-8") as handle:
        payload = json.load(handle)

    # 内联数据后，单文件可以直接双击打开，也可以丢到任意静态托管。
    script = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    script = script.replace("</", "<\\/")
    needle = '<script src="data.js"></script>'
    if needle not in html:
        raise SystemExit("index.html 里找不到 data.js 引用")
    with open(os.path.join(ROOT, "catalog", "field.js"), encoding="utf-8") as handle:
        field = handle.read()
    html = html.replace('<script src="catalog/field.js"></script>', "<script>" + field.replace("</", "<\\/") + "</script>")
    for asset in ("performance", "accuracy", "stack", "subscriptions", "local", "gaps", "engineering", "status", "compat", "estimate", "operations"):
        tag = f'<script src="catalog/{asset}.js"></script>'
        with open(os.path.join(ROOT,"catalog",asset+".js"),encoding="utf-8") as file:
            content = file.read()
        html = html.replace(tag, "<script>" + content.replace("</", "<\\/") + "</script>")
    html = html.replace(needle, "<script>window.NEWS_DATA = " + script + ";</script>")
    html = html.replace(
        "<title>AI 雷达 · 昇腾决策与 FDE 交付</title>",
        "<title>AI 雷达 · 昇腾决策与 FDE 交付</title>\n"
        "<meta name=\"description\" content=\"昇腾决策简报、FDE 部署选型、模型与硬件资料库。\">\n"
        "<meta property=\"og:title\" content=\"AI 雷达 · 昇腾决策与 FDE 交付\">\n"
        "<meta property=\"og:description\" content=\"精选厂商与媒体来源，模型 / 硬件 / 技术 / 实践 / 框架，含官方源、昨日推荐、周报与模型测评。\">\n"
        "<meta property=\"og:type\" content=\"website\">",
    )

    os.makedirs(DIST, exist_ok=True)
    dist_file = os.path.join(DIST, "index.html")
    feed_file = os.path.join(DIST, "feed.xml")
    single_file = os.path.join(ROOT, "AI雷达-单文件.html")
    prior=os.environ.get("HISTORY_BASE")
    index=history.update(payload,DIST,prior)
    archive_js=Path(ROOT,"catalog","history.js").read_text(encoding="utf8")
    Path(DIST,"history-app.js").write_bytes(archive_js.encode())
    packed=history.compact(payload)
    if history.expand(dict(packed))!=payload:
        raise ValueError("Lossy event packing")
    online=html.replace(script,json.dumps(packed,ensure_ascii=False,separators=(",",":")).replace("</","<\\/"),1)
    online=online.replace('js.src="catalog/history.js"', 'js.src="history-app.js?v='+history.digest(archive_js)+'"')
    Path(dist_file).write_bytes(online.encode())
    html=online
    if not prior:
        shards={m:json.loads(Path(DIST,"history-"+m+".json").read_bytes()) for m in index}
        local=history.encode(dict(index=index,shards=shards)).replace("</","<\\/")
        inline="<script>window.RADAR_MONTHS="+local+";\n"+archive_js.replace("</","<\\/")+"</script>"
        html=html.replace("</head>",inline+"</head>",1)
    Path(single_file).write_bytes(html.encode())
    with open(feed_file, "w", encoding="utf-8") as handle:
        handle.write(feed_xml(payload))
    with open(os.path.join(ROOT, "feed.xml"), "w", encoding="utf-8") as handle:
        handle.write(feed_xml(payload))
    print("dist:", dist_file, len(online.encode()), "bytes")
    print("feed:", feed_file, "items", min(60, len(payload.get("items") or [])))
    print("single:", single_file, len(html.encode()), "bytes")
    print("items:", len(payload.get("items") or []), "weeks:", len(payload.get("weeks") or []))


if __name__ == "__main__":
    main()
