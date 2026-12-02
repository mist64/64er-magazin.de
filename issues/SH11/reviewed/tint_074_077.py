#!/usr/bin/env python3
"""074/077, paper tint in bands inside the page box: the before/after proof for regrade_074_077.py.

Definition as SH09 reviewed/colour-030-031.txt and SH10 reviewed/tint_023.py: paper = Rec.601 lum >= 185; a
paper pixel is TINTED if max-min of its RGB >= 6.  Bands 0-3 / 3-6 / 6-10 mm inside the box edge, 20 mm clear
of the corners, on all four edges (074 is a verso, fore edge LEFT; 077 a recto, fore edge RIGHT).
Usage: tint_074_077.py MASTER_PNG X0 Y0 X1 Y1   (the page box in that master's own frame).
  before: <tmp>/recovery/NNN.prefield/masters600/NNN.png with the hand box from regrade_074_077.py
  after : <tmp>/masters600/NNN.png with 0 0 page-px-1 (the master IS the box after the regrade)
"""
import sys
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
MM = 600 / 25.4
path = sys.argv[1]
x0, y0, x1, y1 = (int(v) for v in sys.argv[2:6])
a = np.array(Image.open(path).convert("RGB")).astype(np.int16)[y0:y1 + 1, x0:x1 + 1]
h, w, _ = a.shape
c = int(20 * MM)
lum = a @ np.array([0.299, 0.587, 0.114])
print(path, f"box {x0} {y0} {x1} {y1}")
for edge in ("left", "right", "top", "bottom"):
    cells = []
    for lo, hi in ((0, 3), (3, 6), (6, 10)):
        l, u = int(lo * MM), int(hi * MM)
        sl = {"left": (slice(c, h - c), slice(l, u)), "right": (slice(c, h - c), slice(w - u, w - l)),
              "top": (slice(l, u), slice(c, w - c)), "bottom": (slice(h - u, h - l), slice(c, w - c))}[edge]
        b, Lb = a[sl].reshape(-1, 3), lum[sl].ravel()
        p = b[Lb >= 185]
        if len(p) < 100:
            cells.append(f"{lo}-{hi} mm: paper {len(p) / len(b):5.1%} (no paper to judge)")
            continue
        t = (p.max(1) - p.min(1)) >= 6
        cells.append(f"{lo}-{hi} mm: paper {len(p) / len(b):5.1%} tinted {t.mean():5.1%} "
                     f"R-B {(p[:, 0] - p[:, 2]).mean():+5.1f}")
    print(f"{edge:6s} | " + " | ".join(cells))
