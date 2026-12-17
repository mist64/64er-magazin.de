"""Reconstruction (holes_replay) vs the measure's own level_page() on a NONZERO-angle page.  Read-only."""
import os, sys, json, numpy as np
os.environ.setdefault("ISSUE", "8703")
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), "/Users/mist/Documents/git/64er-magazin.de/tools/img/scan2ocr/rules"]
os.chdir("/Users/mist/Documents/git/64er-magazin.de/tools/img/scan2ocr/rules")
import r005_masters_spread as m, holes_replay as H
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
p = int(sys.argv[1])
g = json.load(open(f"/Users/mist/DNB/8703/tmp/geometry/{p:03d}.json"))
angle, residual, full, img, notes = m.level_page(p)
del full
own = np.array(img).mean(2).astype(np.uint8)
f = Image.open(f"/Volumes/S/png/8703/{p:03d}.png").convert("RGB")
f = f.rotate(g["skew"]["angle"], resample=Image.BICUBIC, fillcolor=(0, 0, 0))
rec = np.array(f.reduce(m.SCAN_REDUCE)).mean(2).astype(np.uint8); del f
print(f"p{p:03d} stored angle {g['skew']['angle']:+.4f}  level_page angle {angle:+.4f}  notes {notes}")
print("shape", own.shape, rec.shape, "pixels differing:", int((own != rec).sum()), "max |diff|", int(np.abs(own.astype(int) - rec).max()))
