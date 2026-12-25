"""Prepare isolated editorial workbooks and flag cross-team conflicts before merge."""
import argparse
from pathlib import Path

from openpyxl import Workbook
from editor import FIELDS, sheet
from yearbook import require, load, save, records, SLUG


def split(project, out):
    raw = load(project/"book.json")
    require(not out.exists(), "Use a fresh work folder")
    groups = {}
    for e in raw["events"]:
        team = e.get("team","editors")
        require(isinstance(team,str) and len(team.strip())>0, "Missing team")
        row = {f:e.get(f,"") for f in FIELDS}
        row.update(team=team,approved="no")
        for field in ["title","body","alt"]:
            for lang in ("en","zh"):
                row[field+"_"+lang] = e.get(field,{}).get(lang,"")
        groups.setdefault(team,[]).append(row)
    out.mkdir(parents=True)
    manifest = {}
    for i,(team,rows) in enumerate(groups.items(),1):
        name = f"team-{i:02}.xlsx"
        wb = Workbook()
        wb.remove(wb.active)
        sheet(wb,"Review",["approved","issues"]+FIELDS,rows)
        wb.save(out/name)
        manifest[name] = {"team":team,"ids":[r["id"] for r in rows]}
    save(out/"assignments.json",manifest)


def merge(project, changes, out):
    source = records(load(project/"book.json")["events"],"events")
    require(not out.exists(), "Choose a new file")
    merged = {}
    for path in changes:
        for key,row in records(load(path)["events"],"events").items():
            require(key not in source or source[key].get("team","editors")==row.get("team","editors"),
                    f"Review reassignment for {key}")
            require(key not in merged or merged[key]==row, f"Conflicting changes to {key}")
            merged[key] = row
    save(out,{"events":list(merged.values())})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("op",choices=["split","merge"])
    parser.add_argument("book",type=Path)
    parser.add_argument("changes",type=Path,nargs="*")
    parser.add_argument("--out",type=Path,required=True)
    args = parser.parse_args()
    if args.op == "split":
        split(args.book,args.out)
    else:
        require(args.changes, "Pass one or more approved patches")
        merge(args.book,args.changes,args.out)
