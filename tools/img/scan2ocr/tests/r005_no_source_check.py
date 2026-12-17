"""r005 NO-SOURCE INVARIANT (control 2026-12-08): a master pixel with no scan under it is unknown -- white, counted.

usage: r005_no_source_check.py GEOMDIR SCRATCH [PAGES]   (PAGES: comma list; default every page with a measure record)

The whole issue (or PAGES) is cut TWICE into SCRATCH from the live measure records: WITH the invariant (r005 as it
stands) and WITHOUT it (no_source_mask replaced by an all-False mask in this process only).  An INDEPENDENT no-source
set is computed per page through a LOCAL, dpi-aware m2raw (since 2026-12-10; it was census/montage.m2raw, a file in one
issue's scratch tree with a hard-coded 4:1) -- built from the stamp's sheet-box, not from cut_page's variables -- as: some of the 16 scan pixels under the master pixel lie outside the
scan.  ASSERTED:
  - NULL TEST over every page cut: every pixel that differs between WITH and WITHOUT is in the independent set and is
    255 in WITH; the pages that change are listed with their pixel counts (any changed pixel with a source FAILS);
  - CLEAN: in WITH, no pixel of the independent set is non-white (< 255), on any page;
  - RECORDED RED: in WITHOUT, the same count is > 0 on at least one page (the defect exists without the invariant);
  - PLANT: page 050's MASTER gets a dark stripe over its outer 20 columns (which lie beyond the scan) after
    `unknown` is painted and before the invariant runs; cut WITH, no dark no-source pixel survives; cut WITHOUT, the
    stripe is there (> 2.0 mm2).  (A stripe planted in the SHEET cannot test this: `unknown` paints it first.)
  - STAMPS: WITH and WITHOUT differ only in the NO SOURCE note and the unknown line.
Thresholds declared here before the first run.

RECORDED RUN (2026-12-08, the whole issue, 192 pages): EXIT 0.
  - NULL TEST: 4 of 192 pages change -- 078 443 px (0.79 mm2), 102 6929 (12.42), 103 3513 (6.30), 181 717 (1.29);
    every changed pixel a no-source pixel and 255; stamps differ only in the NO SOURCE note and the unknown line.
    078 is not a full-bleed page: the mechanism is not confined to full bleed, which a declared list would have missed.
  - CLEAN: 0 non-white no-source pixels remain on any page.  RECORDED RED: without the invariant, 20.79 mm2 of them.
  - PLANT 050: WITH 0.000 mm2, WITHOUT 214.159 mm2.
  - The first PLANT (a stripe in 050's SHEET) could not fail: on a traced page `unknown` whitens every no-source pixel
    before the invariant sees it.  The plant now goes into the MASTER, after `unknown` and before the invariant.
  - The first whole-issue run died in cut(pages) (a partial-report file name built from all 192 page numbers passes
    the OS limit); a whole-issue run calls cut() with no page list.  A second died on a punch-fill declaration line
    (d18e8877, fixed in 4d5b297b), not on the invariant.
  - 2026-12-09: THIS FILE DID NOT PARSE.  The docstring had no closing quotes (SyntaxError: unterminated triple-quoted
    string), so the gate could not run at all while its record above said EXIT 0: written up after its last run and
    committed in 3eb16727 without being run again -- the same defect, the same day, as r005_paper_edge_check.py
    (21f2ba63).  Found when every r005 gate was run after the owner-erase guard; a parse of every tests/*.py at HEAD
    found exactly these two.  RESTORED (the closing quotes only) and RE-RUN, the whole issue, 2026-12-09: EXIT 0, the
    same as 2026-12-08 -- NULL 4 of 192 (078 443, 102 6929, 103 3513, 181 717 px), RECORDED RED 20.792 mm2, PLANT 050
    WITH 0.000 / WITHOUT 214.159 mm2.

8704 (2026-12-10): made dpi-aware and self-contained so it can test the 600 dpi path (it reduces by the scan's own pHYs, and the far
sub-pixel is (reduce-1)/reduce), and the PLANT page is CHOSEN from the sample (the page whose outer 20 columns carry the most no-source area)
instead of being 8703's p050.  Run on a sample that holds BOTH resolutions: a check that only ever runs on the old path does not test new code.
The PLANT now runs once per resolution present in the sample.

RECORDED RUN (8704, 2026-12-10, 9 pages 143 142 1 150 (2400 dpi) and 54 70 100 131 123 (600 dpi)): EXIT 0, "all assertions hold".
NULL TEST 0 of 9 (0 of 23 in a wider run, including the full-bleed 143 at 0.42 deg); no natural instance of the defect on any sampled page,
and the check SAYS SO: "NO PAGE OF THIS ISSUE'S SAMPLE EXERCISES THE INVARIANT (max |skew| 0.42 deg; the non-paper-edge pages are square) ... the
invariant was not NEEDED here" -- a different claim from "the invariant worked on this issue's pages".  PLANTS, one per resolution: p100 (600 dpi)
dark no-source WITH 0.000 / WITHOUT 251.469 mm2; p150 (2400 dpi) WITH 0.000 / WITHOUT 251.469 mm2.
VERDICT (control 2026-12-10): the plant is the red, always; a natural instance is not required but, if present, must be cleared (CLEAN/NULL);
the decision is r005_no_source_verdict.verdict(), tested by test_r005_no_source_verdict.py.  The earlier rule failed any healthy issue.
"""
import sys, os, json, shutil, re
from pathlib import Path
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
sys.path.insert(0, str(Path(__file__).resolve().parent))
from r005_no_source_verdict import verdict
geomdir, scratch = Path(sys.argv[1]), Path(sys.argv[2])
RULES = Path(__file__).resolve().parents[1] / 'rules'; sys.path.insert(0, str(RULES))
import r005_masters_spread as M
ALL = len(sys.argv) <= 3
pages = [int(p) for p in sys.argv[3].split(',')] if len(sys.argv) > 3 else sorted(int(q.stem) for q in geomdir.glob('[0-9][0-9][0-9].json'))
MM = M.MM; PLANT_PAGE, PLANT_MIN = None, 2.0     # PLANT_PAGE is CHOSEN below: the sampled page with the most no-source area in its outer 20 columns
bad = []

def cut_into(out, enabled, plant=False):
    if out.exists(): shutil.rmtree(out)
    (out / 'geometry').mkdir(parents=True)
    for q in geomdir.glob('[0-9][0-9][0-9].json'): shutil.copy2(q, out / 'geometry' / q.name)
    for q in geomdir.glob('fit*.json'): shutil.copy2(q, out / 'geometry' / q.name)
    M.OUT_GEOM = out / 'geometry'; M.OUT_MASTER = out / 'masters'; M.OUT_CUT = M.OUT_GEOM / 'cut'
    keep_ns, keep_open = M.no_source_mask, M.Image.open
    if not enabled: M.no_source_mask = lambda *a, **k: np.zeros((M.MASTER_H_PX, M.MASTER_W_PX), bool)
    keep_fill = M.apply_punch_fill
    if plant:
        # INTO THE MASTER, after `unknown` was painted and before the invariant: on a page whose edges are traced,
        # `unknown` already whitens every no-source pixel, so a stripe planted in the SHEET is painted before the
        # invariant can see it (the first plant did exactly that, 2026-12-08).  Dark into the outer 20 columns.
        def planted(master, page, *a, **k):
            out = keep_fill(master, page, *a, **k)
            if page == PLANT_PAGE:                             # the outer 20 columns: left on an even page, right on an odd one
                if page % 2 == 0: out[0][:, :20] = 40
                else: out[0][:, -20:] = 40
            return out
        M.apply_punch_fill = planted
    # no page list for a whole-issue run: cut(pages) names its partial-fit report after every page, and with all 186
    # the file name passes the OS limit (the first full run died on it, 2026-12-08)
    try: M.cut([PLANT_PAGE] if plant else (None if ALL else pages))
    finally: M.no_source_mask, M.Image.open, M.apply_punch_fill = keep_ns, keep_open, keep_fill
    return out / 'masters'

# THE INDEPENDENT TRANSFORM IS LOCAL AND dpi-AWARE (8704, 2026-12-10).  It used to be census/montage.m2raw, a file in ONE issue's scratch
# tree whose `* 4` assumed a 2400 dpi scan -- so on a mixed-resolution issue the instrument and the thing it checks would both have
# been wrong on the 600 dpi pages, or the check would not have run at all.  Same transform as before (master + the stamp's sheet-box ->
# levelled sheet -> _level_rot(-angle) -> raw), the reduce read from THIS scan's own pHYs.
def m2raw(P, x, y, geo, reduce):
    g, sb = geo; w, h = g['sheet_px']
    xr, yr = M._level_rot(x + sb[0], y + sb[1], w, h, -g['skew']['angle'])
    return xr * reduce, yr * reduce

def independent_nosource(P, stamp_path):
    g = json.load(open(geomdir / f'{P:03d}.json'))
    sb = next(list(map(int, l.split()[1:5])) for l in open(stamp_path) if l.startswith('sheet-box'))
    geo = (g, sb); scan = M.SCAN_DIR / f'{P:03d}.png'; SW, SH = Image.open(scan).size; R = M.scan_reduce(scan)
    (ax, ay), (bx, by), (cx, cy) = m2raw(P, 0, 0, geo, R), m2raw(P, 1, 0, geo, R), m2raw(P, 0, 1, geo, R)
    u = np.arange(M.MASTER_W_PX)[None, :].astype(float); v = np.arange(M.MASTER_H_PX)[:, None].astype(float)
    out = np.zeros((M.MASTER_H_PX, M.MASTER_W_PX), bool)
    far = (R - 1.0) / R                                      # the far sub-pixel of the block: 0.75 at 4:1, 0 at 1:1
    for dx in (0.0, far):
        for dy in (0.0, far):
            X = ax + (bx - ax) * (u + dx) + (cx - ax) * (v + dy); Y = ay + (by - ay) * (u + dx) + (cy - ay) * (v + dy)
            out |= (X < 0) | (Y < 0) | (X > SW - 1) | (Y > SH - 1)
    return out

W_, WO = cut_into(scratch / 'with', True), cut_into(scratch / 'without', False)
changed_pages, red_total = [], 0.0
strip_ns = {}                                                  # page -> no-source mm2 in the outer 20 columns (candidates for the plant)
for P in pages:
    a = np.asarray(Image.open(W_ / f'{P:03d}.png').convert('RGB')); b = np.asarray(Image.open(WO / f'{P:03d}.png').convert('RGB'))
    ns = independent_nosource(P, W_ / f'{P:03d}.stamp.txt')
    strip_ns[P] = float((ns[:, :20] if P % 2 == 0 else ns[:, -20:]).sum()) / MM ** 2
    ch = (a != b).any(2); n = int(ch.sum())
    sourced_changed = int((ch & ~ns).sum()); not_white = int((ch & (a != 255).any(2)).sum())
    clean = int((ns & (a != 255).any(2)).sum()); red = int((ns & (b != 255).any(2)).sum()); red_total += red / MM ** 2
    if n: changed_pages.append((P, n, round(n / MM ** 2, 3)))
    if sourced_changed: bad.append(f'{P:03d}: {sourced_changed} changed px HAVE a source')
    if not_white: bad.append(f'{P:03d}: {not_white} changed px are not 255')
    if clean: bad.append(f'{P:03d}: CLEAN {clean} non-white no-source px remain')
    sa = [x.strip() for x in (W_ / f'{P:03d}.stamp.txt').read_text().replace(';', '\n').splitlines()]
    sb_ = [x.strip() for x in (WO / f'{P:03d}.stamp.txt').read_text().replace(';', '\n').splitlines()]
    diff = sorted(set(sa) ^ set(sb_)); other = [x for x in diff if not x.startswith('NO SOURCE') and not x.startswith('unknown')]
    if other: bad.append(f'{P:03d}: the invariant changed another stamp line: {other[:2]}')
    if n or red: print(f'{P:03d} changed {n} px ({n / MM ** 2:.3f} mm2); without the invariant {red} non-white no-source px; stamp diff {diff[:3]}', flush=True)
print(f'NULL TEST: {len(changed_pages)} of {len(pages)} pages change: {changed_pages}')
print(f'RECORDED RED (without the invariant): {red_total:.3f} mm2 of non-white no-source pixels over the run')
# PLANT, ONE PER RESOLUTION PRESENT IN THE SAMPLE (8704: the invariant is also new code on a 600 dpi page).  On the sampled page of each
# resolution whose outer 20 columns carry the most no-source area (the stripe has to land on pixels with no scan under them).
by_res = {}; plants = {}
for P, v in strip_ns.items():
    by_res.setdefault(M.scan_dpi(M.SCAN_DIR / f'{P:03d}.png'), []).append((v, P))
for dpi_, cands in sorted(by_res.items()):
    PLANT_PAGE = max(cands)[1]
    print(f'PLANT page chosen at {dpi_} dpi: {PLANT_PAGE:03d} ({strip_ns[PLANT_PAGE]:.3f} mm2 no-source in its outer 20 columns)')
    if strip_ns[PLANT_PAGE] < PLANT_MIN: bad.append(f'PLANT {dpi_} dpi: no sampled page has {PLANT_MIN} mm2 of no-source in its outer 20 columns (best {strip_ns[PLANT_PAGE]:.3f})')
    PW, PWO = cut_into(scratch / 'plant_with', True, plant=True), cut_into(scratch / 'plant_without', False, plant=True)
    pa = np.asarray(Image.open(PW / f'{PLANT_PAGE:03d}.png').convert('RGB')); pb = np.asarray(Image.open(PWO / f'{PLANT_PAGE:03d}.png').convert('RGB'))
    pns = independent_nosource(PLANT_PAGE, PW / f'{PLANT_PAGE:03d}.stamp.txt')
    pw = float((pns & (pa < 200).any(2)).sum()) / MM ** 2; pwo = float((pns & (pb < 200).any(2)).sum()) / MM ** 2
    print(f'PLANT {PLANT_PAGE:03d} ({dpi_} dpi): dark no-source px WITH {pw:.3f} mm2, WITHOUT {pwo:.3f} mm2')
    plants[dpi_] = (pw, pwo)
skews = {P: abs(json.load(open(geomdir / f'{P:03d}.json'))['skew']['angle']) for P in pages}
edge_src = {P: json.load(open(geomdir / f'{P:03d}.json'))['edges']['source'] for P in pages}
fullbleed = sorted(P for P in pages if edge_src[P] != 'paper')
vbad, vlines = verdict(red_total, plants, PLANT_MIN, f'sampled pages: max |skew| {max(skews.values()):.2f} deg; non-paper-edge pages in the sample: {fullbleed or "none"} at skew {[round(skews[P], 2) for P in fullbleed] or "-"}')
bad.extend(vbad)
for l in vlines: print(l)
print('FAIL: ' + '; '.join(bad[:20]) if bad else 'all assertions hold')
print('EXIT', int(bool(bad))); sys.exit(int(bool(bad)))
