"""r005 cut() MUST NOT WRITE INTO THE MEASURE RECORD (8703 HARD GATE, LOG:473).

usage: r005_cut_readonly_check.py MODULE GEOMDIR OUTDIR [PAGE...] [--twice]

Loads the r005_masters_spread module at MODULE (the live one, or a plant),
copies GEOMDIR's measure records (NNN.json) into OUTDIR/geometry, points the
module's geometry, cut-record and master outputs into OUTDIR, hashes every
measure record, runs cut() -- on PAGE... if the module accepts pages, on every
page otherwise -- and hashes again.  EXIT 1 if any measure record changed or
appeared, naming each.  --twice: run cut() a second time on the same records
and EXIT 1 unless every master is byte-identical to the first run's: a cut
that never writes its input repeats itself.

Recorded 2026-12-06 on 8703 (the measure set geometry.pre-cut + 015/167):
  PLANT (HEAD 82fd9676's r005, which wrote fills back): EXIT 1, see the commit.
  CLEAN (the fixed r005): EXIT 0, records unchanged, second cut byte-identical.
"""
import sys, os, json, shutil, hashlib, importlib.util, inspect
from pathlib import Path
args = [a for a in sys.argv[1:] if a != '--twice']; twice = '--twice' in sys.argv
mod_path, geom_src, out = Path(args[0]), Path(args[1]), Path(args[2]); pages = [int(a) for a in args[3:]] or None
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'rules'))
spec = importlib.util.spec_from_file_location('r005_under_test', mod_path); M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
if out.exists(): shutil.rmtree(out)
(out / 'geometry').mkdir(parents=True)
for p in geom_src.glob('[0-9][0-9][0-9].json'): shutil.copy2(p, out / 'geometry' / p.name)
M.OUT_GEOM = out / 'geometry'; M.OUT_MASTER = out / 'masters'; M.OUT_MASTER.mkdir()
if hasattr(M, 'OUT_CUT'): M.OUT_CUT = M.OUT_GEOM / 'cut'
h = lambda: {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(M.OUT_GEOM.glob('[0-9][0-9][0-9].json'))}
def run():
    takes = 'pages' in inspect.signature(M.cut).parameters
    print(f"cut({'pages=' + str(pages) if takes and pages else 'ALL PAGES' })", flush=True)
    M.cut(pages) if takes else M.cut()
before = h(); run(); after = h()
changed = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
print(f"measure records: {len(before)}; changed by the cut: {len(changed)}" + (f" -- {' '.join(changed[:20])}{' ...' if len(changed) > 20 else ''}" if changed else ''))
bad = bool(changed)
if twice and not bad:
    first = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(M.OUT_MASTER.glob('*.png'))}
    run()
    second = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(M.OUT_MASTER.glob('*.png'))}
    diff = sorted(k for k in first if first[k] != second.get(k))
    print(f"second cut: {len(first)} masters, {len(diff)} differ" + (f" -- {' '.join(diff)}" if diff else ''))
    bad = bad or bool(diff) or h() != before
print('EXIT', int(bad)); sys.exit(int(bad))
