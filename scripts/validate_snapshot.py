import argparse
import json
import os
import sys
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_DATA = os.path.join(ROOT, "data.json")
REQUIRED = ("id", "title", "url", "publishedAt", "category", "sourceId")


def main():
    parser = argparse.ArgumentParser(description="检查 data.json 是否适合发布")
    parser.add_argument("--data", default=DEFAULT_DATA)
    parser.add_argument("--min-items", type=int, default=40)
    parser.add_argument("--max-age-hours", type=float, default=0,
                        help="超过这个小时数就判失败；0 表示不检查")
    args = parser.parse_args()

    if not os.path.isfile(args.data):
        print("FAIL: 找不到 %s" % args.data)
        return 1
    with open(args.data, "r", encoding="utf-8") as handle:
        payload = json.load(handle)

    errors = []
    items = payload.get("items") or []
    if len(items) < args.min_items:
        errors.append("条目数 %d 少于最低要求 %d" % (len(items), args.min_items))

    generated = payload.get("generatedAt")
    generated_dt = None
    if not generated:
        errors.append("缺少 generatedAt")
    else:
        try:
            generated_dt = datetime.fromisoformat(generated)
            if generated_dt.tzinfo is None:
                generated_dt = generated_dt.replace(tzinfo=timezone.utc)
        except ValueError:
            errors.append("generatedAt 不是合法 ISO 时间: %s" % generated)
    if generated_dt and args.max_age_hours > 0:
        age_hours = (datetime.now(timezone.utc) - generated_dt.astimezone(timezone.utc)).total_seconds() / 3600
        if age_hours > args.max_age_hours:
            errors.append(
                "数据已过期 %.1f 小时（上限 %.1f）：%s" % (age_hours, args.max_age_hours, generated)
            )

    seen = set()
    for index, item in enumerate(items):
        for field in REQUIRED:
            if not item.get(field):
                errors.append("第 %d 条缺少字段 %s" % (index + 1, field))
        item_id = item.get("id")
        if item_id:
            if item_id in seen:
                errors.append("重复 id: %s" % item_id)
            seen.add(item_id)
        url = str(item.get("url") or "")
        if url and not url.lower().startswith(("http://", "https://")):
            errors.append("第 %d 条 URL 不是 http(s): %s" % (index + 1, url[:80]))
        try:
            datetime.fromisoformat(str(item.get("publishedAt") or ""))
        except ValueError:
            errors.append("第 %d 条 publishedAt 不合法" % (index + 1))

    health = payload.get("health") or []
    healthy = len([entry for entry in health if entry.get("ok")])
    if health and healthy * 2 < len(health):
        errors.append("成功来源 %d/%d，低于一半" % (healthy, len(health)))

    stats = payload.get("stats") or {}
    sources = int(stats.get("sources") or len(health) or 0)
    sources_ok = int(stats.get("sourcesOk") or healthy or 0)
    if sources and sources_ok * 2 < sources:
        errors.append("来源健康度 %d/%d，低于一半" % (sources_ok, sources))

    if errors:
        print("FAIL: %d 个问题" % len(errors))
        for message in errors[:20]:
            print("  - " + message)
        return 1

    print("OK: %d 条，来源 %d/%d，生成时间 %s" % (len(items), sources_ok, sources, generated))
    return 0


if __name__ == "__main__":
    sys.exit(main())
