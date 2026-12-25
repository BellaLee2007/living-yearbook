"""Build the four bilingual fictional examples into an offline bookshelf."""
import argparse
import html
from pathlib import Path
import tempfile
import zipfile

from yearbook import ASSETS, EXAMPLES, build, initialize, require
from release import public_data

PAGE = """<!doctype html>
<html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Living Yearbook · Four editions</title>
<style>
*{box-sizing:border-box}body{background:#ffed9f;color:#201c40;margin:0 auto;max-width:1320px;padding:5vw}
h1{font:normal clamp(48px,9vw,120px)/1 Georgia,serif;letter-spacing:-.06em;margin:0}
nav{display:grid;grid-template-columns:1fr 1fr;gap:3vw;margin:4vw 0}
a{display:block;color:inherit;text-decoration:none;min-width:0}
a:hover img{transform:translateY(-5px)}a:focus-visible{outline:4px solid #0946c3;outline-offset:6px}
img{width:100%;height:auto;aspect-ratio:1.75;object-fit:cover;display:block}
strong{display:block;font:normal clamp(26px,3vw,48px) Georgia,serif;margin-top:12px}
span,p,footer{font:16px/1.55 system-ui,sans-serif}p{max-width:70ch}
@media(max-width:640px){nav{grid-template-columns:1fr;gap:32px}body{padding:8vw}}
@media(prefers-reduced-motion:no-preference){img{transition:transform .22s}}
</style><main><h1><i>Living</i> Yearbook</h1>
<p>Choose a book. Mark a story, then open My journey.<br>
<span lang="zh">挑一本打开，标记一篇故事，再去看「我的旅程」。</span></p>
<nav>CARDS</nav></main>
<footer>Li Mohan · Fictional examples / <span lang="zh">虚构案例</span><br>
For illustrated posters, serve the extracted folder over local HTTP.<br>
<span lang="zh">直接打开时海报为文字版，用本地 HTTP 服务打开可生成带图海报。</span></footer></html>"""


def gallery(folder):
    require(not folder.exists(), "Choose a fresh output folder")
    cards = []
    with tempfile.TemporaryDirectory() as tmp:
        for name in EXAMPLES:
            book = Path(tmp) / name
            initialize(book, example=name)
            out = folder / name
            build(book, out, ASSETS / "site", False)
            info = public_data(out)
            title = info["title"]
            image = info["events"][0]["image"]
            require((out / image).is_file(), "Expected an illustrated opening")
            cards.append(f'<a href="{name}/index.html"><img src="{name}/{image}" alt="">'
                         f'<strong>{html.escape(title["en"])}</strong>'
                         f'<span lang="zh">{html.escape(title["zh"])}</span></a>')
    (folder / "index.html").write_text(PAGE.replace("CARDS", "".join(cards)), encoding="utf8")


def package(out):
    require(out.suffix == ".zip" and not out.exists(), "Choose a new ZIP file")
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp) / "books"
        gallery(folder)
        with zipfile.ZipFile(out, "x", compression=zipfile.ZIP_DEFLATED) as archive:
            for path in sorted(folder.rglob("*")):
                if path.is_file():
                    archive.write(path, path.relative_to(folder).as_posix())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="new folder or .zip")
    dest = parser.parse_args().out
    (package if dest.suffix == ".zip" else gallery)(dest)
