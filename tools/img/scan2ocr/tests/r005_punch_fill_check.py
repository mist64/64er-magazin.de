"""r005 DECLARED PUNCH FILL (reviewed/r005-punch-fill.txt, control 2026-12-07, 72986dd7): sixteen plain white discs.

usage: r005_punch_fill_check.py MASTERS600 GEOMDIR CENSUS_DIR [NULL_PAGE] [--stamps SCRATCH]

  MASTERS600  masters BEFORE the fill: for 8703, <tmp>/recovery/prefill_8703/ (durable, links only: each declared page
              from its EARLIEST recovery backup, punch_fill_20261208 -> combined_apply_20261208 -> apply_082_20261208 ->
              apply_tear_20261208, the NULL page from the live masters; its README.txt says how to rebuild it).  NOT the
              live masters600, which are already filled: run on them (2026-12-09, the builder's invocation error) every
              hole read "painted 0.0" and BOTH expected reds failed as "NOW GREEN" -- exactly the failure the NOW GREEN
              clause exists to catch, and it caught it.  The first prefill tree lived in a scratchpad wiped between
              sessions: a gate whose input can vanish stops being runnable without anyone editing it.
  GEOMDIR     the measure records (for --stamps)
  CENSUS_DIR  ~/DNB/8703/tmp/census: montage.py maps master px into the 2400 dpi raw (r005's own transform);
              edgesheets/punch_declaration_table.json holds each hole's ENVELOPE (the PLANT's radius)
  NULL_PAGE   a page not in the file (default 051): left byte-identical

INSTRUMENT: per master pixel, the sd of the 4x4 raw pixels under it; TEXTURED (paper fibre or print) >= 2.2.
PRINT = connected textured components >= 0.2 mm2 among NON-WHITE master pixels (the outer pull's restated gate):
white paper inside a disc is paper and costs nothing; ink inside a disc is the cost.

ASSERTED IN THE RUN:
  - crops.txt: no crop box intersects any declared disc, nor any PLANT envelope (reported per page);
  - 153's declared centre lies within 0.5 mm of the RAW hole's centre -- the smooth (bed-through-the-tear) dark
    component nearest the declared centre in the raw, mapped through r005's transform (the file requires it);
  - NULL page byte-identical;
  - PLANT (each disc enlarged to its envelope, no other test): must paint >= 2.0 mm2 of print on 049 AND on 153;
  - CLEAN, RESTATED (control 2026-12-07/08; the first form failed on the torn paper RIM round each hole, which the
    instrument reads as print): on the fourteen holes on white paper, < 0.5 mm2 of print under the disc OUTSIDE the
    hole's own TORN AREA -- the connected non-white region (inside the disc) that contains the dark core (lum < 60,
    the core nearest the declared centre), the same region whose radius sized 063 and 064. Every hole also prints how
    much of the counted print lies inside the torn area, so the rim reading is shown, not assumed;
  - 049 and 153, EXPECTED-RED: the disc sits on a dark advertisement, the dark ink is non-white and connected to the
    core, so the torn area floods the disc and the restated measure reads ~0 there (measured 2026-12-07: 5.9 and 5.75
    of 6.15 mm2) -- it cannot see the trade.  They are held on the ORIGINAL measure, connected print under the WHOLE
    disc, at the recorded values below +- EXPECTED_TOL: WORSE fails; under CLEAN_MAX fails as NOW GREEN (remove it from
    the table); anything else outside the tolerance fails as CHANGED;
  - --stamps: the declared pages cut twice (with the file, and with it read as empty): every stamp line other than
    the FILLED BY DECLARATION notes identical, and one FILLED note per declared hole.
Thresholds declared here before the first run.

THE MEASURED BOX follows what the module ACTUALLY painted round each hole (a planted module may paint wider than the
record says), and every changed pixel belongs to its NEAREST declared centre: 094's holes lie 13 mm apart, and a box
that took in the neighbour's disc read a false 0.23 / 0.39 mm2 outside the torn area (found 2026-12-08, fixed before
any apply).

RECORDED RUNS (2026-12-08, live masters before the fill):
  - FIRST CLEAN, the original limit (print under the disc < 0.5): FAILED on the 14 -- 0.23-5.15 mm2, the torn paper
    RIM read as print.  Restated by control (outside the torn area) before the re-run.
  - CLEAN, restated: EXIT 0.  14 holes 0.0 outside the torn area; 049 3.78, 153 3.57 (EXPECTED-RED, held); 153's
    centre 0.02 mm from the raw hole; null 051 byte-identical; no crop reached.  --stamps: all 13 pages other lines
    identical, one FILLED note per hole.
  - PLANT, an r005 copy painting every disc 6 mm wider (R005_MODULE): EXIT 1 -- 050 5.83, 063 2.17, 064 2.32,
    098 3.33 mm2 outside the torn area; 049 103.69 and 153 74.39 EXPECTED-RED WORSE.  On the other 10 holes even the
    wider disc lands on blank margin and reads 0.0: the measure sees print; it cannot find print where there is none.
  - 2026-12-08, after the tear re-sizing (63acbee9), on the pre-fill masters: THIS GATE HAD NOT RUN SINCE d18e8877 --
    KeyError 492, its envelope table keyed to the first sixteen. Envelopes for 541 547 492 declared (r + 2.0 mm); 049
    restated 3.44. CLEAN: EXIT 0 (049 3.44, 153 3.57 held; null 051 identical). PLANT, the module 6 mm wider (shape
    included): EXIT 1 -- 049 98.87 WORSE; outside the torn area 050 8.58, 063 2.18, 064 2.32, 091 1.18, 092 1.47.
    082 reads 0.26 (under 0.5): its wider disc lands on blank margin, as ten of the sixteen did -- the plant LANDED
    (162.6 mm2 painted against 6.3), the measure finds little print there.
  - 2026-12-08, the envelope tied to the declared r (r + 2.0 for all 19, the shape's reach + 2.0 for 049): CLEAN EXIT 0;
    the trade plants land far past PLANT_MIN (049 53.59, 153 15.94 mm2). 153 now reads 3.58 against the held 3.57:
    the measured box is sized from the envelope (9.63 -> 3.40 mm), and a smaller box connects border print differently;
    inside the tolerance, and named here rather than left unexplained.
"""
import sys, os, json, shutil
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ND
Image.MAX_IMAGE_PIXELS = None
stamps_dir = None
if '--stamps' in sys.argv:
    i = sys.argv.index('--stamps'); stamps_dir = Path(sys.argv[i + 1]); del sys.argv[i:i + 2]
masters, geomdir, census = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
null_page = int(sys.argv[4]) if len(sys.argv) > 4 else 51
RULES = Path(__file__).resolve().parents[1] / 'rules'
sys.path.insert(0, str(RULES)); sys.path.insert(0, str(census))
if os.environ.get('R005_MODULE'):
    import importlib.util as _u
    _s = _u.spec_from_file_location('r005_masters_spread', os.environ['R005_MODULE']); M = _u.module_from_spec(_s)
    sys.modules['r005_masters_spread'] = M; _s.loader.exec_module(M)
else:
    import r005_masters_spread as M
import montage as MT
MM = M.MM; SUB = 4; TEX = 2.2; PLANT_MIN, CLEAN_MAX, COMP_MIN, CENTRE_MAX = 2.0, 0.5, 0.2, 0.5
EXPECTED_RED = {49: 3.44, 153: 3.57}   # mm2, original measure, the declared trade (control's restatement)
# 049 RESTATED 3.78 -> 3.44 (control, 2026-12-08, in writing BEFORE the cut, on the rehearsal's measurement): the paint is
# no longer a 1.40 mm disc reaching onto the advertisement but the declared tear grown 0.2 mm (r005-punch-tear.txt,
# `shape`), so less of the printed panel lies under it. The < 128 measure agrees in direction (2.75 -> 1.47 mm2).
EXPECTED_TOL = 0.10
TRADE = set(EXPECTED_RED)
rec = M.punch_fill_record(); assert rec, 'r005-punch-fill.txt is empty or missing'
# THE PLANT ENVELOPE IS A RULE, NOT A TABLE (control 2026-12-08): the declared r + 2.0 mm, or for a `shape` hole its
# painted reach (the tear's farthest pixel + PUNCH_SHAPE_GROW_MM) + 2.0. The measured table it replaces
# (edgesheets/punch_declaration_table.json) went stale twice: three holes added after it made this gate unrunnable
# (KeyError 492), and the tear re-sizing (63acbee9) moved 15 of its 16 radii PAST their envelopes (081: 2.07 against
# r 3.03), turning an overshoot into an undershoot -- a plant that cannot fail.  Tied to the declared radius, it cannot.
_tears = M.punch_tear_record(); env = {}
for _P, _v in rec.items():
    for _x, _y, _r, _row, _h in _v:
        if _r is None:
            _t = _tears[(_P, _h)]; _r = float(np.hypot(_t[:, 0] - _x, _t[:, 1] - _y).max()) / MM + M.PUNCH_SHAPE_GROW_MM
        env[_h] = round(_r + 2.0, 2)
bad = []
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
    blk = a[:h * SUB, :w * SUB].reshape(h, SUB, w, SUB)
    return blk.std((1, 3)), blk.mean((1, 3))
def connected(a):
    lab, n = ND.label(a, structure=np.ones((3, 3)))
    if not n: return a & False
    sz = ND.sum(a, lab, range(1, n + 1)) / MM ** 2
    return np.isin(lab, 1 + np.nonzero(sz >= COMP_MIN)[0])
# crops
crops = RULES.parents[3] / 'issues' / M.ISSUE / 'crops.txt'
cbox = {}
for l in crops.read_text(encoding='utf-8').splitlines():
    w = l.split()
    if len(w) >= 4 and not l.startswith('#') and w[0] != 'file' and w[2].isdigit():
        ox, oy = (int(v) for v in w[3].lstrip('+').split('+')); cw, ch = (int(v) for v in w[4].split('x'))
        cbox.setdefault(int(w[2]), []).append((w[0], ox, oy, ox + cw, oy + ch))
def hits_crop(P, x, y, r):
    return [n for n, a, b, c, d in cbox.get(P, []) if a - r <= x <= c + r and b - r <= y <= d + r]
mm2 = lambda a: round(float(a.sum()) / MM ** 2, 2)
for P in sorted(rec):
    m0 = np.asarray(Image.open(masters / f'{P:03d}.png').convert('RGB')).copy(); H, W = m0.shape[:2]
    geo = MT.page_geo(P)
    clean = M.apply_punch_fill(m0.copy(), P, rec)[0]
    plant = M.apply_punch_fill(m0.copy(), P, rec, radius={h: env[h] for *_, h in rec[P]})[0]
    nonwhite = m0.mean(2) < 240
    for x, y, r_mm, row, hole in rec[P]:
        # the measured box follows what the module ACTUALLY painted round this hole (a planted module may paint wider than
        # the record says), never less than the declared disc and the envelope, + 1 mm
        Rn = int(20 * MM); nb = (max(0, x - Rn), max(0, y - Rn), min(W, x + Rn), min(H, y + Rn))
        # every changed pixel belongs to its NEAREST declared centre on the page (094's holes lie 13 mm apart)
        NY, NX = np.ogrid[nb[1]:nb[3], nb[0]:nb[2]]
        own = np.ones((nb[3] - nb[1], nb[2] - nb[0]), bool)
        for ox, oy, *_ in rec[P]:
            if (ox, oy) != (x, y): own &= (NY - y) ** 2 + (NX - x) ** 2 <= (NY - oy) ** 2 + (NX - ox) ** 2
        ch = (clean[nb[1]:nb[3], nb[0]:nb[2]] != m0[nb[1]:nb[3], nb[0]:nb[2]]).any(2) & own
        cy_, cx_ = np.nonzero(ch); painted = float(np.hypot(cy_ + nb[1] - y, cx_ + nb[0] - x).max()) / MM if cy_.size else 0.0
        mine = np.zeros((H, W), bool); mine[nb[1]:nb[3], nb[0]:nb[2]] = own
        r_mm = r_mm if r_mm is not None else painted      # a `shape` hole (049) has no r: its reach is what it painted
        R = int((max(r_mm, env[hole], painted) + 1) * MM); box = (max(0, x - R), max(0, y - R), min(W, x + R), min(H, y + R))
        sd, mu = raw_texture(P, geo, box)
        tex = np.zeros((H, W), bool); tex[box[1]:box[3], box[0]:box[2]] = sd >= TEX
        reg = np.zeros((H, W), bool); reg[box[1]:box[3], box[0]:box[2]] = True
        cp = reg & mine & (clean != m0).any(2); pp = reg & mine & (plant != m0).any(2)
        c_ink, p_ink = mm2(connected(cp & tex & nonwhite)), mm2(connected(pp & tex & nonwhite))
        # the hole's own torn area: inside the declared disc, the non-white region holding the dark core nearest the centre
        Y, X = np.ogrid[0:H, 0:W]; disc = reg & mine & ((Y - y) ** 2 + (X - x) ** 2 <= (max(r_mm, painted) * MM) ** 2)
        lum = m0.mean(2); dl, _ = ND.label(disc & (lum < 60), structure=np.ones((3, 3)))
        ids = [i for i in np.unique(dl) if i]
        if ids:
            def dist(i):
                yy, xx = np.nonzero(dl[box[1]:box[3], box[0]:box[2]] == i)
                return np.hypot(yy + box[1] - y, xx + box[0] - x).min()
            core = dl == min(ids, key=dist)
            nl, _ = ND.label(disc & nonwhite, structure=np.ones((3, 3)))
            torn = np.isin(nl, [v for v in np.unique(nl[core]) if v])
        else:
            torn = np.zeros((H, W), bool)
        counted = connected(cp & tex & nonwhite)
        c_out = mm2(connected(cp & tex & nonwhite & ~torn)); c_in = mm2(counted & torn)
        ch_c = hits_crop(P, x, y, r_mm * MM); ch_p = hits_crop(P, x, y, env[hole] * MM)
        line = (f'{P:03d} hole {hole} row {row}: CLEAN r {r_mm} mm painted {mm2(cp)} mm2, print under it {c_ink} mm2 '
                f'(inside the torn area {c_in}, torn area {mm2(torn)} of disc {mm2(disc)}; OUTSIDE it {c_out}) | '
                f'PLANT r {env[hole]} mm print {p_ink} mm2 | crops reached: clean {ch_c or "none"}, plant {ch_p or "none"}')
        if P == 153:
            # the raw hole: the smooth dark component (bed through the tear) nearest the declared centre
            smooth = (sd < TEX) & (mu < 60)
            lab, n = ND.label(smooth, structure=np.ones((3, 3)))
            best = None
            for i, sl in enumerate(ND.find_objects(lab), 1):
                if sl is None: continue
                c = lab[sl] == i
                if c.sum() / MM ** 2 < 0.05: continue
                ys, xs = np.nonzero(c); gy = ys.mean() + sl[0].start + box[1]; gx = xs.mean() + sl[1].start + box[0]
                dd = np.hypot(gx - x, gy - y) / MM
                if best is None or dd < best[0]: best = (dd, gx, gy, c.sum() / MM ** 2)
            if best is None: bad.append('153: no smooth dark raw component near the declared centre')
            else:
                line += f' | RAW hole centre ({best[1]:.0f}, {best[2]:.0f}) px, {best[3]:.2f} mm2, {best[0]:.2f} mm from the declared centre'
                if best[0] > CENTRE_MAX: bad.append(f'153: declared centre {best[0]:.2f} mm from the raw hole (> {CENTRE_MAX})')
        print(line, flush=True)
        if ch_c: bad.append(f'{P:03d} hole {hole}: a declared disc reaches crop(s) {ch_c}')
        if P in TRADE:
            if p_ink < PLANT_MIN: bad.append(f'{P:03d}: the PLANT paints only {p_ink} mm2 of print -- the check cannot see the trade')
            want = EXPECTED_RED[P]
            if c_ink > want + EXPECTED_TOL: bad.append(f'{P:03d} hole {hole}: EXPECTED-RED got WORSE: {c_ink} mm2 > {want} + {EXPECTED_TOL}')
            elif c_ink < CLEAN_MAX: bad.append(f'{P:03d} hole {hole}: NOW GREEN ({c_ink} mm2) -- remove it from the table')
            elif c_ink < want - EXPECTED_TOL: bad.append(f'{P:03d} hole {hole}: EXPECTED-RED CHANGED: {c_ink} mm2, recorded {want}')
            else: print(f'  EXPECTED-RED {P:03d}: {c_ink} mm2 (recorded {want} +- {EXPECTED_TOL}) -- the declared trade', flush=True)
        elif c_out >= CLEAN_MAX: bad.append(f'{P:03d} hole {hole}: CLEAN paints {c_out} mm2 of print outside the torn area')
    MT._raw.clear()
if null_page in rec: bad.append(f'null page {null_page} is in the file')
m = np.asarray(Image.open(masters / f'{null_page:03d}.png').convert('RGB')).copy()
out, notes, st = M.apply_punch_fill(m.copy(), null_page, rec)
same = np.array_equal(out, m) and not notes
print(f'NULL page {null_page:03d}: byte-identical {same}')
if not same: bad.append(f'null page {null_page} changed')
if stamps_dir is not None:
    pages = sorted(rec)
    def cut_into(out, record):
        if out.exists(): shutil.rmtree(out)
        (out / 'geometry').mkdir(parents=True)
        for q in geomdir.glob('[0-9][0-9][0-9].json'): shutil.copy2(q, out / 'geometry' / q.name)
        M.OUT_GEOM = out / 'geometry'; M.OUT_MASTER = out / 'masters'; M.OUT_CUT = M.OUT_GEOM / 'cut'
        keep = M.punch_fill_record; M.punch_fill_record = (lambda: record)
        try: M.cut(pages)
        finally: M.punch_fill_record = keep
        return {q: (out / 'masters' / f'{q:03d}.stamp.txt').read_text() for q in pages}
    a_, b_ = cut_into(stamps_dir / 'with', rec), cut_into(stamps_dir / 'without', {})
    split = lambda t: [x.strip() for x in t.replace(';', '\n').splitlines() if x.strip()]
    filled = lambda x: x.startswith('FILLED BY DECLARATION')
    for q in pages:
        a = [x for x in split(a_[q]) if not filled(x)]; b = split(b_[q]); nf = sum(filled(x) for x in split(a_[q]))
        print(f'STAMPS {q:03d}: other lines identical {a == b}; FILLED notes {nf} of {len(rec[q])}')
        if a != b: bad.append(f'{q:03d}: the fill changed another stamp line: ' + '; '.join(sorted(set(a) ^ set(b)))[:300])
        if nf != len(rec[q]): bad.append(f'{q:03d}: {nf} FILLED notes for {len(rec[q])} declared holes')
print('FAIL: ' + '; '.join(bad) if bad else 'all assertions hold')
print('EXIT', int(bool(bad))); sys.exit(int(bool(bad)))
