import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML = os.path.join(ROOT, "index.html")


def main():
    parser = argparse.ArgumentParser(description="检查 index.html 内联 JavaScript 的语法")
    parser.add_argument("--node", default="", help="node 可执行文件路径；默认从 PATH 查找")
    args = parser.parse_args()

    with open(HTML, "r", encoding="utf-8") as handle:
        html = handle.read()
    match = re.search(r"(?s)<script>\s*(\(function.*?)</script>", html)
    if not match:
        print("FAIL: 找不到内联应用脚本")
        return 1

    node = args.node or shutil.which("node")
    if not node:
        print("FAIL: 找不到 node，无法做 JS 语法检查")
        return 2

    handle = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    path = handle.name
    try:
        handle.write(match.group(1))
        handle.close()
        result = subprocess.run([node, "--check", path], capture_output=True, text=True)
        if result.returncode != 0:
            print("FAIL: JavaScript 语法错误")
            print((result.stderr or result.stdout)[:2000])
            return 1
        print("OK: 内联 JavaScript 语法通过 (%d bytes)" % os.path.getsize(path))
        return 0
    finally:
        try:
            handle.close()
        except Exception:
            pass
        try:
            os.remove(path)
        except OSError:
            pass


if __name__ == "__main__":
    sys.exit(main())
