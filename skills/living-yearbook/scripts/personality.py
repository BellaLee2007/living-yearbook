"""Validate public personality fields, leaving all unapproved artwork private."""
import json


def configure(raw, book, bilingual, records, require):
    art = []
    if "journey" not in book["modules"]:
        return art
    approved = {e["id"]:e for e in book["events"]}
    for entry in raw["events"]:
        if entry["id"] in approved and entry.get("common") is True:
            approved[entry["id"]]["common"] = True
    spec = raw.get("personality")
    if spec is None:
        return art
    require(isinstance(spec,dict), "Invalid personality configuration")
    types = records(spec.get("types"),"types")
    require(2 <= len(types) <= 48, "Choose 2–48 personality types")
    weights = {"there":5, "saved":4, "liked":1, "favorite":12}
    custom = spec.get("weights",{})
    require(isinstance(custom,dict) and set(custom) <= set(weights), "Unknown scoring weights")
    weights.update(custom)
    require(all(type(n) in (int,float) and 0 <= n <= 1000 for n in weights.values())
            and weights["favorite"] > 0, "Invalid weights")
    common = spec.get("commonWeight", 0.2)
    require(type(common) in (int,float) and 0 <= common <= 1, "Invalid commonWeight")
    public = []
    for key, row in types.items():
        kind = {"id":key,"name":bilingual(row.get("name"),key),
                "description":bilingual(row.get("description"),key)}
        if row.get("artApproved") is True and row.get("image"):
            kind["image"] = row["image"]
            art.append(kind)
        public.append(kind)
    used = set()
    for original in raw["events"]:
        key = original["id"]
        if key not in approved:
            continue
        traits = original.get("traits",[])
        require(isinstance(traits,list) and all(isinstance(i,str) and i in types for i in traits)
                and len(traits)==len(set(traits)), f"Unknown or repeated trait for {key}")
        if traits:
            approved[key]["traits"] = traits
            used.update(traits)
    if used != set(types):
        print("Review unused types:", sorted(set(types)-used))
    book["personality"] = dict(types=public, weights=weights, commonWeight=common)
    return art


def illustration_kit(raw, out, require):
    require(not out.exists(), "Choose a fresh illustration folder")
    out.mkdir(parents=True)
    names = ["idle","walking","running","sleeping","reading","waving","celebrating",
             "taking-photos","delivering-letters","turning-pages"]
    rows = [("guide-"+x, x.replace("-"," ")) for x in names]
    for t in raw.get("personality",{}).get("types",[]):
        rows.append(("type-"+t["id"],t["name"]["en"]+". "+t["description"]["en"]))
    listing = []
    for key, action in rows:
        require(key.replace("-","").isalnum() and len(key)<=70, "Invalid art id")
        prompt = ("Use the rights-cleared character reference supplied by the editor. "
                  "Preserve silhouette, proportions, palette and identifying details. "
                  "Full figure, centered, soft daylight from upper left, ivory paper background, "
                  "square composition with 12% margin. No lettering or logos. Scene — "+action)
        listing.append(dict(file=key+".png", prompt=prompt))
    data = json.dumps(listing,ensure_ascii=False,indent=2)
    (out/"manifest.json").write_text(data,encoding="utf8")
    page = """<!doctype html><meta charset=utf-8><title>Illustration desk</title>
<style>body{background:#fcf4df;color:#282139;font:17px/1.55 Georgia;margin:5vw}
main{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:24px}
img{width:100%;aspect-ratio:1;object-fit:contain;background:#eee0cb;display:block}</style>
<h1>Illustration desk</h1><p>Place the named PNGs beside this page, then refresh.</p>
<main></main><script>for(const row of DATA){const div=document.createElement('div')
const img=new Image(); img.alt=row.file;img.src=row.file
div.append(img,row.file,document.createElement('hr'),row.prompt)
document.querySelector('main').append(div)}</script>"""
    (out/"preview.html").write_text(page.replace("DATA",data.replace("<",r"\u003c")),encoding="utf8")
