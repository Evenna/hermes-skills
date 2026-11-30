#!/usr/bin/env python3
"""Tile a finished corpus into numbered montage sheets for a one-call-per-sheet vision audit.

Per-candidate QC can only say "this image is unusable". This script is for the OTHER question:
"was the whole source tier wrong?" Tile 20 rows per sheet, send each sheet to the model with the
item names in the same order, parse `ID|good` / `ID|bad|reason`.

Usage:
  python3 montage_sheets.py --img-dir img --out-dir . --per 20 \
      --order ie.json ht.json sc.json ch.json
  # --order: JSON files, each a list of {"id": ...}; sheets are built in exactly this order.
  # Omit --order to fall back to sorted *.jpg in --img-dir.

Output: <out-dir>/_sheet0.jpg, _sheet1.jpg, ... plus <out-dir>/sheet_manifest.json
        ({"_sheet0.jpg": ["IE-101", ...], ...}) so the QC prompt can echo the same order.

Pitfall this exists to encode: build the id list ONCE, save it to the manifest, and drive the
vision prompt from the manifest. Recomputing the order with a different sort two steps later
silently mislabels every verdict.
"""
import argparse, glob, json, os, sys
from PIL import Image, ImageDraw

def load_order(args):
    ids, names = [], {}
    if args.order:
        for p in args.order:
            for row in json.load(open(p, encoding="utf-8")):
                ids.append(row["id"])
                names[row["id"]] = (row.get("name") or "", row.get("imgq") or "")
    else:
        ids = [os.path.splitext(os.path.basename(p))[0] for p in sorted(glob.glob(os.path.join(args.img_dir, "*.jpg")))]
    return ids, names

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--img-dir", default="img")
    ap.add_argument("--out-dir", default=".")
    ap.add_argument("--per", type=int, default=20)
    ap.add_argument("--order", nargs="*", default=None)
    ap.add_argument("--cols", type=int, default=5)
    ap.add_argument("--w", type=int, default=380)
    ap.add_argument("--h", type=int, default=270)
    ap.add_argument("--quality", type=int, default=82)
    a = ap.parse_args()

    ids, names = load_order(a)
    rows = max(1, a.per // a.cols)
    os.makedirs(a.out_dir, exist_ok=True)
    manifest, empty = {}, []

    for s in range(0, len(ids), a.per):
        sel = ids[s:s + a.per]
        sheet = Image.new("RGB", (a.cols * a.w, rows * a.h), (15, 15, 15))
        d = ImageDraw.Draw(sheet)
        for n, iid in enumerate(sel):
            x, y = (n % a.cols) * a.w, (n // a.cols) * a.h
            try:
                im = Image.open(os.path.join(a.img_dir, iid + ".jpg")).convert("RGB")
            except Exception:
                d.text((x + 6, y + 5), iid + " MISSING", fill=(255, 60, 60)); empty.append(iid); continue
            im.thumbnail((a.w - 10, a.h - 26))
            sheet.paste(im, (x + 5, y + 22))
            d.text((x + 6, y + 5), iid, fill=(255, 220, 80))   # ID badge: required, the judge cites it
        fn = f"_sheet{s // a.per}.jpg"
        sheet.save(os.path.join(a.out_dir, fn), quality=a.quality)
        manifest[fn] = sel

    json.dump(manifest, open(os.path.join(a.out_dir, "sheet_manifest.json"), "w"), ensure_ascii=False, indent=1)
    item_lines = {}
    for fn, sel in manifest.items():
        item_lines[fn] = "\n".join(f"{i}. {names.get(x, ('', ''))[0]}（{names.get(x, ('', ''))[1]}）" for i, x in enumerate(sel, 1))
    json.dump(item_lines, open(os.path.join(a.out_dir, "sheet_prompts.json"), "w"), ensure_ascii=False, indent=1)

    print("sheets", len(manifest), "rows", len(ids), "missing", len(empty))
    if empty:
        print("MISSING:", " ".join(empty))
    print("next: for each _sheetN.jpg call the model with sheet_prompts.json[_sheetN.jpg],")
    print("      max_tokens>=2000, answer format 'ID|good' or 'ID|bad|短原因'")
    return 0

if __name__ == "__main__":
    sys.exit(main())
