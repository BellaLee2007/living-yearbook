import tempfile
import secrets
import sys
import unittest
from pathlib import Path
from test_release import CLI
sys.path.insert(0,str(CLI.parent))
import editor
import teams
import wall
import yearbook


class Community(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.root = self.base / "book"
        self.site = self.base / "site"
        yearbook.initialize(self.root,True)
        data = yearbook.load(self.root/"book.json")
        data["modules"].append("wall")
        data["events"] = data["events"][:2]
        for row, team in zip(data["events"],["arts","science"]):
            row["team"]=team
            row.pop("image")
        yearbook.save(self.root/"book.json",data)
        yearbook.build(self.root,self.site,yearbook.ASSETS/"site",False)
        self.users = {role:dict(role=role,key=secrets.token_hex(32)) for role in ["reviewer","admin"]}
        self.origin = "https://yearbook.example"
        self.db = self.base/"private/wall.sqlite"
        self.server = wall.create_app(self.site,self.db,self.origin,self.users)
        self.author = self.server.test_client()
        self.reader = self.server.test_client()

    def post(self, client, op, role=None, **values):
        headers = {"Origin":self.origin}
        if role:
            headers["Authorization"]="Bearer "+self.users[role]["key"]
        return client.post("/api/review" if role else "/api/notes",headers=headers,json=dict(op=op,**values))

    def test_notes(self):
        feed = lambda:self.reader.get("/api/notes").json["notes"]
        message=self.post(self.author,"submit",text="A note",consent=True).json
        mid=message["id"]
        self.assertEqual(feed(),[])
        self.assertEqual(self.post(self.author,"list","reviewer").json["notes"][0]["state"],"pending")
        self.assertEqual(self.post(self.author,"public","reviewer",id=mid).status_code,200)
        self.assertEqual(feed(),[dict(text="A note",author="",id=mid)])
        self.post(self.reader,"report",id=mid)
        self.assertEqual(self.post(self.author,"list","reviewer").json["notes"][0]["flags"],1)
        self.post(self.author,"hidden","reviewer",id=mid)
        self.assertEqual(feed(),[])
        self.assertEqual(self.post(self.author,"delete","reviewer",id=mid).status_code,403)
        self.assertEqual(self.post(self.author,"withdraw",id=mid,receipt=message["receipt"]).status_code,200)
        self.assertEqual(self.post(self.author,"list","admin").json["notes"],[])
        other=self.post(self.author,"submit",text="Second note",author="Fern",consent=True).json
        self.assertEqual(self.post(self.author,"delete","admin",id=other["id"]).status_code,200)
        self.assertEqual(self.post(self.author,"list","admin").json["notes"],[])

    def test_consent_and_scope(self):
        self.assertEqual(self.post(self.author,"submit",text="test").status_code,400)
        for url in ["/review","/"]:
            with self.author.get(url) as response:
                self.assertEqual(response.status_code,200)
        raw=yearbook.load(self.root/"book.json")
        raw["id"]="unrelated"
        yearbook.save(self.root/"book.json",raw)
        yearbook.build(self.root,self.base/"other",yearbook.ASSETS/"site",False)
        with self.assertRaisesRegex(ValueError,"separate database"):
            wall.create_app(self.base/"other",self.db,self.origin,self.users)

    def test_team_roundtrip(self):
        folder=self.base/"teams"
        teams.split(self.root,folder)
        rows=[list(editor.table(p)) for p in folder.glob("*.xlsx")]
        self.assertEqual(sorted(a[0]["team"] for a in rows),["arts","science"])
        self.assertTrue(all(len(a)==1 and a[0]["approved"]=="no" for a in rows))
        row=yearbook.load(self.root/"book.json")["events"][0]
        a,b=[self.base/name for name in ["a","b"]]
        yearbook.save(a,dict(events=[row]))
        yearbook.save(b,dict(events=[dict(row,source="new")]))
        with self.assertRaisesRegex(ValueError,"Conflicting"):
            teams.merge(self.root,[a,b],self.base/"merged")
