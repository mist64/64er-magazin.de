"""LIGHT-on-dark punch column for a page whose artwork covers the hole band (p001, the polarity class).
Same measure input as holes_replay v2 (r005's own level_page, grey = rgb.mean), same band, same size/aspect
gates as find_holes -- but the dip is INVERTED: strip > local + HOLE_DIP on a dark surround.  NEW VARIANT,
read-only; validated on the page's own six template rows before any number is used."""
import os, sys, json, numpy as np
from scipy import ndimage as ND
os.environ.setdefault("ISSUE", "8703")
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), "/Users/mist/Documents/git/64er-magazin.de/tools/img/scan2ocr/rules"]
os.chdir("/Users/mist/Documents/git/64er-magazin.de/tools/img/scan2ocr/rules")
import r005_masters_spread as m
T = "/Users/mist/DNB/8703/tmp"; MM = m.MM
p = int(sys.argv[1])
g = json.load(open(f"{T}/geometry/{p:03d}.json")); w, h = g["sheet_px"]; even = g["parity"] == "even"
angle, _r, full, img, _n = m.level_page(p); del full
assert abs(angle - g["skew"]["angle"]) < 1e-9
gray = np.array(img).mean(2).astype(np.float32)
band = int(m.HOLE_BAND_MM * MM); x0 = w - band if even else 0
strip = gray[:, x0:x0 + band]
local = ND.uniform_filter(strip, int(m.HOLE_BG_MM * MM) | 1)
light = (strip > local + m.HOLE_DIP) & (local < 255 - m.HOLE_ABS_MAX)      # bright on a DARK surround
lab, n = ND.label(light); B = []
for i, sl in enumerate(ND.find_objects(lab), 1):
    hh, ww = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
    size = max(hh, ww) / MM
    if size < 0.3 or size > 6: continue
    blob = lab[sl] == i; cy, cx = ND.center_of_mass(blob)
    X = x0 + sl[1].start + cx; Y = sl[0].start + cy
    iy, ix = int(round(Y)), int(round(X - x0))
    B.append({"d": ((w - 1 - X) if even else X) / MM, "y": Y / MM, "size": size, "rise": float(strip[iy, ix] - local[iy, ix]),
              "aspect": max(hh, ww) / max(min(hh, ww), 1), "fill": blob.sum() / (hh * ww)})
best = []
Y0S = np.arange(float(os.environ.get("Y0LO", 60.6)), float(os.environ.get("Y0HI", 64.61)), 0.1)
for y0 in Y0S:
    rows = [y0 + t for t in m.HOLE_TEMPLATE_MM]
    for c in np.arange(10.0, 28.01, 0.25):
        hit = [min((b for b in B if abs(b["d"] - c) < 1.0 and abs(b["y"] - r) < 1.0), key=lambda b: abs(b["y"] - r), default=None) for r in rows]
        best.append((sum(x is not None for x in hit), -sum(abs(x["y"] - r) for x, r in zip(hit, rows) if x), c, y0, hit))
best.sort(key=lambda t: (t[0], t[1]), reverse=True)
k, _, c, y0, hit = best[0]
ds = [x["d"] for x in hit if x]
fit = m.fold_mid_x(g); dfit = ((w - 1 - fit) if even else fit) / MM
print(f"p{p:03d} light blobs {len(B)} | best column: {k}/6 slots at y0 {y0:.1f}, d median {np.median(ds):.2f} mean {np.mean(ds):.2f}"
      f" | per slot {[None if x is None else (round(x['d'], 2), round(x['y'] - r, 2), round(x['size'], 2), round(x['rise'])) for x, r in zip(hit, [y0 + t for t in m.HOLE_TEMPLATE_MM])]}"
      f" | current fold ({g['fold']['source']}) d {dfit:.2f}")
if len(ds) >= 3:
    cf = np.polyfit([x["y"] for x in hit if x], ds, 1)
    print(f"   LSQ column line: d(y) = {cf[1]:.2f} + {cf[0]:+.4f}*y ; at h/2 {np.polyval(cf, h / 2 / MM):.2f} mm")
