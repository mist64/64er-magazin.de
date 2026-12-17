"""Control 22:25 asks 1 and 3: per page, a LEAST-SQUARES line through the six located punches (d vs y, with SE),
the fitted fold line, and max |fit - located| over the page height; plus the inner margin (first own ink from
the REAL punch line inward) on the levelled sheet.  Read-only."""
import os, sys, json, numpy as np
os.environ.setdefault("ISSUE", "8703")
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), "/Users/mist/Documents/git/64er-magazin.de/tools/img/scan2ocr/rules"]
os.chdir("/Users/mist/Documents/git/64er-magazin.de/tools/img/scan2ocr/rules")
import r005_masters_spread as m, holes_replay as H
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
T = "/Users/mist/DNB/8703/tmp"; MM = m.MM
for p in map(int, sys.argv[1:]):
    g = json.load(open(f"{T}/geometry/{p:03d}.json")); w, h = g["sheet_px"]; even = g["parity"] == "even"
    dfit = lambda y: ((w - 1 - np.polyval(g["fold"]["poly"], y * MM)) if even else np.polyval(g["fold"]["poly"], y * MM)) / MM
    H.replay(m, p); B = H.LAST_BLOBS; best = []
    centre = dfit(h / 2 / MM)
    for y0 in np.arange(60.6, 64.61, 0.1):
        rows = [y0 + t for t in m.HOLE_TEMPLATE_MM]
        for c in np.arange(14.0, 27.01, 0.25):
            hit = [min((b for b in B if abs(b["d"] - c) < 1.0 and abs(b["y"] - r) < 1.0 and b["size"] >= 0.3 and b["dip"] > 60),
                       key=lambda b: abs(b["y"] - r), default=None) for r in rows]
            best.append((sum(x is not None for x in hit), -sum(abs(x["y"] - r) for x, r in zip(hit, rows) if x), hit))
    best.sort(key=lambda t: (t[0], t[1]), reverse=True)
    pts = np.array([(x["y"], x["d"]) for x in best[0][2] if x])
    ys, ds = pts[:, 0], pts[:, 1]; n = len(ys); ym = ys.mean()
    X = np.c_[np.ones(n), ys - ym]; coef, res, *_ = np.linalg.lstsq(X, ds, rcond=None)
    resid = ds - X @ coef; s2 = (resid @ resid) / max(n - 2, 1); cov = s2 * np.linalg.inv(X.T @ X)
    yy = np.linspace(0, h / MM, 400)
    loc = coef[0] + coef[1] * (yy - ym); fit = np.array([dfit(y) for y in yy]); diff = fit - loc
    se = np.sqrt(cov[0, 0] + (yy - ym) ** 2 * cov[1, 1])
    i = np.argmax(np.abs(diff))
    slope_deg = np.degrees(np.arctan(coef[1])); slope_se = np.degrees(np.sqrt(cov[1, 1]))
    fit_slope = np.degrees(np.arctan((dfit(200) - dfit(100)) / 100))
    # inner margin: first own ink (lum < 128) inward from the LOCATED line, per row, over the type area
    a = np.asarray(Image.open(f"{T}/sheets600/{p:03d}.png").convert("L"))
    marg = []
    for y in np.arange(30, h / MM - 30, 2.0):
        dl = coef[0] + coef[1] * (y - ym); xr = int(round((w - 1 - dl * MM) if even else dl * MM))
        row = a[int(y * MM)]
        seg = row[:xr][::-1] if even else row[xr:]
        k = np.argmax(seg < 128) if (seg < 128).any() else None
        if k is not None: marg.append(k / MM)
    marg = np.array(marg)
    print(f"p{p:03d} {g['parity']:4s} n_slots {n} | located slope {slope_deg:+.3f} +- {slope_se:.3f} deg, fit slope {fit_slope:+.3f}, "
          f"mismatch {fit_slope - slope_deg:+.3f} | fit-located: at h/2 {np.interp(h / MM / 2, yy, diff):+.2f}, "
          f"MAX |.| {abs(diff[i]):.2f} mm at y {yy[i]:.0f} (SE there {se[i]:.2f}) | slot resid sd {np.sqrt(s2):.2f} | "
          f"inner margin from the real fold: p5 {np.percentile(marg, 5):.1f} p50 {np.median(marg):.1f} mm (min {marg.min():.1f})")
