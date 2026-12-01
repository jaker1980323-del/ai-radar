import argparse
import json
import os
import sys
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOKEN_FILES = (
    os.path.join(ROOT, "github-token.txt"),
    os.path.join(os.path.dirname(ROOT), "github-token.txt"),
)
OWNER = "jaker1980323-del"
REPO = "ai-radar"
API = "https://api.github.com"

SKIP_DIRS = {".git", ".preview", "__pycache__", "backup", "dist", "runtime", ".idea", ".vscode"}
SKIP_FILES = {
    "github-token.txt", "netlify.json", "publish.log",
    "AI雷达-单文件.html", "AI雷达-网页发布包.zip",
    ".github/workflows/update.yml",
    "scripts/deploy_netlify.py", "scripts/serve_public.py",
    "scripts/restore_backup.py",
    "发布说明.md", "自动更新指南.md", "自动更新并发布.bat",
}
SKIP_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".pdf", ".zip", ".exe", ".pyc", ".ico"}


def token():
    for path in TOKEN_FILES:
        if os.path.isfile(path):
            value = open(path, encoding="utf-8-sig").read().strip()
            if value:
                return value
    return os.environ.get("GITHUB_TOKEN", "").strip()


def api(method, path, body=None, auth=True):
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "ai-radar-sync",
    }
    if auth:
        headers["Authorization"] = "Bearer " + token()
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(API + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=90) as response:
            raw = response.read()
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:600]
        raise RuntimeError("%s %s -> HTTP %s: %s" % (method, path, exc.code, detail))


def collect_files():
    files = {}
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [name for name in dirnames if name not in SKIP_DIRS]
        for name in filenames:
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, ROOT).replace("\\", "/")
            if rel in SKIP_FILES or name in SKIP_FILES:
                continue
            if os.path.splitext(name)[1].lower() in SKIP_EXT:
                continue
            raw = open(full, "rb").read()
            if b"\x00" in raw:
                continue
            try:
                files[rel] = raw.decode("utf-8")
            except UnicodeDecodeError:
                continue
    return files


def main():
    parser = argparse.ArgumentParser(description="把本地 AI 雷达源码同步到 GitHub main 分支")
    parser.add_argument("--message", default="Update AI Radar", help="提交说明")
    parser.add_argument("--list", action="store_true", help="只列出将同步的文件")
    parser.add_argument("--dry-run", action="store_true", help="只计算是否有变化，不提交")
    args = parser.parse_args()

    files = collect_files()
    for required in ["index.html", "collector.py", "scripts/build_singlefile.py", ".github/workflows/pages.yml"]:
        if required not in files:
            print("缺少必要文件: " + required)
            return 2

    print("待同步文件: %d 个，共 %.1f KB" % (len(files), sum(len(v.encode("utf-8")) for v in files.values()) / 1024))
    if args.list:
        for name in sorted(files):
            print("  " + name)
        return 0

    if not token():
        print("没有找到 GitHub Token。请把 Token 放到 github-token.txt，或设置 GITHUB_TOKEN。")
        return 2

    try:
        ref = api("GET", "/repos/%s/%s/git/ref/heads/main" % (OWNER, REPO))
        base_sha = ref["object"]["sha"]
        base_commit = api("GET", "/repos/%s/%s/git/commits/%s" % (OWNER, REPO, base_sha))
        base_tree = base_commit["tree"]["sha"]

        shas = {}
        for rel, text in files.items():
            blob = api("POST", "/repos/%s/%s/git/blobs" % (OWNER, REPO), {"content": text, "encoding": "utf-8"})
            shas[rel] = blob["sha"]
        tree = api("POST", "/repos/%s/%s/git/trees" % (OWNER, REPO), {
            "tree": [{"path": rel, "mode": "100644", "type": "blob", "sha": sha} for rel, sha in sorted(shas.items())]
        })
        if tree["sha"] == base_tree:
            print("仓库内容没有变化，不创建提交。")
            return 0
        if args.dry_run:
            print("有变化，未提交（dry-run）。")
            return 0

        commit = api("POST", "/repos/%s/%s/git/commits" % (OWNER, REPO), {
            "message": args.message,
            "tree": tree["sha"],
            "parents": [base_sha],
        })
        api("PATCH", "/repos/%s/%s/git/refs/heads/main" % (OWNER, REPO), {"sha": commit["sha"]})
        print("已推送: https://github.com/%s/%s/commit/%s" % (OWNER, REPO, commit["sha"]))
        print("GitHub Actions 会自动重建并发布页面。")
        return 0
    except RuntimeError as exc:
        print("同步失败: " + str(exc))
        return 1


if __name__ == "__main__":
    sys.exit(main())
