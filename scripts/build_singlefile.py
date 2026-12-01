import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML = os.path.join(ROOT, "index.html")
DATA = os.path.join(ROOT, "data.json")
DIST = os.path.join(ROOT, "dist")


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
    html = html.replace(needle, "<script>window.NEWS_DATA = " + script + ";</script>")
    html = html.replace(
        "<title>AI 雷达 · 模型 / 硬件 / 技术 / 实践 / 框架</title>",
        "<title>AI 雷达 · 模型 / 硬件 / 技术 / 实践 / 框架</title>\n"
        "<meta name=\"description\" content=\"模型 / 硬件 / 技术 / 实践 / 框架，AI 资讯、模型测评与周报。\">\n"
        "<meta property=\"og:title\" content=\"AI 雷达 · AI 资讯与模型测评\">\n"
        "<meta property=\"og:description\" content=\"26 个源，模型 / 硬件 / 技术 / 实践 / 框架，含昨日推荐、周报与模型测评。\">\n"
        "<meta property=\"og:type\" content=\"website\">",
    )

    os.makedirs(DIST, exist_ok=True)
    dist_file = os.path.join(DIST, "index.html")
    single_file = os.path.join(ROOT, "AI雷达-单文件.html")
    with open(dist_file, "w", encoding="utf-8") as handle:
        handle.write(html)
    with open(single_file, "w", encoding="utf-8") as handle:
        handle.write(html)
    print("dist:", dist_file, len(html), "bytes")
    print("single:", single_file, len(html), "bytes")
    print("items:", len(payload.get("items") or []), "weeks:", len(payload.get("weeks") or []))


if __name__ == "__main__":
    main()
