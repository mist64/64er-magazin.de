"""r005 cut must not mask along a FALSE COLUMN it cannot replace (8703 094/099).

usage: ISSUE=8703 r005_pair_false_check.py MODULE GEOMDIR OUTDIR

Copies GEOMDIR's measure records into OUTDIR, runs MODULE's cut() there on the pages below (masters into
OUTDIR, never the live ones), and reads the cut records (geometry/cut/NNN.json) it writes:
  094, 099  both fitted hole folds uncertified, pair sum 14.84 mm against 42.291: the fold must be PLACED
            (source not "holes") AND flagged (fold.pair_false), or a later reader takes it for measured;
  025, 168  a certified pair (CONTROL): source stays "holes";
  096, 097  a certified fold and the false column its conjugate TAKES from it (CONTROL): 096 "holes", 097 "taken".
EXIT 1 on any expectation missed.

Recorded 2026-12-06 on 8703's records (geometry/ after the 094/099 re-measure):
  PLANT (r005 at 15ad9c21): 094/099 stay "holes", EXIT 1.   CLEAN (the fix): EXIT 0.
"""
import sys, json, shutil, importlib.util
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'rules'))
spec = importlib.util.spec_from_file_location('r005_under_test', sys.argv[1]); M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
src, out = Path(sys.argv[2]), Path(sys.argv[3])
if out.exists(): shutil.rmtree(out)
(out / 'geometry').mkdir(parents=True)
for p in src.glob('[0-9][0-9][0-9].json'): shutil.copy2(p, out / 'geometry' / p.name)
M.OUT_GEOM = out / 'geometry'; M.OUT_CUT = M.OUT_GEOM / 'cut'; M.OUT_MASTER = out / 'masters'; M.OUT_MASTER.mkdir()
PAGES = [94, 99, 25, 168, 96, 97]
M.cut(PAGES)
bad = 0
def rec(p): return json.load(open(M.OUT_CUT / f'{p:03d}.json'))['fold']
for p in (94, 99):
    f = rec(p); ok = f['source'] != 'holes' and bool(f.get('pair_false'))
    bad += not ok
    print(f"p{p:03d} source {f['source']}, pair_false {f.get('pair_false')}  {'OK placed and flagged' if ok else 'FAIL: masks along the false column'}")
for p, want in ((25, 'holes'), (168, 'holes'), (96, 'holes'), (97, 'taken')):
    f = rec(p); ok = f['source'] == want and not f.get('pair_false'); bad += not ok
    print(f"p{p:03d} source {f['source']} (control, want {want}){'' if ok else '  FAIL'}")
print('EXIT', int(bad > 0)); sys.exit(int(bad > 0))
