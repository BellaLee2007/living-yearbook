"""Local spreadsheet intake. Never publish the review workbook."""
import argparse
import csv
import hashlib
import re
import unicodedata
from collections import defaultdict
from datetime import date
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

from yearbook import load, save, records, require, SLUG

FIELDS = "id date title_zh title_en body_zh body_en source image alt_zh alt_en team kind published venue group".split()
ALIASES = dict(zip("活动编号 活动日期 中文标题 英文标题 中文正文 英文正文 来源 图片 中文图注 英文图注 部门 类型 发布日期 地点 班级".split(), FIELDS))
PRIORITY = {"preview": 0, "预告": 0, "recap": 2, "回顾": 2}


def string(value):
    if isinstance(value, date):
        return value.isoformat()[:10]
    return "" if value is None else str(value).strip()


def table(path):
    if path.suffix.lower() == ".xlsx":
        wb = load_workbook(path, read_only=True, keep_links=False)
        try:
            data = []
            for row in wb.worksheets[0].iter_rows():
                require(all(cell.data_type != "f" for cell in row), "Use values, not formulas")
                data.append([string(cell.value) for cell in row])
        finally:
            wb.close()
    elif path.suffix.lower() == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as stream:
            data = list(csv.reader(stream))
    else:
        raise ValueError("Expected XLSX or UTF-8 CSV")
    require(data, "Empty input")
    keys = [ALIASES.get(k.strip(), k.strip()) for k in data[0]]
    require(len(keys) == len(set(keys)) and set(keys) <= set(FIELDS+["approved","issues"]),
            "Check column names or duplicates")
    for line, values in enumerate(data[1:], 2):
        if any(values):
            require(len(values) == len(keys), f"Uneven columns at row {line}")
            yield {k: string(v) for k, v in zip(keys, values)}


def clean(title):
    text = unicodedata.normalize("NFKC", title).casefold()
    text = re.sub(r"^(活动)?(回顾|预告|recap|preview)\s*[:|·-]\s*", "", text)
    return re.sub(r"\W+", "", text)


def group_rows(rows, year):
    groups = defaultdict(list)
    for row in rows:
        title = clean(row.get("title_zh") or row.get("title_en") or "")
        source = row.get("source", "")
        require(title and source, "Each row needs a title and a source reference")
        parts = [row.get(f, "") for f in ("date", "group", "venue")]
        match = all(parts)
        fingerprint = [*parts, title] + ([] if match else [source, row.get("published","")])
        key = row.get("id") or "event-" + hashlib.sha256(
            "\n".join(fingerprint).encode()).hexdigest()[:16]
        require(SLUG.fullmatch(key), f"Invalid id {key}")
        groups[key].append(row)
    for key, rows in groups.items():
        items = sorted(rows, key=lambda r: PRIORITY.get(r.get("kind"),1))
        chosen = dict(items[-1], id=key)
        chosen["source"] = " | ".join(dict.fromkeys(r["source"] for r in items))
        issues = []
        if len(rows) > 1:
            issues.append(f"{len(rows)} records · verify merge")
            for field in ("date","group","venue","team"):
                if len({r.get(field) for r in rows if r.get(field)}) > 1:
                    issues.append("conflicting "+field)
        try:
            if date.fromisoformat(chosen.get("date","")).year != year:
                issues.append("outside year")
        except ValueError:
            issues.append("check event date")
        for field in FIELDS[2:6] + (["alt_en","alt_zh"] if chosen.get("image") else []):
            if not chosen.get(field):
                issues.append("missing "+field)
        yield dict(chosen, approved="no", issues=", ".join(issues))


def sheet(wb, title, fields, rows):
    ws = wb.create_sheet(title)
    ws.freeze_panes = "C2"
    ws.sheet_view.showGridLines = False
    for i, values in enumerate([fields]+[[r.get(k,"") for k in fields] for r in rows], 1):
        ws.row_dimensions[i].height = 28 if i == 1 else 58
        for j, val in enumerate(values, 1):
            require(len(str(val)) <= 32767, "Cell exceeds Excel text limit")
            cell = ws.cell(i,j,val)
            if isinstance(val,str):
                cell.data_type = "s"
            cell.alignment = Alignment(wrap_text=True, vertical="center")
            cell.font = Font(name="Calibri", size=11, color="FFFFFF" if i==1 else "272139", bold=i==1)
            color = "34284E" if i==1 else ("FFE6BC" if fields[j-1] in ("issues","approved") else
                                           ("F2F1F8" if i%2 else "FFFFFF"))
            cell.fill = PatternFill("solid", fgColor=color)
            if i == 1:
                ws.column_dimensions[cell.column_letter].width = 46 if val.startswith(
                    ("body","issues","source")) else 25
    ws.auto_filter.ref = ws.dimensions
    if "approved" in fields:
        dv = DataValidation(type="list", formula1='"no,yes"', showErrorMessage=True)
        ws.add_data_validation(dv)
        col = ws.cell(1,fields.index("approved")+1).column_letter
        dv.add(f"{col}2:{col}1048576")


def review(project, inputs, out):
    raw = load(project/"book.json")
    rows = [row for path in inputs for row in table(path)]
    grouped = list(group_rows(rows,raw["year"]))
    wb = Workbook()
    wb.remove(wb.active)
    sheet(wb,"Review",["approved","issues"]+FIELDS,grouped)
    sheet(wb,"Sources",FIELDS,rows)
    require(out.suffix == ".xlsx", "Review output must be .xlsx")
    wb.save(out)
    print(f"{len(rows)} sources → {len(grouped)} candidates, all unapproved")


def patch(project, source, out):
    require(out.suffix == ".json", "Expected patch.json")
    raw = load(project/"book.json")
    existing = records(raw["events"],"events")
    changes = []
    for row in table(source):
        if row.get("approved","").casefold() not in ("yes","是"):
            continue
        key = row["id"]
        record = {**existing.get(key,{}), "id":key, "date":row["date"],
                  "approved":True, "source":row["source"]}
        for field in ("title","body","alt"):
            if field != "alt" or row.get("image"):
                record[field] = {lang: row.get(field+"_"+lang,"") for lang in ("zh","en")}
        if row.get("image"):
            record["image"] = row["image"]
        if row.get("team"):
            record["team"] = row["team"]
        changes.append(record)
    records(changes,"events")
    require(changes, "No approved rows. Mark reviewed entries yes in column A")
    save(out,{"events":changes})
    print(f"{len(changes)} proposals. Run yearbook.py update for validation.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="op",required=True)
    for op in ["review","patch"]:
        p = sub.add_parser(op)
        p.add_argument("project",type=Path)
        p.add_argument("inputs",type=Path,nargs="+")
        p.add_argument("--out",type=Path,required=True)
    args = parser.parse_args()
    require(not args.out.exists() and not args.out.is_symlink(),"Choose a new output path")
    if args.op == "review":
        review(args.project,args.inputs,args.out)
    else:
        require(len(args.inputs)==1, "Pass one reviewed file")
        patch(args.project,args.inputs[0],args.out)


if __name__ == "__main__":
    try:
        main()
    except (ValueError,KeyError,OSError) as error:
        raise SystemExit(f"Editor: {error}")
