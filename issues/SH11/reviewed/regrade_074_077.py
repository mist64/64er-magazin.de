#!/usr/bin/env python3
"""074 and 077 graded WITH the paper-yellowing field, on hand-traced page boxes.  Run with ISSUE=SH11.

What failed: r005_masters_sheet could not trace either page and published the whole levelled sheet
(`uncropped sheet`, 213.3 x 304.9 / 305.0 mm), so FIELD_PAGE_MM refused the box and the field was NOT APPLIED
(check 7g).  074 is the full-bleed black te-wi ad: both finders lock onto its two light panels (183.1 x 269.7 mm).
077 is the right half of the full-bleed "Unschlagbar!" Markt&Technik spread (174.2 x 297.3 mm).  The ink/bed
retry fails on both because the black bleed is photometrically the bed (trace_page() docstring, 49050f02).
005b then centred an A4 window in the uncropped sheet and took in ~84 px of the grey backing at the foot of both
pages and ~36 px of bed at 074's right (looked at: ~/DNB/SH11/tmp/work/a4chk/feet.png).

Both are CASE (a), not (b): the leaf really is ~210 x 297 mm and carries uninked paper -- 077 is half bare
paper with the browning plainly in it (sheets600 top rows R-B +22 against +1 at 9 mm in), 074 has its two
uninked panels.  So, as SH09 p031 and SH10 p023 (issues/SH10/reviewed/regrade_023.py, the precedent this
follows): OVERRIDE.  r005_masters_sheet is imported unchanged and run on the named page alone; the only change
is the traced box, replaced after level_and_trace() has run its bed drop.  The class field_low.txt is applied
on that box; no refit (both pages were rejected from the fit; 174 pages carry the class shape).

THE BOXES, measured by hand on sheets600/NNN.png (the levelled sheet, which for an uncropped page is the
master's own frame: sheet-box 0 0).  Per every 8th row/column, 20 mm clear of the corners, the last pixel of
page before the outer material, then the INNER percentile of each edge, so that no bed, backing or torn
fringe is inside the box and the most a tilted edge costs is a sliver of the page's own margin:
  074 foot : page = 9-px running median lum < 60 and R-B > -9 (ground lum 36-39 R-B -5/-6; edge shadow R-B
             -7..-15; backing lum >= 100 R-B <= -19).  n=512, median 7028, p5 7017, tilt +0.18 deg.
  074 right: the torn gutter (a verso's Bund) with white fibre fringe and the yellow prop beyond it in the
             lower half; read by eye at y 1500/3500/5500/6700 as x ~4965/4961/4953/4945, and the line
             measure's p5 4938.  -> 4940.
  074 left : the centre-band profile said "runs off the frame", and in the upper half the frame edge holds
             the LEVELLING ROTATION'S FILL, not page: a wedge 27 px -> 3 px down the page (= this page's 0.2-0.4
             deg levelling), black in the tracer, and rendered by the low profile's density model as a flat
             saturated yellow R 255 G 242 B 45 on sheets600/masters600 (p50 == p99, no texture).  NOT the prop:
             the RAW thumb reads R 44 G 40 B 40 there, nothing saturated (control's measurement).  Note that this
             colour passes prop_mask, so a prop census taken on MASTERS would see "prop" on every levelled page.
             Per every 8th row, y 12-7012, the run of non-page pixels from the frame edge (fill G-B > 60 &
             lum > 120, or bed / backing lum > 60 or R-B < -9): max 27, p99 25, p50 2; by fifths down the page
             27/18/7/3/3.  -> 28.
  074 top  : same test per every 8th column, x 28-4935: max 20, p99 18, p50 9; by fifths 6/11/15/17/20.
             -> 21.  (Bed on the left above the sheet, the same rotation fill on the right.)
  So 074's box is 208.0 x 296.2 mm, narrower than A4 because the leaf lies ~0.2 deg off the levelled
  type; 005b's window then needs ~49 x 20 px of fill, which on a black ad must be MIRRORED, not painted
  (r005_a4_window.md recovery C): re-cut with FILL=mirror.
  077 foot : page = lum >= 200.  n=512, median 7022, p5 7014, tilt +0.29 deg.
  077 right: page = lum >= 120.  n=783, median 4990, p5 4982.
  077 left : the gutter shadow, x 0-12; page = first lum >= 60.  n=783, median 10, p95 18.
  077 top  : the paper runs off the frame (sheets600 row 0 lum 228, R-B +22: browned paper, no bed).
Scripts and numbers: ~/DNB/SH11/tmp/work/a4chk/{prof.py,box.py,box074.py} and their output in LOG.md.

Proof (before/after % tinted at the edges) goes in reviewed/field-not-applied.txt and LOG.md.
Pre-fix artefacts are kept under <tmp>/recovery/NNN.prefield/.  Refuses a master that already carries this
OVERRIDE.  After it: re-run `FILL=mirror r005_a4_window.py 74 77` (named), and re-take r005 checks 1-7g for them.
"""
import shutil
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools/img/scan2ocr/rules"))
import r005_masters_sheet as R  # noqa: E402

BOXES = {                      # sheets600/NNN.png frame (the levelled sheet, 600 dpi): x0 y0 x1 y1
    74: (28, 21, 4940, 7017),
    77: (18, 0, 4982, 7014),
}
WHY = {
    74: "full-bleed black ad, both finders lock onto its light panels (183.1 x 269.7 mm)",
    77: "right half of a full-bleed spread, black bleed read as bed (174.2 x 297.3 mm)",
}
TAG = "OVERRIDE field"
pages = [int(a) for a in sys.argv[1:]] or sorted(BOXES)
tmp = Path(R.ISS.tmp)

_locate = R.Traced.locate


def locate(self):
    _locate(self)
    if self.page not in BOXES:
        return self
    x0, y0, x1, y1 = BOXES[self.page]
    ys, xs = np.arange(self.h)[:, None], np.arange(self.w)[None, :]
    self.keep = (xs >= x0) & (xs <= x1) & (ys >= y0) & (ys <= y1)   # REPLACES keep: see regrade_023.py
    self.box = (x0, y0, x1, y1)
    self.page_w_mm, self.page_h_mm = (x1 - x0) / R.MM, (y1 - y0) / R.MM
    self.klass = R.page_class(self.page_w_mm, self.page_h_mm)
    if self.klass is None or not R.field_box_ok(self.page_w_mm, self.page_h_mm):
        sys.exit(f"hand box {self.box} is {self.page_w_mm:.1f} x {self.page_h_mm:.1f} mm: "
                 f"not a page the field takes")
    self.why = None
    self.notes[:] = [n for n in self.notes if not n.startswith("NOT CROPPED")]
    self.notes.append(
        f"{TAG}: the trace failed ({WHY[self.page]}); page box traced by hand on sheets600, "
        f"{x0} {y0} {x1} {y1} = {self.page_w_mm:.1f} x {self.page_h_mm:.1f} mm, and the class field "
        f"applied on it; issues/SH11/reviewed/regrade_074_077.py")
    return self


R.Traced.locate = locate

for page in pages:
    stem = f"{page:03d}"
    st = R.OUT_MASTER / f"{stem}.stamp.txt"
    if TAG in st.read_text(encoding="utf-8"):
        print(f"{stem} already carries the field OVERRIDE; nothing done")
        continue
    pre = tmp / "recovery" / f"{stem}.prefield"
    if not (pre / "masters600" / f"{stem}.stamp.txt").exists():
        for d, names in ((R.OUT_MASTER, (".png", ".stamp.txt")), (R.OUT_SHEET600, (".png",)),
                         (R.OUT_CMYK, (".tif", ".colors.txt")), (R.OUT_DEBUG, (".png",))):
            (pre / d.name).mkdir(parents=True, exist_ok=True)
            for ext in names:
                shutil.copy2(d / f"{stem}{ext}", pre / d.name / f"{stem}{ext}")
        print(f"{stem}: automatic artefacts kept under {pre}")
    R.process(page)
    out = st.read_text(encoding="utf-8")
    assert TAG in out and "NOT APPLIED" not in out, f"{stem}: stamp does not say what was done"
    print("\n".join(l for l in out.splitlines() if l.split(" ", 1)[0] in
                    ("field", "field-sha", "page-class", "page-size", "page-px", "sheet-box", "notes",
                     "field-page-gain")))
