"""Round-trip: un-level p's slot inliers with _level_rot, draw them as dots on a blank 2400 dpi canvas of the
raw's size, push the canvas through level_page's OWN transform (PIL rotate(angle, BICUBIC, black fill),
reduce(SCAN_REDUCE)), and compare the dots' centroids with the stored levelled coordinates.  Read-only."""
import os, sys, json, numpy as np
os.environ.setdefault("ISSUE", "8703")
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), "/Users/mist/Documents/git/64er-magazin.de/tools/img/scan2ocr/rules"]
os.chdir("/Users/mist/Documents/git/64er-magazin.de/tools/img/scan2ocr/rules")
import r005_patched as m
from PIL import Image, ImageDraw
from scipy import ndimage as ND
Image.MAX_IMAGE_PIXELS = None
p = int(sys.argv[1]); g = json.load(open(f"/Users/mist/DNB/8703/tmp/geometry/{p:03d}.json"))
w, h = g["sheet_px"]; a = g["skew"]["angle"]; R = m.SCAN_REDUCE
W, H = Image.open(f"/Volumes/S/png/8703/{p:03d}.png").size
print("raw", (W, H), "sheet", (w, h), "raw/R", (W / R, H / R))
holes = g["fold"]["holes"]
raw600 = [m._level_rot(hx, hy, w, h, -a) for hx, hy, _ in holes]
canvas = Image.new("L", (W, H), 0); d = ImageDraw.Draw(canvas); r = 24
for x, y in raw600:
    X, Y = (x + 0.5) * R - 0.5, (y + 0.5) * R - 0.5          # 600-px centre -> 2400-px centre
    d.ellipse((X - r, Y - r, X + r, Y + r), fill=255)
lev = np.array(canvas.rotate(a, resample=Image.BICUBIC, fillcolor=0).reduce(R), float)
lab, n = ND.label(lev > 20); cms = ND.center_of_mass(lev, lab, range(1, n + 1))
errs = []
for (hx, hy, _), _r in zip(holes, raw600):
    cy, cx = min(cms, key=lambda c: (c[0] - hy) ** 2 + (c[1] - hx) ** 2)
    errs.append(((cx - hx), (cy - hy)))
e = np.array(errs)
print(f"p{p:03d} angle {a:+.2f}: {len(holes)} holes, {n} dots; round-trip error dx max {np.abs(e[:,0]).max():.3f} "
      f"dy max {np.abs(e[:,1]).max():.3f} px (600 dpi) = {np.abs(e).max() / m.MM:.4f} mm")
