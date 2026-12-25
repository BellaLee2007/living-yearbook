"""Test the installed interface and the actual release contents."""
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from PIL import Image

CLI = Path(__file__).resolve().parents[1] / "skills/living-yearbook/scripts/yearbook.py"


class Yearbook(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.source = self.root / "source/book.json"
        self.cli("init", "source", "--sample")
        self.book = json.loads(self.source.read_text(encoding="utf8"))

    def cli(self, *args, fail=False):
        run = subprocess.run([sys.executable, str(CLI), *args], cwd=self.root,
                             capture_output=True, encoding="utf8")
        self.assertEqual(run.returncode != 0, fail, run.stderr)
        return run.stdout

    def write(self):
        self.source.write_text(json.dumps(self.book), encoding="utf8")

    def test_publish_allowlist(self):
        self.book["private"] = "PRIVATE"
        self.book["numbers"][0]["source"] = "PRIVATE"
        self.book["events"][0].update(source="PRIVATE", staffNotes="PRIVATE")
        self.book["events"][0]["body"]["en"] = "</script><script>alert(1)</script>"
        self.book["events"].append(dict(id="draft", approved=False, notes="PRIVATE"))
        (self.source.parent / "media/unlisted.png").write_bytes(b"PRIVATE")
        self.write()
        self.cli("package", "source", "--out", "year.zip")
        with zipfile.ZipFile(self.root / "year.zip") as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(set(n for n in z.namelist() if not n.startswith("media/")),
                             {"index.html", "style.css", "app.js"})
            self.assertEqual(len(z.namelist()), 9)
            for file in z.namelist():
                self.assertNotIn(b"PRIVATE", z.read(file))
            html = z.read("index.html").decode()
            self.assertNotIn("<script>alert", html)
            self.assertNotIn("draft", html)

    def test_reject_invalid_source(self):
        event = self.book["events"][0]
        for field, bad in [("date", "1998-01-01"), ("date","2026-02-30"), ("source",""),
                           ("title", {"en":"English only"}), ("image","../outside.png"),
                           ("approved","yes"), ("id",self.book["events"][1]["id"])]:
            with self.subTest(field=field):
                old = event[field]
                event[field] = bad
                self.write()
                self.cli("build", "source", "--out", "bad", fail=True)
                self.assertFalse((self.root/"bad").exists())
                event[field] = old

    def test_update_and_preserve(self):
        before = self.source.read_bytes()
        patch = self.root / "delta.json"
        extra = dict(self.book["events"][0], id="another-night")
        patch.write_text(json.dumps({"events":[extra]}), encoding="utf8")
        self.assertIn("exact image", self.cli("update", "source", "delta.json"))
        self.assertEqual(self.source.read_bytes(), before)
        for _ in range(2):
            self.cli("update", "source", "delta.json", "--apply")
        new = self.source.read_bytes()
        self.assertEqual(json.loads(new)["events"], self.book["events"]+[extra])
        patch.write_text('{"events":[{"id":"oops","approved":true}]}')
        self.cli("update", "source", "delta.json", "--apply", fail=True)
        self.assertEqual(self.source.read_bytes(), new)

    def test_metadata_and_fresh_output(self):
        row = self.book["events"][0]
        row["image"] = "snapshot.jpg"
        exif = Image.Exif()
        exif[270] = "PRIVATE"
        Image.new("RGB",(800,600),"navy").save(self.source.parent/"media/snapshot.jpg",exif=exif)
        self.write()
        self.cli("build", "source", "--out", "site")
        for path in (self.root/"site/media").glob("*"):
            with Image.open(path) as img:
                self.assertFalse(img.getexif())
        self.cli("build", "source", "--out", "site", fail=True)
        self.cli("package", "source", "--out", "source/year.zip", fail=True)


if __name__ == "__main__":
    unittest.main()
