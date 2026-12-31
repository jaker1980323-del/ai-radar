import json
from datetime import datetime,timedelta,timezone
from pathlib import Path
import unittest

from scripts.cadence import INTERVALS,Clock,slot,recovery_work
from scripts.watchdog import report


class WatchdogTests(unittest.TestCase):
    def setUp(self):
        self.start=datetime(2026,12,30,22,17,tzinfo=timezone.utc)
        self.clock=Clock(self.start)
        for key in INTERVALS:
            self.clock.mark(key,True)
        self.state={"signature":"a","refresh":self.clock.snapshot(),
                    "runs":[dict(id="1",event="schedule",start=self.clock.stamp,
                                 status={k:"ok" for k in INTERVALS},signature="a",changed=True)]}

    def check(self,minutes=105,prior=None,jobs=None,**kw):
        return report(self.start+timedelta(minutes=minutes),self.state,jobs or [],prior or {},"99",**kw)

    def test_grace_backlog_and_slot_delay(self):
        self.assertFalse(self.check(104)[1])
        r,target=self.check()
        self.assertEqual(set(r["due"]),{"news","signals","upstream","releases"})
        self.assertEqual(len(r["gaps"]),1)
        self.assertEqual(target,str(slot(self.start)+1))
        self.assertEqual(r["issue"],"recovering")
        self.assertFalse(self.check(109,r)[1])
        self.assertEqual(self.check(109,r)[0]["issue"],"cooldown")
        self.assertIn("usage",self.check(230)[0]["due"])
        self.assertEqual(set(self.check(500)[0]["due"]),set(INTERVALS))

    def test_pages_link_exact_only(self):
        job=dict(id=32, name="pages build and deployment", head_branch="gh-pages", status="completed",
                 conclusion="success", created_at=(self.start+timedelta(seconds=19)).isoformat(),
                 updated_at=(self.start+timedelta(seconds=66)).isoformat(),head_commit={"message":"Radar gh-pages 1"})
        other=dict(job,id=33,head_commit={"message":"Radar gh-pages 12"})
        def linked(*jobs):
            return self.check(jobs=list(jobs))[0]["timeline"][0].get("deployment")
        self.assertEqual(linked(other,job),dict(id="32",result="success",toPages=19,pages=47,elapsed=66))
        self.assertIsNone(linked(other))
        self.assertIsNone(linked(job,dict(job,id=34)))
        self.assertIsNone(linked(dict(job,head_branch="main")))
        self.assertNotIn("elapsed",linked(dict(job,conclusion="failure")))
        self.assertNotIn("elapsed",linked(dict(job,updated_at="bad")))
        self.state["runs"][0]["changed"]=False
        self.assertIsNone(linked(job))

    def test_active_job_mismatch_and_deployment_failure(self):
        main=dict(name="Update AI Radar",head_branch="main",status="queued")
        r,target=self.check(jobs=[main])
        self.assertFalse(target)
        self.assertEqual(r["issue"],"busy")
        self.assertFalse(self.check(published="other")[1])
        job=dict(main,id=22,status="completed",conclusion="failure",created_at=self.clock.stamp)
        r,target=self.check(jobs=[job,dict(job,name="pages build and deployment")])
        self.assertTrue(target)
        self.assertEqual(r["failedRuns"],["22"])
        self.assertEqual(r["pageStatus"],"failure")

    def test_recheck_after_lock_and_failed_recovery(self):
        prev,target=self.check()
        now=self.start+timedelta(minutes=111)
        rows=self.state["refresh"]["rows"]
        self.assertEqual(set(prev["due"]),recovery_work(target,now,rows))
        for key in prev["due"]:
            rows[key]["success"]=now.isoformat()
        self.assertFalse(recovery_work(target,now,rows))
        with self.assertRaises(ValueError):
            recovery_work(target,self.start+timedelta(minutes=104),rows)
        for invalid in ["bad","-1",str(slot(now)+1),str(slot(now)-3)]:
            with self.assertRaises(ValueError):
                recovery_work(invalid,now,rows)
        r,next_target=self.check(111,prev,outcome="failure")
        self.assertFalse(next_target)
        self.assertEqual(r["attempts"][0]["result"],"failure")

    def test_real_recovery_keeps_historical_gap(self):
        prev,target=self.check()
        later=self.start+timedelta(minutes=126)
        for key in prev["due"]:
            self.state["refresh"]["rows"][key]["success"]=later.isoformat()
        self.state["runs"].append(dict(id="99",event="recovery",start=later.isoformat(),
            tasks=prev["due"],status={k:"ok" for k in prev["due"]},changed=False,signature="a"))
        r,target=self.check(127,prev,outcome="success")
        self.assertFalse(target)
        self.assertEqual(len(r["gaps"]),1)
        self.assertEqual(r["attempts"][0]["result"],"success")
        self.assertEqual((r["scheduled"],r["duplicates"],r["skipped"]),(1,0,1))

    def test_duplicates_and_rolling_expiration(self):
        row=self.state["runs"][0]
        self.state["runs"].append(dict(row,id="2",start=(self.start+timedelta(minutes=33)).isoformat()))
        r,_=self.check(59)
        self.assertEqual((r["duplicates"],r["late"],r["maxOffset"]),(1,1,33))
        r,_=self.check(1600)
        self.assertEqual(r["scheduled"],0)
        self.assertEqual(len(r["gaps"]),24)

    def test_idle_push_is_not_a_poll_and_partial_is_visible(self):
        first=self.state["runs"][0]
        first["status"]["upstream"]="partial"
        later=(self.start+timedelta(minutes=15)).isoformat()
        self.state["runs"].append(dict(first,id="2",event="push",start=later,status={},changed=False))
        r,_=self.check(55)
        self.assertEqual((r["idle"],r["skipped"],r["changed"]),(1,0,1))
        self.assertEqual(r["lastRun"],later)
        self.assertEqual(r["lastCollection"],first["start"])
        self.assertEqual(r["timeline"][0]["tasks"],[])
        self.assertEqual(r["timeline"][1]["degraded"],["upstream"])
        self.assertEqual(self.check(1500)[0]["timeline"],[])

    def test_state_and_branches_are_separate(self):
        workflow=Path(".github/workflows/monitor.yml").read_text(encoding="utf8")
        self.assertIn('cron: "7,37 * * * *"',workflow)
        self.assertIn('uses: ./.github/workflows/pages.yml',workflow)
        self.assertIn('group: radar-watchdog',workflow)
        self.assertNotIn('actions: write',workflow)
        self.assertNotIn('--force',workflow)
        self.assertIn('RECOVERY_OUTCOME',workflow)
