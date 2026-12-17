"""Which find_holes() test rejected 036's slots 1, 2, 5?  Replays the exact stages on the
measure input (levelled UNGRADED 600 dpi; 036's angle is 0.00, so = raw.reduce(4)).  Read-only."""
import os, sys, json, numpy as np
os.environ.setdefault("ISSUE", "8703")
sys.path.insert(0, "/Users/mist/Documents/git/64er-magazin.de/tools/img/scan2ocr/rules")
os.chdir("/Users/mist/Documents/git/64er-magazin.de/tools/img/scan2ocr/rules")
import r005_masters_spread as m
from PIL import Image
from scipy import ndimage as ND
Image.MAX_IMAGE_PIXELS = None
g = json.load(open("/Users/mist/DNB/8703/tmp/geometry/036.json"))
assert abs(g["skew"]["angle"]) < 1e-9
im = Image.open("/Volumes/S/png/8703/036.png").convert("RGB").reduce(m.SCAN_REDUCE)
rgb = np.array(im); gray = rgb.mean(2).astype(np.uint8)
h, w = gray.shape; MM = m.MM
band = int(m.HOLE_BAND_MM * MM); x0 = w - band
strip = gray[:, x0:].astype(np.float32)
local = ND.uniform_filter(strip, int(m.HOLE_BG_MM * MM) | 1)
dip = strip < local - m.HOLE_DIP; absd = strip < m.HOLE_ABS_MAX; dark = dip & absd
lab, n = ND.label(dark); OBJ = ND.find_objects(lab)
T = m.HOLE_TEMPLATE_MM; y0 = 62.6
for k, t in enumerate(T, 1):
    yc = (y0 + t) * MM; xc = w - 1 - 18.7 * MM - x0          # the column the three found ones sit in
    win = (slice(int(yc - 3 * MM), int(yc + 3 * MM)), slice(int(xc - 2.5 * MM), int(xc + 2.5 * MM)))
    s = strip[win]; mn = s.min(); iy, ix = np.unravel_index(s.argmin(), s.shape)
    py, px = win[0].start + iy, win[1].start + ix
    print(f"slot {k} (y {y0+t:.2f}): darkest {mn:.0f} at d {(w-1-(x0+px))/MM:.2f} y {py/MM:.2f}; local {local[py,px]:.0f} "
          f"dip {local[py,px]-strip[py,px]:.0f} (need >{m.HOLE_DIP}) abs<{m.HOLE_ABS_MAX}: {strip[py,px] < m.HOLE_ABS_MAX}")
    labs = set(np.unique(lab[win])) - {0}
    for L in labs:
        sl = OBJ[L - 1]
        hh, ww = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if max(hh, ww) / MM < 0.15:
            continue
        blob = (lab[sl] == L); fill = blob.sum() / (hh * ww); d = max(hh, ww) / MM
        cy, cx = ND.center_of_mass(blob)
        why = []
        if sl[1].start == 0 or sl[1].stop == band: why.append("touches band border")
        if d < m.HOLE_MIN_MM: why.append(f"size {d:.2f} < MIN {m.HOLE_MIN_MM}")
        if ww / MM > m.HOLE_MAX_MM: why.append(f"across {ww/MM:.2f} > {m.HOLE_MAX_MM}")
        if hh / MM > m.HOLE_LONG_MAX_MM: why.append(f"along {hh/MM:.2f} > {m.HOLE_LONG_MAX_MM}")
        if max(hh, ww) / max(min(hh, ww), 1) > m.HOLE_ASPECT_MAX: why.append(f"aspect {max(hh,ww)/max(min(hh,ww),1):.2f} > {m.HOLE_ASPECT_MAX}")
        if fill < m.HOLE_FILL_MIN: why.append(f"fill {fill:.2f} < {m.HOLE_FILL_MIN}")
        print(f"     blob d {(w-1-(x0+sl[1].start+cx))/MM:.2f} y {(sl[0].start+cy)/MM:.2f}: {hh/MM:.2f} along x {ww/MM:.2f} across, "
              f"fill {fill:.2f} -> {'KEPT' if not why else 'REJECTED: ' + '; '.join(why)}")
