"""r005's fitted fold line must follow the clip's punch COLUMN, not the crowd of fragments around it (8703 LOG:690).

usage: ISSUE=8703 r005_fold_slope_check.py MODULE PAGE...

For each page: MODULE's fit_fold() replayed on the page's stored hole candidates (geometry/NNN.json "holes",
pure w.r.t. them), against the LOCATED COLUMN -- the punches found again in the pixels by the 8703 instrument
conjfold/holes_replay.py (the measure's own level_page, read-only), one per template slot, and a
least-squares line through them.  The quantity is max |fit - located| over the page height, in mm.
EXIT 1 if any page exceeds TOL_MM.

TOL_MM = 0.30, DECLARED BEFORE THE FIRST RUN from the record: good certified folds' located-minus-fit scatter
sd 0.09, range +-0.16 mm (LOG 8703 22:20), controls 025 0.00 and 107 0.08 over the height (22:35).
A page whose punches the instrument cannot locate (fewer than 3 slots: 040's dark photo edge) is reported
NOT MEASURABLE and does not count either way.

Recorded 2026-12-06 on 103 090 095 096 025 107: PLANT (r005 at 41408192): 1.21 0.78 1.02 0.65 0.00 0.08, EXIT 1.
CLEAN (the inlier fix): 0.43 0.44 0.59 0.24 0.00 0.08 under the first instrument (nearest blob per slot).
WITH THE FIXED INSTRUMENT (largest blob per slot): 0.11 0.11 0.59 0.24 0.00 0.08 -- 095 EXPECTED RED, EXIT 0;
the 0.43/0.44 on 103/090 were partly the instrument's own choice of a fragment.
PLANT (41408192) with the fixed instrument: 0.83 0.40 1.02 0.65 0.00 0.08, EXIT 1.
"""
import os, sys, json, importlib.util, numpy as np
from pathlib import Path
R = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(R / 'issue_instruments' / '8703' / 'conjfold'), str(R / 'rules')]
spec = importlib.util.spec_from_file_location('r005_under_test', sys.argv[1]); M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
import holes_replay as Hr
TOL_MM = 0.30; T = '/Users/mist/DNB/8703/tmp'; MM = M.MM; bad = 0
# KNOWN REDS, IN THE GATE AND NOT IN A COMMENT (control 2026-12-06): pages still over TOL_MM with the fix of
# 2026-12-06, the value then, and why.  An expected red within SLACK_MM of its value is reported and passes;
# one that gets WORSE fails; one that turns GREEN fails too, saying so, so this list cannot go stale.
SLACK_MM = 0.05
EXPECTED_RED = {
    95:  (0.59, "its bottom punch (slot 6, 1.693 mm across) is rejected by find_holes' HOLE_MAX_MM 1.5, so the "
                "line has five punches; a wider limit fixes 095 but lets 096 select a false column (LOG 8703 "
                "2026-12-06), so it is not taken"),
}
for p in map(int, sys.argv[2:]):
    g = json.load(open(f'{T}/geometry/{p:03d}.json')); w, h = g['sheet_px']; even = g['parity'] == 'even'
    f = M.fit_fold(g['holes'])
    if f is None: print(f'p{p:03d} no fold from the candidates'); continue
    dfit = lambda y: ((w - 1 - np.polyval(f['poly'], y * MM)) if even else np.polyval(f['poly'], y * MM)) / MM
    Hr.replay(M, p); B = Hr.LAST_BLOBS; best = []
    for y0 in np.arange(60.6, 64.61, 0.1):
        rows = [y0 + t for t in M.HOLE_TEMPLATE_MM]
        for c in np.arange(14.0, 27.01, 0.25):
            # THE PUNCH AT A SLOT IS THE LARGEST qualifying blob there, not the one nearest the row: nearest took a
            # 0.38 mm fragment at 103's slot 2 where the punch is 1.19 mm, so part of every residual was the
            # instrument's own choice (control 2026-12-06: fix the instrument before judging the fit by it).
            hit = [max((b for b in B if abs(b['d'] - c) < 1.0 and abs(b['y'] - r) < 1.0 and b['size'] >= 0.3 and b['dip'] > 60),
                       key=lambda b: (b['size'], -abs(b['y'] - r)), default=None) for r in rows]
            best.append((sum(x is not None for x in hit), -sum(abs(x['y'] - r) for x, r in zip(hit, rows) if x), hit))
    best.sort(key=lambda t: (t[0], t[1]), reverse=True)
    pts = np.array([(x['y'], x['d']) for x in best[0][2] if x])
    if len(pts) < 3: print(f'p{p:03d} NOT MEASURABLE ({len(pts)} slots located)'); continue
    k, c0 = np.polyfit(pts[:, 0], pts[:, 1], 1)
    yy = np.linspace(0, h / MM, 400); diff = np.array([dfit(y) for y in yy]) - (k * yy + c0)
    i = int(np.argmax(np.abs(diff))); v = abs(diff[i]); over = v > TOL_MM; verdict = '  OVER' if over else ''
    if p in EXPECTED_RED:
        was, why = EXPECTED_RED[p]
        if not over:
            verdict = f'  NOW GREEN (expected red {was:.2f}) -- remove it from EXPECTED_RED'; bad += 1
        elif v > was + SLACK_MM:
            verdict = f'  WORSE than its expected red {was:.2f}'; bad += 1
        else:
            verdict = f'  EXPECTED RED ({was:.2f}): {why}'
    else:
        bad += over
    print(f"p{p:03d} slots {len(pts)} | fit slope {np.degrees(np.arctan((dfit(200) - dfit(100)) / 100)):+.3f}, located {np.degrees(np.arctan(k)):+.3f} deg"
          f" | MAX |fit - located| {v:.2f} mm at y {yy[i]:.0f}{verdict} | fit n {f['n']} (stored holes {len(g['holes'])})", flush=True)
print('EXIT', int(bad > 0)); sys.exit(int(bad > 0))
