"""Daily public document status for the reviewed deployment collection."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
HOSTS = {"modelscope.cn", "www.hiascend.com", "huggingface.co", "www.modelscope.cn", "github.com"}


def records():
    text = (ROOT / "catalog" / "field.js").read_text(encoding="utf8")
    return json.loads(text.split("=", 1)[1].strip().removesuffix(";"))


def urls(field):
    return sorted({r[k].split("#", 1)[0] for r in field["plans"] + field["refs"]
                   for k in ("url", "weight") if r.get(k)
                   and urlsplit(r[k]).scheme == "https" and urlsplit(r[k]).netloc in HOSTS})


def check(fetch, field, day, prior):
    targets = urls(field)
    cached = prior.get("results", {}) if prior.get("date") == day else {}

    def probe(url):
        if cached.get(url) in {"ok", "gone"}:
            return cached[url]
        try:
            raw, final, mime = fetch(url, timeout=5, retries=0, max_bytes=4096)
            return "ok" if raw and urlsplit(final).hostname in HOSTS and "html" in mime else "unknown"
        except HTTPError as exc:
            return "gone" if exc.code in (404, 410) else "unknown"
        except (OSError, ValueError):
            return "unknown"

    with ThreadPoolExecutor(max_workers=5) as pool:
        return {"date": day, "results": dict(zip(targets, pool.map(probe, targets)))}
