#!/usr/bin/env python3
"""Review images for OUR check (never the owner's): the _1cm context at 33 %, with the proposal's boundary
drawn as a 3 px RED line just outside it and painted rectangles in BLUE. Written to <tmp>/r150/review/."""
import json, sys, glob
import numpy as np
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None
T = "/Users/mist/DNB/8703/tmp"
recs = {}
for f in sorted(glob.glob(f"{T}/crops_work/out_pass*_w*.jsonl")):
    for l in open(f):
        d = json.loads(l); recs[d["name"]] = d          # pass 2 overrides pass 1 (later files sort after)
names = sys.argv[1:] or sorted(recs)
S = 1 / 3
for n in names:
    d = recs[n]
    g = Image.open(f"{T}/crops_v1/{n}_1cm.png").convert("RGB")
    x0, y0 = d["origin"]; w, h = d["size"]
    cl = d["clamp_1cm"]
    px = cl.get("L", 236); py = cl.get("T", 236)
    im = g.resize((round(g.width * S), round(g.height * S)), Image.LANCZOS)
    dr = ImageDraw.Draw(im)
    def box(a, b, c, e, col):
        dr.rectangle([a * S - 4, b * S - 4, c * S + 3, e * S + 3], outline=col, width=3)
    box(px, py, px + w, py + h, (255, 0, 0))
    for (qx, qy, qw, qh) in d["paints"]:
        box(px + qx, py + qy, px + qx + qw, py + qy + qh, (0, 0, 255))
    im.save(f"{T}/r150/review/{n}.png")
print(len(names))
