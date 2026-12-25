"""Living Yearbook • local-only project builder. Python 3.10+."""
import argparse
import hashlib
import json
import re
import shutil
import sys
import tempfile
import zipfile
from datetime import date
from pathlib import Path

from PIL import Image, ImageOps
from personality import configure, illustration_kit

ASSETS = Path(__file__).resolve().parents[1] / "assets"
SLUG = re.compile(r"[a-z0-9][a-z0-9-]{0,63}")
MEDIA = re.compile(r"[A-Za-z0-9_-]+\.(?:jpg|jpeg|webp|png)", re.I)
LANGS = ("en", "zh")
THEMES = ("editorial", "scrapbook", "cinematic", "wrapped", "storybook", "museum", "minimal", "experimental", "cyanotype", "sleeve", "sprint")
MODULES = ("letter", "numbers", "album", "archive", "journey", "wall")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def load(path):
    def unique(pairs):
        obj = dict(pairs)
        require(len(pairs) == len(obj), f"duplicate key in {path}")
        return obj
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)


def save(path, data):
    content = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf8", dir=path.parent,
                                     delete=False) as tmp:
        tmp.write(content)
    Path(tmp.name).replace(path)


EXAMPLES = ("lantern", "herbarium", "radio", "relay")


def initialize(root, sample=False, example=None):
    require(not root.exists(), "Choose a new project folder")
    if sample or example:
        require(not (sample and example) and (sample or example in EXAMPLES), "Choose one example")
        source = ASSETS / "sample" if sample or example == "lantern" else ASSETS / "examples" / example
        shutil.copytree(source, root)
    else:
        (root / "media").mkdir(parents=True)
        empty = {lang: "" for lang in LANGS}
        save(root / "book.json", dict(id="", year=date.today().year, title=empty,
                                      letter=empty, events=[], numbers=[]))


def bilingual(value, field):
    require(isinstance(value, dict) and set(value) == set(LANGS)
            and all(isinstance(x, str) and x.strip() for x in value.values()),
            f"{field} needs non-empty en and zh text")
    return value


def records(rows, label):
    require(isinstance(rows, list), f"{label} must be an array")
    result = {}
    for row in rows:
        require(isinstance(row, dict), f"invalid {label} entry")
        key = row.get("id")
        require(isinstance(key, str) and SLUG.fullmatch(key), f"invalid {label} id")
        require(key not in result, f"duplicate {label} id {key}")
        result[key] = row
    return result


def get_media(root, filename):
    require(isinstance(filename, str) and MEDIA.fullmatch(filename),
            "image must be a simple local JPEG, WebP or PNG filename")
    path = root / "media" / filename
    require(path.resolve().parent == root.resolve() / "media" and path.is_file()
            and not path.is_symlink(), f"missing or external image {filename}")
    return path


def inspect_images(root, events, dest=None):
    seen = []
    for event in events:
        if "image" not in event:
            continue
        path = get_media(root, event["image"])
        digest = hashlib.sha256(path.read_bytes()).digest()
        with Image.open(path, formats=["JPEG", "PNG", "WEBP"]) as original:
            require(original.width * original.height <= 50000000, f"{path.name} too large")
            im = ImageOps.exif_transpose(original).convert("RGB")
        if im.width < 640:
            print(f"Review resolution: {path.name} {im.width}x{im.height}")
        grey = im.convert("L").resize((9, 8))
        bits = sum((grey.getpixel((x, y)) > grey.getpixel((x+1, y))) << (y*8+x)
                   for y in range(8) for x in range(8))
        for sha, other, key in seen:
            if sha == digest or (other ^ bits).bit_count() <= 4:
                kind = "exact" if sha == digest else "similar"
                print(f"Review {kind} image: {key} / {event['id']}")
        seen.append((digest, bits, event["id"]))
        if dest:
            im.thumbnail((1800, 1800), Image.Resampling.LANCZOS)
            buf = tempfile.SpooledTemporaryFile(max_size=4000000)
            with buf:
                im.save(buf, format="WEBP", quality=87, exif=b"", icc_profile=b"")
                buf.seek(0)
                payload = buf.read()
            name = hashlib.sha256(payload).hexdigest()[:24] + ".webp"
            (dest / "media" / name).write_bytes(payload)
            event["image"] = "media/" + name
            event.update(width=im.width, height=im.height)


def validate(root, raw, dest=None):
    require(isinstance(raw, dict), "book must be an object")
    require(isinstance(raw.get("id"), str) and SLUG.fullmatch(raw["id"]), "invalid book id")
    year = raw.get("year")
    require(type(year) is int and 1000 <= year <= 9999, "invalid year")
    book = {"id": raw["id"], "year": year}
    for key in ("title", "letter"):
        book[key] = bilingual(raw.get(key), key)
    theme = raw.get("theme", "editorial")
    require(theme in THEMES, "Unknown visual theme")
    modules = raw.get("modules", ["letter","numbers","journey"])
    require(isinstance(modules,list) and all(m in MODULES for m in modules)
            and len(set(modules)) == len(modules), "Unknown or duplicate module")
    book.update(theme=theme, modules=modules)
    public = []
    events = records(raw.get("events"), "events")
    for key, event in events.items():
        require(type(event.get("approved")) is bool, f"{key} needs explicit approval status")
        if not event["approved"]:
            continue
        when = event.get("date", "")
        require(isinstance(when, str) and re.fullmatch(r"\d{4}-\d\d-\d\d", when)
                and date.fromisoformat(when).year == year, f"{key} date outside year")
        require(isinstance(event.get("source"), str) and event["source"].strip(),
                f"{key} missing private source reference")
        row = {"id": key, "date": when}
        for field in ("title", "body"):
            row[field] = bilingual(event.get(field), key+"."+field)
        if "image" in event:
            row["image"] = event["image"]
            row["alt"] = bilingual(event.get("alt"), key+".alt")
        public.append(row)
    require(public, "need at least one approved event")
    book["events"] = sorted(public, key=lambda row: row["date"])
    numbers = []
    for key, item in records(raw.get("numbers", []), "numbers").items():
        require(type(item.get("approved")) is bool, f"{key} needs explicit approval status")
        if not item["approved"]:
            continue
        require(isinstance(item.get("source"), str) and item["source"].strip(),
                f"{key} missing evidence")
        value = item.get("value")
        require(type(value) is int and 0 <= value < 2**53, f"{key} invalid value")
        if "eventIds" in item:
            ids = item["eventIds"]
            require(isinstance(ids,list) and all(isinstance(i,str) for i in ids)
                    and len(set(ids)) == len(ids) == value
                    and set(ids) <= {e["id"] for e in public},
                    f"{key} event count or references need review")
        numbers.append({"value": value, "caption": bilingual(item.get("caption"), key)})
    book["numbers"] = numbers
    if "numbers" not in modules:
        book["numbers"] = []
    if "letter" not in modules:
        book.pop("letter")
    art = configure(raw, book, bilingual, records, require)
    guide = raw.get("guide")
    if isinstance(guide,dict) and guide.get("approved") is True:
        book["guide"] = dict(id="guide", image=guide.get("image"),
                             alt=bilingual(guide.get("alt"),"guide"))
        art.append(book["guide"])
    inspect_images(root, public+art, dest)
    print(f"{len(public)} published entries / {len(events)-len(public)} drafts / "
          f"{len(numbers)} reviewed numbers")
    return book


def update(root, patch, apply):
    raw = load(root / "book.json")
    require(isinstance(patch, dict) and patch and set(patch) <= {"numbers", "events"},
            "patch accepts events and numbers only")
    for group, rows in patch.items():
        index = records(raw.get(group, []), group)
        for key, row in records(rows, group).items():
            old = index.get(key)
            if old == row:
                continue
            print(group, key, "replace" if old else "add", "public" if row.get("approved") else "draft")
            index[key] = row
        raw[group] = list(index.values())
    validate(root, raw)
    if apply:
        save(root / "book.json", raw)
    else:
        print("Dry run. No source files changed.")


def build(root, out, kit, archive, theme=None):
    require(not out.exists() and not out.is_symlink(), "Choose a fresh output path")
    require(root.resolve() not in out.resolve().parents, "Keep releases outside the source folder")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        stage = Path(tmp) / "site"
        (stage / "media").mkdir(parents=True)
        raw = load(root / "book.json")
        if theme:
            raw["theme"] = theme
        book = validate(root, raw, stage)
        html = (kit / "index.html").read_text(encoding="utf8")
        require(html.count("/*BOOK*/") == 1, "kit needs one /*BOOK*/ marker")
        encoded = json.dumps(book, ensure_ascii=True).replace("<", "\\u003c")
        (stage / "index.html").write_text(html.replace("/*BOOK*/", encoded), encoding="utf8")
        for name in ["app.js", "style.css"]:
            shutil.copyfile(kit / name, stage / name)
        if (kit/"persona.js").is_file():
            script = stage/"app.js"
            script.write_text((kit/"persona.js").read_text(encoding="utf8")+"\n"+
                              script.read_text(encoding="utf8"),encoding="utf8")
        if "wall" in book["modules"]:
            with (stage/"app.js").open("a",encoding="utf8") as stream:
                stream.write("\n"+(kit/"wall.js").read_text(encoding="utf8"))
        if archive:
            with zipfile.ZipFile(out, "x", compression=zipfile.ZIP_DEFLATED) as z:
                for path in sorted(stage.rglob("*")):
                    if path.is_file():
                        z.write(path, path.relative_to(stage).as_posix())
        else:
            stage.rename(out)
    print("Local release:", out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="action", required=True)
    for action in ["init", "check", "build", "update", "package", "art-kit"]:
        cmd = subs.add_parser(action)
        cmd.add_argument("project", type=Path)
        if action == "art-kit":
            cmd.add_argument("--out",type=Path,required=True)
        if action == "init":
            fixture = cmd.add_mutually_exclusive_group()
            fixture.add_argument("--sample", action="store_true", help="copy the fictional Lantern Club")
            fixture.add_argument("--example", choices=EXAMPLES, help="copy a complete fictional edition")
        if action in ("build", "package"):
            cmd.add_argument("--out", type=Path, required=True, help="new folder or package ZIP path")
            cmd.add_argument("--kit", type=Path, default=ASSETS / "site")
            cmd.add_argument("--theme", choices=THEMES, help="preview a style without editing the project")
        if action == "update":
            cmd.add_argument("patch", type=Path)
            cmd.add_argument("--apply", action="store_true", help="save validated full-row replacements")
    args = parser.parse_args()
    root = args.project
    if args.action == "art-kit":
        illustration_kit(load(root/"book.json"), args.out, require)
    elif args.action == "init":
        initialize(root, args.sample, args.example)
    elif args.action == "check":
        validate(root, load(root / "book.json"))
    elif args.action == "update":
        update(root, load(args.patch), args.apply)
    else:
        build(root, args.out, args.kit, args.action == "package", args.theme)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, Image.DecompressionBombError) as error:
        sys.exit(f"Yearbook: {error}")
