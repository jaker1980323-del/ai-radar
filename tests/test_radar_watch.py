import json
import os
import unittest
from datetime import datetime,timedelta,timezone
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch

from scripts.cadence import Clock,INTERVALS,checkpoint
from scripts.hardware_sources import RULES,verify,document


class HardwareTest(unittest.TestCase):
    def test_reviewed_sources(self):
        cards={x['id']:x for x in json.loads(Path("catalog/hardware.json").read_text(encoding="utf8"))["items"]}
        self.assertEqual(len(RULES),8)
        for key,rules in RULES.items():
            card=cards[key]
            self.assertGreaterEqual(len(card["sources"]),len(rules))
            self.assertTrue(all(s.startswith("https://") for s in card["sources"]))
        self.assertEqual(cards["alibaba-zhenwu-810e"]["bandwidth"],"?")
        self.assertEqual(cards["huawei-ascend-910c"]["compute"],"?")

    def test_model_specific_checks(self):
        def verify_text(key,s):
            return verify(key,["source"],lambda _:s)["review"]
        self.assertFalse(verify_text("nvidia-h20","H20 SXM5 141 GB, H20 SXM5 96 GB"))
        self.assertTrue(verify_text("nvidia-h20","H20 SXM5 141 GB, H100 SXM5 96 GB"))
        self.assertTrue(verify_text("intel-lunar-lake","Ultra 9 Processor 288V Overall Peak TOPS (Int8) 120"))
        self.assertFalse(verify_text("alibaba-zhenwu-810e","真武 810E 高易用训推一体 AI 芯片 96 GB 700 GB/s 已商业化开服"))
        self.assertTrue(verify_text("huawei-ascend-910c","Ascend 910B 910C 384 GB"))
        self.assertFalse(verify_text("huawei-ascend-910b","MindIE Motor 硬件环境 910B、910C 软件版本 MindIE 2.3.0"))
        self.assertFalse(verify_text("amd-ryzen-ai-300","AI 9 HX 370 15-54W Yes (50 TOPs)"))
        self.assertFalse(verify_text("intel-gaudi3","Gaudi 3 AI Accelerator HL-338 PCIe 128GB of HBM2e HBM Peak BW 3.7 TB/s TDP 600W (air cooling)"))
        self.assertTrue(verify_text("qualcomm-x2-elite","Hexagon NPU TOPS X2E-84-100 X2-85 1.70 GHz 80 X2E-80-100 X2-85 1.70 GHz 80"))

    def test_pdf_columns_and_oem(self):
        text="X2E-88-100 X2E-84-100 X2E-80-100 X2E-78-100 GPU TOPS (INT8) 80 85 80 80 Hexagon NPU"
        for report,changed in [(text,False),(text.replace("80 85","85 80"),True)]:
            self.assertEqual(verify("qualcomm-x2-elite",["pdf"],lambda _:report)["review"],changed)
        row=verify("intel-lunar-lake",["intel","dell"],lambda url:
                   "Ultra 9 288V (8 Cores, up to 5.1 GHz) 48 TOPS NPU" if url=="dell" else "empty")
        self.assertEqual(row["source"],"dell")
        self.assertFalse(row["review"])

    def test_access_error_and_fallback(self):
        def read(url):
            if url=="primary":
                raise TimeoutError()
            return "H20 Hopper GH100 9.0 96GB 7"
        self.assertIsNone(verify("nvidia-h20",["primary"],read))
        result=verify("nvidia-h20",["primary","second"],read)
        self.assertEqual(result["source"],"second")
        self.assertFalse(result["review"])
        with self.assertRaises(ValueError):
            document("https://example.org",lambda _:"Security Verification"+" "*300,lambda s:s)


class ActualScheduleTest(unittest.TestCase):
    def test_late_then_on_time_and_skipped_slot(self):
        start=datetime(2026,12,30,13,52,tzinfo=timezone.utc)
        first=Clock(start)
        for key in INTERVALS:
            first.mark(key,True)
        def due(minutes,scheduled=True):
            return set(Clock(start+timedelta(minutes=minutes),first.snapshot(),scheduled=scheduled).work)
        self.assertFalse(due(24))
        self.assertFalse(due(25,False))
        self.assertEqual(due(25),{"upstream","releases","news","signals"})
        self.assertNotIn("models",due(144))
        self.assertIn("models",due(145))
        self.assertEqual(due(325),set(INTERVALS))
        self.assertEqual(due(540),set(INTERVALS))

    def test_same_run_records_once_and_noop_stays_noop(self):
        now=datetime.now(timezone.utc)
        clock=Clock(now)
        clock.mark("news",True)
        payload={"refresh":clock.snapshot()}
        with TemporaryDirectory() as temp,patch.dict(os.environ,GITHUB_RUN_ID="987",GITHUB_EVENT_NAME="schedule"):
            path=Path(temp)/"state.json"
            for _ in range(2):
                self.assertFalse(checkpoint(payload,payload,path,["news"],clock.stamp))
            state=json.loads(path.read_text(encoding="utf8"))
            self.assertEqual(len(state["runs"]),1)
            self.assertFalse(state["runs"][0]["changed"])
