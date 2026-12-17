"""r005 OWNER-ERASE GUARD (control 2026-12-09): `cut` refuses a page whose live master carries an `owner-erase` line.

usage: r005_owner_erase_guard_check.py SCRATCH [CLEAN_PAGE]

The owner erased dirt (a hair) on 8703's 095 and 099 by hand (reviewed/r005-owner-erase.txt).  cut cannot re-derive that,
so a re-cut brings the hair back with every check green; owner_erase_guard() in r005_masters_spread refuses it.

ASSERTED (all through the REAL cut(), its output redirected into SCRATCH as the cut-twice gates do; the live masters600
is never written, and every run asserts it was never READ by the guard either):
  - PLANT SIDECAR: SCRATCH/masters/<P>.stamp.txt = the live stamp + one `owner-erase` line.  cut([P]) must REFUSE
    (SystemExit naming RECUT_ERASED), and the guard must have read THAT planted file (the first declarations plant read
    the clean file and reported "accepted": a plant that did not land).  Nothing may be written into SCRATCH/masters.
  - PLANT CHUNK: no sidecar, the key only in a PNG's r005 text chunk (a master whose .stamp.txt was lost): REFUSE.
  - PLANT SWITCH: RECUT_OVERRIDE=1 must NOT wave it through (one switch that waved both would be a gate disarming
    another); RECUT_ERASED=1 must (the guard only -- no cut is run with the switch).
  - CLEAN: CLEAN_PAGE (default 051, no key) cuts normally into an empty SCRATCH, and its master is byte-identical to the
    same page cut with the guard stubbed out (the guard adds nothing to a page it does not refuse).

RECORDED RUNS (2026-12-09, 8703):
  - CLEAN: SIDECAR refused, read the planted stamp, read no live file, wrote nothing; CHUNK refused; RECUT_OVERRIDE=1
    does not pass, RECUT_ERASED=1 does; 051 byte-identical to the stubbed cut (and to the live master).  EXIT 0.
  - THE REAL RED: the same gate on a scratch r005 with ONLY the guard's call removed from cut(): the cut overwrote the
    planted page -- not refused, planted stamp never read, a file written; the chunk plant not refused.  EXIT 1.
  - After the owner's erasure was applied (live 095/099 carry `owner-erase`): EXIT 0 again; the guard over the live
    masters refuses 095 and 099 and passes the other 190 pages.
"""
import sys, os, shutil, hashlib
from pathlib import Path
from PIL import Image, PngImagePlugin
scratch = Path(sys.argv[1]); clean_page = int(sys.argv[2]) if len(sys.argv) > 2 else 51
RULES = Path(__file__).resolve().parents[1] / 'rules'; sys.path.insert(0, str(RULES))
import r005_masters_spread as M
LIVE_MASTER, LIVE_GEOM = Path(M.OUT_MASTER), Path(M.OUT_GEOM)
P = 95 if (LIVE_MASTER / '095.stamp.txt').exists() else clean_page + 1
bad = []
seen = []
_guard = M.owner_erase_guard
def spy(pages, out_master=None):
    try:
        r = _guard(pages, out_master); seen.extend(r); return r
    except SystemExit:
        d = Path(out_master or M.OUT_MASTER)
        seen.extend(f for p in pages for f in (d / f'{p:03d}.stamp.txt', d / f'{p:03d}.png') if f.exists()); raise
M.owner_erase_guard = spy
def setup(name):
    out = scratch / name
    if out.exists(): shutil.rmtree(out)
    (out / 'geometry').mkdir(parents=True); (out / 'masters').mkdir()
    for q in LIVE_GEOM.glob('[0-9][0-9][0-9].json'): shutil.copy2(q, out / 'geometry' / q.name)
    M.OUT_GEOM = out / 'geometry'; M.OUT_MASTER = out / 'masters'; M.OUT_CUT = M.OUT_GEOM / 'cut'
    return out
def refuses(name, pages):
    seen.clear(); before = sorted(os.listdir(M.OUT_MASTER))
    try:
        M.cut(pages); return False, 'cut ran', before
    except SystemExit as e:
        return 'RECUT_ERASED' in str(e), str(e)[:160], before
line = 'owner-erase  2026-12-09 PLANTED by r005_owner_erase_guard_check -- not a real erasure\n'
live_stamp = (LIVE_MASTER / f'{P:03d}.stamp.txt').read_text(encoding='utf-8')
# PLANT SIDECAR
out = setup('sidecar'); planted = out / 'masters' / f'{P:03d}.stamp.txt'
planted.write_text(live_stamp.replace('\n\n', '\n' + line + '\n', 1), encoding='utf-8')
ok, msg, before = refuses('sidecar', [P])
read_planted = planted in seen; read_live = any(str(f).startswith(str(LIVE_MASTER)) for f in seen)
wrote = sorted(os.listdir(out / 'masters')) != before
print(f'PLANT SIDECAR {P:03d}: refused {ok} ({msg!r}); read the planted stamp {read_planted}; read live {read_live}; wrote {wrote}')
if not ok: bad.append('PLANT SIDECAR: cut did not refuse')
if not read_planted: bad.append('PLANT SIDECAR: the guard did not read the planted stamp -- the plant did not land')
if read_live: bad.append('PLANT SIDECAR: the guard read the LIVE masters600')
if wrote: bad.append('PLANT SIDECAR: something was written before the refusal')
# PLANT CHUNK
out = setup('chunk'); png = out / 'masters' / f'{P:03d}.png'
meta = PngImagePlugin.PngInfo(); meta.add_text('r005', live_stamp.replace('\n\n', '\n' + line + '\n', 1))
Image.new('RGB', (1, 1), 'white').save(png, pnginfo=meta)
ok, msg, _ = refuses('chunk', [P]); read_planted = png in seen
print(f'PLANT CHUNK {P:03d}: refused {ok}; read the planted PNG {read_planted}')
if not ok: bad.append('PLANT CHUNK: a key in the PNG chunk alone was not refused')
if not read_planted: bad.append('PLANT CHUNK: the guard did not read the planted PNG')
# PLANT SWITCH (the guard alone)
d = out / 'masters'
for var, must_pass in (('RECUT_OVERRIDE', False), ('RECUT_ERASED', True)):
    os.environ[var] = '1'
    try: _guard([P], d); passed = True
    except SystemExit: passed = False
    finally: del os.environ[var]
    print(f'PLANT SWITCH {var}=1: guard passes {passed} (must be {must_pass})')
    if passed != must_pass: bad.append(f'PLANT SWITCH: {var}=1 -> passes {passed}, must be {must_pass}')
# CLEAN
setup('clean'); seen.clear(); M.cut([clean_page]); a = (scratch / 'clean/masters' / f'{clean_page:03d}.png').read_bytes()
cs = (scratch / 'clean/masters' / f'{clean_page:03d}.stamp.txt').read_text(encoding='utf-8')
M.owner_erase_guard = lambda pages, out_master=None: []
setup('clean_noguard'); M.cut([clean_page]); b = (scratch / 'clean_noguard/masters' / f'{clean_page:03d}.png').read_bytes()
same = a == b; live_same = a == (LIVE_MASTER / f'{clean_page:03d}.png').read_bytes()
print(f'CLEAN {clean_page:03d}: cut ran; byte-identical to the guard-stubbed cut {same} '
      f'(sha {hashlib.sha256(a).hexdigest()[:12]}); identical to the live master {live_same} (recorded, not asserted)')
if not same: bad.append(f'CLEAN {clean_page:03d}: the guard changed the cut')
if M.OWNER_ERASE_KEY in cs: bad.append(f'CLEAN {clean_page:03d}: a fresh cut wrote the key')
print('FAIL: ' + '; '.join(bad) if bad else 'all assertions hold')
print('EXIT', int(bool(bad))); sys.exit(int(bool(bad)))
