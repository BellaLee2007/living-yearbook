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
