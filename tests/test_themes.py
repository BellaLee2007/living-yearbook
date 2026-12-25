import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from test_release import CLI

sys.path.insert(0, str(CLI.parent))
import yearbook


class Themes(unittest.TestCase):
    def test_themes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)/"sample"
            yearbook.initialize(root,True)
            raw = yearbook.load(root/"book.json")
            raw["events"] = [raw["events"][0]]
            raw["modules"] = ["archive"]
            yearbook.save(root/"book.json", raw)
            for theme in yearbook.THEMES:
                out = Path(tmp)/theme
                yearbook.build(root,out,yearbook.ASSETS/"site",False,theme)
                data = json.loads(re.search('id="data">(.+?)</script>',
                    (out/"index.html").read_text(encoding="utf8")).group(1))
                self.assertEqual(data["theme"], theme)
                self.assertNotIn("letter",data)
                self.assertFalse(data["numbers"])
            self.assertEqual(raw,yearbook.load(root/"book.json"))
            with self.assertRaisesRegex(ValueError,"theme"):
                yearbook.validate(root,dict(raw,theme="no-such-theme"))

    def test_example_gallery(self):
        import gallery
        import zipfile
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "examples.zip"
            gallery.package(dest)
            with zipfile.ZipFile(dest) as z:
                self.assertIsNone(z.testzip())
                self.assertFalse(any(name.endswith("book.json") for name in z.namelist()))
                home = z.read("index.html").decode()
                for name in yearbook.EXAMPLES:
                    link = name + "/index.html"
                    self.assertIn(link, home)
                    self.assertIn(link, z.namelist())
                    self.assertNotIn('"source":', z.read(link).decode())
