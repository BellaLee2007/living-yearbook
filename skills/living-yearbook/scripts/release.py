"""Release manager for Living Yearbook. Upload requires a separate --publish flag."""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from yearbook import ASSETS, build, load, require, save, validate

PUBLIC = re.compile(r"(?:index\.html|app\.js|style\.css|media/[0-9a-f]{24}\.webp)")
TARGET = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,99}")


def digest(path):
    with path.open("rb") as stream:
        h = hashlib.sha256()
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
        return h.hexdigest()


def contents(site):
    require(site.is_dir() and not site.is_symlink(),"Missing site or linked directory")
    files = {}
    for path in sorted(site.rglob("*")):
        name = path.relative_to(site).as_posix()
        require(not path.is_symlink() and site.resolve() in path.resolve().parents,"Unexpected link")
        if path.is_dir():
            require(name == "media","Unrecognized directory")
            continue
        require(PUBLIC.fullmatch(name) and path.is_file(),f"Unexpected release file {name}")
        files[name] = digest(path)
    require({"index.html","app.js","style.css"} <= files.keys(),"Incomplete site")
    return files


def public_data(site):
    html = (site/"index.html").read_text(encoding="utf8")
    marker = 'id="data">'
    require(marker in html, "Expected a Living Yearbook build")
    return json.loads(html.split(marker,1)[1].split("</script>",1)[0])


def snapshot(project, out, kit=ASSETS/"site"):
    require(not out.exists() and project.resolve() not in out.resolve().parents,
            "Use a new release folder outside your source")
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        folder = Path(tmp)/"release"
        site = folder/"site"
        build(project,site,kit,False)
        data = public_data(site)
        manifest = dict(version=1, book=data["id"], year=data["year"],
                        events=[e["id"] for e in data["events"]], files=contents(site))
        save(folder/"manifest.json",manifest)
        folder.rename(out)
    print("Snapshot",out, len(manifest["files"]), "files")


def verify(folder):
    manifest = load(folder/"manifest.json")
    files = contents(folder/"site")
    require(manifest.get("version")==1 and files==manifest.get("files"),
            "Release has changed. Do not ship it.")
    data = public_data(folder/"site")
    require((manifest["book"],manifest["year"],manifest["events"]) ==
            (data["id"],data["year"],[e["id"] for e in data["events"]]),"Metadata mismatch")
    print("Verified",manifest["book"],manifest["year"],len(files),"files")
    return data


def compare(old, new):
    a,b = verify(old),verify(new)
    before,after = [{e["id"]:e for e in d["events"]} for d in (a,b)]
    report = dict(storageKeyChanged=(a["id"],a["year"])!=(b["id"],b["year"]),
                  added=sorted(after.keys()-before.keys()), removed=sorted(before.keys()-after.keys()),
                  edited=sorted(k for k in before.keys() & after.keys() if before[k]!=after[k]),
                  numbersChanged=a["numbers"]!=b["numbers"],
                  filesChanged=contents(old/"site")!=contents(new/"site"))
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return report


def restore(folder, out):
    verify(folder)
    require(not out.exists() and folder.resolve() not in out.resolve().parents,
            "Restore to a fresh destination outside the snapshot")
    shutil.copytree(folder/"site",out)
    require(contents(out)==load(folder/"manifest.json")["files"],"Restored site differs")
    print("Recovered public build",out)


def rollover(project, out, year):
    raw = load(project/"book.json")
    validate(project,raw)
    require(raw["year"] < year <= 9999,"Choose a later four-digit year")
    require(not out.exists() and project.resolve() not in out.resolve().parents,
            "Choose a new project outside the previous one")
    (out/"media").mkdir(parents=True)
    empty = {"en":"","zh":""}
    # Reconfirm everything that could identify people or describe last year's events.
    modules = [m for m in raw.get("modules",["letter","numbers","journey"]) if m!="wall"]
    data = dict(id=raw["id"], year=year, title=empty, letter=empty, theme=raw.get("theme","editorial"),
                modules=modules, events=[], numbers=[])
    save(out/"book.json",data)
    print("Empty edition ready",out,"— fill title, letter and approved events before building")


def deploy(folder, provider, target, branch=None, publish=False):
    data = verify(folder)
    require("wall" not in data.get("modules",[]),"Use the integrated server for shared notes")
    require(TARGET.fullmatch(target),"Use the existing project name or site ID")
    if provider=="cloudflare":
        require(branch and TARGET.fullmatch(branch),"Supply the exact branch with --branch")
        cmd=["wrangler","pages","deploy","site","--project-name",target,"--branch",branch]
    else:
        require(provider=="netlify" and not branch,"Netlify deploys to the chosen production site")
        cmd=["netlify","deploy","--dir","site","--site",target,"--prod"]
    print("Public deployment" if publish else "Dry run. No upload.",*cmd)
    if not publish:
        return cmd
    executable = shutil.which(cmd[0])
    require(executable, f"Install and sign into the official {cmd[0]} CLI first")
    with tempfile.TemporaryDirectory() as tmp:
        restore(folder,Path(tmp)/"site")
        subprocess.run([executable,*cmd[1:]],cwd=tmp,check=True)
    print("Check the provider deployment and public URL before reporting success.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="op",required=True)
    for op in ["snapshot","verify","compare","restore","rollover","deploy"]:
        cmd = subs.add_parser(op)
        cmd.add_argument("source",type=Path)
        if op in ("snapshot","restore","rollover"):
            cmd.add_argument("--out",type=Path,required=True)
        if op=="snapshot":
            cmd.add_argument("--kit",type=Path,default=ASSETS/"site")
        if op=="compare":
            cmd.add_argument("next",type=Path)
        if op=="rollover":
            cmd.add_argument("--year",type=int,required=True)
        if op=="deploy":
            cmd.add_argument("provider",choices=["cloudflare","netlify"])
            cmd.add_argument("project")
            cmd.add_argument("--branch")
            cmd.add_argument("--publish",action="store_true",help="upload this snapshot to the stated target")
    args=parser.parse_args()
    if args.op=="snapshot":
        snapshot(args.source,args.out,args.kit)
    elif args.op=="restore":
        restore(args.source,args.out)
    elif args.op=="compare":
        compare(args.source,args.next)
    elif args.op=="rollover":
        rollover(args.source,args.out,args.year)
    elif args.op=="verify":
        verify(args.source)
    else:
        deploy(args.source,args.provider,args.project,args.branch,args.publish)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        raise SystemExit(f"Release: {exc}")
