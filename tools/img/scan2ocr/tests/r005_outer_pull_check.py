"""r005 DECLARED OUTER PULL (reviewed/r005-outer-pull.txt, control 2026-12-07): the envelope is a MAXIMUM and
the bed test does the shaping.  Checked BOTH WAYS against an instrument of another kind -- the RAW scan's own
texture -- never against the bed test itself.

usage: r005_outer_pull_check.py MASTERS600 GEOMDIR CENSUS_DIR [NULL_PAGE] [--stamps SCRATCH]

  MASTERS600  masters BEFORE the pull (the live set, or the backup of it)
  GEOMDIR     the measure records (NNN.json), for the punch holes
  CENSUS_DIR  ~/DNB/8703/tmp/census: its montage.py maps a master pixel into the 2400 dpi raw
              (r005's own transform, the same one the census montages use)
  NULL_PAGE   a page NOT in the file (default 049): the reader must leave it byte-identical

THE INSTRUMENT.  Per master pixel, the sd of the 4x4 raw pixels (2400 dpi) under it.  Scanner backing is smooth
there (sd 1.3-1.8 measured on 029/103/189); paper and print are not (2.4-8: fibres, halftone).  A pixel is
TEXTURED (paper or print) when that sd >= 2.2 -- census/bededge.py's calibrated split.

--stamps SCRATCH: CUT TWICE (control 2026-12-07, after a pull placed before the BED note changed that note's verdict).
  The declared pages are cut into SCRATCH twice, from copies of GEOMDIR's measure records: once with the declaration,
  once with it read as empty.  EVERY stamp line other than the "PULLED BY DECLARATION" note must be identical, or the
  check fails: the pull may change the pixels it declares and nothing else a later check reads.
  ONE MEASURED EXCEPTION (control 2026-12-09): the PIXEL COUNT in a "PAPER EDGE BY DECLARATION" note -- that note
  counts the non-white px of its band it paints, and in cut_page the pull runs BEFORE the paper edge, so on a page with
  both the pull has already whitened some of them.  The exception is the count ONLY: the note's wording is compared with
  the count masked, and the count is not waived but ASSERTED: per note, (count without the pull) - (count with it) must
  equal exactly the px the pull painted inside that note's band that were non-white, in the no-pull cut, when the paper
  edge ran (the pull's painted px measured by diffing apply_outer_pull's input and output in the with-pull cut; the band
  and the pre-paper-edge master captured at apply_paper_edge's call in the no-pull cut).  Any other difference FAILS.
  WHY ONLY NOW: the paper edge (21f2ba63, 2026-12-08) landed a day after this gate's last --stamps run (2026-12-07);
  nothing ran it again until 2026-12-09, when it went red on 153 189 191 at HEAD, before and without any other change.
  ITS PLANT: OUTER_PULL_COUNT_PLANT=1 darkens one WHITE px of the first band, in the with-pull cut only, just before the
  paper edge runs: the count moves by one the pull did not paint, and the assertion must fail.
  RECORDED (2026-12-09, --stamps on the pre-pull masters, recovery/outer_pull_20261207 + live 049/003):
    - AT HEAD, before the measured exception: EXIT 1, "153/189/191: the pull changed another stamp line: PAPER EDGE
      ... N px changed" -- the same with and without the owner-erase guard (not today's change).
    - CLEAN, the measured exception: EXIT 0.  Per note, count without the pull - count with it == px the pull painted:
      153 35156 - 339 = 34817 == 34817; 189 168198 - 1291 = 166907 == 166907; 191 39463 - 607 = 38856 == 38856.
      Every other line, and the paper-edge notes' wording with the count masked, identical.
    - PLANT (OUTER_PULL_COUNT_PLANT=1): EXIT 1 on all three -- the count fell by one less than the pull painted.

ASSERTED IN THE RUN:
  - crops.txt: no crop has its origin on a declared page (exit 1 if one does);
  - punch holes (the measure record's fold holes, in master pixels): none lies inside a declared region;
  - NULL page: apply_outer_pull leaves it byte-identical;
  - PLANT (the region painted WITHOUT the bed test): must overpaint >= 2.0 mm2 of textured pixels on 175 -- the
    page whose paper reaches the master edge near the foot -- else the check cannot see what it exists to see;
  - CLEAN (with the bed test): overpaints < 0.5 mm2 of PRINT on EVERY entry, where PRINT is the CONNECTED textured
    components of >= 0.2 mm2 lying inside the paint (8-connected).  Print is connected; dust and shadow noise in
    the backing are isolated specks.
GATE HISTORY.  First declared (2026-12-07): < 0.5 mm2 of textured PIXELS.  It FAILED on every entry (003 0.76,
153 15.58, 175 16.08, 189 13.23, 191 10.52 mm2) and the paint was backing by eye: the instrument flags dust in
the backing's shadow (false-positive rate 0.8-1.9 % on pure backing 2-6 mm beyond the master), which that limit
ignored.  Restated by control the same day, BEFORE the re-run, to the connected-component form above; both
numbers are reported so the difference stays visible.  The PLANT must still fail under it.
Recorded 2026-12-07 on 8703's live masters (before the pull), restated gate:
  CLEAN connected print painted: 003 0.26, 153 0.43, 175 0.0, 189 0.0, 191 0.0 mm2 (texture total 0.76/15.58/
  16.08/13.23/10.52) -- PASS.  PLANT connected: 003 11.49, 153 163.88, 175 178.29, 189 25.95, 191 75.11 -- RED.
  Textured matter REFUSED inside the envelopes: 003 9.84, 153 156.07, 175 172.65, 189 21.24, 191 67.08 mm2.
  NULL 049 byte-identical; crops 0 of 102; punch holes inside 0.  EXIT 0.
  003 was then WITHDRAWN from the pull (the test leaves 1435 of the box's 2545 dark px: a half-repair).
Recorded 2026-12-07, --stamps, on the pre-pull masters of 153 175 189 191 (recovery/outer_pull_20261207) + 049:
  CLEAN (r005 at this commit, pull LAST in cut_page): every other stamp line identical on all four; EXIT 0.
  PLANT (R005_MODULE = a copy with the pull placed BEFORE the BED note): EXIT 1 -- 153, 175, 189 "the numbers say:
  ink to the trim" became "unresolved ..."; 191 identical (its BED verdict never read the outer ink).  Reported per entry: px painted, textured px painted, the
textured area the test REFUSED to paint inside the region (the design's whole argument), and the smooth
backing left unpainted inside the region.
"""
import sys, json, importlib.util
from pathlib import Path
import numpy as np
from scipy import ndimage as ND
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
stamps_dir = None
if '--stamps' in sys.argv:
    i = sys.argv.index('--stamps'); stamps_dir = Path(sys.argv[i + 1]); del sys.argv[i:i + 2]
masters, geomdir, census = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
null_page = int(sys.argv[4]) if len(sys.argv) > 4 else 49
RULES = Path(__file__).resolve().parents[1] / 'rules'
sys.path.insert(0, str(RULES)); sys.path.insert(0, str(census))
import os
if os.environ.get('R005_MODULE'):                       # a PLANT copy of r005, for showing a check fail
    import importlib.util as _u
    _s = _u.spec_from_file_location('r005_masters_spread', os.environ['R005_MODULE']); M = _u.module_from_spec(_s)
    sys.modules['r005_masters_spread'] = M; _s.loader.exec_module(M)
else:
    import r005_masters_spread as M
import montage as MT
MM = M.MM; SUB = 4; TEX = 2.2
PLANT_MIN_MM2, CLEAN_MAX_MM2, COMP_MIN_MM2 = 2.0, 0.5, 0.2
rec = M.outer_pull_record()
assert rec, 'r005-outer-pull.txt is empty or missing'
bad = []
# crops.txt
crops = RULES.parents[3] / 'issues' / M.ISSUE / 'crops.txt'
orig = [l.split()[2] for l in crops.read_text(encoding='utf-8').splitlines()
        if l.strip() and not l.startswith('#') and not l.startswith('file') and len(l.split()) >= 3]
hit = sorted({o for o in orig if o.isdigit() and int(o) in rec})
print(f'crops.txt: {len(orig)} rows; with origin on a declared page: {hit or "none"}')
if hit: bad.append(f'crops on {hit}')
def raw_texture(P, geo, box):
    x0, y0, x1, y1 = box
    raw = MT._raw.get(P)
    if raw is None: MT.raw_panel(P, 0, 0, 1, 1, geo); raw = MT._raw[P]
    pts = [MT.m2raw(P, x, y, geo) for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1))]
    rx0 = int(min(q[0] for q in pts)) - 8; ry0 = int(min(q[1] for q in pts)) - 8
    rx1 = int(max(q[0] for q in pts)) + 8; ry1 = int(max(q[1] for q in pts)) + 8
    sub = raw.crop((rx0, ry0, rx1, ry1)).convert('L')
    (ax, ay), (bx, by), (cx, cy) = MT.m2raw(P, x0, y0, geo), MT.m2raw(P, x0 + 1, y0, geo), MT.m2raw(P, x0, y0 + 1, geo)
    data = ((bx - ax) / SUB, (cx - ax) / SUB, ax - rx0, (by - ay) / SUB, (cy - ay) / SUB, ay - ry0)
    a = np.asarray(sub.transform(((x1 - x0) * SUB, (y1 - y0) * SUB), Image.AFFINE, data, resample=Image.NEAREST)).astype(float)
    h, w = y1 - y0, x1 - x0
    return a[:h * SUB, :w * SUB].reshape(h, SUB, w, SUB).std((1, 3))
for P in sorted(rec):
    m0 = np.asarray(Image.open(masters / f'{P:03d}.png').convert('RGB')).copy(); H, W = m0.shape[:2]
    g = json.loads((geomdir / f'{P:03d}.json').read_text())
    stamp = (masters / f'{P:03d}.stamp.txt').read_text()
    bx0, by0 = (int(v) for v in stamp.split('sheet-box')[1].split()[:2])
    geo = MT.page_geo(P)
    clean, cst = M.apply_outer_pull(m0.copy(), P, g['parity'], rec, bed_test=True)[0::2]
    plant, pst = M.apply_outer_pull(m0.copy(), P, g['parity'], rec, bed_test=False)[0::2]
    for k, (kind, vals) in enumerate(rec[P]):
        region = np.zeros((H, W), bool)
        if kind == 'outer':
            d = vals[0]
            if g['parity'] == 'odd': region[:, W - d:] = True
            else: region[:, :d] = True
        else:
            x0, y0, x1, y1 = (int(round(v * MM)) for v in vals); region[y0:y1, x0:x1] = True
        ys, xs = np.nonzero(region); box = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
        tex = np.zeros((H, W), bool)
        tex[box[1]:box[3], box[0]:box[2]] = raw_texture(P, geo, box) >= TEX
        holes = [(hx - bx0, hy - by0) for hx, hy, _ in g['fold'].get('holes', [])]
        inside = [(round(x), round(y)) for x, y in holes if 0 <= x < W and 0 <= y < H and region[int(y), int(x)]]
        if inside: bad.append(f'{P:03d} {kind}: punch holes inside the region {inside}')
        before = np.asarray(Image.open(masters / f'{P:03d}.png').convert('RGB'))
        cp = region & (clean != before).any(2); pp = region & (plant != before).any(2)
        mm2 = lambda a: round(float(a.sum()) / MM ** 2, 2)
        def connected(a):
            lab, n = ND.label(a, structure=np.ones((3, 3)))
            if not n: return a & False
            sz = ND.sum(a, lab, range(1, n + 1)) / MM ** 2
            return np.isin(lab, 1 + np.nonzero(sz >= COMP_MIN_MM2)[0])
        c_tot, p_tot = mm2(cp & tex), mm2(pp & tex)
        c_over, p_over = mm2(connected(cp & tex)), mm2(connected(pp & tex))
        refused_tex = mm2(region & ~cp & tex & (before.mean(2) < 240))
        left_bed = mm2(region & ~cp & ~tex & (before.mean(2) < 60))
        print(f'{P:03d} {kind} {vals}: CLEAN painted {int(cp.sum())} px, texture painted {c_tot} mm2 total, '
              f'{c_over} mm2 in connected components >= {COMP_MIN_MM2} | PLANT {p_tot} total, {p_over} connected | '
              f'textured REFUSED by the test {refused_tex} mm2 | '
              f'smooth backing left unpainted in the region {left_bed} mm2 | punch holes inside: {len(inside)}')
        if c_over >= CLEAN_MAX_MM2: bad.append(f'{P:03d} {kind}: CLEAN overpaints {c_over} mm2 of connected texture (print)')
        if P == 175 and p_over < PLANT_MIN_MM2: bad.append(f'175: the PLANT overpaints only {p_over} mm2 of connected texture -- the check cannot see it')
    MT._raw.clear()
# NULL page
if null_page in rec: bad.append(f'null page {null_page} is in the file')
m = np.asarray(Image.open(masters / f'{null_page:03d}.png').convert('RGB')).copy()
g = json.loads((geomdir / f'{null_page:03d}.json').read_text())
out, notes, st = M.apply_outer_pull(m.copy(), null_page, g['parity'], rec)
same = np.array_equal(out, m) and not notes and not st
print(f'NULL page {null_page:03d}: byte-identical {same}, notes {notes}')
if not same: bad.append(f'null page {null_page} changed')
if stamps_dir is not None:
    import shutil
    pages = sorted(rec)
    def cut_into(out, record):
        if out.exists(): shutil.rmtree(out)
        (out / 'geometry').mkdir(parents=True)
        for q in geomdir.glob('[0-9][0-9][0-9].json'): shutil.copy2(q, out / 'geometry' / q.name)
        M.OUT_GEOM = out / 'geometry'; M.OUT_MASTER = out / 'masters'; M.OUT_CUT = M.OUT_GEOM / 'cut'
        keep = M.outer_pull_record; M.outer_pull_record = (lambda: record)
        keep_pull, keep_edge = M.apply_outer_pull, M.apply_paper_edge
        def pull_spy(master, page, *a, **k):
            before = master.copy(); out = keep_pull(master, page, *a, **k)
            seen.setdefault(page, {})['pulled'] = (out[0] != before).any(2); return out
        def edge_spy(master, page, parity, record=None):
            parts = [m for *_, m in M.paper_edge_mask(page, parity, record)[1]]
            if PLANT_COUNT and out.name == 'with' and parts:     # PLANT: one WHITE band px darkened, not by the pull
                ys, xs = np.nonzero(parts[0] & (master == 255).all(2))
                if len(xs): master[ys[0], xs[0]] = 0; planted.append((page, int(xs[0]), int(ys[0])))
            seen.setdefault(page, {})['nonwhite'] = (master != 255).any(2)
            seen[page]['parts'] = parts
            return keep_edge(master, page, parity, record)
        seen = {}; M.apply_outer_pull, M.apply_paper_edge = pull_spy, edge_spy
        try: M.cut(pages)
        finally: M.outer_pull_record = keep; M.apply_outer_pull, M.apply_paper_edge = keep_pull, keep_edge
        captured[out.name] = seen
        return {q: (out / 'masters' / f'{q:03d}.stamp.txt').read_text() for q in pages}
    import re
    captured, planted = {}, []
    PLANT_COUNT = os.environ.get('OUTER_PULL_COUNT_PLANT') == '1'   # the PLANT for the measured paper-edge exception
    with_pull, without = cut_into(stamps_dir / 'with', rec), cut_into(stamps_dir / 'without', {})
    PE = re.compile(r'^(PAPER EDGE BY DECLARATION .* -- )(\d+)( px changed -- .*)$')
    mask_count = lambda x: PE.sub(r'\1<N>\3', x)
    pe_counts = lambda t: [int(PE.match(x).group(2)) for x in split(t) if PE.match(x)]
    split = lambda t: [x.strip() for x in t.replace(';', '\n').splitlines() if x.strip()]
    pulled = lambda x: x.startswith('PULLED BY DECLARATION') or x.startswith('the bed test painted') or x.startswith("a 1-2 px line of backing")
    for q in pages:
        a = [mask_count(x) for x in split(with_pull[q]) if not pulled(x)]; b = [mask_count(x) for x in split(without[q])]
        cw, co = pe_counts(with_pull[q]), pe_counts(without[q])
        if cw or co:
            W_, O_ = captured['with'].get(q, {}), captured['without'].get(q, {})
            parts, pulled_px, nonwhite = O_.get('parts', []), W_.get('pulled'), O_.get('nonwhite')
            if len(parts) != len(co) or len(cw) != len(co) or pulled_px is None or nonwhite is None:
                bad.append(f'{q:03d}: PAPER EDGE counts CANNOT BE COMPUTED (notes {len(cw)}/{len(co)}, bands {len(parts)}, '
                           f'pull captured {pulled_px is not None}, master captured {nonwhite is not None})'); print(bad[-1])
            else:
                for i, (m, nw, no) in enumerate(zip(parts, cw, co)):
                    want = int((m & pulled_px & nonwhite).sum())
                    print(f'PAPER EDGE {q:03d} band {i}: count without the pull {no}, with it {nw}, difference {no - nw}; '
                          f'the pull painted {want} non-white px of this band -- {"EQUAL" if no - nw == want else "DIFFERENT"}')
                    if no - nw != want:
                        bad.append(f'{q:03d} band {i}: the paper-edge count fell by {no - nw}, the pull painted {want} of its px')
        n_pull = sum(pulled(x) for x in split(with_pull[q]))
        same = a == b
        print(f'STAMPS {q:03d}: lines other than the pull note identical: {same} (pull note lines: {n_pull})')
        if not same:
            bad.append(f'{q:03d}: the pull changed another stamp line: ' + '; '.join(sorted(set(a) ^ set(b)))[:300])
        if n_pull == 0: bad.append(f'{q:03d}: no PULLED BY DECLARATION note in the stamp')
if stamps_dir is not None and PLANT_COUNT:
    print(f'PLANT (OUTER_PULL_COUNT_PLANT=1): one white band px darkened in the with-pull cut on {planted}')
    if not planted: bad.append('PLANT: nothing was planted -- the plant did not land')
print('FAIL: ' + '; '.join(bad) if bad else 'all assertions hold')
print('EXIT', int(bool(bad))); sys.exit(int(bool(bad)))
