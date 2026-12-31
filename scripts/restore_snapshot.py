"""Restore data from the last successful Pages build without executing its JS."""
import json
import sys
from pathlib import Path
from datetime import datetime


def restore(page, target):
    marker = "<script>window.NEWS_DATA = "
    content = page.read_text(encoding="utf-8").split(marker, 1)[1]
    published, _ = json.JSONDecoder().raw_decode(content)
    if "packedEvents" in published or "itemShapes" in published:
        if __package__:
            from .history import expand
        else:
            from history import expand
        published=expand(published)
    if not published.get("items") or published.get("schema") != 1:
        raise ValueError("Invalid published snapshot")
    baseline = json.loads(target.read_text(encoding="utf-8"))
    if datetime.fromisoformat(published["generatedAt"]) > datetime.fromisoformat(baseline["generatedAt"]):
        target.write_text(json.dumps(published, ensure_ascii=False), encoding="utf-8")
        print("Using Pages snapshot", published["generatedAt"], len(published["items"]))


if __name__ == "__main__":
    restore(Path(sys.argv[1]), Path("data.json"))
