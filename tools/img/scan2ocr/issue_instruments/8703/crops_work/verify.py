#!/usr/bin/env python3
"""8703 crops_v1 verification -- r150 'WHAT AN ACCEPTED DELIVERY LOOKS LIKE' and 'Verification -- the pair'.
For every crop in the final log (pass 2 overrides pass 1):
  A  <name>.png == masters600[origin] byte for byte, EXCEPT inside the painted rectangles the log lists
  B  <name>.png == sheets600[origin + sheet-box] byte for byte, same exception
  C  <name>_1cm.png == masters600 over the crop grown 236 px, clamped at the master's bounds
  D  _1cm grown by exactly 472 px per axis unless clamped, and its centre == the crop (except paint)
  E  _1cm_box differs from _1cm ONLY on the drawn rectangles (boundary + one per paint), and every drawn
     pixel follows the parity rule black if ((x//20)+(y//20))%2==0 else white
  F  the folder holds exactly 3 files per crop + README.txt, dims.txt, LOOK_AT.txt and nothing else
  G  edge flags: bare-paper runs (0.5 % < 200 OR 0.2 % < 128, per-channel min) and ink continuing past
     the edge (mirror check) on every side, reported, never auto-trimmed
  H  frame tilt on frame-cut crops: the rule's position just outside each cut side, fitted along the side
Not covered: no crop is rotated in this set, so byte-identity covers every crop (no substitute check needed).
"""
import glob, json, os, re, sys
import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation
Image.MAX_IMAGE_PIXELS = None
T = "/Users/mist/DNB/8703/tmp"
D = f"{T}/crops_v1"
G = 236
recs = {}
for f in sorted(glob.glob(f"{T}/crops_work/out_pass1_w*.jsonl")) + sorted(glob.glob(f"{T}/crops_work/out_pass2_w*.jsonl")) \
        + sorted(glob.glob(f"{T}/crops_work/out_pass3_w*.jsonl")):
    for l in open(f):
        d = json.loads(l); recs[d["name"]] = d
fails = []
def bad(n, m): fails.append(f"{n}: {m}"); print("FAIL", n, m)
def par(x, y): return 0 if ((x // 20) + (y // 20)) % 2 == 0 else 255
cur = {}
def page(kind, p):
    k = (kind, p)
    if k not in cur:
        cur.clear(); cur[k] = np.asarray(Image.open(f"{T}/{kind}/{p}.png").convert("RGB"))
    return cur[k]
rows = []
for n, d in sorted(recs.items(), key=lambda kv: (kv[1]["page"], kv[0])):
    p = d["page"]; x0, y0 = d["origin"]; w, h = d["size"]; sx, sy = d["sheetbox"]
    c = np.asarray(Image.open(f"{D}/{n}.png").convert("RGB"))
    g = np.asarray(Image.open(f"{D}/{n}_1cm.png").convert("RGB"))
    bx = np.asarray(Image.open(f"{D}/{n}_1cm_box.png").convert("RGB"))
    if c.shape[:2] != (h, w): bad(n, f"size {c.shape} vs log {w}x{h}")
    mask = np.ones((h, w), bool)
    for (qx, qy, qw, qh) in d["paints"]:
        mask[qy:qy + qh, qx:qx + qw] = False
    M = page("masters600", p)
    A = np.array_equal(M[y0:y0 + h, x0:x0 + w][mask], c[mask])
    Sh = np.asarray(Image.open(f"{T}/sheets600/{p}.png").convert("RGB"))
    Bv = (y0 + sy >= 0 and x0 + sx >= 0 and np.array_equal(Sh[y0 + sy:y0 + sy + h, x0 + sx:x0 + sx + w][mask], c[mask]))
    del Sh
    H, W = M.shape[:2]
    gx0, gy0, gx1, gy1 = max(0, x0 - G), max(0, y0 - G), min(W, x0 + w + G), min(H, y0 + h + G)
    C = np.array_equal(M[gy0:gy1, gx0:gx1], g)
    px, py = x0 - gx0, y0 - gy0
    clamp = {s: v for s, v in (("T", py), ("L", px), ("B", gy1 - y0 - h), ("R", gx1 - x0 - w)) if v < G}
    Dd = (g.shape[1] - w == (px + (gx1 - x0 - w)) and g.shape[0] - h == (py + (gy1 - y0 - h))
          and (clamp or (g.shape[1] - w, g.shape[0] - h) == (472, 472))
          and np.array_equal(g[py:py + h, px:px + w][mask], c[mask]))
    # E: drawn pixels
    exp = np.zeros(g.shape[:2], bool)
    def rect(a0, b0, a1, b1):
        for yy in (b0, b1):
            if 0 <= yy < g.shape[0]: exp[yy, max(0, a0):min(g.shape[1], a1 + 1)] = True
        for xx in (a0, a1):
            if 0 <= xx < g.shape[1]: exp[max(0, b0):min(g.shape[0], b1 + 1), xx] = True
    rect(px - 1, py - 1, px + w, py + h)
    for (qx, qy, qw, qh) in d["paints"]:
        rect(px + qx - 1, py + qy - 1, px + qx + qw, py + qy + qh)
    diff = (bx != g).any(2)
    yy, xx = np.nonzero(exp)
    want = np.array([par(x, y) for x, y in zip(xx, yy)], np.uint8)
    E = (not (diff & ~exp).any()) and all((bx[yy, xx, k] == want).all() for k in range(3))
    open_sides = [s for s, v in clamp.items() if v == 0]
    # G: edge flags
    ink = c.min(2)
    def view(a, s): return {"T": a, "B": a[::-1], "L": a.T, "R": a.T[::-1]}[s]
    def run_in(s, frac, thr):
        k = 0
        for l in view(ink, s):
            if (l < thr).mean() < frac: k += 1
            else: break
        return k
    paper = {s: max(run_in(s, .005, 200), run_in(s, .002, 128)) for s in "TBLR"}
    mm = M.min(2)
    cont = {}
    for s in "TBLR":
        if s == "T": cu, nx = mm[y0, x0:x0 + w], (mm[y0 - 1, x0:x0 + w] if y0 > 0 else None)
        if s == "B": cu, nx = mm[y0 + h - 1, x0:x0 + w], (mm[y0 + h, x0:x0 + w] if y0 + h < H else None)
        if s == "L": cu, nx = mm[y0:y0 + h, x0], (mm[y0:y0 + h, x0 - 1] if x0 > 0 else None)
        if s == "R": cu, nx = mm[y0:y0 + h, x0 + w - 1], (mm[y0:y0 + h, x0 + w] if x0 + w < W else None)
        cont[s] = 0 if nx is None else int(((nx < 200) & binary_dilation(cu < 200, iterations=2)).sum())
    # H: tilt of the removed rule, per cut side: rule row/col = argmax darkness in the 45 px outside the edge
    tilt = {}
    for s in d.get("frame_cut", ""):
        pos, at = [], []
        L = w if s in "TB" else h
        for c0 in range(0, L - 100, 100):
            if s == "T": band = mm[max(0, y0 - 45):y0, x0 + c0:x0 + c0 + 100]; prof = (band < 160).mean(1); k = len(prof) - 1 - int(np.argmax(prof[::-1]))
            if s == "B": band = mm[y0 + h:y0 + h + 45, x0 + c0:x0 + c0 + 100]; prof = (band < 160).mean(1); k = int(np.argmax(prof))
            if s == "L": band = mm[y0 + c0:y0 + c0 + 100, max(0, x0 - 45):x0]; prof = (band < 160).mean(0); k = len(prof) - 1 - int(np.argmax(prof[::-1]))
            if s == "R": band = mm[y0 + c0:y0 + c0 + 100, x0 + w:x0 + w + 45]; prof = (band < 160).mean(0); k = int(np.argmax(prof))
            if prof.max() >= 0.8: pos.append(k); at.append(c0 + 50)
        if len(pos) >= 4:
            sl = np.polyfit(at, pos, 1)[0]
            ang = np.degrees(np.arctan(sl)) * (1 if s in "TB" else -1)
            tilt[s] = round(float(ang), 3)
    ok = A and Bv and C and Dd and E
    if not A: bad(n, "A crop != master at origin")
    if not Bv: bad(n, "B crop != sheet at origin+sheet-box")
    if not C: bad(n, "C _1cm != master")
    if not Dd: bad(n, "D _1cm growth/centre")
    if not E: bad(n, "E _1cm_box differs off the rectangles or off parity")
    rows.append(dict(name=n, page=p, A=A, B=Bv, C=C, D=Dd, E=E, clamp=clamp, open=open_sides, paper=paper, cont=cont, tilt=tilt,
                     paints=len(d["paints"])))
    print(f"{n:16s} A{int(A)} B{int(Bv)} C{int(C)} D{int(Dd)} E{int(E)} clamp{clamp} paper{paper} cont{cont} tilt{tilt}", flush=True)
# F
files = sorted(os.listdir(D))
expect = set()
for n in recs: expect |= {f"{n}.png", f"{n}_1cm.png", f"{n}_1cm_box.png"}
extra = [f for f in files if f not in expect and f not in ("README.txt", "dims.txt", "LOOK_AT.txt")]
missing = [f for f in expect if f not in files]
print(f"F: {len(files)} files; {len(recs)} crops x 3 = {3 * len(recs)}; extra {extra}; missing {missing}")
if extra or missing: fails.append("F folder content")
json.dump(rows, open(f"{T}/crops_work/verify.json", "w"), indent=0)
print("RESULT:", "PASS" if not fails else f"{len(fails)} FAIL", f"over {len(rows)} crops")
