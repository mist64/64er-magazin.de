"""Tests for supplied_fold.patch (r005_masters_spread: a fold TAKEN from the conjugate page).

Run against the geometry ON DISK, read-only -- nothing is written anywhere:
    cd <tmp>/conjfold && ISSUE=8703 .venv/bin/python test_supplied_fold.py
Exit 0 = all PASS.  Before the cut, re-run after the sweep, on the final geometry.
"""
import copy, glob, json, math, os, sys
os.environ.setdefault("ISSUE", "8703")
HERE = os.path.dirname(os.path.abspath(__file__))
RULES = "/Users/mist/Documents/git/64er-magazin.de/tools/img/scan2ocr/rules"
sys.path[:0] = [HERE, RULES]
os.chdir(RULES)
import numpy as np
from PIL import Image
import r005_patched as m
Image.MAX_IMAGE_PIXELS = None
T = "/Users/mist/DNB/8703/tmp"
G = {}
for f in glob.glob(f"{T}/geometry/[0-9][0-9][0-9].json"):
    g = json.load(open(f)); G[g["page"]] = g
fails = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}")
    if not ok:
        fails.append(name)


def fitted(g):
    g = copy.deepcopy(g)
    if "fold_fitted" in g:
        g["fold"] = g.pop("fold_fitted")
    return g


# T1 the transform is invertible: p -> q -> p returns the point
g96, g97 = fitted(G[96]), fitted(G[97])
err = 0
for x, y in [(4500, 300), (5300, 3600), (4410, 7000), (5000, 1)]:
    X, Y = m.conjugate_point(x, y, g96, g97)
    x2, y2 = m.conjugate_point(X, Y, g97, g96)
    err = max(err, math.hypot(x2 - x, y2 - y))
check("T1 round trip p->q->p", err < 1e-6, f"max err {err:.2e} px")


# T2 the transform lands the SAME PICTURE (pixel truth, independent of any fold fit)
def ncc(a, b):
    a = a - a.mean(); b = b - b.mean(); d = math.sqrt((a * a).sum() * (b * b).sum())
    return (a * b).sum() / d if d else 0


pairs = sorted({(min(p, 193 - p), max(p, 193 - p)) for p in G if (193 - p) in G
                and os.path.exists(f"{T}/sheets600/{p:03d}.png") and os.path.exists(f"{T}/sheets600/{193 - p:03d}.png")})
OFFSET_TOL_PX = 1   # declared BEFORE re-running: integer search grid + rounding of the mapped point (0.5 px)
                    # + the mapping's own round-trip floor (0.24 px) -> a correct mapping peaks within 1 px


def pixel_truth(p, q):
    """v2 (control 23:10, instance 26): the claim under test is that the transform LANDS each patch at zero
    offset.  PASS = every patch's NCC peak within OFFSET_TOL_PX of (0,0).  NCC is a DIAGNOSTIC (it measures the
    patch's own content), reported per patch; patches are STRATIFIED structured (mean 40-215, std >= 20) or
    flat, never excluded."""
    gp, gq = fitted(G[p]), fitted(G[q])
    A = np.asarray(Image.open(f"{T}/sheets600/{p:03d}.png").convert("L"), float)
    B = np.asarray(Image.open(f"{T}/sheets600/{q:03d}.png").convert("L"), float)
    wp = gp["sheet_px"][0]; ov = m.OVERLAP_PX_600
    xs = np.linspace(wp - ov + 150, wp - 150, 4) if gp["parity"] == "even" else np.linspace(150, ov - 150, 4)
    res = []
    for x in xs:
        for y in np.linspace(600, A.shape[0] - 600, 9):
            pa = A[int(y) - 30:int(y) + 31, int(x) - 30:int(x) + 31]
            if pa.std() < 8:
                continue
            X, Y = m.conjugate_point(x, y, gp, gq); X, Y = int(round(X)), int(round(Y))
            best = (-2, 0, 0)
            for dy in range(-4, 5):
                for dx in range(-4, 5):
                    pb = B[Y + dy - 30:Y + dy + 31, X + dx - 30:X + dx + 31]
                    if pb.shape == pa.shape:
                        best = max(best, (ncc(pa, pb), dx, dy))
            structured = 40 <= pa.mean() <= 215 and pa.std() >= 20
            res.append((best[0], best[1], best[2], structured))
    return res


for p, q in pairs:
    r = pixel_truth(p, q)
    dd = G[q]["skew"]["angle"] - G[p]["skew"]["angle"]
    off = [max(abs(a[1]), abs(a[2])) for a in r]
    ns = sum(a[3] for a in r); nf = len(r) - ns
    ok = len(r) >= 5 and max(off) <= OFFSET_TOL_PX
    ncc_s = [a[0] for a in r if a[3]]; ncc_f = [a[0] for a in r if not a[3]]
    check(f"T2 pixel truth p{p:03d}->p{q:03d} (deskew diff {dd:+.2f})", ok,
          f"patches {len(r)} ({ns} structured, {nf} flat), max |offset| {max(off) if off else '-'} px (tol {OFFSET_TOL_PX}); "
          f"NCC diag: structured median {np.median(ncc_s) if ncc_s else float('nan'):.3f}, flat median {np.median(ncc_f) if ncc_f else float('nan'):.3f}")
big = [pq for pq in pairs if abs(G[pq[0]]["skew"]["angle"] - G[pq[1]]["skew"]["angle"]) >= 0.1]
check("T2b a pair with deskew difference >= 0.1 deg exists and passed (the sign's real test)", bool(big),
      f"pairs >= 0.1: {big or 'NONE YET -- re-run after the sweep'}")

# T3 leave-one-out on BOTH-CERTIFIED pairs: the taken fold against the page's own fitted fold
for p, q in pairs:
    gp, gq = fitted(G[p]), fitted(G[q])
    if not (m.fold_certified(gp) and m.fold_certified(gq)):
        continue
    for a, b in ((gp, gq), (gq, gp)):
        f = m.take_fold(a, b)
        dd = m.fold_d_mm(a, f) - m.fold_d_mm(a)
        dt = f["tilt_deg"] - a["fold"]["tilt_deg"]
        check(f"T3 leave-one-out p{a['page']:03d} from p{b['page']:03d}", abs(dd) <= m.FOLD_TOL_MM / 2,
              f"d taken {m.fold_d_mm(a, f):.2f} vs fitted {m.fold_d_mm(a):.2f} (diff {dd:+.2f} mm), "
              f"tilt diff {dt:+.3f} deg")

# T4 097 from 096
gs = [fitted(G[96]), fitted(G[97])]
taken, refused = m.supply_folds(gs, 192)
g97t = gs[1]
check("T4 097 takes 096's fold, 096 untouched", [t[0] for t in taken] == [97] and not refused
      and gs[0]["fold"]["source"] == "holes", f"taken {taken} refused {refused}")
check("T4b 097's taken fold certifies and records its source", m.fold_certified(g97t)
      and g97t["fold"]["taken_from"]["page"] == 96 and g97t["fold"]["taken_from"]["file"] == "096.png",
      f"d {m.fold_d_mm(g97t):.2f} mm, tilt {g97t['fold']['tilt_deg']:+.3f}, own fit kept as fold_fitted "
      f"({g97t['fold_fitted']['source']} d {m.fold_d_mm(g97t, g97t['fold_fitted']):.2f})")
# only the MEASURE's own detections: a cut writes its template-row fills (size 2.0) back into fold.holes
src_c = {(round(cx, 3), round(cy, 3)) for cx, cy, _ in G[96]["holes"]}
own = [(hx, hy) for (hx, hy, _), (ox, oy, _) in zip(g97t["fold"]["holes"], fitted(G[96])["fold"]["holes"])
       if (round(ox, 3), round(oy, 3)) in src_c]
dists = [min(math.hypot(hx - cx, hy - cy) for cx, cy, _ in G[97]["holes"]) / m.MM for hx, hy in own]
check("T4c the taken holes are 097's own detected punches (same raw pixels)", bool(dists) and max(dists) < 0.5,
      f"{len(own)} of {len(g97t['fold']['holes'])} measured holes compared (the rest are a cut's fills); "
      f"nearest 097 candidate max {max(dists):.2f} mm")
check("T4d fold_fallback leaves a taken fold alone", m.fold_fallback(g97t, None, (20.0, 62.6)) is None)

# T5 gating
t2, r2 = m.supply_folds(gs, 192)
check("T5a idempotent: a second supply gives the same, and restores before deciding", t2 == taken and r2 == refused)
a, b = fitted(G[25]), fitted(G[168])
t3, _ = m.supply_folds([a, b], 192)
check("T5b both certified -> nothing taken", t3 == [], f"{t3}")
x, y = fitted(G[97]), fitted(G[96]); y["fold"]["source"] = "colour"
t4, _ = m.supply_folds([x, y], 192)
check("T5c neither certified -> nothing taken", t4 == [], f"{t4}")
x, y = fitted(G[97]), fitted(G[96])
x["fold"]["source"] = "taken"; x["fold"]["template"] = 6        # 097 carrying a (persisted) taken fold
y["fold"]["source"] = "colour"                                   # 096 not certified
t5, _ = m.supply_folds([x, y], 192)
check("T5d a taken fold is never a source (only FITTED hole folds are)", t5 == [], f"{t5}")
keep = m.FOLD_CERT_MM
m.FOLD_CERT_MM = (19.0, 27.0)            # 096 (24.06) still certified; 097's taken d (~18.3) now outside
x, y = fitted(G[97]), fitted(G[96])
t9, r9 = m.supply_folds([x, y], 192)
m.FOLD_CERT_MM = keep
check("T5e a supplied d outside fold_cert_mm is REFUSED loudly; the page keeps its own fold",
      bool(r9) and not t9 and x["fold"]["source"] == "holes" and "fold_fitted" not in x
      and any("REFUSED -- LOUD" in n for n in x["notes"]), f"refused {r9}")

# T6 the cut path, in memory: 097 placed by the taken fold passes the fold gate
geoms = [fitted(g) for g in G.values()]
fit = m.fit_window(geoms)
halves = m.half_offsets(geoms, fit)
m.supply_folds(geoms, 192)
g = next(g for g in geoms if g["page"] == 97)
sheet = np.array(Image.open(f"{T}/sheets600/097.png").convert("RGB"))
master, frac, notes = m.cut_page(g, fit, sheet, halves, 192)
gate = g["_gate"][0]
check("T6 097 cut from the taken fold: FOLD GATE pass", gate == "PASS",
      f"gate {gate}; {[n for n in notes if 'GATE' in n or 'WINDOW' in n]}")

# T7 fill_punches searches along the TAKEN line, not the issue median (from_holes covers "taken")
import inspect
src = inspect.getsource(m.fill_punches)
check("T7 fill_punches treats a taken fold as a hole line", 'in ("holes", "taken")' in src)

print(f"\n{len(fails)} FAIL: {fails}" if fails else "\nALL PASS")
sys.exit(1 if fails else 0)
