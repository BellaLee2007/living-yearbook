"""Optional single-site guestbook. Keep the database and review page outside the build."""
import argparse
import json
import os
import secrets
import sqlite3
import time
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlsplit

from flask import Flask, abort, g, request, send_from_directory
from waitress import serve

HERE = Path(__file__).resolve().parent
DDL = """
CREATE TABLE IF NOT EXISTS notes (
 id TEXT PRIMARY KEY, text TEXT NOT NULL, author TEXT NOT NULL,
 receipt TEXT NOT NULL, state TEXT NOT NULL, created INTEGER NOT NULL,
 flags INTEGER NOT NULL DEFAULT 0, assigned TEXT
);
CREATE TABLE IF NOT EXISTS limits (client TEXT, ts INTEGER);
CREATE INDEX IF NOT EXISTS recent ON limits(ts);
CREATE TABLE IF NOT EXISTS site (scope TEXT PRIMARY KEY);
"""


def digest(value):
    return sha256(value.encode()).hexdigest()


def create_app(site, db, origin, reviewers):
    site, db = Path(site).resolve(), Path(db).resolve()
    address = urlsplit(origin)
    if not (address.scheme == "https" or (address.scheme == "http" and
            address.hostname in ("127.0.0.1","localhost"))) or not address.hostname or address.path:
        raise ValueError("Set an exact HTTPS origin or loopback HTTP origin without a trailing slash")
    if site in db.parents or not (site/"index.html").is_file():
        raise ValueError("Serve a built site. Put the database outside the site.")
    if not isinstance(reviewers,dict) or not reviewers:
        raise ValueError("Set individual LY_REVIEWERS before starting")
    keys = {}
    for name, role in reviewers.items():
        if not name or not isinstance(role,dict) or role.get("role") not in ("reviewer","admin"):
            raise ValueError("Invalid reviewer or role")
        key = role.get("key")
        if not isinstance(key,str) or not key.isascii() or len(key)<32 or key in keys:
            raise ValueError("Each reviewer needs a different random key of 32+ ASCII characters")
        keys[key] = (name,role["role"])
    html = (site/"index.html").read_text(encoding="utf8")
    data = json.loads(html.split('id="data">',1)[1].split("</script>",1)[0])
    if "wall" not in data["modules"]:
        raise ValueError("Enable the wall module and rebuild first")
    scope = f"{data['id']}/{data['year']}"
    db.parent.mkdir(parents=True,exist_ok=True)
    conn = sqlite3.connect(db)
    try:
        conn.executescript(DDL)
        with conn:
            conn.execute("BEGIN IMMEDIATE")
            active = conn.execute("SELECT scope FROM site").fetchone()
            if active and active[0]!=scope:
                raise ValueError("Use a separate database per book and year")
            conn.execute("INSERT OR IGNORE INTO site VALUES (?)",(scope,))
    finally:
        conn.close()
    app = Flask(__name__,static_folder=None)
    app.config.update(MAX_CONTENT_LENGTH=8192)

    @app.before_request
    def start():
        if request.method == "POST":
            if request.headers.get("Origin") != origin or request.mimetype != "application/json":
                abort(403)
        g.con = sqlite3.connect(db,timeout=5)
        g.con.row_factory = sqlite3.Row

    @app.teardown_request
    def finish(_):
        if "con" in g:
            g.con.close()

    @app.after_request
    def headers(response):
        response.headers["Cache-Control"]="no-store"
        response.headers["X-Content-Type-Options"]="nosniff"
        response.headers["Referrer-Policy"]="no-referrer"
        response.headers["X-Frame-Options"]="DENY"
        if request.path.startswith("/api"):
            response.headers["X-Robots-Tag"]="noindex"
        return response

    def identify():
        auth = request.headers.get("Authorization","")
        if not auth.startswith("Bearer "):
            abort(403)
        token = auth.removeprefix("Bearer ")
        for key, user in keys.items():
            if secrets.compare_digest(key.encode(),token.encode()):
                return user
        abort(403)

    def payload():
        info = request.get_json()
        if not isinstance(info,dict):
            abort(400)
        return info

    def field(data,name,limit,optional=False):
        value = data.get(name,"")
        if not isinstance(value,str) or len(value)>limit or (not optional and not value.strip()):
            abort(400)
        return value.strip()

    def throttle():
        now = int(time.time())
        client = digest(str(request.remote_addr)+str(now//3600))
        with g.con:
            g.con.execute("BEGIN IMMEDIATE")
            g.con.execute("DELETE FROM limits WHERE ts<?",(now-60,))
            if g.con.execute("SELECT count(*) FROM limits WHERE client=?",(client,)).fetchone()[0]>=12:
                abort(429)
            g.con.execute("INSERT INTO limits VALUES (?,?)",(client,now))

    @app.get("/")
    def cover():
        return send_from_directory(site,"index.html")

    @app.get("/<name>")
    def files(name):
        if name=="review":
            return send_from_directory(HERE,"review.html")
        if name not in {"index.html","style.css","app.js"}:
            abort(404)
        return send_from_directory(site,name)

    @app.get("/media/<name>")
    def photo(name):
        if not name.endswith(".webp"):
            abort(404)
        return send_from_directory(site/"media",name)

    @app.get("/api/notes")
    def feed():
        return {"notes":[dict(r) for r in g.con.execute(
            "SELECT id,text,author FROM notes WHERE state='public' ORDER BY created DESC,id DESC")]}

    @app.post("/api/notes")
    def submit():
        info = payload()
        op = field(info,"op",16)
        if op=="submit":
            throttle()
            if info.get("consent") is not True:
                abort(400)
            body,author = field(info,"text",600),field(info,"author",32,True)
            note,receipt = secrets.token_hex(16),secrets.token_urlsafe(32)
            with g.con:
                g.con.execute("INSERT INTO notes(id,text,author,receipt,state,created) VALUES(?,?,?,?,'pending',?)",
                              (note,body,author,digest(receipt),int(time.time())))
            return {"id":note,"receipt":receipt,"state":"pending"},201
        note = field(info,"id",64)
        if op=="report":
            throttle()
            with g.con:
                g.con.execute("UPDATE notes SET flags=flags+1 WHERE id=? AND state='public'",(note,))
        elif op=="withdraw":
            with g.con:
                done = g.con.execute("DELETE FROM notes WHERE id=? AND receipt=?",
                                     (note,digest(field(info,"receipt",128))))
                if not done.rowcount:
                    abort(404)
        else:
            abort(400)
        return {"ok":True}

    @app.post("/api/review")
    def review():
        name,role = identify()
        info = payload()
        op = field(info,"op",16)
        if op=="list":
            return {"role":role,"notes":[dict(r) for r in g.con.execute(
                "SELECT id,text,author,flags,state,assigned FROM notes ORDER BY flags DESC,created DESC")]}
        note = field(info,"id",64)
        with g.con:
            if op=="delete" and role=="admin":
                result = g.con.execute("DELETE FROM notes WHERE id=?",(note,))
            elif op in ("public","hidden"):
                result = g.con.execute("UPDATE notes SET state=?,assigned=?,flags=0 WHERE id=?",(op,name,note))
            else:
                abort(403)
            if not result.rowcount:
                abort(404)
        return {"ok":True}
    return app


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site",type=Path)
    parser.add_argument("--db",type=Path,required=True)
    parser.add_argument("--port",default=8080,type=int)
    parser.add_argument("--origin")
    args = parser.parse_args()
    app = create_app(args.site,args.db,args.origin or f"http://127.0.0.1:{args.port}",
                     json.loads(os.environ.get("LY_REVIEWERS","{}")))
    serve(app,host="127.0.0.1",port=args.port)
