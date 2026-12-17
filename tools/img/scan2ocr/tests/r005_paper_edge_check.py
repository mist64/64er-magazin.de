"""r005 DECLARED PAPER EDGE (reviewed/r005-paper-edge.txt, control 2026-12-08, 3e55b61d): the master beyond the paper's
own edge is scanner backing, unknown -- painted white and counted.

usage: r005_paper_edge_check.py MASTERS600 GEOMDIR CENSUS_DIR [NULL_PAGE] [--stamps SCRATCH]

INSTRUMENT: each changed master pixel's RAW source brightness (census/montage.raw_panel, r005's own transform).
Backing reads dark in the raw (8703: 20-37); the paper the edges are declared against is LIGHT on the edges declared
by the instrument or a light-anchored fit (paper side median 104-131).  So:
  - CLEAN, on the LIGHT edges (185 foot, 185 outer, 189 outer, 191 outer, 187's corner -- its depths were measured on
    the light paper's brightness cliff): >= CLEAN_MIN of the painted pixels have a raw source < DARK; the rest are the
    one-row blend at the cut, reported;
  - 181 outer and 153 outer are DARK-sided (declared by the fit and by look): their raw statistics are REPORTED, not
    asserted -- the raw cannot tell their sheet from bed, which is why they are declared, not tested;
  - GEOMETRY on EVERY row, dark-sided included: the allowed band re-derived from the record independently of the
    reader; every changed pixel inside it, the changed count equal to its non-white count, every changed pixel 255
    (this tests the READER; the judgement was tested by the fit and the looks before the file was committed);
  - PLANT: every declared depth +1.0 mm.  On EVERY light edge it must (i) FAIL THE CLEAN CRITERION (share of its
    changed pixels with a dark raw source < CLEAN_MIN) and (ii) LAND: the planted band COVERS >= PLANT_MIN mm2 of
    raw-light paper, measured on the band against the raw whether or not those master pixels were already white.
    RESTATED BEFORE THE RE-RUN (control 2026-12-08): the first form counted CHANGED pixels on raw-light paper; on 187
    the paper beyond the tear is already 255, so a correct plant changes almost nothing and it read 0.89 < 1.0 while
    working.  1.0 did not move; what it counts did -- a white-on-white paint covers paper without changing a pixel;
  - NULL page (not in the file): mask empty, master unchanged;
  - crops.txt: no crop on a declared page;
  - --stamps: the declared pages cut twice (with the file, and with it read as empty): every stamp line other than the
    PAPER EDGE notes and the unknown line identical, one PAPER EDGE note per declared row.
Thresholds declared here before the first run.

RECORDED RUNS (2026-12-08, live masters, the reader as committed):
  - FIRST RUN, EXIT 1, two counts.  (1) STAMPS on all six: the note ended "...; declared, not traced" and every stamp
    reader splits on ';' -- the check reported a line it had made out of the note (fixed in the note: " -- ").
    (2) 187's PLANT read 0.89 < 1.0 mm2: it counted CHANGED pixels, and the paper beyond the tear is already 255.
    Restated by control before the re-run (the plant must fail the CLEAN criterion; the band must COVER >= 1.0 mm2
    of raw-light paper) -- the number did not move, what it counts did.
  - RE-RUN, EXIT 0.  CLEAN dark share: 185 foot 100%, 185 outer 100%, 189 99.0%, 191 99.8%, 187 97.9%; reported
    153 100%, 181 100%.  PLANT dark share 94.2 (187) / 84.3 / 76.0 / 59.1 / 13.0 %, band covers 9.47-227.9 mm2 of paper.
    GEOMETRY exact: 153 339 px, 181 51,273, 185 14,809, 187 8,151, 189 1,291, 191 607; all inside, all 255.
    NULL 050 byte-identical; no crops on declared pages; stamps: other lines identical, one note per row.
  - 2026-12-09: THIS FILE DID NOT PARSE.  The docstring above had no closing quotes (SyntaxError: unterminated
    triple-quoted string), so the gate could not run at all -- yet its own record said "RE-RUN, EXIT 0".  It was edited
    after its last run (the docstring was written up) and committed in 21f2ba63 without being run again: a test that
    records a green it can no longer produce.  Found when every r005 gate was run after the owner-erase guard.
    RESTORED (the closing quotes only, nothing else changed) and RE-RUN on the live masters with --stamps: EXIT 0 --
    the same seven rows, CLEAN dark share 100 % on 153 181 185(foot, outer) 187 189 191, PLANT covers 9.47-227.9 mm2,
    NULL 050 byte-identical, stamps: other lines identical, one PAPER EDGE note per row.
"""
import sys, os, json, shutil
from pathlib import Path
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
stamps_dir = None
if '--stamps' in sys.argv:
    i = sys.argv.index('--stamps'); stamps_dir = Path(sys.argv[i + 1]); del sys.argv[i:i + 2]
masters, geomdir, census = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
null_page = int(sys.argv[4]) if len(sys.argv) > 4 else 50
RULES = Path(__file__).resolve().parents[1] / 'rules'
sys.path.insert(0, str(RULES)); sys.path.insert(0, str(census))
if os.environ.get('R005_MODULE'):
    import importlib.util as _u
    _s = _u.spec_from_file_location('r005_masters_spread', os.environ['R005_MODULE']); M = _u.module_from_spec(_s)
    sys.modules['r005_masters_spread'] = M; _s.loader.exec_module(M)
else:
    import r005_masters_spread as M
import montage as MT
MM = M.MM; DARK, CLEAN_MIN, PLANT_MIN, PLANT_ADD_MM = 80, 0.97, 1.0, 1.0
LIGHT = {(185, 'foot'), (185, 'outer'), (189, 'outer'), (191, 'outer'), (187, 'outer')}
rec = M.paper_edge_record(); assert rec, 'r005-paper-edge.txt is empty or missing'
bad = []
mm2 = lambda n: round(float(n) / MM ** 2, 2)
def plant_record(rec):
    out = {}
    for p, rows in rec.items():
        out[p] = [(s, k, lo, hi, (lambda f: lambda x: f(x) + PLANT_ADD_MM)(fn)) for s, k, lo, hi, fn in rows]
    return out
PL = plant_record(rec)
# crops
crops = RULES.parents[3] / 'issues' / M.ISSUE / 'crops.txt'
on_pages = [l.split()[0] for l in crops.read_text(encoding='utf-8').splitlines()
            if l.split() and not l.startswith('#') and len(l.split()) > 2 and l.split()[2].isdigit() and int(l.split()[2]) in rec]
print(f'crops on declared pages: {on_pages or "none"}')
if on_pages: bad.append(f'crops on declared pages: {on_pages}')
def raw_L(P, geo, m):
    ys, xs = np.nonzero(m)
    if not len(ys): return np.zeros(0)
    x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
    R = np.asarray(MT.raw_panel(P, x0, y0, x1, y1, geo).convert('L')).astype(int)
    return R[ys - y0, xs - x0]
for P in sorted(rec):
    par = 'odd' if P % 2 else 'even'; geo = MT.page_geo(P)
    m0 = np.asarray(Image.open(masters / f'{P:03d}.png').convert('RGB'))
    _, parts = M.paper_edge_mask(P, par, rec); _, pparts = M.paper_edge_mask(P, par, PL)
    for (side, kind, lo, hi, dmax, m), (_, _, _, _, _, pm) in zip(parts, pparts):
        ch = m & (m0 != 255).any(2); pch = pm & (m0 != 255).any(2)
        v = raw_L(P, geo, ch); pv = raw_L(P, geo, pch); pband = raw_L(P, geo, pm)
        dark = float((v < DARK).mean()) if len(v) else 1.0
        plant_dark = float((pv < DARK).mean()) if len(pv) else 1.0
        plant_paper = mm2((pband >= DARK).sum())       # the planted BAND against the raw, whether or not the master px changed
        line = (f'{P:03d} {side:5} {kind:6} {lo:.1f}-{hi:.1f} mm: CLEAN paints {mm2(ch.sum())} mm2, raw < {DARK} on '
                f'{dark:.1%} (raw median {np.median(v) if len(v) else 0:.0f}) | PLANT +{PLANT_ADD_MM} mm paints {mm2(pch.sum())} mm2, '
                f'raw < {DARK} on {plant_dark:.1%}; its band COVERS {plant_paper} mm2 of raw-light paper')
        print(line, flush=True)
        if (P, side) in LIGHT:
            if dark < CLEAN_MIN: bad.append(f'{P:03d} {side}: CLEAN paints raw-light pixels ({dark:.1%} dark < {CLEAN_MIN:.0%})')
            if plant_dark >= CLEAN_MIN: bad.append(f'{P:03d} {side}: the PLANT passes the CLEAN criterion ({plant_dark:.1%} dark) -- the check cannot see a wrong depth')
            if plant_paper < PLANT_MIN: bad.append(f'{P:03d} {side}: the PLANT band covers only {plant_paper} mm2 of raw-light paper -- it did not land')
    # GEOMETRY, asserted on EVERY row, dark-sided ones included (control 2026-12-08: the raw cannot adjudicate 153/181,
    # but whether the READER paints exactly the declared band is testable).  The allowed band is re-derived here from
    # the record's own functions, independently of paper_edge_mask: per position along the edge, the outermost
    # round(depth * MM) pixels.  Every changed pixel must lie in it, and the changed count must equal its non-white count.
    H, W = m0.shape[:2]; allowed = np.zeros((H, W), bool)
    for side, kind, lo, hi, fn in rec[P]:
        L = W if side in ('top', 'foot') else H
        for t in range(L):
            pmm = t / MM
            if not (lo <= pmm <= hi): continue
            d = int(np.rint(max(0.0, float(fn(np.array([pmm]))[0])) * MM))
            if d <= 0: continue
            if side == 'top': allowed[:d, t] = True
            elif side == 'foot': allowed[H - d:, t] = True
            elif par == 'odd': allowed[t, W - d:] = True
            else: allowed[t, :d] = True
    out = M.apply_paper_edge(m0.copy(), P, par, rec)[0]
    changed = (out != m0).any(2); stray = int((changed & ~allowed).sum()); want = int((allowed & (m0 != 255).any(2)).sum())
    notwhite = int((changed & (out != 255).any(2)).sum())
    print(f'{P:03d} GEOMETRY: changed {int(changed.sum())} px, outside the declared band {stray}, expected {want}, changed-not-255 {notwhite}', flush=True)
    if stray: bad.append(f'{P:03d}: {stray} changed px lie OUTSIDE the declared band')
    if int(changed.sum()) != want: bad.append(f'{P:03d}: changed {int(changed.sum())} px != the band\'s non-white {want}')
    if notwhite: bad.append(f'{P:03d}: {notwhite} changed px are not 255')
    MT._raw.clear()
if null_page in rec: bad.append(f'null page {null_page} is in the file')
m = np.asarray(Image.open(masters / f'{null_page:03d}.png').convert('RGB')).copy()
out, notes, mask = M.apply_paper_edge(m.copy(), null_page, 'odd' if null_page % 2 else 'even', rec)
same = np.array_equal(out, m) and not notes and not mask.any()
print(f'NULL page {null_page:03d}: byte-identical {same}')
if not same: bad.append(f'null page {null_page} changed')
if stamps_dir is not None:
    pages = sorted(rec)
    def cut_into(out, record):
        if out.exists(): shutil.rmtree(out)
        (out / 'geometry').mkdir(parents=True)
        for q in geomdir.glob('[0-9][0-9][0-9].json'): shutil.copy2(q, out / 'geometry' / q.name)
        M.OUT_GEOM = out / 'geometry'; M.OUT_MASTER = out / 'masters'; M.OUT_CUT = M.OUT_GEOM / 'cut'
        keep = M.paper_edge_record; M.paper_edge_record = (lambda: record)
        try: M.cut(pages)
        finally: M.paper_edge_record = keep
        return {q: (out / 'masters' / f'{q:03d}.stamp.txt').read_text() for q in pages}
    a_, b_ = cut_into(stamps_dir / 'with', rec), cut_into(stamps_dir / 'without', {})
    split = lambda t: [x.strip() for x in t.replace(';', '\n').splitlines() if x.strip()]
    ours = lambda x: x.startswith('PAPER EDGE BY DECLARATION') or x.startswith('unknown')
    for q in pages:
        a = [x for x in split(a_[q]) if not ours(x)]; b = [x for x in split(b_[q]) if not ours(x)]
        nf = sum(x.startswith('PAPER EDGE BY DECLARATION') for x in split(a_[q]))
        print(f'STAMPS {q:03d}: other lines identical {a == b}; PAPER EDGE notes {nf} of {len(rec[q])}')
        if a != b: bad.append(f'{q:03d}: the paper edge changed another stamp line: ' + '; '.join(sorted(set(a) ^ set(b)))[:300])
        if nf != len(rec[q]): bad.append(f'{q:03d}: {nf} PAPER EDGE notes for {len(rec[q])} declared rows')
print('FAIL: ' + '; '.join(bad) if bad else 'all assertions hold')
print('EXIT', int(bool(bad))); sys.exit(int(bool(bad)))
