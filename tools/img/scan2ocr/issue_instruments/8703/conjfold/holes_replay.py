"""Replay r005's find_holes() on ONE page's exact measure input and say, per template slot, which test
kept or rejected the blob nearest the slot.  Read-only (raw from png/, nothing written).

The measure input is the levelled UNGRADED 600 dpi sheet, obtained by CALLING r005's own level_page()
(v2; never reconstructed) and measure_geometry's grey (rgb.mean(2) as uint8).  sheets600/ is the GRADED
render and is NOT that input.  Peak RSS: level_page's, several GiB.
"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ND

Image.MAX_IMAGE_PIXELS = None
T = "/Users/mist/DNB/8703/tmp"


def replay(m, page, y0=62.60, col_mm=None):
    """m: the imported r005_masters_spread module.  Returns a list of per-slot dicts."""
    g = json.load(open(f"{T}/geometry/{page:03d}.json"))
    # v2 (control 19:40): NO RECONSTRUCTION.  The measure's own level_page() -- skew, refusal, re-level and
    # all -- then measure_geometry's own grey.  Exact by construction.  (v1's rotate-and-reduce was checked
    # against it on p096, angle +0.30: 0 of 39 M pixels differ -- but a re-levelled or refused page would
    # have needed its own proof, and this needs none.)
    angle, _res, full, img, _notes = m.level_page(page)
    del full
    if abs(angle - g["skew"]["angle"]) > 1e-9:
        raise RuntimeError(f"level_page angle {angle} != stored {g['skew']['angle']}")
    gray = np.array(img).mean(2).astype(np.uint8)
    h, w = gray.shape; MM = m.MM; par = g["parity"]
    band = int(m.HOLE_BAND_MM * MM); x0 = w - band if par == "even" else 0
    strip = gray[:, x0:x0 + band].astype(np.float32)
    local = ND.uniform_filter(strip, int(m.HOLE_BG_MM * MM) | 1)
    dark = (strip < local - m.HOLE_DIP) & (strip < m.HOLE_ABS_MAX)
    lab, n = ND.label(dark); obj = ND.find_objects(lab)
    dist = lambda xs: (w - 1 - (x0 + xs)) / MM if par == "even" else (x0 + xs) / MM
    blobs = []
    for i, sl in enumerate(obj, 1):
        if sl is None:
            continue
        hh, ww = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        blob = lab[sl] == i; cy, cx = ND.center_of_mass(blob)
        cyy, cxx = sl[0].start + cy, sl[1].start + cx
        why = []
        if sl[1].start == 0 or sl[1].stop == band: why.append("band border")
        d = max(hh, ww) / MM
        if d < m.HOLE_MIN_MM: why.append(f"size {d:.2f}<{m.HOLE_MIN_MM}")
        if ww / MM > m.HOLE_MAX_MM: why.append(f"across {ww / MM:.2f}>{m.HOLE_MAX_MM}")
        if hh / MM > m.HOLE_LONG_MAX_MM: why.append(f"along {hh / MM:.2f}>{m.HOLE_LONG_MAX_MM}")
        asp = max(hh, ww) / max(min(hh, ww), 1)
        if asp > m.HOLE_ASPECT_MAX: why.append(f"aspect {asp:.2f}>{m.HOLE_ASPECT_MAX}")
        fill = blob.sum() / (hh * ww)
        if fill < m.HOLE_FILL_MIN: why.append(f"fill {fill:.3f}<{m.HOLE_FILL_MIN}")
        iy, ix = int(round(cyy)), int(round(cxx))
        blobs.append({"d": dist(cxx), "y": cyy / MM, "along": hh / MM, "across": ww / MM, "size": d,
                      "aspect": asp, "fill": fill, "dip": float(local[iy, ix] - strip[iy, ix]),
                      "verdict": "KEPT" if not why else "REJECTED " + "; ".join(why)})
    # the column: the median d of KEPT blobs within 1.5 mm of a template row, else the caller's
    global LAST_BLOBS; LAST_BLOBS = blobs
    rows = [y0 + t for t in m.HOLE_TEMPLATE_MM]
    kept_on_rows = [b["d"] for b in blobs if b["verdict"] == "KEPT" and min(abs(b["y"] - r) for r in rows) < 1.5]
    col = col_mm if col_mm is not None else (float(np.median(kept_on_rows)) if kept_on_rows else None)
    out = []
    for k, r in enumerate(rows, 1):
        near = [b for b in blobs if abs(b["y"] - r) < 2.5 and b["size"] >= 0.3
                and (col is None or abs(b["d"] - col) < 1.5)]
        if not near:
            out.append({"slot": k, "row_y": r, "blob": None}); continue
        b = min(near, key=lambda b: abs(b["y"] - r) + (0 if col is None else abs(b["d"] - col)))
        out.append({"slot": k, "row_y": r, "blob": b})
    return col, out


def fmt(col, out):
    s = [f"column d {col:.2f}" if col is not None else "column ?"]
    for o in out:
        b = o["blob"]
        if b is None:
            s.append(f"s{o['slot']} no dark blob within 2.5 mm"); continue
        s.append(f"s{o['slot']} d {b['d']:.2f} dy {b['y'] - o['row_y']:+.2f} {b['along']:.2f}x{b['across']:.2f} "
                 f"fill {b['fill']:.3f} asp {b['aspect']:.2f} dip {b['dip']:.0f} {b['verdict']}")
    return " | ".join(s)


if __name__ == "__main__":
    os.environ.setdefault("ISSUE", "8703")
    sys.path.insert(0, "/Users/mist/Documents/git/64er-magazin.de/tools/img/scan2ocr/rules")
    os.chdir("/Users/mist/Documents/git/64er-magazin.de/tools/img/scan2ocr/rules")
    import r005_masters_spread as m
    for p in map(int, sys.argv[1:]):
        print(f"p{p:03d}", fmt(*replay(m, p)))
