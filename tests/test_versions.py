import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
from test_release import CLI

sys.path.insert(0,str(CLI.parent))
import release
import yearbook


class Versions(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base=Path(tmp.name)
        self.book=self.base/"book"
        yearbook.initialize(self.book,True)
        self.a,self.b=self.base/"a",self.base/"b"
        self.data=yearbook.load(self.book/"book.json")
        for e in self.data["events"]:
            del e["image"]
        yearbook.save(self.book/"book.json",self.data)
        release.snapshot(self.book,self.a)

    def test_restore(self):
        row=self.data["events"][0]
        row["body"]["en"]="Edited"
        self.data["events"][1]["approved"]=False
        yearbook.save(self.book/"book.json",self.data)
        release.snapshot(self.book,self.b)
        diff=release.compare(self.a,self.b)
        self.assertEqual(diff["edited"],[row["id"]])
        self.assertEqual(diff["removed"],[self.data["events"][1]["id"]])
        self.assertFalse(diff["storageKeyChanged"])
        release.restore(self.a,self.base/"recovered")
        self.assertEqual(release.contents(self.a/"site"),release.contents(self.base/"recovered"))
        with self.assertRaisesRegex(ValueError,"fresh"):
            release.restore(self.a,self.base/"recovered")

    def test_fail_closed(self):
        with patch.object(release.subprocess,"run") as runner:
            for provider,branch in [("cloudflare","main"),("netlify",None)]:
                release.deploy(self.a,provider,"fictional",branch)
            runner.assert_not_called()
            with patch.object(release.shutil,"which",return_value="/fake/cli"):
                release.deploy(self.a,"cloudflare","fictional","main",True)
                self.assertEqual(runner.call_args.args[0][1:],["pages","deploy","site","--project-name","fictional","--branch","main"])
            (self.a/"site/style.css").write_text("modified")
            with self.assertRaisesRegex(ValueError,"changed"):
                release.deploy(self.a,"netlify","fictional",publish=True)
            runner.assert_called_once()

    def test_annual(self):
        self.data["modules"].append("wall")
        yearbook.save(self.book/"book.json",self.data)
        release.rollover(self.book,self.b,2027)
        raw=yearbook.load(self.b/"book.json")
        self.assertEqual(raw["year"],2027)
        self.assertEqual(raw["id"],self.data["id"])
        self.assertEqual(raw["events"],[])
        self.assertFalse(raw["numbers"])
        self.assertNotIn("wall",raw["modules"])
        self.assertEqual(list((self.b/"media").iterdir()),[])
        self.assertEqual(yearbook.load(self.book/"book.json"),self.data)
        release.snapshot(self.book,self.base/"wall")
        with self.assertRaisesRegex(ValueError,"server"):
            release.deploy(self.base/"wall","netlify","fictional")
