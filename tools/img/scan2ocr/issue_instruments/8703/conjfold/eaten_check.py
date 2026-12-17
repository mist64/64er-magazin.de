"""Does the gutter mask (u |= beyond the fold LINE, FOLD_INSET 0) paint over this page's OWN ink?  Per row: own
ink nearest the REAL punch line (LSQ through the located slots) vs the line the cut would use (the fitted fold,
or for 097/098 the TAKEN fold from the conjugate, via r005_patched).  Read-only."""
import os, sys, json, numpy as np
os.environ.setdefault("ISSUE", "8703")
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), "/Users/mist/Documents/git/64er-magazin.de/tools/img/scan2ocr/rules"]
os.chdir("/Users/mist/Documents/git/64er-magazin.de/tools/img/scan2ocr/rules")
import r005_patched as m, holes_replay as H
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
T = "/Users/mist/DNB/8703/tmp"; MM = m.MM
TAKE = {97: 96, 98: 95, 86: 107, 76: 117, 36: 157, 129: 64}
for p in map(int, sys.argv[1:]):
    g = json.load(open(f"{T}/geometry/{p:03d}.json")); w, h = g["sheet_px"]; even = g["parity"] == "even"
    poly = g["fold"]["poly"]; src = "fitted"
    if p in TAKE:
        gq = json.load(open(f"{T}/geometry/{TAKE[p]:03d}.json")); poly = m.take_fold(g, gq)["poly"]; src = f"taken from p{TAKE[p]:03d}"
    xcut = lambda ypx: np.polyval(poly, ypx)
    H.replay(m, p); B = H.LAST_BLOBS; best = []
    for y0 in np.arange(60.6, 64.61, 0.1):
        rows = [y0 + t for t in m.HOLE_TEMPLATE_MM]
        for c in np.arange(14.0, 27.01, 0.25):
            hit = [min((b for b in B if abs(b["d"] - c) < 1.0 and abs(b["y"] - r) < 1.0 and b["size"] >= 0.3 and b["dip"] > 60),
                       key=lambda b: abs(b["y"] - r), default=None) for r in rows]
            best.append((sum(x is not None for x in hit), -sum(abs(x["y"] - r) for x, r in zip(hit, rows) if x), hit))
    best.sort(key=lambda t: (t[0], t[1]), reverse=True)
    pts = np.array([(x["y"], x["d"]) for x in best[0][2] if x]); cf = np.polyfit(pts[:, 0], pts[:, 1], 1)
    xreal = lambda ypx: (w - 1 - np.polyval(cf, ypx / MM) * MM) if even else np.polyval(cf, ypx / MM) * MM
    a = np.asarray(Image.open(f"{T}/sheets600/{p:03d}.png").convert("L"))
    holes = [(hx, hy, hd) for hx, hy, hd in g["fold"]["holes"]]
    eaten = []; inboard_max = 0; out_max = 0
    for ypx in range(int(5 * MM), h - int(5 * MM), 4):
        xr, xc = xreal(ypx), xcut(ypx)
        inb = (xr - xc) if even else (xc - xr)            # > 0: the cut line is INSIDE the page by this many px
        inboard_max = max(inboard_max, inb / MM); out_max = max(out_max, -inb / MM)
        if inb <= 0:
            continue
        lo, hi = (int(xc), int(xr)) if even else (int(xr), int(xc))
        seg = a[ypx, max(lo, 0):max(hi, 0)]
        # ignore the punch marks themselves (within 2.5 mm of a slot row)
        if any(abs(ypx - hy) < 2.5 * MM for _, hy, _ in holes): continue
        if (seg < 110).sum() >= 3:
            eaten.append((round(ypx / MM, 1), round(inb / MM, 2), int((seg < 110).sum())))
    print(f"p{p:03d} {g['parity']:4s} cut line {src}: inboard max {inboard_max:.2f} mm, outboard max {out_max:.2f} mm; "
          f"rows where the mask would paint OWN ink: {len(eaten)}" + (f" e.g. {eaten[:4]} ... {eaten[-2:]}" if eaten else ""))
