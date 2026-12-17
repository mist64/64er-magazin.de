"""r005 fold certification must be a test of the PAIR, not of whichever half you hand it (8703 instance 14).

usage: ISSUE=8703 r005_foldcert_pair_check.py MODULE

A sheet's two halves are one scan, so for a true crease d(even) + d(odd) = the pair constant C exactly
(999 px = 42.291 mm on 8703's split, OVERLAP_PX_600 = 1000).  A fold at d forces its conjugate to C - d.
For every d on a 0.01 mm grid from 0 to C, this builds a hole fold at d on an even page and at C - d on an
odd page and asks MODULE's fold_certified() about both.  EXIT 1 if the two verdicts ever differ, naming the
ranges -- a certification that admits one half of a sheet and rejects the other is not a test of the sheet.

Recorded 2026-12-06 on 8703 (declared band 14-27):
  PLANT (r005 at d3c27259): disagree on d 14.00-15.29 and 27.00-28.29 (a fold at 14 admitted, its conjugate
         at 28.29 rejected), EXIT 1.
  CLEAN (the fix): agree everywhere, EXIT 0.
"""
import sys, importlib.util
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'rules'))
spec = importlib.util.spec_from_file_location('r005_under_test', sys.argv[1]); M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
W, H = 5000, 7000; C = (M.OVERLAP_PX_600 - 1) / M.MM
def geom(d, parity):
    x = (W - 1 - d * M.MM) if parity == 'even' else d * M.MM
    return {'fold': {'source': 'holes', 'poly': [0.0, float(x)], 'template': 1e9}, 'sheet_px': [W, H], 'parity': parity}
bad, run = [], None
for i in range(int(C * 100) + 1):
    d = i / 100
    a, b = M.fold_certified(geom(d, 'even')), M.fold_certified(geom(C - d, 'odd'))
    if a != b:
        if run is None: run = [d, d, a, b]
        run[1] = d
    elif run is not None: bad.append(run); run = None
if run is not None: bad.append(run)
print(f"band {M.FOLD_CERT_MM}, pair constant {C:.3f} mm")
for lo, hi, a, b in bad:
    print(f"  DISAGREE d {lo:.2f}-{hi:.2f}: even fold {'admitted' if a else 'rejected'}, its conjugate at {C - lo:.2f}-{C - hi:.2f} {'admitted' if b else 'rejected'}")
print('EXIT', int(bool(bad))); sys.exit(int(bool(bad)))
