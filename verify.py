#!/usr/bin/env python3
"""Independent checker for the 4 December 2026 entry.

Re-reads sources.json and entry.png from this directory and verifies,
without importing render.py:
- 36 stories, tiers 3 / 10 / 23, numbers 1-36 in order
- every story has a certainty label, a UTC time, a region and a place
- 8 market ticks with a labelled date
- entry.png exists, is 1024x1024, and its pixels are not blank
- main.py imports stdlib only
- .makefun/owner.json holds this entry's own wallet

Exit 0 when every check passes, 1 otherwise.
"""
import ast
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WALLET = "ASk3KK8zuSouwb5xZrDvjLeNbZbFpE1tKAmYhZGbxPmx"
FAILS = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (" " + detail if detail else ""))
    if not ok:
        FAILS.append(name)


def main():
    with open(os.path.join(HERE, "sources.json"), encoding="utf-8") as fh:
        data = json.load(fh)
    stories = data["stories"]
    check("story_count_36", len(stories) == 36, "got %d" % len(stories))
    tiers = {t: sum(1 for s in stories if s["tier"] == t) for t in (1, 2, 3)}
    check("tiers_3_10_23", tiers == {1: 3, 2: 10, 3: 23}, str(tiers))
    check("numbering_1_36",
          [s["n"] for s in stories] == list(range(1, 37)))
    check("regions_7",
          len({s["region"] for s in stories}) == 7,
          str(sorted({s["region"] for s in stories})))
    bad = [s["n"] for s in stories
           if s["certainty"] not in ("CONFIRMED", "OFFICIAL", "REPORTED", "CLAIM")
           or not s.get("utc") or not s.get("place") or not s.get("country")]
    check("every_story_labelled", not bad, "bad=%s" % bad)
    pins = [s for s in stories if s["tier"] in (1, 2)]
    check("pins_13", len(pins) == 13)
    check("pins_have_coords",
          all(-180 <= s["lon"] <= 180 and -90 <= s["lat"] <= 90 for s in pins))
    check("markets_8", len(data.get("markets", [])) == 8)
    check("markets_labelled",
          all(m.get("asof") and m.get("value") and m.get("change")
              for m in data.get("markets", [])))
    png = os.path.join(HERE, "entry.png")
    check("entry_png_exists", os.path.exists(png))
    if os.path.exists(png):
        from PIL import Image
        im = Image.open(png)
        check("entry_png_1024", im.size == (1024, 1024), str(im.size))
        px = im.convert("RGB")
        colors = px.getcolors(maxcolors=1 << 24)
        check("entry_png_not_blank", len(colors) > 1000,
              "%d colours" % len(colors))
    owner = json.load(open(os.path.join(HERE, ".makefun", "owner.json")))
    check("owner_wallet", owner.get("wallet") == WALLET)
    tree = ast.parse(open(os.path.join(HERE, "main.py")).read())
    imports = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.update(a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.add(node.module.split(".")[0])
    check("main_stdlib_only", imports <= set(sys.stdlib_module_names),
          "imports=%s" % sorted(imports))
    print("FAILURES: %d" % len(FAILS))
    return 1 if FAILS else 0


if __name__ == "__main__":
    raise SystemExit(main())
