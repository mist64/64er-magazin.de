"""Settle the deskew sign on PIXELS, independent of any fold fit.
Files N and 193-N are crops of one raw scan with 4000 raw px (1000 px at 600 dpi) of overlap; each is
levelled by PIL rotate(angle) about its own centre.  Map points of p's levelled sheet into q's levelled
sheet under SIGN=+1 and -1 and see which one lands the same picture (NCC of 61x61 patches, +-6 px search)."""
import json, sys, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
T = "/Users/mist/DNB/8703/tmp"; OV = 1000

def R(x, y, cx, cy, deg, s):
    t = np.radians(deg) * s
    return cx + (x - cx) * np.cos(t) + (y - cy) * np.sin(t), cy - (x - cx) * np.sin(t) + (y - cy) * np.cos(t)

def to_q(x, y, gp, gq, s):
    wp, hp = gp["sheet_px"]; wq, hq = gq["sheet_px"]
    # un-level p (rotate by -angle_p), shift raw, level q
    xr, yr = R(x, y, wp / 2, hp / 2, -gp["skew"]["angle"], s)
    xr = xr - (wp - OV) if gp["parity"] == "even" else xr + (wq - OV)
    return R(xr, yr, wq / 2, hq / 2, gq["skew"]["angle"], s)

def ncc(a, b):
    a = a - a.mean(); b = b - b.mean(); d = np.sqrt((a * a).sum() * (b * b).sum())
    return (a * b).sum() / d if d else 0

p, q = int(sys.argv[1]), int(sys.argv[2])
gp, gq = (json.load(open(f"{T}/geometry/{k:03d}.json")) for k in (p, q))
A = np.asarray(Image.open(f"{T}/sheets600/{p:03d}.png").convert("L"), float)
B = np.asarray(Image.open(f"{T}/sheets600/{q:03d}.png").convert("L"), float)
wp = gp["sheet_px"][0]
xs = np.linspace(wp - OV + 150, wp - 150, 4) if gp["parity"] == "even" else np.linspace(150, OV - 150, 4)
ys = np.linspace(600, A.shape[0] - 600, 9)
print(f"p{p:03d} angle {gp['skew']['angle']:+.2f}  p{q:03d} angle {gq['skew']['angle']:+.2f}  diff {gq['skew']['angle']-gp['skew']['angle']:+.2f}")
for s in (+1, -1):
    off = []; cs = []
    for x in xs:
        for y in ys:
            if A[int(y)-30:int(y)+31, int(x)-30:int(x)+31].std() < 8:
                continue
            X, Y = to_q(x, y, gp, gq, s); X, Y = int(round(X)), int(round(Y))
            pa = A[int(y)-30:int(y)+31, int(x)-30:int(x)+31]
            best = (-2, 0, 0)
            for dy in range(-6, 7):
                for dx in range(-6, 7):
                    pb = B[Y+dy-30:Y+dy+31, X+dx-30:X+dx+31]
                    if pb.shape == pa.shape:
                        c = ncc(pa, pb); best = max(best, (c, dx, dy))
            cs.append(best[0]); off.append((best[1], best[2], y))
    off = np.array(off)
    # vertical offset varying with x/y is the rotation mismatch; report mean |offset| and its trend in y
    print(f" SIGN {s:+d}: patches {len(cs)}  NCC median {np.median(cs):.3f}  |dx| mean {np.abs(off[:,0]).mean():.2f}  |dy| mean {np.abs(off[:,1]).mean():.2f} px"
          f"  dx-vs-y slope {np.polyfit(off[:,2], off[:,0], 1)[0]*1000:+.3f} px/1000px")
