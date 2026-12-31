from pathlib import Path
import tempfile
import json
import unittest
from scripts.history import update,compact,expand,single
from scripts.restore_snapshot import restore

class ArchiveTest(unittest.TestCase):
    def setUp(self):
        i=dict(id="ab",official=True,kind="release",title="v0.1",summary="summary",source="vLLM",
               url="https://github.com/example/releases/tag/v0.1",category="framework",publishedAt="2026-12-31T17:00:00+00:00")
        self.data=dict(items=[i],schema=1,events=[dict(single(i),title="Custom")],generatedAt="2027-01-02T00:00:00+08:00")

    def test_article_shapes(self):
        items = [dict(id=str(i), extra=None) if i%2 else dict(id=str(i), flag=False) for i in range(75)]
        base = dict(items=items)
        packed = compact(base)
        self.assertEqual(len(packed["itemShapes"]), 2)
        self.assertEqual(expand(dict(packed)), base)
        for bad in ([-1, "x", None], [0, "x"], [True, "x", None]):
            with self.assertRaises(ValueError):
                expand(dict(packed, items=[bad]))

    def test_packing_and_recovery(self):
        packed=compact(self.data)
        self.assertEqual(expand(dict(packed)),self.data)
        with tempfile.TemporaryDirectory() as tmp:
            html=Path(tmp,"index.html")
            html.write_text("<script>window.NEWS_DATA = "+json.dumps(packed)+";</script>")
            target=Path(tmp,"data.json")
            target.write_text('{"generatedAt":"2025-01-01T00:00:00+08:00"}')
            restore(html,target)
            self.assertEqual(json.loads(target.read_bytes()),self.data)

    def test_replay_boundary_and_missing_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(list(update(self.data,tmp)),["2027-01"])
            first=Path(tmp,"history-2027-01.json").read_bytes()
            item=self.data["items"][0]
            item["publishedAt"]="2026-12-01T01:00:00+08:00"
            self.assertEqual(list(update(self.data,tmp)),["2027-01"])
            item["url"]+="b"
            self.assertEqual(len(update(self.data,tmp)),2)
            self.assertEqual(Path(tmp,"history-2027-01.json").read_bytes(),first)
            self.assertEqual(update(self.data,tmp)["2026-12"]["count"],1)
            Path(tmp,"history-2026-12.json").write_text("[]")
            self.assertRaises(ValueError,update,self.data,tmp)

    def test_unknown_and_unconfirmed_excluded(self):
        with tempfile.TemporaryDirectory() as tmp:
            for key,value in (("official",False),("dateUnknown",True),("rumor",True)):
                test=dict(self.data,items=[dict(self.data["items"][0],**{key:value})])
                self.assertFalse(update(test,tmp))
