from test_release import CLI
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(CLI.parent))
from openpyxl import load_workbook
import editor
import yearbook


class Intake(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.book = self.base/"book"
        yearbook.initialize(self.book, True)

    def test_review(self):
        f = self.base/"events.csv"
        f.write_text("活动日期,班级,地点,中文标题,英文标题,中文正文,英文正文,来源,类型\n"
                     "2026-04-09,51,B,预告｜走访,visit,预告,soon,first,preview\n"
                     "2026-04-09,51,B,回顾｜走访,visit,回顾,recap,second,recap\n"
                     "2026-12-11,63,B,走访,visit,再次,return,third,recap\n"
                     ",63,B,待确认,unknown,待定,unknown,=test,preview\n",encoding="utf8")
        path = self.base/"review.xlsx"
        editor.review(self.book,[f],path)
        a,b,c = list(editor.table(path))
        self.assertEqual(a["source"],"first | second")
        self.assertEqual(a["body_zh"],"回顾")
        self.assertNotEqual(a["id"],b["id"])
        self.assertIn("date",c["issues"])
        wb = load_workbook(path)
        self.assertEqual(wb.active["I4"].data_type,"s")
        wb.active["A2"]="yes"
        wb.save(path)
        editor.patch(self.book,path,self.base/"changes.json")
        change = yearbook.load(self.base/"changes.json")
        self.assertEqual(len(change["events"]),1)
        yearbook.update(self.book,change,True)
        self.assertEqual(len(yearbook.load(self.book/"book.json")["events"]),7)

    def test_metric_evidence(self):
        raw = yearbook.load(self.book/"book.json")
        raw["numbers"][0]["eventIds"] = [raw["events"][0]["id"]]
        with self.assertRaisesRegex(ValueError,"references"):
            yearbook.validate(self.book,raw)
