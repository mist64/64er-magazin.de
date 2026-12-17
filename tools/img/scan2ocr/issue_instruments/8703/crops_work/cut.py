#!/usr/bin/env python3
"""8703 step 150, input 2: the build's FIRST CUT of every figure on the crop worklist (r150, THE BUILD CUTS
THE FIRST VERSION OF EVERY CROP).  Lives in <tmp>/crops_work/ beside its geometry file (crops_in.tsv) and its
per-crop log (cut_log.jsonl), so a re-cut re-runs it.

usage: cut.py [NAME ...]          (default: every row of crops_in.tsv that is not HOLD)
       env PASS=1|2  -- pass 1 cuts; pass 2 pads the unframed crops with the margin measured in pass 1

INPUT  crops_in.tsv: name <TAB> page <TAB> x0,y0,x1,y1 (master600 px, the rough box from the survey, x4)
       <TAB> ops (space separated, may be '-')
OPS    photo        the edge is the picture's own edge: no frame cut, no padding
       keepframe    a printed box stays (owner: lines inside touch it)
       noframe      skip the frame test entirely
       exact        take the box as given (no trim / grow)
       nopad        never pad
       trim:S:N     drop N lines on side S (T B L R) after the edge pass
       grow:S:N     add N lines on side S after the edge pass
       capcut:S:x0,y0,x1,y1  caption in a band at edge S; region as fractions of the crop
       paint:x0,y0,x1,y1     caption beside artwork, quilted over (fractions of the crop)

EDGE PASS (r150 NO CROP MAY BEGIN OR END WITH A LINE OF BARE PAPER / THE MIRROR CHECK):
  1. from the rough box, each side moves INWARD while its line is bare paper on EITHER predicate
     (< 0.5 % of the line under 200, or < 0.2 % under 128; per-channel minimum), at most 120 lines;
  2. then OUTWARD while the next line out carries ink (< 200) continuing the ink of the edge line
     (>= 3 px overlap after a 2 px dilation), at most 120 lines; repeated until stable.
FRAME (r150 A BLACK BOX ROUND A FIGURE GOES -- BUT FIRST, IS IT A BOX?):
  dark = per-channel min < 160.  A side's RULE: a band >= 0.95 coverage, <= 15 px thick, starting within
  12 px, mean exceeding the 10 lines inside it by >= 0.30.  Saturated band > 15 px = indeterminate.
  continuity = longest unbroken dark run along the band's peak line / side.  spokes = dark runs >= 80 px
  inward from just inside the band.  FRAMED = >= 2 rule sides with continuity >= 0.8.
  spokes <= 2 on every rule side -> the box goes: each rule side cut at the DEEPEST the rule reaches
  (200 px chunks every 100 px, last partial chunk kept; peak within 45 lines; first line past it where
  the dark fraction (min < 200) has fallen 75 % of the way to the inside ground = median of lines
  peak+8..peak+28; chunks > 5 px past the side median discarded); indeterminate sides at the median
  inner offset of the resolved sides.  spokes > 5 on any side -> kept (table-shaped).  3-5 -> FLAG, kept.
PAD (pass 2, r150 AN UNFRAMED FIGURE IS PADDED): for a crop that is neither framed, nor photo, nor
  exact: each side grows outward in the master to TARGET px of clear air (TARGET = the median clear run
  inside the frame over this issue's frame-cut sides, measured in pass 1), stopping two lines short of
  the first outward line with >= max(6 px, 0.5 %) under 200 (foreign ink) or the page edge.
"""
import json, os, re, sys
import numpy as np
from pathlib import Path
from PIL import Image
from scipy.ndimage import binary_dilation, uniform_filter
Image.MAX_IMAGE_PIXELS = None
T = Path("/Users/mist/DNB/8703/tmp")
W = T / "crops_work"
OUT = T / "crops_v1"
GROW = 236                       # 1 cm at 600 dpi
SIDES = "TBLR"
PASS = int(os.environ.get("PASS", "1"))

def sheetbox(p):
    st = (T / f"masters600/{p}.stamp.txt").read_text()
    x0, y0 = map(int, re.search(r"^sheet-box\s+(-?\d+)\s+(-?\d+)", st, re.M).groups())
    return x0, y0

_pages = {}
def master(p):
    if p not in _pages:
        _pages.clear()
        _pages[p] = np.array(Image.open(T / f"masters600/{p}.png").convert("RGB"))
    return _pages[p]

# ---------------------------------------------------------------- edge pass
def is_paper(line):
    """bare paper on EITHER ink predicate, AND white on average: this issue's masters grade the paper to
    255, so a pale tint panel (min-channel 220-252, measured on 030 137 046 174 072) is NOT paper even
    where it carries no ink -- without the mean clause the trim walks into a tinted panel."""
    n = line.size
    return ((line < 200).sum() < 0.005 * n or (line < 128).sum() < 0.002 * n) and line.mean() >= 253.0

def edge_line(m, b, s, off=0):
    """line of the min-channel image m on side s of box b=[x0,y0,x1,y1) shifted outward by off"""
    x0, y0, x1, y1 = b
    H, Wd = m.shape
    if s == "T": y = y0 - off; return m[y, x0:x1] if 0 <= y < H else None
    if s == "B": y = y1 - 1 + off; return m[y, x0:x1] if 0 <= y < H else None
    if s == "L": x = x0 - off; return m[y0:y1, x] if 0 <= x < Wd else None
    if s == "R": x = x1 - 1 + off; return m[y0:y1, x] if 0 <= x < Wd else None

def move(b, s, d):                # d > 0 outward
    b = list(b)
    if s == "T": b[1] -= d
    if s == "B": b[3] += d
    if s == "L": b[0] -= d
    if s == "R": b[2] += d
    return b

def edge_pass(m, b, log, sides=SIDES, tint=False):
    b = list(b)
    inward = {}
    for s in sides:
        k = 0
        while k < 400 and is_paper(edge_line(m, b, s)):
            b = move(b, s, -1); k += 1
        inward[s] = k
    out = {s: 0 for s in sides}
    changed = True
    while changed:
        changed = False
        for s in sides:
            if out[s] >= 120:
                continue
            cur, nxt = edge_line(m, b, s), edge_line(m, b, s, 1)
            if nxt is None:
                continue
            cont = ((nxt < 200) & binary_dilation(cur < 200, iterations=2)).sum() >= 3
            if tint and not cont:          # a tinted panel continues while the next line is still panel
                cont = nxt.mean() < 251.0 and cur.mean() < 251.0
            if cont:
                b = move(b, s, 1); out[s] += 1; changed = True
    # and a final inward trim: a continuation chain can walk out over dust into bare paper (154-x2: 10 lines
    # of paper, mean 254, under the photo after the growth), so lines that are paper on every count come off
    fin = {}
    for s in sides:
        k = 0
        while k < 400 and is_paper(edge_line(m, b, s)):
            b = move(b, s, -1); k += 1
        fin[s] = k
    log.append("edge: in " + " ".join(f"{s}{inward[s]}" for s in sides) +
               "; out (continuation) " + " ".join(f"{s}{out[s]}" for s in sides) +
               "; final trim " + " ".join(f"{s}{fin[s]}" for s in sides))
    return b, inward, out

# ---------------------------------------------------------------- frame test
def view(a, s):
    return {"T": a, "B": a[::-1], "L": a.T, "R": a.T[::-1]}[s]

def longest_run(v):
    best = cur = 0
    for x in v:
        cur = cur + 1 if x else 0
        best = max(best, cur)
    return best

def side_test(d, s):
    L = view(d, s)
    n = L.shape[1]
    mg = int(n * 0.03)
    cov = L[:60, mg:n - mg].mean(1)
    hi = np.where(cov[:12] >= 0.95)[0]
    if not len(hi):
        return dict(v="none")
    st = hi[0]; e = st
    while e + 1 < len(cov) and cov[e + 1] >= 0.95:
        e += 1
    th = e - st + 1
    if th > 15:
        return dict(v="indeterminate", start=int(st), thick=int(th))
    band = cov[st:e + 1].mean(); inside = cov[e + 1:e + 11].mean()
    if band - inside < 0.30:
        return dict(v="no-step", step=round(float(band - inside), 2))
    pk = st + int(np.argmax(cov[st:e + 1]))
    cont = longest_run(L[pk]) / n
    inner = L[e + 2:e + 2 + 80]
    cols = inner.all(0)
    spokes = int(np.sum(np.diff(np.r_[0, cols.astype(int)]) == 1))
    return dict(v="rule", start=int(st), thick=int(th), step=round(float(band - inside), 2),
                cont=round(float(cont), 2), spokes=spokes)

def frame_depth(a, s, log):
    d = view(a.min(2) < 200, s).astype(np.float32)
    n = d.shape[1]
    starts = sorted(set(list(range(0, max(1, n - 200), 100)) + [max(0, n - 200)]))
    deps = []
    for c0 in starts:
        cov = d[:80, c0:c0 + 200].mean(1)
        pk = int(np.argmax(cov[:45]))
        ground = float(np.median(cov[pk + 8:pk + 29]))
        lim = cov[pk] - 0.75 * (cov[pk] - ground)
        k = pk
        while k < 79 and cov[k] > lim:
            k += 1
        deps.append(k)
    med = float(np.median(deps))
    keep = [x for x in deps if x <= med + 5]
    dep = int(max(keep))
    log.append(f"frame cut {s}: {dep} px (chunks {len(deps)}, median {med:.0f}, discarded {len(deps) - len(keep)})")
    return dep

def rule_outside(m, b, s, reach=150):
    """is there a rule-like line within `reach` px OUTSIDE side s? (>= 60 % of the line under 160)"""
    for k in range(1, reach + 1):
        l = edge_line(m, b, s, k)
        if l is None:
            return None
        if (l < 160).mean() >= 0.6:
            return k
    return None

# ---------------------------------------------------------------- caption ops (r150 owner 2026-11-29)
INK, LINE = 60, 6

def blocks(idx, gap):
    out = []
    for i in idx:
        if out and i - out[-1][1] < gap:
            out[-1][1] = i
        else:
            out.append([i, i])
    return out

def region_box(a, reg, pick=None):
    h, w = a.shape[:2]
    x0, y0, x1, y1 = int(reg[0] * w), int(reg[1] * h), int(reg[2] * w), int(reg[3] * h)
    mm = a.min(2)[y0:y1, x0:x1] < INK
    rows = np.where(mm.sum(1) >= LINE)[0]; cols = np.where(mm.sum(0) >= LINE)[0]
    if pick == "B":
        r0, r1 = blocks(rows, 30)[-1]; c = np.where(mm[r0:r1 + 1].sum(0) >= 1)[0]
        return x0 + c[0], y0 + r0, x0 + c[-1], y0 + r1
    if pick == "T":
        r0, r1 = blocks(rows, 30)[0]; c = np.where(mm[r0:r1 + 1].sum(0) >= 1)[0]
        return x0 + c[0], y0 + r0, x0 + c[-1], y0 + r1
    if pick == "R":
        c0, c1 = blocks(cols, 60)[-1]; r = np.where(mm[:, c0:c1 + 1].sum(1) >= 1)[0]
        return x0 + c0, y0 + r[0], x0 + c1, y0 + r[-1]
    if pick == "L":
        c0, c1 = blocks(cols, 60)[0]; r = np.where(mm[:, c0:c1 + 1].sum(1) >= 1)[0]
        return x0 + c0, y0 + r[0], x0 + c1, y0 + r[-1]
    return x0 + cols[0], y0 + rows[0], x0 + cols[-1], y0 + rows[-1]

def capcut(a, s, reg, log):
    """returns the number of lines to remove from side s"""
    bx = region_box(a, reg, s)
    mm = a.min(2) < INK
    h, w = mm.shape
    prof = mm.sum(1) if s in "TB" else mm.sum(0)
    if s in "BR":
        edge = bx[1] if s == "B" else bx[0]
        k = edge - 1
        while k >= 0 and prof[k] < LINE: k -= 1
        gap = edge - k - 1
        new_end = k + 1 + gap // 2
        n = (h if s == "B" else w) - new_end
    else:
        edge = bx[3] if s == "T" else bx[2]
        k = edge + 1
        L = h if s == "T" else w
        while k < L and prof[k] < LINE: k += 1
        gap = k - edge - 1
        n = edge + 1 + (gap - gap // 2)
    log.append(f"capcut {s}: caption ink {tuple(int(v) for v in bx)}, gap {gap}, removed {n} lines (half the gap kept)")
    return n

TILE, RING, NCAND, REACH = 40, 6, 4000, 400
RNG = np.random.default_rng(1)

def paint(a, reg, log):
    x0, y0, x1, y1 = region_box(a, reg)
    h, w = a.shape[:2]
    x0, y0, x1, y1 = max(0, x0 - 10), max(0, y0 - 10), min(w - 1, x1 + 10), min(h - 1, y1 + 10)
    bad = a.min(2) < 65
    hole = np.zeros((h, w), bool); hole[y0:y1 + 1, x0:x1 + 1] = True
    loc = uniform_filter(a.mean(2), 15)
    ringm = binary_dilation(hole, iterations=30) & ~hole & ~bad
    gmean = float(np.median(loc[ringm]))
    bad = bad | (np.abs(loc - gmean) > 10)
    excl = (bad | hole).astype(np.int32)
    ii = np.pad(excl.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    def clean(sx, sy, sw, sh):
        return ii[sy + sh, sx + sw] - ii[sy, sx + sw] - ii[sy + sh, sx] + ii[sy, sx] == 0
    known = ~hole
    f = a.astype(np.float32)
    E = TILE + 2 * RING
    worst = 0.0
    for ty in range(y0, y1 + 1, TILE):
        for tx in range(x0, x1 + 1, TILE):
            cx0, cy0 = max(0, tx - RING), max(0, ty - RING)
            cx1, cy1 = min(w, tx - RING + E), min(h, ty - RING + E)
            cw, ch = cx1 - cx0, cy1 - cy0
            km = known[cy0:cy1, cx0:cx1]; tgt = f[cy0:cy1, cx0:cx1]
            sx = RNG.integers(max(0, cx0 - REACH), min(w - cw, cx0 + REACH) + 1, NCAND)
            sy = RNG.integers(max(0, cy0 - REACH), min(h - ch, cy0 + REACH) + 1, NCAND)
            best, bs = None, None
            for X, Y in zip(sx, sy):
                if not clean(X, Y, cw, ch): continue
                d = f[Y:Y + ch, X:X + cw] - tgt
                sc = float((d[km] ** 2).mean()) if km.any() else 0.0
                if bs is None or sc < bs: best, bs = (X, Y), sc
            if best is None:
                raise SystemExit(f"no clean ground for tile {tx},{ty}")
            X, Y = best
            ix0, iy0 = tx - cx0, ty - cy0
            tw, th = min(TILE, x1 + 1 - tx), min(TILE, y1 + 1 - ty)
            a[ty:ty + th, tx:tx + tw] = a[Y + iy0:Y + iy0 + th, X + ix0:X + ix0 + tw]
            f[ty:ty + th, tx:tx + tw] = a[ty:ty + th, tx:tx + tw]
            known[ty:ty + th, tx:tx + tw] = True
            worst = max(worst, bs ** 0.5)
    log.append(f"paint {x1 - x0 + 1}x{y1 - y0 + 1}+{x0}+{y0}: quilted (40 px tiles, 6 px ring, ground {gmean:.0f}), worst seam RMS {worst:.1f}")
    return (int(x0), int(y0), int(x1 - x0 + 1), int(y1 - y0 + 1))

# ---------------------------------------------------------------- output
def dashed(g, x0, y0, x1, y1):
    """1 px rectangle on columns x0,x1 and rows y0,y1 (1 px OUTSIDE the proposal);
    black if ((x//20)+(y//20)) % 2 == 0 else white -- r150, phased on the 20 px grid of the _1cm frame.
    A side whose line falls outside the image is left open."""
    H, Wd = g.shape[:2]
    def c(x, y): return 0 if ((x // 20) + (y // 20)) % 2 == 0 else 255
    for y in (y0, y1):
        if 0 <= y < H:
            for x in range(max(0, x0), min(Wd, x1 + 1)): g[y, x] = c(x, y)
    for x in (x0, x1):
        if 0 <= x < Wd:
            for y in range(max(0, y0), min(H, y1 + 1)): g[y, x] = c(x, y)

def write(name, p, M, b, paints, crop):
    x0, y0, x1, y1 = b
    H, Wd = M.shape[:2]
    gx0, gy0, gx1, gy1 = max(0, x0 - GROW), max(0, y0 - GROW), min(Wd, x1 + GROW), min(H, y1 + GROW)
    cm = M[gy0:gy1, gx0:gx1].copy()
    px, py = x0 - gx0, y0 - gy0
    bx = cm.copy()
    dashed(bx, px - 1, py - 1, px + (x1 - x0), py + (y1 - y0))
    for (qx, qy, qw, qh) in paints:
        dashed(bx, px + qx - 1, py + qy - 1, px + qx + qw, py + qy + qh)
    OUT.mkdir(exist_ok=True)
    Image.fromarray(crop).save(OUT / f"{name}.png")
    Image.fromarray(cm).save(OUT / f"{name}_1cm.png")
    Image.fromarray(bx).save(OUT / f"{name}_1cm_box.png")
    clamp = {s: v for s, v in (("T", py), ("L", px), ("B", gy1 - y1), ("R", gx1 - x1)) if v < GROW}
    return clamp

def clear_run(c, s):
    L = view(c.min(2) < 60, s).sum(1)
    k = 0
    while k < len(L) and L[k] < 6: k += 1
    return k

def first_ink(m, b, s, limit):
    for k in range(1, limit + 1):
        l = edge_line(m, b, s, k)
        if l is None:
            return k, "page edge"
        if (l < 200).sum() >= max(6, 0.005 * l.size):
            return k, "ink"
    return None, None

# ---------------------------------------------------------------- one crop
def run(row, target=None):
    name, p, box, ops = row["name"], row["page"], row["box"], row["ops"]
    M = master(p); m = M.min(2)
    log = []
    b = list(box)
    has = lambda o: any(x == o or x.startswith(o + ":") for x in ops)
    if not has("exact"):
        b, _, _ = edge_pass(m, b, log, tint=has("tint"))
    framed, frame_info, cut_sides = False, {}, ""
    if not has("noframe") and not has("exact") and not has("photo"):
        a = M[b[1]:b[3], b[0]:b[2]]
        d = a.min(2) < 160
        frame_info = {s: side_test(d, s) for s in SIDES}
        rules = [s for s, r in frame_info.items() if r["v"] == "rule" and r["cont"] >= 0.8]
        framed = len(rules) >= 2
        if framed:
            sp = [frame_info[s]["spokes"] for s in rules]
            if has("keepframe"):
                log.append(f"FRAMED, kept by op keepframe (spokes {dict(zip(rules, sp))})")
            elif max(sp) > 5:
                log.append(f"FRAMED, kept: table-shaped (spokes {dict(zip(rules, sp))})")
            elif max(sp) >= 3:
                log.append(f"FRAMED, FLAG: spokes in the 3-5 band {dict(zip(rules, sp))} -- left as cut, needs the eye")
                row["flag"] = f"frame kept, spokes {dict(zip(rules, sp))} (3-5 band)"
            else:
                deps = {s: frame_depth(a, s, log) for s in rules}
                ind = [s for s in SIDES if frame_info[s]["v"] == "indeterminate"]
                med = int(np.median(list(deps.values())))
                for s in ind:
                    deps[s] = med
                    log.append(f"frame cut {s}: indeterminate side, at the resolved sides' median {med}")
                for s, k in deps.items():
                    b = move(b, s, -k)
                cut_sides = "".join(sorted(deps))
                log.append(f"FRAMED, box removed on {cut_sides} (spokes {dict(zip(rules, sp))})")
        else:
            log.append("frame test: " + " ".join(f"{s}:{frame_info[s]['v']}" for s in SIDES))
    for o in ops:
        if o.startswith("framecut:"):          # a printed rule the side test missed (start past 12 px, or a
            a = M[b[1]:b[3], b[0]:b[2]]        # photo's keyline): cut it the same way, at its deepest
            for s_ in o.split(":")[1]:
                b = move(b, s_, -frame_depth(a, s_, log))
            log.append(f"framecut {o.split(':')[1]} (op)")
            cut_sides = "".join(sorted(set(cut_sides + o.split(":")[1])))
            framed = True
    for o in ops:
        if o.startswith("trim:") or o.startswith("grow:"):
            _, s, n = o.split(":"); n = int(n)
            b = move(b, s, n if o.startswith("grow:") else -n)
            log.append(f"{o.split(':')[0]} {s} {n} (op)")
    for o in ops:
        if o.startswith("capcut:"):
            _, s, reg = o.split(":", 2)
            a = M[b[1]:b[3], b[0]:b[2]]
            n = capcut(a, s, [float(v) for v in reg.split(",")], log)
            b = move(b, s, -n)
    crop = M[b[1]:b[3], b[0]:b[2]].copy()
    paints = []
    for o in ops:
        if o.startswith("paint:"):
            reg = [float(v) for v in o.split(":", 1)[1].split(",")]
            paints.append(paint(crop, reg, log))
        if o.startswith("paintabs:"):          # region in MASTER px (e.g. a caption bbox from blocks/pNNN.txt)
            X0, Y0, X1, Y1 = [int(v) for v in o.split(":", 1)[1].split(",")]
            h, w = crop.shape[:2]
            reg = [max(0, X0 - b[0]) / w, max(0, Y0 - b[1]) / h, min(w, X1 - b[0]) / w, min(h, Y1 - b[1]) / h]
            paints.append(paint(crop, reg, log))
    # padding (pass 2)
    # a figure whose own edge is already a boundary is not padded (r150): >= 2 sides reading a rule or a
    # saturated (indeterminate) band at the edge = it carries its own printed border (136-1: a 2.3 mm
    # rounded frame, 55 px solid, indeterminate on all four sides)
    bordered = sum(1 for s_ in SIDES if frame_info.get(s_, {}).get("v") in ("rule", "indeterminate")) >= 2
    if bordered and not framed and not has("photo"):
        log.append("own border kept: sides " + "".join(s_ for s_ in SIDES if frame_info[s_]["v"] in ("rule", "indeterminate"))
                   + " read rule/indeterminate; not a frame the test can cut, not padded")
        row["flag"] = row.get("flag") or "border kept: " + " ".join(f"{s_}:{frame_info[s_]['v']}" for s_ in SIDES)
    unframed = not framed and not bordered and not has("photo") and not has("exact") and not has("nopad")
    # a side that finds a rule within 150 px outside is a frame side cut short, not an unframed one
    rule_out = {s: rule_outside(m, b, s) for s in SIDES} if unframed else {}
    pad, why = {}, {}
    if unframed and target is not None and not paints:
        want = {s: (0 if rule_out.get(s) else max(0, target - clear_run(crop, s))) for s in SIDES}
        pad = dict(want)
        for _ in range(3):
            for s in SIDES:
                if want[s] == 0:
                    pad[s] = 0; continue
                if s in "TB": span = [b[0] - pad["L"], b[1], b[2] + pad["R"], b[3]]
                else: span = [b[0], b[1] - pad["T"], b[2], b[3] + pad["B"]]
                k, kind = first_ink(m, span, s, want[s] + 2)
                lim = want[s] if k is None else max(0, min(want[s], k - 2))
                pad[s] = lim
                if lim < want[s]: why[s] = f"{kind} {k} px out"
                else: why.pop(s, None)
        for s in SIDES:
            b = move(b, s, pad[s])
        crop = M[b[1]:b[3], b[0]:b[2]].copy()
        log.append("pad " + " ".join(f"{s}{pad[s]}" + (f"(clamp: {why[s]})" if s in why else "") for s in SIDES) + f" to target {target}")
    clamp = write(name, p, M, b, paints, crop)
    # edge flags on the result (both predicates, from each edge inward)
    ink = crop.min(2)
    def run_in(s, frac, thr):
        L = view(ink, s); k = 0
        for l in L:
            if (l < thr).mean() < frac: k += 1
            else: break
        return k
    paper = {s: max(run_in(s, 0.005, 200), run_in(s, 0.002, 128)) for s in SIDES}
    air = {s: clear_run(crop, s) for s in SIDES}
    sx, sy = sheetbox(p)
    rec = dict(name=name, page=p, origin=[b[0], b[1]], sheet=[b[0] + sx, b[1] + sy], sheetbox=[sx, sy],
               size=[b[2] - b[0], b[3] - b[1]], rough=box, ops=ops, framed=framed, frame_cut=cut_sides,
               frame_test={s: frame_info.get(s, {}) for s in SIDES} if frame_info else {},
               bordered=bordered, unframed=unframed, rule_outside=rule_out, pad=pad, pad_clamp=why, paints=paints,
               clamp_1cm=clamp, paper_run=paper, air=air, flag=row.get("flag"), log=log)
    print(json.dumps(rec, default=int), flush=True)
    return rec

def read_rows():
    rows = []
    for l in (W / "crops_in.tsv").read_text().splitlines():
        if not l.strip() or l.startswith("#"): continue
        f = l.split("\t")
        ops = [] if f[3].strip() in ("", "-") else f[3].split()
        rows.append(dict(name=f[0], page=f[1], box=[int(v) for v in f[2].split(",")], ops=ops))
    return rows

if __name__ == "__main__":
    rows = read_rows()
    want = set(sys.argv[1:])
    rows = [r for r in rows if not want or r["name"] in want]
    rows.sort(key=lambda r: r["page"])          # one master in memory at a time
    target = None
    if PASS == 2:
        target = int(json.loads((W / "pad_target.json").read_text())["target"])
    logf = W / f"cut_log_pass{PASS}_w{os.environ.get('WORKER', '0')}.jsonl"
    with open(logf, "a") as fh:
        for r in rows:
            rec = run(r, target)
            fh.write(json.dumps(rec, default=int) + "\n"); fh.flush()
