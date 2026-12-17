"""r005 PUNCH COVERAGE (control 2026-12-08): every declared tear pixel lies inside its hole's paint, and is white.

usage: r005_punch_cover_check.py MASTERS600 [NULL_PAGE]

The other punch gate (r005_punch_fill_check.py) asserts CONTAINMENT: the paint changes nothing but the hole. This one
asserts COVERAGE, the direction no gate tested (HARVEST 2026-12-08, "a gate that tests one direction of a repair will
pass a repair that does nothing"): 082 was re-cut under every containment assertion and still showed a tip of tear
beside its disc, as did 049, 081, 097, 098 and, by one pixel, 050.

The tear is DECLARED (reviewed/r005-punch-tear.txt: the pixels a look named as tear in the raw), so the gate asserts
what the declaration states and invents no predicate.

ASSERTED:
  - every declared hole has a declared tear, and every declared tear a hole;
  - FORMULA: a disc's r = max(d/2, 1.0) + 0.4 mm rounded up to 0.01, d = 2 x the tear's farthest pixel from the
    declared centre (a `shape` hole has no r);
  - COVERAGE OF THE DECLARATION: every tear pixel is inside the paint r005's own apply_punch_fill produces;
  - COVERAGE IN THE ARTEFACT: every tear pixel is 255 in the live master;
  - PLANT: the disc hole with the largest tear is shrunk to (its tear's reach - 0.3 mm). Its paint must differ from the
    clean paint (the plant landed), and the coverage assertion must FAIL for it;
  - NULL 153: the hole whose tear sits on a printed panel. Its paint is exactly the declared 1.40 mm disc and grows
    over nothing beyond it. NULL_PAGE (default 051), a page not in the file: apply_punch_fill changes nothing.

RECORDED RUNS (2026-12-08):
  - THE REAL RED, the drafted declaration against the live masters BEFORE the re-cut: EXIT 1. Every tear px is inside
    its new paint and every r matches the formula; but in the live masters, tear px not white: 049 789, 081 103,
    082 53, 097 5, 050 1. PLANT (063 shrunk to 2.41 mm, tear reach 2.71): landed, 49 tear px outside the planted
    paint. NULL 153: the paint is the 1.40 mm disc exactly (3433 px). NULL 051 byte-identical.
  - AFTER the re-cut of the twelve (63acbee9; census/apply/apply_tear.py): EXIT 0 on the live masters -- 0 tear px
    outside any paint, 0 not white, on all 19; the PLANT and both NULLs as above.
"""
import sys, math
from pathlib import Path
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
masters = Path(sys.argv[1]); null_page = int(sys.argv[2]) if len(sys.argv) > 2 else 51
RULES = Path(__file__).resolve().parents[1] / 'rules'; sys.path.insert(0, str(RULES))
import r005_masters_spread as M
MM = M.MM; bad = []
rec = M.punch_fill_record(); tears = M.punch_tear_record()
assert rec, 'r005-punch-fill.txt is empty or missing'
holes = {(P, h): (x, y, r) for P, v in rec.items() for x, y, r, row, h in v}
if set(holes) != set(tears):
    bad.append(f'holes without a tear {sorted(set(holes) - set(tears))}; tears without a hole {sorted(set(tears) - set(holes))}')
def paint(P, radius=None):
    W, H = Image.open(masters / f'{P:03d}.png').size
    z = np.zeros((H, W, 3), np.uint8)
    return (M.apply_punch_fill(z, P, rec, radius=radius)[0] == 255).all(2)
def reach(P, h):
    x, y, _ = holes[(P, h)]; t = tears[(P, h)]
    return float(np.hypot(t[:, 0] - x, t[:, 1] - y).max()) / MM
masks = {}
for P in sorted(rec):
    masks[P] = paint(P); live = np.asarray(Image.open(masters / f'{P:03d}.png').convert('RGB'))
    for x, y, r, row, h in rec[P]:
        t = tears.get((P, h))
        if t is None: continue
        dm = reach(P, h)
        if r is not None:
            want = math.ceil((max(dm, 1.0) + 0.4) * 100 - 1e-9) / 100
            if abs(r - want) > 0.005: bad.append(f'{P:03d} hole {h}: r {r} but the formula gives {want} (tear reach {dm:.3f} mm)')
        outside = int((~masks[P][t[:, 1], t[:, 0]]).sum())
        notwhite = int((live[t[:, 1], t[:, 0]] != 255).any(1).sum())
        print(f'{P:03d} hole {h}: tear {len(t)} px, reach {dm:.2f} mm, paint {"shape" if r is None else f"r {r}"} | '
              f'tear px OUTSIDE the paint {outside} | tear px NOT WHITE in the live master {notwhite}', flush=True)
        if outside: bad.append(f'{P:03d} hole {h}: {outside} declared tear px outside the paint')
        if notwhite: bad.append(f'{P:03d} hole {h}: {notwhite} declared tear px not white in the live master')
# PLANT
disc_holes = [(k, reach(*k)) for k, (x, y, r) in holes.items() if r is not None and k in tears]
(Pp, hp), dmp = max(disc_holes, key=lambda kv: kv[1])
planted = paint(Pp, radius={hp: max(dmp - 0.3, 0.1)})
landed = not np.array_equal(planted, masks[Pp]); t = tears[(Pp, hp)]; pout = int((~planted[t[:, 1], t[:, 0]]).sum())
print(f'PLANT {Pp:03d} hole {hp}: disc shrunk to {max(dmp - 0.3, 0.1):.2f} mm (tear reach {dmp:.2f}) -- landed {landed}, '
      f'tear px outside the planted paint {pout}', flush=True)
if not landed: bad.append('PLANT did not land: the shrunk disc painted the same pixels')
elif pout == 0: bad.append('PLANT: a disc 0.3 mm short of its tear still "covers" it -- the coverage test cannot fail')
# NULL 153
if (153, 156) in holes:
    x, y, r = holes[(153, 156)]; H, W = masks[153].shape; Y, X = np.ogrid[0:H, 0:W]
    disc = (X - x) ** 2 + (Y - y) ** 2 <= (1.40 * MM) ** 2
    same = r == 1.40 and np.array_equal(masks[153], disc)
    print(f'NULL 153 hole 156: r {r}, paint == the 1.40 mm disc exactly: {same} ({int(masks[153].sum())} px)', flush=True)
    if not same: bad.append('NULL 153: the paint is not exactly the 1.40 mm disc -- it grew over the printed panel or moved')
else:
    bad.append('NULL 153 hole 156 is not in the file')
if null_page in rec: bad.append(f'null page {null_page} is in the file')
m = np.asarray(Image.open(masters / f'{null_page:03d}.png').convert('RGB')).copy()
out, notes, _ = M.apply_punch_fill(m.copy(), null_page, rec)
same = np.array_equal(out, m) and not notes
print(f'NULL page {null_page:03d}: byte-identical {same}')
if not same: bad.append(f'null page {null_page} changed')
print('FAIL: ' + '; '.join(bad) if bad else 'all assertions hold')
print('EXIT', int(bool(bad))); sys.exit(int(bool(bad)))
