import copy
import json
import os
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch, MagicMock
from urllib.error import HTTPError

import collector
from scripts import cadence, knowledge, upstream, evidence_checks


class CadenceTests(unittest.TestCase):
    def test_source_diagnostics_and_recovery(self):
        self.clock.mark("signals/test", True)
        last = self.clock.rows["signals/test"]["success"]
        self.clock.group("signals", {"test": False}, {"test": "请求超时"})
        self.assertEqual(self.clock.rows["signals/test"]["detail"], "请求超时")
        self.assertEqual(self.clock.rows["signals/test"]["success"], last)
        self.clock.group("signals", {"test": True}, {"test": "请求超时"})
        self.assertEqual(self.clock.rows["signals/test"]["detail"], "")

    def test_stack_failure_private(self):
        def fail(url):
            raise HTTPError("https://example.org/private", 429, "private", {}, None)
        diagnostics = {}
        k = knowledge.collect(fail, {"stack": {"date": "2026-12-27"}}, self.start, diagnostics=diagnostics,
                              documents=False, releases=False)
        self.assertEqual(diagnostics["CANN 配套"], "HTTP 429 限流")
        self.assertEqual(k["stack"]["date"], "2026-12-27")
        self.assertNotIn("private", str(k))

    def test_notice_diagnostics(self):
        from scripts import signals
        def fail(url):
            raise ValueError("private")
        s = signals.collect(fail, str, {}, self.start)
        self.assertIn("结构", s["health"][0]["reason"])
        self.assertNotIn("private", str(s))

    def setUp(self):
        self.start=datetime(2026,12,29,23,17,tzinfo=timezone.utc)
        self.clock=cadence.Clock(self.start)
        for name in cadence.INTERVALS:
            self.clock.mark(name,True)
        self.prior=self.clock.snapshot()

    def at(self,minutes,force=False):
        return set(cadence.Clock(self.start+timedelta(minutes=minutes),self.prior,force).work)

    def test_first_duplicate_delayed_and_manual(self):
        self.assertEqual(set(self.clock.work),set(cadence.INTERVALS))
        self.assertFalse(self.at(59))
        one={"news","signals","releases","upstream"}
        self.assertEqual(self.at(60),one)
        self.assertEqual(self.at(179),one)
        self.assertEqual(self.at(219),one|{"usage","models"})
        self.assertEqual(self.at(407),set(cadence.INTERVALS))
        self.assertEqual(self.at(2,True),set(cadence.INTERVALS))

    def test_partial_failure_keeps_source_time(self):
        self.clock.group("docs",{"sg":True,"library":True})
        last=self.clock.snapshot()
        delayed=cadence.Clock(self.start+timedelta(hours=7),last)
        delayed.group("docs",{"sg":False,"library":True})
        self.assertEqual(delayed.rows["docs/sg"]["success"],self.clock.stamp)
        self.assertEqual(delayed.rows["docs/library"]["success"],delayed.stamp)
        self.assertEqual(delayed.rows["docs"]["status"],"partial")
        delayed.mark("usage",False)
        self.assertEqual(delayed.rows["usage"]["success"],self.clock.stamp)
        self.assertTrue(delayed.due("usage"))

    def test_no_change_and_independent_checkpoint(self):
        first=dict(refresh=self.prior,generatedAt="old",items=[dict(id="one",title="same")],
                   health=[dict(id="source",ok=True,ms=16)],upstream=dict(checked="old",rows=[{"key":"one"}]))
        second=copy.deepcopy(first)
        second["refresh"]["rows"]["news"]["success"]="2026-12-30T00:17:00+00:00"
        second["health"][0]["ms"]=342
        second["upstream"]["checked"]="later"
        second["generatedAt"]="later"
        second["items"][0]["score"]=0.25
        second["weeks"]=[{"delta":2}]
        with tempfile.TemporaryDirectory() as root:
            file=Path(root)/"checkpoint.json"
            self.assertFalse(cadence.checkpoint(first,second,file))
            self.assertEqual(cadence.restore(first,file),second["refresh"])
            second["upstream"]["rows"].append({"key":"two"})
            self.assertTrue(cadence.checkpoint(first,second,file))
            self.assertEqual(cadence.restore(first,file),first["refresh"])
            first["refresh"]["rows"]["news"]["status"]="failed"
            self.assertNotEqual(cadence.fingerprint(first),cadence.fingerprint(second))

    def test_http_limits_retry_after_dates_and_host_isolation(self):
        with patch("scripts.cadence.time.time",return_value=100):
            limits=cadence.Limits()
            limits.defer("a",{"Retry-After":"60"})
            limits.defer("a",{"Retry-After":"15"})
            limits.defer("b",{"Retry-After":"Thu, 01 Jan 1970 00:03:00 GMT"})
            self.assertEqual(limits.active(),{"a":160,"b":180})
            self.assertRaises(TimeoutError,limits.allow,"a")
            limits.allow("c")
        with patch("scripts.cadence.time.time",return_value=200):
            self.assertFalse(limits.active())

    def test_truncated_response_retry_and_intentional_limit(self):
        from http.client import IncompleteRead
        with patch.object(collector,"build_opener") as op, patch("collector.time.sleep"):
            url="https://example.org/notice"
            response=op.return_value.open.return_value.__enter__.return_value
            response.headers={"Content-Length":"6"}
            response.read.side_effect=[b"abc",b"abcdef",b"abc",b"abc"]
            self.assertEqual(collector.http_get(url)[0],b"abcdef")
            self.assertEqual(collector.http_get(url,max_bytes=3)[0],b"abc")
            with self.assertRaises(IncompleteRead) as err:
                collector.http_get(url,retries=0)
            self.assertEqual(cadence.failure_reason(err.exception),"响应内容不完整")
            self.assertEqual(response.read.call_count,4)

    def test_http_429_no_early_retry_or_foreign_credentials(self):
        with patch.object(collector,"limits",cadence.Limits()),patch.object(collector,"build_opener") as op,patch.dict(os.environ,{"GITHUB_TOKEN":"fixture"}):
            url="https://example.org/api.github.com"
            call=op.return_value.open
            call.side_effect=HTTPError(url,429,"rate",{"Retry-After":"3600"},None)
            self.assertRaises(HTTPError,collector.http_get,url)
            self.assertRaises(TimeoutError,collector.http_get,url,retries=0)
            self.assertEqual(call.call_count,1)
            self.assertIsNone(call.call_args.args[0].get_header("Authorization"))

    def test_guide_respects_short_limit_and_retries_once(self):
        url = knowledge.GUIDE
        for cooldown, second_error in [(60, False), (60, True), (3600, False)]:
            with self.subTest(cooldown=cooldown, second_error=second_error), \
                    patch.object(collector, "limits", cadence.Limits()), \
                    patch.object(collector, "build_opener") as op, \
                    patch("time.time", return_value=100) as clock, \
                    patch("time.sleep") as sleep:
                sleep.side_effect = lambda seconds: setattr(clock, "return_value", 100 + seconds)
                error = HTTPError(url, 429, "rate", {"Retry-After":str(cooldown)}, None)
                response = MagicMock()
                response.__enter__.return_value.read.return_value = b"guide"
                call = op.return_value.open
                call.side_effect = [error, error if second_error else response]
                if second_error or cooldown > 90:
                    self.assertRaises(HTTPError, collector.fetch_install_guide, url)
                    self.assertIn("docs.vllm.ai", collector.limits.active())
                else:
                    self.assertEqual(collector.fetch_install_guide(url)[0], b"guide")
                self.assertEqual(call.call_count, 1 if cooldown > 90 else 2)
                if cooldown > 90:
                    sleep.assert_not_called()
                else:
                    sleep.assert_called_once_with(61)

    def test_hourly_does_not_download_templates(self):
        before={k:{"date":"prior"} for k in ("library","sg","motor","stack")}
        fetch=MagicMock(side_effect=OSError())
        result=knowledge.collect(fetch,before,self.start,documents=False)
        for k in ("library","sg","motor"):
            self.assertEqual(result[k],before[k])
        self.assertFalse(any("/git/trees/" in c.args[0] for c in fetch.call_args_list))
        self.assertEqual(fetch.call_count,len(knowledge.PROJECTS)+1)
        self.assertTrue(result["stack"]["cached"])

    def test_no_extra_poll_on_document_only(self):
        previous=dict(rows=[dict(key="pr",time=self.clock.stamp)],checked="prior",stats={},errors=[])
        fetch=MagicMock(side_effect=AssertionError())
        self.assertEqual(upstream.collect(fetch,previous,{}, {},self.start,poll=False),previous)
        fetch.assert_not_called()

    def test_hardware_change_requires_review_and_outage_keeps_evidence(self):
        rows=[dict(id="A",sources=["https://example.org"])]
        def probe(old,text):
            return evidence_checks.hardware(rows,old,lambda url:text,lambda s:s,self.clock)
        base=probe({},"x "*120+"80 GB")
        self.assertFalse(base["A"]["review"])
        changed=probe(base,"x "*120+"96 GB")
        self.assertTrue(changed["A"]["review"])
        self.assertEqual(probe(changed,""),changed)
        self.assertEqual(self.clock.rows["hardware/A"]["status"],"failed")

    def test_workflow_serialized_gates(self):
        text=Path(".github/workflows/pages.yml").read_text(encoding="utf8")
        self.assertEqual(text.count("cron:"),1)
        for expected in ['cron: "17 * * * *"',"force_full:","workflow_dispatch:","branches: [main]",
                         "group: update-ai-radar","cancel-in-progress: false","if: steps.collect.outputs.publish == 'true'"]:
            self.assertIn(expected,text)
        self.assertNotIn("git push --force",text)
        self.assertLess(text.index("unittest discover"),text.index("python collector.py"))
        self.assertLess(text.index("python scripts/check_build.py"),text.index("write_branch gh-pages"))
