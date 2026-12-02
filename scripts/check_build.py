import argparse
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT = os.path.join(ROOT, "dist", "index.html")


def main():
    parser = argparse.ArgumentParser(description="检查构建产物是否完整")
    parser.add_argument("--file", default=DEFAULT)
    parser.add_argument("--min-size", type=int, default=100_000)
    args = parser.parse_args()

    if not os.path.isfile(args.file):
        print("FAIL: 找不到构建产物 %s" % args.file)
        return 1
    size = os.path.getsize(args.file)
    if size < args.min_size:
        print("FAIL: 产物只有 %d bytes，低于 %d" % (size, args.min_size))
        return 1
    with open(args.file, "r", encoding="utf-8") as handle:
        html = handle.read()
    checks = {
        "inline data": "window.NEWS_DATA" in html,
        "feed container": 'id="feedList"' in html,
        "app script": "<script>" in html,
        "html end": "</html>" in html,
    }
    failed = [name for name, ok in checks.items() if not ok]
    if failed:
        print("FAIL: 构建产物缺少 " + ", ".join(failed))
        return 1
    feed = os.path.join(os.path.dirname(args.file), "feed.xml")
    if not os.path.isfile(feed):
        print("FAIL: 缺少 feed.xml")
        return 1
    with open(feed, "r", encoding="utf-8") as handle:
        xml = handle.read()
    if "<rss" not in xml or "<item>" not in xml:
        print("FAIL: feed.xml 结构不完整")
        return 1
    print("OK: 构建产物 %.1f KB，RSS %d 条，关键结构完整" % (size / 1024, xml.count("<item>")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
