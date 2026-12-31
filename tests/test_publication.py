"""Exercise the actual Pages writer against a disposable local remote only."""
import os
import shutil
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path


class PublishTest(unittest.TestCase):
    def test_replay_build_failure_and_stale_writer(self):
        git=shutil.which("git")
        bash=shutil.which("bash")
        if git and os.name=="nt":
            bash=Path(git).parents[1]/"bin"/"bash.exe"
        if not git or not bash or not Path(bash).exists():
            self.skipTest("requires git and bash")
        yaml=Path(".github/workflows/pages.yml").read_text(encoding="utf8")
        script=textwrap.dedent(yaml[yaml.index("          set -euo",yaml.index("      - name: Publish validated")):])
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            local_env={k:v for k,v in os.environ.items() if not k.startswith(("GIT_","GITHUB_"))}
            local_env.update(GIT_CONFIG_NOSYSTEM="1",GIT_CONFIG_GLOBAL=os.devnull)
            def run(*args,check=True,env=local_env):
                result=subprocess.run(args,cwd=root,env=env,check=False,
                                      capture_output=True,text=True,encoding='utf8',errors='replace')
                if check and result.returncode:
                    self.fail(result.stderr)
                return result
            def rev():
                return run(git,"--git-dir=local.git","rev-parse","gh-pages").stdout.strip()
            run(git,"init","--bare","local.git")
            run(git,"init")
            run(git,"remote","add","origin","./local.git")
            (root/"writer.sh").write_text(script,encoding="utf8",newline="\n")
            (root/"dist").mkdir()
            file=root/"dist/index.html"
            file.write_text("release one")
            for name in ("history-app.js","history-index.json","history-keys.json","history-2026-10.json"):
                (root/"dist"/name).write_text("fixture")
            (root/"dist/feed.xml").write_text("<rss/>")
            (root/"checkpoint.json").write_text("{}")
            env=dict(local_env,RUNNER_TEMP=".",PUBLISH="true",GITHUB_RUN_ID="1")
            run(bash,"writer.sh",env=env)
            first=rev()
            for branch in ("gh-pages","radar-state"):
                sha=run(git,"--git-dir=local.git","rev-parse",branch).stdout
                (root/(branch+".base")).write_text(sha.strip())
            run(bash,"writer.sh",env=env)
            self.assertEqual(rev(),first)
            (root/"dist/history-2026-10.json").rename(root/"unchanged.json")
            (root/"dist/history-2026-11.json").write_text("new")
            file.write_text("release two")
            run(bash,"writer.sh",env=dict(env,PUBLISH="false"))
            self.assertEqual(rev(),first)
            self.assertNotEqual(run(bash,"-c","set -e; false; bash writer.sh",env=env,check=False).returncode,0)
            self.assertEqual(rev(),first)
            run(bash,"writer.sh",env=env)
            second=rev()
            self.assertNotEqual(second,first)
            for month in ("10","11"):
                run(git,"--git-dir=local.git","show","gh-pages:history-2026-"+month+".json")
            file.write_text("stale competing build")
            self.assertNotEqual(run(bash,"writer.sh",env=env,check=False).returncode,0)
            self.assertEqual(rev(),second)
