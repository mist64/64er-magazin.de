#!/usr/bin/env python3
"""
Step 005, SPREAD variant -- raw 2400 dpi scan -> the 600 dpi masters r010 reads.

    r005_masters_spread   the frame holds a clipped SPREAD  (8610, the monthlies)  <- this file
    r005_masters_sheet    the frame holds one loose SHEET   (SH8601)

The suffix NAMES THE VARIANT; exactly one runs per issue (see r005_masters_sheet
for why that is not a `9b`).  Both write <tmp>/masters600/NNN.png.

What this variant is for.  The monthly was disbound into A3 SHEETS, held in a
rigid 6-hole binder clip, and each sheet was scanned twice, one A4 half per
frame with some overlap.  MEASURED on 8610's 150 dpi thumbs:

    top          a grey bed strip, lum ~130-185 -- NOT the near-black bed of
                 SH8601; the paper-distance mask sees it, BED_LUM would not
    bottom       the yellow prop, ~7 mm deep
    outer side   usually OFF-FRAME: the paper runs to the frame edge
    inner side   the FOLD, then the neighbour half of the same sheet -- blank
                 margin on some pages, its content on others
    on the fold  6 clip holes, 3 vertical pairs: dark teardrops 0.42-1.06 mm
                 across the crease and up to 2.84 mm along it (MEASURED on
                 p100/p101's sheets600)

Even page -> neighbour on the RIGHT, odd -> LEFT.  Sheet pairing is k <-> 201-k.

Why the master is anchored on the PRINTED WORDMARK and not on the paper: the
outer trim is often not in the frame, and print-to-trim registration varies,
so a trace-based page box would align the paper and misalign the type.  The
"64'er" wordmark is print-registered to the content, is the same glyph on
every page, and sits in the outer-bottom corner.  8609's masters were made
this way and the corpus was measured on them.

Two phases, because the window offsets are an ISSUE-WIDE fit:

    measure [pages..]   per page, heavy: level at 2400, grade, then measure the
                        geometry on the levelled 600 dpi sheet -> geometry/NNN.json
    cut                 issue-wide: fit ONE (S, B) per parity over the pages
                        that have their own logo, then cut every master off
                        sheets600 with paper-white fills -> masters600/NNN.png

`measure` is what a change to the grade or the finders re-runs; `cut` is
seconds a page and is re-run alone after a change to the fit or the fills.
Page numbers are positional so the work can be split across processes.  No
flags, no env knobs.
"""

import json
import math
import os
import re
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ND
from scipy.signal import fftconvolve

from r005_masters import (
    HERE, ISSUE, ISS, MM, MASTER_DPI, THUMB_DPI, scan_dpi, grade_for,
    SKEW_RESIDUAL_MAX, SKEW_COARSE, CLEAN_PCT, TRACE_BANDS, BODY_PAPER_FRAC,
    DEBUG_REDUCE, DEBUG_COLOR, DEBUG_WIDTH, DEBUG_STEP,
    ANCHORS, LEVELS, HAVE_PROFILE, GRADE_SHA,
    SKEW_PEAK_MIN, SKEW_WEAK_MAX_DEG,
    PageFailed, measure_skew, skew_peakiness,
    separate_and_render, archive_cmyk, save_master, write_profile, stamp_text,
    paper_mask, prop_mask, boundaries, trace, tilt,
)

Image.MAX_IMAGE_PIXELS = None

VARIANT = "r005_masters_spread"
BINDING = "spread"

# --- the master ------------------------------------------------------------
# Exactly A4 at 600 dpi, every page, anchored on the wordmark (see the module
# docstring).  4961 x 7016.  8609's masters are 4960 x 7015 because they were
# reduced 4:1 from an odd-sized 2400 window; one pixel is 0.04 mm and r010's
# geometry is fractional, so the two issues share a coordinate system to
# within that.
A4_W_MM, A4_H_MM = 210.0, 297.0
MASTER_W_PX = int(round(A4_W_MM * MM))       # 4961
MASTER_H_PX = int(round(A4_H_MM * MM))       # 7016

# ---------------------------------------------------------------------------
# The issue descriptor
# ---------------------------------------------------------------------------
if ISS.binding != BINDING:
    raise SystemExit(
        f"{VARIANT}: {ISSUE} has binding={ISS.binding!r}, not {BINDING!r}. "
        f"This issue belongs to r005_masters_sheet. Record this variant in its "
        f"LOG.md as not applicable rather than forcing it.")

# THE HALF SPLIT IS THE ISSUE'S PAGE COUNT, NEVER THE SIZE OF THE SET BEING
# CUT.  Which half a page is in decides which wordmark-to-fold offset it is
# placed by (front and back differ by ~4 mm, 8701 p110/p112), and `cut` was
# asking `len(geoms)` for it -- the number of geometry JSONs it happened to
# find.  On a full sweep that is the same number; on a SAMPLE or a GATE cut it
# is not.  MEASURED by the 8702 build, 2026-11-17: on a 25-page sample
# len(geoms)//2 = 12, so pages 040, 044 and 090 took the BACK-half offset and
# came out dx +50 px (2.12 mm) from their full-sweep masters, 0 px residual
# after the shift -- a pure translation, invisible in anything but a pixel
# diff against a master cut the other way.  The descriptor knows the real
# number and is validated against the scans at load.
N_PAGES = ISS.pages

SCAN_DIR = Path(ISS.scan_dir)
THUMB_DIR = Path(ISS.thumb_150)
OUT_MASTER = Path(ISS.masters600)
OUT_SHEET = Path(ISS.tmp) / "masters2400"
OUT_SHEET600 = Path(ISS.tmp) / "sheets600"
OUT_CMYK = Path(ISS.tmp) / "cmyk2400"
OUT_GEOM = Path(ISS.tmp) / "geometry"
# THE MEASURE RECORD AND THE CUT RECORD ARE TWO FILES.  geometry/NNN.json is
# what measure() found, and cut() only ever READS it.  What a cut decides --
# the punches it fills at the template's rows, a fold it re-places or takes
# from the conjugate, a foot it replaces with the issue median, its notes --
# goes to geometry/cut/NNN.json.  When cut() wrote its decisions back into the
# measure record, a second cut read the first cut's guesses as measurements:
# fills became "detected" holes in punch_priors and in the page's own row,
# a placed fold was never re-decided, a replaced foot entered the median it
# came from.  MEASURED on 8703 after its one cut: 75 of 192 records carried
# fills (036: 0 holes measured, 6 after the cut), 192's colour fold had become
# "median".  A HARD GATE since 2026-12-03 (LOG:473); test_r005_cut_readonly.py.
OUT_CUT = OUT_GEOM / "cut"
OUT_DEBUG = Path(ISS.tmp) / "debug600"
OUT_DIRS = (OUT_MASTER, OUT_SHEET, OUT_SHEET600, OUT_CMYK, OUT_GEOM, OUT_DEBUG)


# --- MIXED RESOLUTION (8704, control 2026-12-09) -------------------------------
# A monthly is not always 2400 dpi throughout: 8704's colour sheets are 2400 and
# its b/w sheets 600.  The reduce to the 600 dpi master is therefore PER PAGE,
# from the scan's own pHYs (r005_masters.scan_dpi, the same call the sheet variant
# makes): 4 at 2400, 1 at 600.  There is no module-level SCAN_REDUCE any more --
# it was the constant that turned a 5385 px page into a 1346 px "master" without
# an error.  See r005_masters_spread.md, "MIXED RESOLUTION".
def scan_reduce(scan):
    """The 2400 -> 600 reduce for THIS scan file: scan_dpi(scan) // MASTER_DPI."""
    return scan_dpi(scan) // MASTER_DPI


SHEET_MM_TOL = 0.2     # the reduce rounds a size UP by at most 1 px (0.042 mm); 0.2 mm is five of them
MASTER_MM_TOL = 0.1    # the master is A4 to the pixel: 4961 px = 209.99 mm, 7016 = 296.99


def check_sheet_mm(page, sheet_wh, scan_wh, dpi):
    """THE GUARD (control 2026-12-09): the levelled 600 dpi sheet must be the SCAN's physical size.

    Width and height in mm, read off the scan (px / its own dpi) and off the sheet (px / MASTER_DPI), must agree
    within SHEET_MM_TOL, or the page STOPS.  This is the check the fixed 4:1 reduce never had: on a 600 dpi page it
    produced 1346 x 1801 px -- a quarter-size "master" -- and nothing anywhere raised.  It guards the NEXT mistake
    of this kind (a wrong pHYs, a wrong reduce, a resolution this file has not seen), not just the one we know."""
    for axis, sp, sc in (("width", sheet_wh[0], scan_wh[0]), ("height", sheet_wh[1], scan_wh[1])):
        want, got = sc / dpi * 25.4, sp / MM
        if abs(want - got) > SHEET_MM_TOL:
            raise PageFailed(f"r005 p{page:03d}: the levelled sheet's {axis} is {got:.2f} mm ({sp} px at {MASTER_DPI} dpi) "
                             f"but the scan's is {want:.2f} mm ({sc} px at {dpi} dpi) -- the 2400 -> 600 reduce is wrong "
                             f"for this page; refusing to cut a master from it")


def check_master_mm(page, master_shape):
    """The master is exactly A4 (A4_W_MM x A4_H_MM) within MASTER_MM_TOL, or the page STOPS."""
    h, w = master_shape[:2]
    for axis, px, want in (("width", w, A4_W_MM), ("height", h, A4_H_MM)):
        if abs(px / MM - want) > MASTER_MM_TOL:
            raise PageFailed(f"r005 p{page:03d}: the master's {axis} is {px / MM:.2f} mm ({px} px) -- A4 is {want} mm")


def parity(page):
    """'even' or 'odd'.  Even -> neighbour on the RIGHT, odd -> LEFT."""
    return "even" if page % 2 == 0 else "odd"


# --- the three outer edges -------------------------------------------------
# Top, bottom and the OUTER side are paper-vs-backing boundaries and are traced
# exactly as the sheet variant traces a clean edge: band medians of the
# per-row / per-column first and last paper pixel, a straight line through the
# bands.  Backing is whatever the paper mask does not see -- the grey bed strip
# at the top (lum ~130-185, MEASURED on 8610's thumbs; the paper-distance mask
# sees it at city-block ~200 from W, BED_LUM would not) and the yellow prop at
# the foot (prop_mask).  Where the paper runs off the frame the samples are a
# constant 0 (or w-1) and the line is the frame edge: the scan does not
# contain the trim, and the window -- not this trace -- decides the page.
#
# A FULL-BLEED page has no paper for the mask to see, and a page is never
# refused: the covers are art to the trim.  MEASURED, the fraction of rows /
# columns whose paper fraction passes BODY_PAPER_FRAC, the smaller of the two
# (8610's thumbs; the mask is colour-only, so the scale is immaterial):
#
#     p001 0.023   p200 0.005      the two covers -- p200's trace raised
#     p010 0.879   p011 0.872      "12 usable edge samples for 24 bands", p001
#     p100 0.414   p101 0.724      traced its title band as the "top" at 67 mm
#
# Below FULLBLEED_BODY_FRAC (or if a trace still raises above it) the frame
# is the edge on top and outside, and the bottom is the PROP's top boundary,
# which prop_mask sees on any page: per column, its first prop row in the
# foot of the frame.  The source is returned so the JSON and the overlay say
# which case this was.
#
# The INNER side is NOT traced here.  The neighbour half of the sheet is paper
# too, and the paper mask cannot see the fold.  See fit_fold() (the clip
# holes) and neighbour_boundary() (the fallback).
EDGE_INSET_MM = 0.3          # inside its own line, as the sheet variant
FULLBLEED_BODY_FRAC = 0.15   # in the gap between 0.023 (p001) and 0.414 (p100)
# A page that is NOT full-bleed can still carry ink to the trim on one side,
# and there the paper trace follows the ink's inner boundary, not the trim.
# MEASURED on the full 8610 sweep: p027 (a purple ad ground) traced its top
# 27.2 mm down and its bottom 15.7 mm up at -4.05 deg; p092 (a red band at
# the top of a 0.80-paper page) its top 15.2 mm down at +2.49 deg; p149 (a
# black column) its outer edge 13.5 mm in at +0.96 deg; p177 its bottom 16.4
# mm up at -5.97 deg; p057 its outer edge at -1.49 deg into a photo -- and
# the masters were painted white there.  The body fraction cannot see this
# (p092 is 0.80 paper).  The FRAME can: it is 304.3 mm high for 297 of page
# and 7 of prop, so on the 195 sound pages the top trim sits 0-1.1 mm below
# the frame's top, the bottom 6.4-9.4 mm above its foot, the outer trim
# 0-5.7 mm in (the frame's slack over A4 beyond the fold is at most 8 mm),
# and no sound edge tilts more than 0.82 deg on a levelled page.  A traced
# edge beyond those is ink, and that edge alone -- not the page -- takes the
# full-bleed line (the frame row / column, the prop's top), NOTEd, with the
# other two traces kept.
EDGE_TOP_MAX_MM = 3.0        # traced top further below the frame's top than this: ink
EDGE_BOT_MAX_MM = 12.0       # traced bottom further above the frame's foot than this: ink
EDGE_OUTER_MAX_MM = 8.0      # traced outer edge further into the frame than this: ink
EDGE_TILT_MAX = 1.0          # deg; a levelled page's trim is level
# AND 8 mm IS 8610'S FRAME, NOT EVERY FRAME.  MEASURED on 8702, 2026-11-16:
# the operator split each A3 at H/2-360, so every ODD half carries +720 px --
# 7.6 mm at 2400 dpi -- and its outer trim sits 4.5-6.8 mm in where an even
# page's sits 0.0-0.3.  On 4 of 12 odd sample pages the correct paper trace ran
# 9.0-12.7 mm in, over the limit, and was overruled as "ink to the trim": the
# frame column was used and 1.3-2.3 mm of textured neutral bed went into the
# master.  About 30 pages of the issue would have shipped that way.
#
# The limit STAYS -- an edge that deep usually is ink, and 8610's p149 is a
# black column 13.5 mm in.  What changes is that crossing it is no longer the
# end of the question.  ASK WHAT IS IN THE BAND: beyond a trim lies bed, which
# is neutral, dark and runs to the frame edge, and beyond an ink edge lies more
# page.  That is the same discrimination backing_outer() already makes for a
# narrow leaf, with the same three parts -- how much of the band is backing,
# how neutral it is, and whether what sits just INSIDE the traced line is paper.
# A trim is paper-white ending in neutral black; ink to the trim is not.
# THE TWO TESTS REJECT DIFFERENT THINGS, AND ONLY ONE OF THEM REJECTS DARK ART.
# VALIDATED on 8702's 25-page sample, 2026-11-16, and the first version of this
# comment was wrong: it said p141's green ad art would read "24+ in the mean
# over its halftone", which was reasoned and not measured.  MEASURED, at 9, 12,
# 15 and 20 mm in, on the ungraded thumbs and again on the 600 dpi raw: chroma
# 4.5-11.0, band median RGB 34 34 35.  So p141 passes the chroma test easily
# and OUTER_BED_CHROMA does not separate it at any resolution.
#
#   real bed   (067/081/091/121)  chroma 2.0-2.9   paper inside 178-196  -> KEPT
#   dark art   (p141, green)      chroma 4.5-11.0  paper inside  32-36   -> frame
#   saturated  (p051, yellow)     chroma 27-53     paper inside 137-130  -> frame
#
# **OUTER_BED_PAPER_LUM is the discriminator**: what sits just inside the traced
# line is paper where the line is a trim, and more art where it is not. The
# chroma test earns its place on the OTHER case -- a saturated prop or ground,
# which is bright enough in chroma to be refused before the inside strip is even
# read. Each rejects what the other cannot. Neither alone is the test.
OUTER_BED_FRAC = 0.70        # the overruled band is at least this much backing...
OUTER_BED_CHROMA = 18.0      # ...this neutral (rejects a saturated prop/ground)...
OUTER_BED_PAPER_LUM = 150.0  # ...and the strip just inside the trace is PAPER --
                             # the test that does the real work here.
                             # NARROW_STEP_LUM, the same test and the same number.


def outer_band_is_bed(rgb, par, line, depth_mm):
    """True when what lies BEYOND the traced outer edge is bed, not ink.

    None when it cannot be read, which the caller treats as "no" -- the frame
    column is the documented fallback and stays the default on any doubt.

    ONLY REACHED ON THE TRACED PATH.  A full-bleed page (body < FULLBLEED_BODY_FRAC)
    never gets here at all: outer_edges() returns before the limit loop, so
    p141 and p051 are silent because they are not asked, not because they were
    tested and refused.  Their numbers above were measured by hand for exactly
    that reason -- a test that is never called on the hard case has not passed it.
    """
    h, w = rgb.shape[:2]
    x = int(np.polyval(line, h / 2.0))
    y0, y1 = int(h * .1), int(h * .9)
    band = rgb[y0:y1, :x] if par == "even" else rgb[y0:y1, x + 1:]
    if band.size == 0:
        return None
    bed = float(backing_mask(band).mean())
    chroma = float((band.max(2).astype(int) - band.min(2)).mean())
    i0, i1 = ((x + int(MM), x + int(3 * MM)) if par == "even"
              else (x - int(3 * MM), x - int(MM)))
    i0, i1 = max(i0, 0), min(i1, w)
    if i1 <= i0:
        return None
    inside = float(rgb[int(h * .2):int(h * .8), i0:i1].mean())
    ok = (bed >= OUTER_BED_FRAC and chroma <= OUTER_BED_CHROMA
          and inside >= OUTER_BED_PAPER_LUM)
    print("  outer edge %.2f mm in (over %.1f): band %.0f%% backing, chroma %.1f, "
          "paper inside %.0f -> %s" % (depth_mm, EDGE_OUTER_MAX_MM, 100 * bed,
          chroma, inside, "BED, trace KEPT" if ok else "ink, frame used"), flush=True)
    return bool(ok)
PROP_FOOT_MM = 15.0          # the backing's top is looked for this far up
PROP_AT_FOOT_MM = 2.0        # ...in columns whose backing starts within this of it
# THE FOOT UNDER THE SHEET IS NOT ALWAYS THE YELLOW PROP.  MEASURED on the
# derived 150 dpi thumbs, p050, foot median RGB and G-B:
#     8610/8611  248 215 112   G-B 103      the yellow prop
#     8612       249 216 113   G-B 103
#     8701        34  34  36   G-B  -1      a near-black BED, no prop at all
# `prop_mask` is a YELLOW test (G-B > 50 AND mean > 120), so on 8701 it sees
# nothing, prop_top() returns None, and every full-bleed page takes the frame's
# last row instead: the window sits ~7 mm low and the bed stays in the master.
# The sheet variant already knows this -- r005_masters_sheet.py builds its bed
# as `(lum < BED_LUM) | prop_mask(rgb)` -- and r005_a4_window.py says why in as
# many words: "a saturated prop (yellow on one side of the bed, red on the
# other -- BOTH, which is why saturation and not a yellow test)".
# So test for BACKING, not for yellow.  This variant had simply never met a bed
# the prop did not cover.
BED_LUM = 70                 # 0-255 mean channel; as the sheet variant
BACKING_BOT_MAX_MM = 12.0    # a backing line further up than this is INK, not bed


def backing_mask(rgb):
    """True where the pixel is BACKING: the dark bed, or the saturated prop."""
    return (rgb.mean(2, dtype=np.float32) < BED_LUM) | prop_mask(rgb)


def backing_top(rgb):
    """The backing's top boundary as a line y(x), or None if it cannot be read.

    Per column, the top of the backing RUN THAT TOUCHES THE FOOT -- not the
    first backing-coloured row in the foot: MEASURED on p001, the cover's
    orange banner sits inside the foot and pulled the first-row line 4.7 mm up
    on the left.  The run may start a few rows above the frame's last row,
    which is black where the levelling rotation left a wedge.

    BLACK INK TO THE BOTTOM TRIM LOOKS EXACTLY LIKE A BLACK BED, so the fitted
    line is gated against the frame's measured slack before it is believed: on
    8610's 195 sound pages the bottom trim sits 6.4-9.4 mm above the frame's
    foot, and 8701's black band measures 6.1-7.8 mm.  A line further up than
    BACKING_BOT_MAX_MM is a page whose ink runs off the foot, not the bed --
    say so and fall back to the frame row, which is the documented behaviour.
    """
    h, w = rgb.shape[:2]
    foot = backing_mask(rgb[h - int(PROP_FOOT_MM * MM):])[::-1]  # row 0 = the foot
    first = np.argmax(foot, axis=0)                              # first backing row up
    cols = np.where(foot.any(0) & (first <= PROP_AT_FOOT_MM * MM))[0]
    if len(cols) < TRACE_BANDS:
        print("  backing_top: %d columns reach the foot (< %d) -- no line; "
              "frame row used, cut() replaces it with the issue's foot"
              % (len(cols), TRACE_BANDS), flush=True)
        return None
    tops = np.empty(len(cols))
    for k, c in enumerate(cols):
        run = foot[first[c]:, c]
        end = first[c] + (int(np.argmin(run)) if not run.all() else len(run))
        tops[k] = h - end                                        # first non-prop row
    try:
        line = trace(tops, cols.astype(float), CLEAN_PCT, MM)
    except PageFailed as exc:
        print("  backing_top: the trace failed (%s) -- frame row used, cut() "
              "replaces it with the issue's foot" % exc, flush=True)
        return None
    up_mm = (h - 1 - float(np.polyval(line, w / 2.0))) / MM
    if up_mm > BACKING_BOT_MAX_MM:
        print("  backing_top: line sits %.1f mm above the frame foot (> %.1f) "
              "-- reading that as INK to the trim, not bed; frame row used"
              % (up_mm, BACKING_BOT_MAX_MM), flush=True)
        return None
    return line


# A LEAF NARROWER THAN A4 IS NEITHER PAPER NOR FULL BLEED.  MEASURED on 8701:
# p003/p004 are the bound-in reply card, about half the page wide, and the
# rest of the frame is the black bed -- 43/44 % of the master, in ONE column
# run touching the outer edge (p003 columns 2738-4937 of 4961, p004 0-2225).
# The card fills about half of every row, under BODY_PAPER_FRAC, so `body`
# read 0.00, the page was called full-bleed, `outer` was taken at the frame,
# the bed went into the master, and `unknown` certified 2 %.  Unlike a dark
# foot, this edge IS a step (card lum 200+ against bed 33), so it is traced:
# per row, the run of backing from the outer frame edge inward.  A row counts
# when that run is at least NARROW_BED_MIN_MM; the page counts when most rows
# do AND what lies just inside the boundary is bright -- p005, the control,
# is 21 % dark but in the artwork, not edge-contiguous, and is not touched.
NARROW_BED_MIN_MM = 20.0     # a bed run from the outer edge at least this wide
NARROW_ROWS_MIN = 0.6        # ...in at least this fraction of the rows
NARROW_STEP_LUM = 150        # and the leaf just inside the boundary this bright


def backing_outer(rgb, par):
    """The outer edge of a leaf narrower than A4, as x(y), or None."""
    h, w = rgb.shape[:2]
    bk = backing_mask(rgb)
    b = bk if par == "even" else bk[:, ::-1]          # column 0 = the outer edge
    run = np.argmin(b, axis=1)
    run[b.all(1)] = w
    rows = np.where(run >= NARROW_BED_MIN_MM * MM)[0]
    if len(rows) < NARROW_ROWS_MIN * h:
        return None
    x = run[rows].astype(float) if par == "even" else (w - 1 - run[rows]).astype(float)
    try:
        line = trace(x, rows.astype(float), CLEAN_PCT, MM)
    except PageFailed:
        return None
    xm = int(np.polyval(line, h / 2.0))
    # Clamped, and refused when empty: unclamped, an even page whose run
    # reaches the far edge gave an EMPTY slice, .mean() was nan, `nan < 150`
    # is False and an all-backing frame (a blank or failed scan) was accepted
    # as a narrow leaf; on an odd page a negative start silently read the
    # opposite side of the sheet.
    x0, x1 = ((xm + int(MM), xm + int(3 * MM)) if par == "even"
              else (xm - int(3 * MM), xm - int(MM)))
    x0, x1 = max(x0, 0), min(x1, w)
    if x1 <= x0:
        return None
    if rgb[int(h * .2):int(h * .8), x0:x1].mean() < NARROW_STEP_LUM:
        return None
    return line


def outer_edges(rgb, par):
    """dict(top, bot, outer, source, body): straight lines in 600 dpi sheet pixels.

    top/bot are y(x); outer is x(y).  Parity says which side is outer: an even
    page's neighbour is on the right, so its outer edge is the LEFT one.
    source is "paper" (traced) or "fullbleed" (frame + prop, see above); body
    is the measured paper body fraction either way.
    """
    mask = paper_mask(rgb)
    h, w = mask.shape
    body = float(min((mask.mean(1) > BODY_PAPER_FRAC).mean(),
                     (mask.mean(0) > BODY_PAPER_FRAC).mean()))
    frame = {"top": np.array([0.0, 0.0]),
             "outer": np.array([0.0, 0.0 if par == "even" else w - 1.0])}
    if body >= FULLBLEED_BODY_FRAC:
        try:
            rows, starts, ends, cols, tops, bots = boundaries(mask)
            e = {"top": trace(tops, cols, CLEAN_PCT, MM),
                 "bot": trace(bots, cols, CLEAN_PCT, MM),
                 "outer": trace(starts if par == "even" else ends, rows, CLEAN_PCT, MM),
                 "source": "paper", "body": body, "replaced": [],
                 "kept_bed": []}
            # each edge against the frame: how far in, and how tilted
            top_in = np.polyval(e["top"], w / 2) / MM
            bot_in = (h - 1 - np.polyval(e["bot"], w / 2)) / MM
            ox = np.polyval(e["outer"], h / 2)
            outer_in = (ox if par == "even" else w - 1 - ox) / MM
            for key, depth, limit in (("top", top_in, EDGE_TOP_MAX_MM),
                                      ("bot", bot_in, EDGE_BOT_MAX_MM),
                                      ("outer", outer_in, EDGE_OUTER_MAX_MM)):
                t = tilt(e[key])
                if depth > limit or abs(t) > EDGE_TILT_MAX:
                    # Over the depth limit on the OUTER edge, and level: the
                    # band beyond it decides.  Bed there means the trace was
                    # right and this frame is simply wider than 8610's.
                    if (key == "outer" and depth > limit
                            and abs(t) <= EDGE_TILT_MAX
                            and outer_band_is_bed(rgb, par, e["outer"], depth)):
                        e["kept_bed"].append([key, float(depth), float(t)])
                        continue
                    e["replaced"].append([key, float(depth), float(t)])
                    if key == "bot":
                        pt = backing_top(rgb)
                        e["bot"] = np.array([0.0, h - 1.0]) if pt is None else pt
                    else:
                        e[key] = frame[key]
            return e
        except PageFailed:
            pass
    bot = backing_top(rgb)
    narrow = backing_outer(rgb, par)
    return {"top": frame["top"],
            "bot": np.array([0.0, h - 1.0]) if bot is None else bot,
            "outer": frame["outer"] if narrow is None else narrow,
            "source": "fullbleed" if narrow is None else "narrow",
            "body": body, "replaced": [], "kept_bed": []}


# --- the fold: the clip holes --------------------------------------------
# The sheet was held in a rigid 6-hole binder clip whose punches left DARK
# TEARDROPS on the fold, 3 vertical pairs.  They are the one physical mark of
# the fold that survives on every sheet, and they are on the SAME line as the
# crease (seen on p100 at thumb scale).  MEASURED on 8610's sheets600 (the
# graded 600 dpi sheet, paper ~230, the holes 16-31 at their darkest), p100
# and p101 -- the two halves of one sheet, so the same six holes twice.  The
# finder itself runs earlier, on the levelled UNGRADED sheet (see measure()
# and measure_geometry()'s "read the sheet before the grade" note below); the
# full 200-page sweep found the fold there on 196/200 pages, so the
# thresholds below hold on the ungraded grey, not just on the graded PNG they
# were read off:
#
#     where      8.3-10.5 mm in from the frame edge on p100, 10.1-12.2 on
#                p101 -- NOT the ~20 mm the thumbs suggested.  The nearest
#                type is 19.2 mm in on p100 (an ad column) and ~22 on p101.
#     size       0.42-1.06 mm ACROSS the crease, 0.51-2.84 mm ALONG it:
#                the punch tore the paper along the fold, and two of the
#                six are > 2 mm long.  Aspect up to 3.72.  Fill 0.51-0.71.
#     darkness   155-184 below the local surround.  NO gap to type: a digit
#                on white paper dips 165, so darkness cannot tell them apart
#                and the band must.
#
# The band is the whole argument.  At 30 mm it held 96 (p100) / 108 (p101)
# candidates, and a text column's left edge is as collinear as a clip: the
# fit locked on the column both times.  16 mm sits in the measured gap
# between the farthest hole (12.2) and the nearest type (19.2).  A fold
# beyond the band is a MISS (no line; the sweep reports it), not a wrong
# line -- the safe way round.
#
# BUT IT IS MEASURED FROM THE INNER FRAME EDGE, AND THAT EDGE IS THE
# OPERATOR'S CUT, NOT A PROPERTY OF THE MAGAZINE.  The holes are at the FOLD,
# which the magazine has; the band's origin is wherever the A3 sheet was split.
# 8702 was split at H/2-360; 8703 at H/2-520, with 2000 px of overlap, which
# puts 8703's holes 17-23 mm in -- MEASURED p010 even 17.2-18.0, p060 even
# 20.2-20.8, p011 odd 22.1-22.7, every one of them outside this 16 mm band.
# Every page reported `fold none` and no clip template could be derived at all
# (the same defect THE OUTER LIMIT IS ONE FRAME'S SLACK found on the outer edge
# for 8702).  So this and FOLD_CERT_MM below are per-issue, overridable from
# the descriptor's `clip` block as `hole_band_mm` and `fold_cert_mm`; absent --
# 8610 through 8702 -- the measured values here hold unchanged.
HOLE_BAND_MM = (16.0 if ISS.clip is None or ISS.clip.hole_band_mm is None
                else ISS.clip.hole_band_mm)   # in from the inner frame edge
HOLE_BG_MM = 3.5             # local-mean window for the contrast test
HOLE_DIP = 45                # a hole is this far below its local surround...
HOLE_ABS_MAX = 120           # ...and absolutely dark: a hole is a hole, not a tint
HOLE_MIN_MM = 0.4            # longest extent; the satellite specks are 0.17-0.38
HOLE_MAX_MM = 1.5            # ACROSS the crease (measured 0.42-1.06)
HOLE_LONG_MAX_MM = 4.0       # ALONG it (measured 0.51-2.84; next up is 16 mm)
HOLE_FILL_MIN = 0.40         # area / bbox: a teardrop, not a line fragment
HOLE_ASPECT_MAX = 4.5        # long/short: measured <= 3.72; a clipped printed rule reads 5.2+
# The line through them: at least this many holes, within this of the line,
# and near-vertical (the clip is rigid and the sheet is levelled).  The
# tolerance is ACROSS the crease, where a torn hole's centre of mass moves:
# MEASURED on the sweep, the four holes of p064, p083, p117 and p137 sit
# 0.8-0.9 mm apart across the line and no line held them at 0.5 mm (fold
# none on all four, two of them without a wordmark to place the window by);
# at 0.8 all four fit, no page moves more than 0.4 mm, and the template
# below -- not this tolerance -- is what keeps a text column out.
FOLD_TOL_MM = 0.8
FOLD_MIN_HOLES = 4
FOLD_TILT_MAX = 1.0          # deg
# WHICH line: the one that matches the clip's rigid 3-pair TEMPLATE, not the
# one with most holes.  MEASURED on the full 8610 sweep: with "most inliers
# wins" 25 of 200 pages locked on the NEIGHBOUR's justified column edge --
# the line-end hyphens, commas and letter fragments that the inner frame
# edge clips off, 0.4-3.7 mm in, hole-shaped and collinear to 0.1 mm, 15-152
# of them against six holes (p061 22 at 0.6 mm, p086 64 at 1.9, p189 50 at
# 2.3; the true holes on every one of those pages at 8.5-14.8 mm).  The six
# holes' y positions, over 75 pages where the six were the line's only
# inliers: gaps 13.35 / 76.27 / 13.30 / 66.44 / 13.59 mm, sd 0.14-0.19 mm,
# and no page's six deviate more than 0.41 mm (p95 0.30) from the template
# below once it is shifted onto them.  A line SCORES the template: for every
# "inlier k is hole j" hypothesis, how many of the six positions have an
# inlier within HOLE_TEMPLATE_TOL_MM, and the RMS of those offsets; the
# best hypothesis is the line's score.  Matches, then RMS, then inliers,
# then residual decide; under HOLE_TEMPLATE_MIN matches a line is not a
# fold.  Four matches replace the old half-height span rule: pairs 1+2 span
# 103 mm and are the clip (p092, p109, p124 -- their other holes are off
# the line or under type).
#
# WHAT THE TEMPLATE DOES AND DOES NOT TELL APART.  On 8610 a neighbour
# column fakes at most 5 matches, at RMS 0.31-0.45 (the six pages where it
# reaches 5: p084, 086, 091, 187, 189, 193); the holes score 6 there, and
# where only 5 holes are seen they fit at RMS <= 0.30 and win on RMS.  That
# 0.30-vs-0.31 margin is a fact about 8610's fragments -- line ends are
# ragged, so the column's y's are IRREGULAR and match the template only by
# chance -- not a property of the scorer.  A perfectly REGULAR column at
# body-text pitch is a different thing: the template's gaps (13.35, 76.27,
# 13.30, 66.44, 13.59) are near-multiples of some pitches, and a synthetic
# column alone at 4.5 mm pitch scores 4 at RMS 0.24, at 4.7 mm scores 6 at
# RMS 0.41; 8 of the 26 pitches from 3.5 to 6.0 mm pass HOLE_TEMPLATE_MIN
# (tests: the known-accepting case).  Where the holes are also seen it still
# loses on matches or RMS; alone -- the holes torn, inked over, or off the
# line -- it would be reported as the fold.  The test that would refuse it
# is a regularity test on the inliers' y spacing (a clip has six marks,
# type has a pitch), not built: no page of 8610 needed it.
#
# THE ABSOLUTE PRIOR.  The clip is one rigid object and it sat on the same
# stop of the scanner for every sheet: MEASURED over the 196 pages with a
# hole fold, the best template shift (hole 1's y in the frame) is 58.05-
# 59.97 mm on 192 of them (mean 58.91), and the four outside are the pages
# where it was arbitrary -- p005 / p038 / p163 (a screen or a cracked crease
# dense enough that any shift matches) and p084 (the fake, at 65.9).  So a
# hypothesis is only counted if its shift is within HOLE_TEMPLATE_Y0_TOL_MM
# of HOLE_TEMPLATE_Y0_MM: 3 mm is three times the measured spread, and a
# levelling rotation of 0.5 deg about the sheet's centre moves y at the fold
# by under 1 mm.  This kills a chance match (p084) and pins the dense pages'
# shift on their real holes; it does NOT kill a regular column, whose
# fitting shifts recur every pitch, so one always lands inside +-3 mm.  It
# is a fact about the operator's placement, re-measured per issue like the
# template; an issue whose clip sat elsewhere reports `fold none` on every
# page, and checks 5 and 8 say so.
# THE CLIP IS A FACT ABOUT ONE PHYSICAL COPY, so the descriptor's `clip` block
# overrides these.  They are the fallback, measured on 8610, and they are NOT a
# default to rely on: applied to 8611 they fit 4 of 6 holes on every page and
# nothing failed, because 8611's clip has holes 3 and 4 sitting 3.3 mm higher --
# the same to 0.1 mm on every page, so a different clip or the same one re-set.
# The tell is a hole count that never reaches 6 on a clean page.  See
# r005_masters_spread.md, *The absolute prior*, for how to measure a new one.
_BUILTIN_HOLE_TEMPLATE_MM = (0.0, 13.35, 89.62, 102.92, 169.36, 182.95)
_BUILTIN_Y0_MM, _BUILTIN_Y0_TOL_MM = 59.0, 3.0

if ISS.clip is not None:
    HOLE_TEMPLATE_MM = ISS.clip.holes_mm
    HOLE_TEMPLATE_Y0_MM = ISS.clip.y0_mm
    HOLE_TEMPLATE_Y0_TOL_MM = ISS.clip.tol_mm
    CLIP_SOURCE = "descriptor"
else:
    HOLE_TEMPLATE_MM = _BUILTIN_HOLE_TEMPLATE_MM
    HOLE_TEMPLATE_Y0_MM = _BUILTIN_Y0_MM
    HOLE_TEMPLATE_Y0_TOL_MM = _BUILTIN_Y0_TOL_MM
    CLIP_SOURCE = "built-in (8610's clip)"


# THE CLIP A FOLD WAS FITTED AGAINST IS RECORDED AT MEASURE, IN THE GEOMETRY,
# AND THE STAMP READS IT FROM THERE.  It used to be stamped at cut from the
# constants live at cut time -- but the fold is fitted at measure, so a clip
# changed between the two (8703: provisional clip for a 31-page sample, the
# final one written before the re-cut) stamped the NEW clip onto folds fitted
# under the OLD one, silently.  A geometry with no record is stamped
# UNRECORDED, never filled in from the current constants.
def clip_record():
    """The clip this run fits against, for geometry/*.json."""
    return {"source": CLIP_SOURCE,
            "holes_mm": [float(v) for v in HOLE_TEMPLATE_MM],
            "y0_mm": float(HOLE_TEMPLATE_Y0_MM),
            "tol_mm": float(HOLE_TEMPLATE_Y0_TOL_MM),
            "hole_band_mm": float(HOLE_BAND_MM),
            "fold_cert_mm": [float(v) for v in FOLD_CERT_MM]}


def clip_line(rec):
    """The stamp's `clip` line, from a geometry's recorded clip."""
    if not rec:
        return ("UNRECORDED -- this page's geometry carries no clip; the fold "
                "was fitted against a clip nobody wrote down (NOT the run's)")
    return (f"{rec['source']} y0 {rec['y0_mm']:.2f}+-{rec['tol_mm']:.2f}mm "
            + " ".join(f"{v:.2f}" for v in rec["holes_mm"])
            + f" | band {rec['hole_band_mm']:.1f} cert "
            + "-".join(f"{v:.1f}" for v in rec["fold_cert_mm"]))


HOLE_TEMPLATE_TOL_MM = 0.75  # measured max 0.41, p95 0.30
HOLE_TEMPLATE_MIN = 4        # matches; 6 on an ordinary page, 4-5 with a torn or inked-over hole
# WHICH inliers are the clip's punches, for the fill: those within this of a
# template position along the line.  An inlier elsewhere on the line is the
# crease -- a crack in the ink (p001: 25 inliers, 4 punches), a speck, or,
# on p005, the first dot column of a picture whose edge is the crease (205
# inliers, 19 punches; filling all 205 scalloped 530 mm2 off the picture's
# edge).  2 mm: a punch tore the paper up to 2.84 mm along the fold, so a
# fragment's centre sits within ~1.5 mm of it; the template itself is good
# to 0.41.
HOLE_FILL_NEAR_MM = 2.0


def find_holes(gray, par):
    """Hole-shaped dark blobs in the inner band: [(cx, cy, size_mm), ...].

    size_mm is the blob's longest extent.  A blob that touches either border
    of the band is not a candidate: it is cut off by the frame edge or by the
    band itself, so its size and centre are unknown.  MEASURED: on p101 the
    neighbour's screened boxes run to the frame edge and their clipped ends
    line up at x = 15 to a tenth of a millimetre, 15 of them -- a fold.
    """
    h, w = gray.shape
    band = int(HOLE_BAND_MM * MM)
    x0 = w - band if par == "even" else 0
    strip = gray[:, x0:x0 + band].astype(np.float32)
    local = ND.uniform_filter(strip, int(HOLE_BG_MM * MM) | 1)
    dark = (strip < local - HOLE_DIP) & (strip < HOLE_ABS_MAX)
    lab, n = ND.label(dark)
    holes = []
    for i, sl in enumerate(ND.find_objects(lab), 1):
        if sl is None:
            continue
        if sl[1].start == 0 or sl[1].stop == band:
            continue
        hh, ww = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        d = max(hh, ww) / MM
        if d < HOLE_MIN_MM or ww / MM > HOLE_MAX_MM or hh / MM > HOLE_LONG_MAX_MM:
            continue
        if max(hh, ww) / max(min(hh, ww), 1) > HOLE_ASPECT_MAX:
            continue
        blob = lab[sl] == i
        if blob.sum() / (hh * ww) < HOLE_FILL_MIN:
            continue
        cy, cx = ND.center_of_mass(blob)
        holes.append((x0 + sl[1].start + cx, sl[0].start + cy, d))
    return holes


def template_score(ys):
    """(matches, rms_mm, shift_mm) of the clip template on the inlier y's (px):
    the best over every 'inlier k is template hole j' shift whose hole 1
    lands within HOLE_TEMPLATE_Y0_TOL_MM of HOLE_TEMPLATE_Y0_MM -- shift_mm
    is that hole 1's y; (0, 0.0, None) if no shift qualifies."""
    ys = np.sort(np.asarray(ys, float) / MM)
    t = np.asarray(HOLE_TEMPLATE_MM)
    shifts = (ys[:, None] - t[None, :]).ravel()
    shifts = shifts[np.abs(shifts - HOLE_TEMPLATE_Y0_MM) <= HOLE_TEMPLATE_Y0_TOL_MM]
    if not len(shifts):
        return 0, 0.0, None
    pos = shifts[:, None] + t[None, :]                                # (k, 6)
    idx = np.searchsorted(ys, pos)
    lo = ys[np.clip(idx - 1, 0, len(ys) - 1)]
    hi = ys[np.clip(idx, 0, len(ys) - 1)]
    dev = np.minimum(np.abs(pos - lo), np.abs(pos - hi))
    hit = dev <= HOLE_TEMPLATE_TOL_MM
    m = hit.sum(1)
    best = np.flatnonzero(m == m.max())
    rms = np.array([math.sqrt((dev[b][hit[b]] ** 2).mean()) for b in best])
    j = int(rms.argmin())                  # among the equal-best shifts, the tightest
    k = best[j]
    return int(m[k]), float(rms[j]), float(shifts[k])


def fit_fold(holes, d_of=None):
    """The line that matches the clip template, or None.

    Every pair of holes proposes a line x = a*y + b (dropped if steeper than
    FOLD_TILT_MAX); the holes within FOLD_TOL_MM are its inliers, and a
    proposal with fewer than FOLD_MIN_HOLES is not scored.  Each distinct
    inlier set is scored against HOLE_TEMPLATE_MM; the most template matches
    win, then the smallest template RMS, then the most inliers, then the
    smallest residual; fewer than HOLE_TEMPLATE_MIN matches is no fold.  The
    winner is refitted by least squares over its inliers; `holes` returns
    the inliers within HOLE_FILL_NEAR_MM along the line of a template
    position -- the clip's punches and their torn fragments, the only
    candidates `cut` fills.

    SELECTION: IN-BAND FIRST (8704, 2026-12-10; `d_of` given).  The ranking used to put
    template MATCHES first, so a text column whose line spacing happens to
    hit the template outranked the punch column -- and a line outside the
    certification band can NEVER be certified, so it crowded out the one that
    could.  With `d_of(a, b)` (the line x = a*y + b's distance from the inner
    frame edge, mm, at mid-height) the first key is now "this line is in the
    certification band AND its pair complement is" (`in_cert_band`); the old
    score follows unchanged.  THE BEST OUT-OF-BAND PROPOSAL IS NEVER DISCARDED:
    it is returned as `out_of_band_best` (d, matches, inliers) and written into
    the geometry, because a fold far outside the band is a SIGNAL (8703's 183
    came back at 3.10 mm, eleven millimetres outside, and that told us the page
    was crooked and from another copy).  Without `d_of` the ranking is exactly
    the old one.  KNOWN RISK, not tested by any page: a page whose TRUE fold is
    out of band while a text column with >= 4 template rows lies IN band would
    now take the column.  That is why the out-of-band record is not bookkeeping:
    it is what found a real defect once (8703's 183 at 3.10 mm, eleven
    millimetres outside the band: a crooked page from another copy), and here it
    makes that case visible instead of silent.  Theoretical on 8704: no
    certified page moved.
    BEFORE THE CHANGE, written from 8703 and kept because it is the reason for
    it: the ranking puts template MATCHES first, so a text column whose line
    spacing happens to hit the template outranks the punch column: 8703's index
    pages 094/099 chose columns at d 11.07 / 3.76 mm (pair sum 14.84 against
    42.291), 097 and 098 at 2.33 / 2.09.  The fixes of 2026-12-06 (the refit through one
    punch per slot, the inliers re-collected, the band read as a pair) all act
    AFTER selection, so they cannot repair such a page; neither can a
    re-measure.  What stands in for a fix: a certified conjugate's fold is
    TAKEN (supply_folds), and where there is none the false column is caught
    by its pair sum and PLACED (pair_false_columns, fold_fallback).  The 8703
    text went on: "Changing the ranking changes the chosen line on every page
    of every issue -- that is a design change for a new issue's start, not an
    end-of-build repair."  MEASURED ON 8704 (2026-12-10, the module's own
    fit_fold replayed on the stored candidates of all 184 pages, the old
    ranking first reproducing all 184 recorded folds): the in-band-first
    ranking changed the chosen line on 16 pages, ALL of them pages that were
    failing certification, and not one certified page moved.  So the warning
    earned its keep as a demand for evidence -- it is why the replay and a
    written prediction exist -- and the evidence contradicts its claim.  8704
    was a new issue's start in any case; 8703's folds were chosen under the OLD
    ranking and a re-measure of any earlier issue would not reproduce them
    (HARVEST).  The reason the harm is bounded: certification already requires
    the band, so no page that was certified can be harmed by preferring it.
    """
    if len(holes) < FOLD_MIN_HOLES:
        return None
    pts = np.array([(cx, cy) for cx, cy, _ in holes])
    seen, best, best_out = set(), None, None
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            (x1, y1), (x2, y2) = pts[i], pts[j]
            if abs(y2 - y1) < 1:
                continue
            a = (x2 - x1) / (y2 - y1)
            if abs(math.degrees(math.atan(a))) > FOLD_TILT_MAX:
                continue
            b = x1 - a * y1
            res = np.abs(pts[:, 0] - (a * pts[:, 1] + b))
            inl = res < FOLD_TOL_MM * MM
            n = int(inl.sum())
            if n < FOLD_MIN_HOLES:
                continue
            key = np.packbits(inl).tobytes()
            if key in seen:
                continue
            seen.add(key)
            m, rms, shift = template_score(pts[inl, 1])
            if m < HOLE_TEMPLATE_MIN:
                continue
            tail = (m, -rms, n, -float(res[inl].mean()))
            inb = 0
            if d_of is not None:
                d = d_of(a, b)
                inb = 1 if in_cert_band(d) else 0
                if not inb and (best_out is None or tail > best_out[0]):
                    best_out = (tail, d, m, n)
            score = (inb,) + tail
            if best is None or score > best[0]:
                best = (score, inl, shift)
    if best is None:
        return None
    (win_inb, m, neg_rms, _, _), inl, shift = best
    # THE LINE GOES THROUGH THE PUNCHES, ONE EACH -- not through every inlier.
    # The inliers are every candidate within FOLD_TOL of the winning line:
    # the punches, and the torn fragments and crease debris beside them, so a
    # least-squares fit over all of them weighs a slot by how torn it is.
    # MEASURED on 8703 (tests/r005_fold_slope_check.py, against the punches
    # located again in the pixels): 103's 14 inliers (6 punches + 8
    # fragments) tilted its line +0.158 deg against the column's +0.416, 1.21
    # mm off at the top; 090 0.78, 095 1.02, 096 0.65 mm; clean 025 0.00.
    # Per matched slot the PUNCH is the largest inlier at its row (fragments
    # are small); the refit is through those, so every punch counts once.
    # AND THE INLIERS ARE COLLECTED AGAIN ON THE REFITTED LINE, until they stop
    # changing.  They were taken once, against the PAIR that proposed the
    # winner; where that pair's slope was wrong, a real punch fell outside
    # FOLD_TOL and could never come back: 103's bottom punch (y 237.6, d 20.46,
    # located in the pixels) was not an inlier, so the refit had five punches
    # to go through.  The template score and shift stay the selection's -- they
    # decide WHETHER this is the clip (and certification reads them); this only
    # finds where its line runs.
    slot_y = (shift + np.asarray(HOLE_TEMPLATE_MM)) * MM
    size = np.array([s for _, _, s in holes])
    for _ in range(5):
        reps = []
        for ty in slot_y:
            at = np.flatnonzero(inl & (np.abs(pts[:, 1] - ty) <= HOLE_FILL_NEAR_MM * MM))
            if len(at):
                reps.append(at[np.argmax(size[at])])
        fit_on = np.asarray(reps) if len(reps) >= 2 else np.flatnonzero(inl)
        poly = np.polyfit(pts[fit_on, 1], pts[fit_on, 0], 1)    # x = f(y)
        again = np.abs(pts[:, 0] - np.polyval(poly, pts[:, 1])) < FOLD_TOL_MM * MM
        if (again == inl).all():
            break
        inl = again
    res = np.abs(pts[inl, 0] - np.polyval(poly, pts[inl, 1]))
    punches = np.abs(pts[:, 1][:, None] / MM - (shift + np.asarray(HOLE_TEMPLATE_MM))[None, :]
                     ).min(1) <= HOLE_FILL_NEAR_MM
    return {"poly": poly, "n": int(inl.sum()), "template": m, "template_rms_mm": -neg_rms,
            "residual_mm": float(res.mean() / MM),
            "in_band": bool(win_inb) if d_of is not None else None,
            # the best proposal OUTSIDE the band, whether or not it lost (None: no d_of, or none existed)
            "out_of_band_best": None if best_out is None else {"d_mm": round(float(best_out[1]), 2),
                                                               "template": int(best_out[2]), "n": int(best_out[3])},
            "holes": [holes[i] for i in np.flatnonzero(inl & punches)]}


# --- the fold fallback: the neighbour's content boundary ------------------
# 8609's winning spine signal, kept as the FALLBACK for a page whose holes do
# not fit a line: where the neighbour bled in, dark fraction and saturation
# step up together at one x, and the clean margin between is a band of
# neither.  Per horizontal band, the content block NEAREST the inner border
# that starts within NB_BORDER_NEAR_MM of it (rejects this page's own type),
# is at least NB_BLOCK_MIN_MM wide (rejects specks) and does not reach the
# interior limit (rejects full-bleed / merged) gives one boundary point; a
# robust line through the points is the boundary.  It finds a fold only where
# the neighbour has content -- blank margin gives NO boundary, correctly.
NB_BANDS = 28
NB_STRIP_MM = 50.0           # the inner search strip
NB_DARK_LUM = 95
NB_DARK_FRAC = 0.05
NB_SAT_MIN = 0.17            # (max-min)/255 of a column's mean colour
NB_BLOCK_MIN_MM = 0.85       # ~20 px @600
NB_BORDER_NEAR_MM = 10.0     # the block must START this close to the border
NB_RESID_MM = 1.9            # ~45 px @600: iterative reject
NB_MIN_BANDS = 6
NB_TILT_MAX = 1.5            # deg
NB_PRIOR_MM = 5.0            # within this of the issue's median fold, if known


def neighbour_boundary(rgb, par, prior_x=None):
    h, w = rgb.shape[:2]
    strip_w = int(NB_STRIP_MM * MM)
    if par == "even":
        strip = rgb[:, w - strip_w:]
        to_x = lambda i: w - strip_w + i          # strip index -> sheet x
        inward = lambda cols: cols[::-1]          # border-first order
    else:
        strip = rgb[:, :strip_w]
        to_x = lambda i: i
        inward = lambda cols: cols
    lum = strip.mean(2, dtype=np.float32)
    pts = []
    for band in np.array_split(np.arange(h), NB_BANDS):
        b = strip[band]
        dark = (lum[band] < NB_DARK_LUM).mean(0)
        mean = b.mean(0, dtype=np.float32)
        sat = (mean.max(1) - mean.min(1)) / 255.0
        content = (dark > NB_DARK_FRAC) | (sat > NB_SAT_MIN)
        c = inward(content)                        # index 0 = at the border
        # first content run from the border
        i = 0
        while i < len(c) and not c[i]:
            i += 1
        if i >= len(c) or i > NB_BORDER_NEAR_MM * MM:
            continue
        j = i
        while j < len(c) and c[j]:
            j += 1
        if j - i < NB_BLOCK_MIN_MM * MM or j >= len(c):    # too thin, or full-bleed
            continue
        edge = j                                    # page-facing edge, border-first index
        x = to_x(strip_w - edge) if par == "even" else to_x(edge)
        pts.append((band.mean(), x))
    if len(pts) < NB_MIN_BANDS:
        return None
    pts = np.array(pts)
    keep = np.ones(len(pts), bool)
    for _ in range(5):
        poly = np.polyfit(pts[keep, 0], pts[keep, 1], 1)
        res = np.abs(pts[:, 1] - np.polyval(poly, pts[:, 0]))
        new = res < NB_RESID_MM * MM
        if new.sum() < NB_MIN_BANDS or (new == keep).all():
            break
        keep = new
    if keep.sum() < NB_MIN_BANDS or abs(tilt(poly)) > NB_TILT_MAX:
        return None
    if prior_x is not None and abs(np.polyval(poly, h / 2) - prior_x) > NB_PRIOR_MM * MM:
        return None
    return {"poly": poly, "n": int(keep.sum()),
            "residual_mm": float(res[keep].mean() / MM)}


# --- the anchor: the 64'er wordmark ---------------------------------------
# The wordmark is the same glyph on every page, not mirrored between parities,
# print-registered to the content, in the OUTER-bottom corner: even pages
# bottom-left ("<num>  64'er"), odd bottom-right ("64'er  <num>").  8609 found
# it on 129/176 pages at a median score of 0.95 by normalised cross-
# correlation against this template; the pages without it are ads and
# full-bleed pictures.  The template is a 600 dpi grey crop of the wordmark,
# 394 x 131 px, kept in scan2ocr/ (rules/ admits only rNNN_ files).
#
# The page is levelled before this runs, so there is no angle sweep.
TEMPLATE_PATH = HERE.parent / "template_64er_600.png"
LOGO_BAND_TOP_MM = 30.0      # search rows h-30mm .. h-5mm: 8609 saw the
LOGO_BAND_BOT_MM = 5.0       # baseline at h-420..h-300 px (13-18 mm); 8610's
                             # sheets600 have it at h-11.2..11.4 mm (p010, p011)
                             # -- the band's last 1.7 mm is the yellow prop
                             # (starts h-6.6..6.8 mm), and the windows that
                             # overlap it score <= 0.29: no spurious peak, so
                             # the band is not clipped to the prop line
LOGO_CORNER_FRAC = 0.48      # ...and this fraction of the width, from the outer edge
LOGO_SCORE_MIN = 0.5         # 8609 accepted 0.42 with an angle sweep; here the
                             # page is level.  MEASURED on 8610's sheets600
                             # (the graded PNG on disk, read for these figures;
                             # find_logo() itself runs earlier, on the levelled
                             # UNGRADED sheet -- see measure_geometry()):
                             # p010 0.941, p011 0.933 (the wordmark, 26.5 /
                             # 20.9 mm in from the outer edge); p100 and p101
                             # are ad pages without one and their best window
                             # is 0.290 / 0.292 -- the runner-up on the two
                             # logo'd pages is 0.247 / 0.234.  0.5 sits in
                             # the gap between the ceiling of a page without
                             # the wordmark (~0.29) and the floor of one with.
                             # The full 200-page sweep found the wordmark on
                             # 145/200 pages with no false positive found
                             # among the 62 pages looked at, so this threshold
                             # holds on the ungraded grey the finder reads.
NCC_SIGMA_MIN = 1.0          # grey levels: a window with less texture than this
                             # per pixel has no score (see ncc)


def load_template():
    return np.array(Image.open(TEMPLATE_PATH).convert("L"), np.float32)


TEMPLATE = load_template()


def ncc(region, tmpl):
    """Zero-mean normalised cross-correlation, valid mode, by FFT.

    The window sums run in float64 and the variance is floored at
    NCC_SIGMA_MIN.  The variance is the difference of two ~3e9 sums (51614
    px of paper at ~230), which single precision holds to ~256: MEASURED on
    a synthetic blank page, a flat window's variance came out 128 or -2180
    where the truth is 0, and the numerator's rounding noise over that
    scored 522 at a blank spot.  In float64 the same window is 1e-7 -- and
    that is still a zero divisor waiting for a flatter page, so the floor
    is one grey level of texture per pixel, not an epsilon.
    """
    t = (tmpl - tmpl.mean()).astype(np.float64)
    tn = math.sqrt(float((t * t).sum()))
    ones = np.ones_like(t)
    region = region.astype(np.float64)
    num = fftconvolve(region, t[::-1, ::-1], mode="valid")
    s1 = fftconvolve(region, ones, mode="valid")
    s2 = fftconvolve(region * region, ones, mode="valid")
    var = np.maximum(s2 - s1 * s1 / t.size, t.size * NCC_SIGMA_MIN ** 2)
    return (num / (np.sqrt(var) * tn)).astype(np.float32)


def find_logo(gray, par, tmpl):
    """The wordmark's outer-bottom corner, or None."""
    h, w = gray.shape
    th, tw = tmpl.shape
    y0, y1 = h - int(LOGO_BAND_TOP_MM * MM), h - int(LOGO_BAND_BOT_MM * MM)
    cw = int(w * LOGO_CORNER_FRAC)
    x0 = 0 if par == "even" else w - cw
    region = gray[y0:y1, x0:x0 + cw].astype(np.float32)
    if region.shape[0] < th or region.shape[1] < tw:
        return None
    m = ncc(region, tmpl)
    iy, ix = np.unravel_index(int(m.argmax()), m.shape)
    score = float(m[iy, ix])
    if score < LOGO_SCORE_MIN:
        return None
    bx0, by0 = x0 + int(ix), y0 + int(iy)
    bbox = (bx0, by0, bx0 + tw, by0 + th)
    x = bx0 if par == "even" else bx0 + tw
    return {"x": int(x), "y": int(by0 + th), "score": score, "bbox": bbox}


# ---------------------------------------------------------------------------
# measure, part 1: level and grade  (verbatim from the sheet variant)
# ---------------------------------------------------------------------------

RELEVEL_NAME = 'r005-relevel.txt'


def relevel_record():
    """{page:int -> (correction_deg, reason)} from reviewed/r005-relevel.txt.

    A DECLARED PER-PAGE CORRECTION, for a page whose levelling this step got
    wrong and CANNOT KNOW IT GOT WRONG: measure_skew() produces the angle and
    residual_of() checks it with THE SAME INSTRUMENT, so a page the instrument
    misreads is misread twice and the SKEW_RESIDUAL_MAX gate never fires.
    MEASURED on 8703: masters 015 and 167 sit at -0.222 and +0.275 by three
    instruments of other kinds, against a published-corpus median of 0.025 and
    maximum of 0.129 over 25 pages -- and NEITHER is in r005_flagged.json,
    whose every entry is anchor/fold/unknown.  167 is figure-heavy with little
    clean body text, which is the page measure_skew has least to work with and
    the page its own re-measurement is least able to catch.

    Tab-separated, '#' comments:
        page  correction  instrument_before  instrument_after  reason
    `correction` is degrees to apply ON TOP of this step's own angle, in
    r150's `rot` convention (+ clockwise), so ONE sign rule covers crops and
    pages.  `instrument_before` is the different-kind reading that established
    it, with n and rms; `instrument_after` is the same instrument re-run after
    the re-level, so the row records its own verification.  r005's Verification
    requires every declared row to carry an after-value within
    SKEW_RESIDUAL_MAX; an EMPTY after-field is a finding, not a pass.
    """
    path = Path(ISS.issue_dir) / 'reviewed' / RELEVEL_NAME
    out = {}
    if not path.exists():
        return out
    for n, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        f = line.split('\t')
        if len(f) < 2:
            raise PageFailed(f'{RELEVEL_NAME}:{n}: need at least page and '
                             f'correction, tab-separated')
        try:
            out[int(f[0])] = (float(f[1]), (f[4] if len(f) > 4 else '').strip())
        except ValueError:
            raise PageFailed(f'{RELEVEL_NAME}:{n}: page and correction must be '
                             f'numbers, got {f[0]!r} {f[1]!r}')
    return out


RELEVEL = None   # filled on first use; {page: (correction, reason)}


def level_page(page):
    """Skew off the thumb, rotate the scan at ITS resolution, re-measure, re-level once.

    Returns (angle, residual, full-resolution PIL RGB, img600 PIL RGB, notes); for a 600 dpi page the two images
    are the same size.  The
    same two-pass arrangement as the sheet variant, for the same reason: the
    thumb is 1/16 scale and cannot resolve a hundredth of a degree.
    """
    notes = []
    stem = f"{page:03d}"
    scan, thumb = SCAN_DIR / f"{stem}.png", THUMB_DIR / f"{stem}.png"
    for p in (scan, thumb):
        if not p.exists():
            raise PageFailed(f"r005 p{stem}: missing input {p}")
    thumb_rgb = Image.open(thumb).convert("RGB")
    thumb_gray = np.array(thumb_rgb.convert("L"), float)
    angle = measure_skew(thumb_gray)
    # A flat skew profile may not move the page far (SKEW_PEAK_MIN, in
    # r005_masters): on 8701 p051 it put a level sheet 3 deg off, and the
    # residual pass, using the same instrument, confirmed it.  Refused, the page
    # is left as scanned and NOT re-levelled, because re-levelling would ask the
    # same blind instrument again.
    peak = skew_peakiness(thumb_gray)
    refused = peak < SKEW_PEAK_MIN and abs(angle) > SKEW_WEAK_MAX_DEG
    if refused:
        notes.append(f"SKEW refused: the profile has no peak (peak/median "
                     f"{peak:.2f} < {SKEW_PEAK_MIN}) and it asked for "
                     f"{angle:+.2f} deg (> {SKEW_WEAK_MAX_DEG}) -- levelled to 0. "
                     f"LOOK AT the page")
        angle = 0.0

    dpi = scan_dpi(scan)
    reduce = dpi // MASTER_DPI                  # 4 at 2400, 1 at 600

    def levelled(a):
        f = Image.open(scan).convert("RGB")
        f = f.rotate(a, resample=Image.BICUBIC, fillcolor=(0, 0, 0))
        r = f.reduce(reduce)
        check_sheet_mm(page, r.size, f.size, dpi)
        return f, r

    def residual_of(im):
        return measure_skew(np.array(im.reduce(MASTER_DPI // THUMB_DPI)
                                     .convert("L"), float))

    # A DECLARED CORRECTION OVERRIDES THE BLIND PASS, AND SUPPRESSES IT.
    # It comes from an instrument of another kind (a justified column's left
    # margin, a printed rule); letting residual_of() -- the same instrument
    # that produced the wrong angle -- then "correct" it back is precisely the
    # defect the declaration exists to repair.  One rotation, so the page is
    # resampled once.
    global RELEVEL
    if RELEVEL is None:
        RELEVEL = relevel_record()
    declared = RELEVEL.get(page)
    if declared is not None:
        corr, why = declared
        # TWO CONVENTIONS MEET HERE AND THEY HAVE OPPOSITE SIGNS.
        #   `angle` is what goes to PIL `rotate()`, and MEASURED by experiment:
        #   a page whose rule descends to the right at +0.30 is levelled by
        #   rotate(+0.30); rotate(-0.30) takes it to +0.606, DOUBLED.
        #   `corr` is in r150's `rot` convention, + CLOCKWISE, which is
        #   -(the page's measured angle) -- 167 measures +0.275 and declares
        #   -0.275.
        # So the correction is SUBTRACTED.  `angle + corr` would turn the page
        # the wrong way by exactly twice its error, and -- because a declared
        # page SUPPRESSES the blind residual pass by design -- NOTHING IN THIS
        # STEP WOULD CATCH IT.  Only `instrument_after` would, after the fact.
        # Caught by 64er_8703 reading this branch against PIL's docs; control's
        # own both-directions test had exercised the PARSER and never the
        # ROTATION, which is the test defining what it cannot see.
        # tests/test_r005_relevel_sign.py fails if this becomes `+`.
        angle = angle - corr
        full, img = levelled(angle)
        residual = residual_of(img)
        notes.append(f"SKEW declared: {corr:+.3f} deg applied on top "
                     f"({RELEVEL_NAME}), total {angle:+.3f}, blind residual "
                     f"now {residual:+.2f} -- NOT re-levelled from it. {why}")
        return angle, residual, full, img, notes

    full, img = levelled(angle)
    residual = residual_of(img)
    if refused:
        return angle, residual, full, img, notes
    if abs(residual) > SKEW_RESIDUAL_MAX:
        first, angle = residual, angle + residual
        full, img = levelled(angle)
        residual = residual_of(img)
        notes.append(f"SKEW re-levelled: residual was {first:+.2f}, "
                     f"corrected to {angle:+.2f} deg, now {residual:+.2f}")
        _lo, _hi, _ = SKEW_COARSE
        if not (_lo <= angle <= _hi):
            notes.append(f"SKEW total {angle:+.2f} deg is OUTSIDE the coarse "
                         f"sweep [{_lo:+.1f}, {_hi:+.1f}] -- the sweep clamped "
                         f"and the re-level pass added the rest. This is almost "
                         f"always ARTWORK printed tilted, not a tilted sheet "
                         f"(8612 p183: -6.60 applied). LOOK AT the page")
        # A SECOND PASS THAT MOVES AWAY FROM ZERO IS THE INSTRUMENT REFUTING
        # ITSELF, AND NEITHER PASS SURVIVES IT.  Correcting by the residual
        # must REDUCE it; when it grows instead, the projection is not
        # measuring the sheet at all -- it is following artwork that is
        # printed at an angle, and each pass follows it further.  Nothing in
        # the chain could see this: SKEW_PEAK_MIN does not fire (the profile
        # HAS a peak, the banners' own), and the residual check re-measures
        # with the same instrument, which is why it confirmed itself.
        #
        # MEASURED on 8702, 2026-11-17 (census over 184 pages, 152 certified
        # folds): p137, a Star NG-10 ad whose banners are printed at an angle,
        # went -0.36 -> residual -0.76 -> corrected -1.12 -> residual -1.60,
        # and its master carried ~30 px of the neighbour at the top-left and
        # ~60 px of bed at the bottom-right.  p139, the only other re-levelled
        # page in the issue, went +0.12 -> 0.00.  No paper-levelled page
        # diverges.
        #
        # LEVELLED TO 0, NOT TO THE FIRST PASS, AND NOT TO THE FOLD.  The clip
        # holds the sheet square: over those 152 certified folds the fold's
        # tilt BEFORE levelling (fold.tilt_deg - angle) has median -0.05 deg,
        # sd 0.15, p1/p99 -0.47/+0.38.  So an unrotated page is within ~0.15
        # deg of the sheet's own geometry, and that -- not a pass from an
        # instrument that has just contradicted itself -- is the honest
        # fallback.  The FOLD is not the reference either: the same census
        # shows fold.tilt ~= +1.00 x angle (slope -1.03 against -angle,
        # r -0.86), i.e. we level to the TYPE and the paper is up to 0.7 deg
        # off its own print (p008: angle -0.66, fold -0.53, type dead level).
        # Levelling to the fold would tilt the type on 43 of the 152.
        if abs(residual) > abs(first):
            notes.append(f"SKEW diverged: the first residual was {first:+.2f}, "
                         f"correcting by it gave {angle:+.2f} deg and a LARGER "
                         f"residual {residual:+.2f} -- the projection is "
                         f"following artwork, not the sheet.  Both passes "
                         f"refused, levelled to 0. LOOK AT the page")
            angle = 0.0
            full, img = levelled(angle)
            residual = residual_of(img)
            return angle, residual, full, img, notes
    if abs(residual) > SKEW_RESIDUAL_MAX:
        notes.append(f"SKEW still {residual:+.2f} deg after a second pass "
                     f"(allowed {SKEW_RESIDUAL_MAX}) -- published anyway")
    return angle, residual, full, img, notes


def grade_page(stem, full, stamp, reduce=4):
    """Separate the levelled sheet, undo the GCR, render once, reduce `reduce`:1.

    `reduce` is scan_dpi // MASTER_DPI for THIS page.  Writes masters2400/NNN.png ONLY for a 2400 dpi page (reduce >
    1) -- a 600 dpi page has no 2400 sheet, its full-resolution render IS sheets600, and publishing it under
    masters2400 would claim a resolution it does not have (the sheet variant's rule).  A masters2400/NNN.png that
    already exists for a 600 dpi page is a STALE file from another run and stops the page: nothing may find it and
    take it for a 2400 dpi master.  Always writes cmyk2400/NNN.tif + NNN.colors.txt (the separation, at whatever
    resolution the scan had; the stamp says which) and sheets600/NNN.png.  Returns the sheets600 array (h, w, 3)
    uint8.
    """
    stale = OUT_SHEET / f"{stem}.png"
    if reduce == 1 and stale.exists():
        raise PageFailed(f"r005 p{stem}: {stale} exists but this is a 600 dpi scan -- a masters2400 file for a page "
                         f"with no 2400 dpi sheet; remove it by hand (it is derived) after looking at where it came from")
    with tempfile.TemporaryDirectory(prefix=f"r005_{ISSUE}_{stem}_") as work:
        work = Path(work)
        profile_txt = OUT_CMYK / f"{stem}.colors.txt"
        write_profile(ANCHORS, LEVELS, profile_txt, VARIANT)
        src_png, cmyk_tiff = work / "in.png", work / "sep.tiff"
        full.save(src_png)
        full_png = (OUT_SHEET if reduce > 1 else work) / f"{stem}.png"
        separate_and_render(src_png, cmyk_tiff, full_png, profile_txt, stamp, dpi=MASTER_DPI * reduce)
        archive_cmyk(cmyk_tiff, OUT_CMYK / f"{stem}.tif", stamp)
        sheet = np.array(Image.open(full_png).convert("RGB").reduce(reduce))
    save_master(sheet, OUT_SHEET600 / f"{stem}.png", stamp)
    return sheet


# ---------------------------------------------------------------------------
# measure, part 2: the geometry, on the levelled UNGRADED 600 dpi sheet
# ---------------------------------------------------------------------------
# The finders read the sheet as `level_page` hands it over, BEFORE the grade:
# that is where paper_mask / prop_mask were calibrated (the built-in W is the
# raw scan's paper), and the hole and logo finders read its grey.  The graded
# sheet is only for the master.

def measure_geometry(rgb, page, angle, residual, notes, tmpl):
    par = parity(page)
    h, w = rgb.shape[:2]
    gray = rgb.mean(2).astype(np.uint8)
    edges = outer_edges(rgb, par)
    if edges["source"] == "fullbleed":
        notes.append(f"EDGES fullbleed: paper body {edges['body']:.2f} -- top/outer "
                     f"at the frame, bottom from the prop")
    if edges["source"] == "narrow":
        ox = float(np.polyval(edges["outer"], h / 2.0))
        notes.append(f"EDGES narrow leaf: {(ox if par == 'even' else w - 1 - ox) / MM:.1f} mm "
                     f"of bed from the outer frame edge -- a leaf printed NARROWER "
                     f"than A4 (a bound-in card); the bed is fabricated white, so "
                     f"`unknown` is large BY DESIGN. LOOK AT, not a failure")
    for key, depth, t in edges.get("kept_bed", []):
        notes.append(f"EDGES {key} kept at {depth:.2f} mm (over "
                     f"{EDGE_OUTER_MAX_MM:.0f}): the band beyond it is bed, not ink")
    for key, depth, t in edges["replaced"]:
        notes.append(f"EDGES {key} from the {'prop' if key == 'bot' else 'frame'}: "
                     f"the paper trace ran {depth:.1f} mm in at {t:+.2f} deg -- ink to the trim")
    holes = find_holes(gray, par)
    # the line's distance from the inner frame edge at mid-height, for the in-band ranking
    d_of = ((lambda a, b: (w - 1 - (a * h / 2.0 + b)) / MM) if par == "even"
            else (lambda a, b: (a * h / 2.0 + b) / MM))
    fold = fit_fold(holes, d_of)
    source = "holes"
    if fold is None:
        nb = neighbour_boundary(rgb, par)
        if nb is not None:
            fold, source = nb, "colour"
            notes.append(f"FOLD from the neighbour's colour boundary "
                         f"({nb['n']} bands, residual {nb['residual_mm']:.2f} mm) "
                         f"-- {len(holes)} hole candidates did not fit a line")
        else:
            source = "none"
            notes.append(f"FOLD not found: {len(holes)} hole candidates, no "
                         f"colour boundary -- the inner side is not cut")
    logo = find_logo(gray, par, tmpl)
    if logo is None:
        notes.append("LOGO not found -- the window is anchored on the fold "
                     "(or the inner frame edge when there is no fold) and "
                     "the bottom trim instead")
    return {
        "page": page, "parity": par, "sheet_px": [w, h],
        "skew": {"angle": angle, "residual": residual},
        "edges": {**{k: [float(v) for v in edges[k]] for k in ("top", "bot", "outer")},
                  "source": edges["source"], "body": edges["body"],
                  "replaced": edges["replaced"],
                  "kept_bed": edges.get("kept_bed", [])},
        "fold": {"source": source,
                 "poly": None if fold is None else [float(v) for v in fold["poly"]],
                 "n": 0 if fold is None else fold["n"],
                 "residual_mm": None if fold is None else fold["residual_mm"],
                 "template": fold.get("template", 0) if fold else 0,
                 "template_rms_mm": fold.get("template_rms_mm") if fold else None,
                 "tilt_deg": None if fold is None else tilt(fold["poly"]),
                 "in_band": None if not fold else fold.get("in_band"),
                 "out_of_band_best": None if not fold else fold.get("out_of_band_best"),
                 "holes": [[float(a), float(b), float(c)] for a, b, c in fold.get("holes", [])] if fold else []},
        "holes": [[float(a), float(b), float(c)] for a, b, c in holes],
        "anchor": None if logo is None else {"source": "logo", **logo},
        "clip": clip_record(),
        "notes": notes,
    }


# --- the debug overlay -----------------------------------------------------
# Edges green (the sheet variant's colour) when traced from paper, ORANGE when
# they are the full-bleed frame + prop lines, fold magenta, holes circled in
# the same magenta, the wordmark's box blue.  The lines and circles are drawn
# at 600 dpi and reduced with the page; the text is drawn AFTER the reduction,
# because PIL's default font is ~11 px and would be 2 px tall otherwise.  A
# hole is ~0.7 mm = 16 px, and after the 5:1 reduction a 16 px circle would be
# an invisible 3 px ring, so the ring is drawn wide enough to survive it.
DEBUG_FOLD = (230, 0, 200)
DEBUG_LOGO = (0, 120, 255)
DEBUG_FULLBLEED = (255, 140, 0)
DEBUG_HOLE_RING_PX = 12 * DEBUG_REDUCE       # radius at 600 dpi; 12 px after


def draw_debug(img, geom, dest):
    """Edges green, fold magenta, holes circled, logo box blue, notes as text."""
    w, h = img.size
    overlay = img.copy()
    d = ImageDraw.Draw(overlay)
    replaced = {r[0] for r in geom["edges"]["replaced"]}
    def edge_colour(key):
        return DEBUG_FULLBLEED if geom["edges"]["source"] != "paper" or key in replaced else DEBUG_COLOR
    for key in ("top", "bot"):
        p = geom["edges"][key]
        d.line([(x, np.polyval(p, x)) for x in range(0, w, DEBUG_STEP)],
               fill=edge_colour(key), width=DEBUG_WIDTH)
    p = geom["edges"]["outer"]
    d.line([(np.polyval(p, y), y) for y in range(0, h, DEBUG_STEP)],
           fill=edge_colour("outer"), width=DEBUG_WIDTH)
    if geom["fold"]["poly"]:
        p = geom["fold"]["poly"]
        d.line([(np.polyval(p, y), y) for y in range(0, h, DEBUG_STEP)],
               fill=DEBUG_FOLD, width=DEBUG_WIDTH)
    filled = {(cx, cy) for cx, cy, _ in geom["fold"]["holes"]}
    for cx, cy, dm in geom["holes"]:
        r = max(dm * MM, DEBUG_HOLE_RING_PX)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=DEBUG_FOLD,
                  width=DEBUG_WIDTH * (3 if (cx, cy) in filled else 1))   # the filled ones ring thick
    if geom["anchor"]:
        d.rectangle(geom["anchor"]["bbox"], outline=DEBUG_LOGO, width=DEBUG_WIDTH)
    small = overlay.resize((w // DEBUG_REDUCE, h // DEBUG_REDUCE), Image.LANCZOS)
    text = [f"p{geom['page']:03d} {geom['parity']}  edges:{geom['edges']['source']} "
            f"fold:{geom['fold']['source']} "
            f"anchor:{'logo %.2f' % geom['anchor']['score'] if geom['anchor'] else 'NONE'}"]
    ImageDraw.Draw(small).text((12, 12), "\n".join(text + geom["notes"]), fill=DEBUG_FOLD)
    small.save(dest)


def measure(page):
    stem = f"{page:03d}"
    for d in OUT_DIRS:
        d.mkdir(parents=True, exist_ok=True)
    angle, residual, full, img, notes = level_page(page)
    reduce = round(full.size[0] / img.size[0])      # 4 at 2400 dpi, 1 at 600 (level_page checked it against the mm)
    rgb = np.array(img)                      # the levelled, UNGRADED 600 dpi sheet
    geom = measure_geometry(rgb, page, angle, residual, notes, TEMPLATE)
    geom["scan_dpi"] = MASTER_DPI * reduce       # the separator's resolution: cut stamps the matching grade
    f, anchor = geom["fold"], geom["anchor"]
    stamp = stamp_text(VARIANT, grade_dpi=MASTER_DPI * reduce, **{"page": f"{stem} of {ISSUE}",
                                   "phase": "measure",
                                   "scan-dpi": f"{MASTER_DPI * reduce}",
                                   "skew": f"{angle:+.2f} -> {residual:+.2f} deg",
                                   "fold": f["source"],
                                   "anchor": f"logo {anchor['score']:.2f}" if anchor else "none",
                                   "notes": "; ".join(notes) or "(none)"})
    grade_page(stem, full, stamp, reduce)
    (OUT_GEOM / f"{stem}.json").write_text(json.dumps(geom, indent=1))
    draw_debug(img, geom, OUT_DEBUG / f"{stem}.png")
    print(f"p{stem}: skew {angle:+.2f} -> {residual:+.2f} deg | edges T {tilt(geom['edges']['top']):+.2f} "
          f"B {tilt(geom['edges']['bot']):+.2f} O {tilt(geom['edges']['outer']):+.2f} | "
          f"fold {f['source']} n={f['n']}"
          + (f" t={f['template']}/{f['template_rms_mm']:.2f}" if f["source"] == "holes" else "")
          + (f" x={np.polyval(f['poly'], rgb.shape[0] / 2):.0f} tilt {f['tilt_deg']:+.2f}" if f["poly"] else "")
          + f" | logo {'%.2f' % anchor['score'] if anchor else 'none'}"
          + f" | grade {grade_for(MASTER_DPI * reduce)[0]}"
          + "".join(f"\n      NOTE p{stem}: {n}" for n in notes), flush=True)


# ---------------------------------------------------------------------------
# cut: the window
# ---------------------------------------------------------------------------
# ONE rigid (S, B) per parity: the anchor's distance from the window's left
# and top edge, chosen to minimise the UNKNOWN fraction inside the window --
# bed, prop, beyond the fold, off the frame -- over the pages that carry their
# own wordmark.  8609's fit: even S=568 B=6892, odd S=4416 B=6900 (600 dpi
# px), unknown p50 1.38 % / 1.92 %.  The search spans the whole page width;
# capping it once pinned the odd optimum to the cap and reported a window
# mostly off the page.  Fitted at 1/FIT_SCALE resolution: one step is 0.17
# mm, below the 0.3 mm the edge inset already gives away.
FIT_SCALE = 4
FIT_B_RANGE_MM = (250.0, 297.0)   # the anchor is 4-30 mm above the foot
FOLD_INSET_MM = 0.0               # cut ON the fold; the holes are filled separately
HOLE_FILL_R_MM = 0.4              # radius added to a hole's own before filling
# WHICH holes are filled: fold.holes -- the fold line's inliers at the
# template's positions, the clip's punches and their fragments -- and never
# the other candidates.  The first sweep filled every candidate, on the
# argument that a candidate is a hole-shaped dark mark in the fold band
# whether or not it sat on the line; MEASURED, that painted 518 dots of
# p005's coarse-screened picture white (1137 mm2, its first ~5 mm along the
# inner edge) and crease specks and cracks off 41 other pages; filling every
# inlier still took the picture's first dot column, which IS the crease
# (530 mm2).  A candidate off the line or off the template is ink, a speck,
# a crack or the picture, and stays.
CUT_INSET_MM = EDGE_INSET_MM


def unknown_mask(geom, scale=1):
    w, h = geom["sheet_px"]
    ws, hs = w // scale, h // scale
    ys = np.arange(hs) * scale
    xs = np.arange(ws) * scale
    mm = MM
    top = np.polyval(geom["edges"]["top"], xs) + CUT_INSET_MM * mm
    bot = np.polyval(geom["edges"]["bot"], xs) - CUT_INSET_MM * mm
    outer = np.polyval(geom["edges"]["outer"], ys)
    u = (ys[:, None] < top[None, :]) | (ys[:, None] > bot[None, :])
    if geom["parity"] == "even":
        u |= xs[None, :] < (outer + CUT_INSET_MM * mm)[:, None]
    else:
        u |= xs[None, :] > (outer - CUT_INSET_MM * mm)[:, None]
    if geom["fold"]["poly"]:
        fold = np.polyval(geom["fold"]["poly"], ys)
        if geom["parity"] == "even":
            u |= xs[None, :] > (fold - FOLD_INSET_MM * mm)[:, None]
        else:
            u |= xs[None, :] < (fold + FOLD_INSET_MM * mm)[:, None]
    for cx, cy, dm in geom["fold"]["holes"]:      # the clip's punches -- never the other candidates
        r = (dm / 2 + HOLE_FILL_R_MM) * mm / scale
        cy_, cx_ = cy / scale, cx / scale
        y0, y1 = max(int(cy_ - r) - 1, 0), min(int(cy_ + r) + 2, hs)
        x0, x1 = max(int(cx_ - r) - 1, 0), min(int(cx_ + r) + 2, ws)
        yy, xx = np.mgrid[y0:y1, x0:x1]
        u[y0:y1, x0:x1] |= (yy - cy_) ** 2 + (xx - cx_) ** 2 <= r * r
    return u


def punch_remnants(geom, sheet600, u):
    """NOT CALLED -- it ate printed ink, and the record of that is the point.

    WITHDRAWN 2026-11-17, same day, on 8702 p104: a full-bleed dark ad with ink
    to the gutter.  The grow painted a white rectangle about 3.4 x 8 mm over
    PRINTED INK around a punch disc -- 14,407 px, 2,079 of them outside the
    gutter band the diff is allowed to touch.  `backing_mask` cannot tell the
    bed from dark plate ink at the trim (the same blindness the BED-in-window
    NOTE carries on 106/107/141/184), and the bounds did not save it: a 1.5 mm
    disc is ~7 mm2, PUNCH_GROW_AREA_MAX 6x allows 42 mm2, and the ink it ate
    was 27 mm2 -- inside the cap.  **A cap that admits the failure is not a
    guard.**

    What is still true is the finding that prompted it: a torn punch is not a
    disc, and on several pages the hole is recorded, its disc painted, and the
    remnant bigger than the disc.  The replacement has to separate bed from
    ink by something other than darkness -- the hole is ENCLOSED by paper and
    ink to the trim is not -- and that needs measuring on the pages where both
    occur before it goes anywhere near a master.

    The original docstring follows.

    The BED still showing around each filled punch, grown from its disc.

    A punch is recorded as a centre and a diameter and filled with a disc. A
    clip hole in 40-year-old paper is not a disc: it tears, and the tear shows
    the bed. MEASURED on 8702's marks census -- which is the only reason any of
    this is known -- 33 punch remnants survived into the delivered PDF on 21
    pages, and on most of them the hole WAS recorded and its disc WAS painted:
    p092's c9499 is 3.77 x 6.27 mm against a 2.4 mm disc.

    So the disc is the seed and the bed is the extent: backing-coloured pixels
    (`backing_mask`, the same test the BED check uses) connected to the disc,
    inside a PUNCH_GROW_MAX_MM window around the hole. Nothing else grows --
    not ink, not a dark photo that merely touches the gutter, because those are
    not backing-coloured -- and a growth that runs away is refused rather than
    allowed to eat the page: over PUNCH_GROW_AREA_MAX times the disc's own
    area the component is dropped and the disc stands alone.
    """
    h, w = u.shape
    out = np.zeros_like(u)
    for cx, cy, dm in geom["fold"]["holes"]:
        r = (dm / 2 + HOLE_FILL_R_MM) * MM
        g = PUNCH_GROW_MAX_MM * MM
        y0, y1 = int(max(cy - g, 0)), int(min(cy + g, h))
        x0, x1 = int(max(cx - g, 0)), int(min(cx + g, w))
        if y1 - y0 < 3 or x1 - x0 < 3:
            continue
        win = sheet600[y0:y1, x0:x1]
        bed = backing_mask(win)
        yy, xx = np.mgrid[y0:y1, x0:x1]
        disc = (yy - cy) ** 2 + (xx - cx) ** 2 <= r * r
        lab, _ = ND.label(bed)
        keep = {int(v) for v in np.unique(lab[disc & bed]) if v}
        if not keep:
            continue
        comp = np.isin(lab, list(keep))
        if comp.sum() > PUNCH_GROW_AREA_MAX * max(disc.sum(), 1):
            continue                                   # runs away: leave the disc
        out[y0:y1, x0:x1] |= comp
    return out


def anchor_of(geom):
    """("logo", ax, ay) -- the wordmark, placed through the parity's (S, B) --
    or ("edges", x0, y0) -- the window's own top-left, placed directly on the
    page's PHYSICAL edges: its inner edge on the fold and its foot on the
    bottom trim (the prop's top).  The second is for pages without a wordmark
    -- covers, full-page ads -- and uses no fit at all: the two edges it needs
    are the two every page has, whatever its ink."""
    if geom["anchor"]:
        return "logo", geom["anchor"]["x"], geom["anchor"]["y"]
    w, h = geom["sheet_px"]
    bot_y = float(np.polyval(geom["edges"]["bot"], w / 2))
    if geom["fold"]["poly"]:
        fold_x = float(np.polyval(geom["fold"]["poly"], h / 2))
    else:
        fold_x = float(w - 1 if geom["parity"] == "even" else 0)
    x0 = fold_x - MASTER_W_PX if geom["parity"] == "even" else fold_x
    return "edges", x0, bot_y - MASTER_H_PX


def _window_sums(u, W, H):
    """Sum of `u` over every W x H window whose top-left is (x0, y0), for all
    x0 in [-W, w) and y0 in [-H, h): an integral image over `u` padded with
    UNKNOWN (off the frame is not this page)."""
    h, w = u.shape
    pad = np.ones((h + 2 * H, w + 2 * W), np.int64)
    pad[H:H + h, W:W + w] = u
    I = np.zeros((pad.shape[0] + 1, pad.shape[1] + 1), np.int64)
    I[1:, 1:] = pad.cumsum(0).cumsum(1)
    # window top-left at padded (py, px) -> sum = I[py+H, px+W] - I[py, px+W] - I[py+H, px] + I[py, px]
    py = np.arange(0, h + H)          # = y0 + H, y0 in [-H, h)
    px = np.arange(0, w + W)
    return (I[py[:, None] + H, px[None, :] + W] - I[py[:, None], px[None, :] + W]
            - I[py[:, None] + H, px[None, :]] + I[py[:, None], px[None, :]])


def fit_window(geoms):
    W, H = MASTER_W_PX // FIT_SCALE, MASTER_H_PX // FIT_SCALE
    out = {"stats": {}}
    for par in ("even", "odd"):
        acc, n = None, 0
        for g in geoms:
            if g["parity"] != par or not g["anchor"]:
                continue
            u = unknown_mask(g, FIT_SCALE)
            sums = _window_sums(u, W, H)                 # indexed by (y0+H, x0+W)
            ax, ay = g["anchor"]["x"] // FIT_SCALE, g["anchor"]["y"] // FIT_SCALE
            # window top-left (x0, y0) = (ax - S, ay - B); accumulate over (S, B)
            # on a common grid: S in [0, W), B in [Bmin, Bmax]
            Bs = np.arange(int(FIT_B_RANGE_MM[0] * MM) // FIT_SCALE,
                           int(FIT_B_RANGE_MM[1] * MM) // FIT_SCALE + 1)
            Ss = np.arange(0, W)
            y_idx = ay - Bs + H
            x_idx = ax - Ss + W
            ok_y = (y_idx >= 0) & (y_idx < sums.shape[0])
            ok_x = (x_idx >= 0) & (x_idx < sums.shape[1])
            grid = np.full((len(Bs), len(Ss)), W * H, np.int64)   # off-grid = all unknown
            grid[np.ix_(ok_y, ok_x)] = sums[np.ix_(y_idx[ok_y], x_idx[ok_x])]
            acc = grid if acc is None else acc + grid
            n += 1
        if n == 0:
            raise SystemExit(f"{VARIANT} cut: no {par} page has a logo anchor -- "
                             f"nothing to fit the window on")
        bi, si = np.unravel_index(int(acc.argmin()), acc.shape)
        S_, B_ = int(Ss[si] * FIT_SCALE), int(Bs[bi] * FIT_SCALE)
        out[par] = (S_, B_)
        out["stats"][par] = {"pages": n, "mean_unknown": float(acc[bi, si] / (n * W * H))}
    return out


# A FOOT THE PAGE COULD NOT MEASURE TAKES THE ISSUE'S, NEVER THE FRAME ROW.
# MEASURED on 8701 (black bed), the bottom trim's depth above the frame foot,
# read off the geometry sidecars: 173 paper-traced feet 5.14-7.98 mm, median
# 7.45, sd 0.41; 16 of 19 full-bleed pages got a backing_top line inside that
# population (6.52-7.85).  THREE took the frame row at 0.00 mm -- p051, p178,
# p179 -- and kept 6-8 mm of bed in the master.  That cannot be cured with a
# threshold: on a dark full-bleed page the trim is a GRADIENT, not a step
# (p051 runs lum 32 -> 30 -> 28 -> 25 -> 18 over 2 mm, the sheet's edge-shadow
# on the bed), and the bed (lum 33) sits between the ink (17-25) and the paper
# (96).  So the depth is fitted issue-wide from the pages that can measure it,
# as the window is from the pages that carry a logo, and applied where a page
# cannot.  A foot shallower than FOOT_FRAME_MM is the frame row by construction.
FOOT_FRAME_MM = 3.0          # a foot this close to the frame's is the frame row
FOOT_OUTLIER_MM = 2.0        # the end gate: further than this from the median


def foot_depth_mm(g):
    w, h = g["sheet_px"]
    return (h - 1 - float(np.polyval(g["edges"]["bot"], w / 2.0))) / MM


def fit_foot(geoms):
    """Replace every frame-row foot with the issue's median depth; NOTE it.

    Returns (median_mm, replaced pages, outliers) -- the outliers are the
    pages whose foot, measured or not, sits further than FOOT_OUTLIER_MM from
    the issue's median, which is the check that would have named all three
    8701 pages without an eye."""
    depths = {g["page"]: foot_depth_mm(g) for g in geoms}
    sound = [d for d in depths.values() if d >= FOOT_FRAME_MM]
    if not sound:
        raise SystemExit(f"{VARIANT} cut: no page measured its foot")
    med = float(np.median(sound))
    replaced = []
    for g in geoms:
        if depths[g["page"]] < FOOT_FRAME_MM:
            w, h = g["sheet_px"]
            g["edges"]["bot"] = [0.0, h - 1.0 - med * MM]
            g.setdefault("notes", []).append(
                f"FOOT from the issue: the page's own foot sat "
                f"{depths[g['page']]:.2f} mm above the frame foot (the frame row, "
                f"bed kept) -- replaced with the issue median {med:.2f} mm over "
                f"{len(sound)} measured pages")
            replaced.append(g["page"])
            # NOT back into the measure record: a replaced foot read there by
            # the next cut is a "sound" foot and enters the median it came
            # from.  The replacement and its note reach the CUT record (cut()
            # writes geometry/cut/NNN.json for every page it cuts), which is
            # what an audit of cut-time feet reads -- p179 was found that way.
    outliers = sorted((p, round(d, 2)) for p, d in depths.items()
                      if d >= FOOT_FRAME_MM and abs(d - med) > FOOT_OUTLIER_MM)
    return med, replaced, outliers


# MEASURED on 8701's finished masters, which is the wrong time to find out.
# Three carry a backing-coloured strip at an edge and NONE was reported:
# p028 right 0.8 mm over 98 % of the rows, p147 left 1.9 mm over 49 %, p103
# left 0.7 mm over 47 % -- the last of them the yellow prop, which came in
# because p103's fold was never found (`fold none`) so the inner side was not
# cut.  The check saw all three and dismissed them: the width floor was 2.0 mm
# and the height fraction 0.9.  A prop strip does not have to be wide to be
# wrong, and it does not have to run the full page: 0.7 mm of prop at 600 dpi
# is 17 px of saturated yellow down half a published page.
BED_RUN_FRAC = 0.4           # a column/row this much backing counts as bed
BED_RUN_LOOK_MM = 0.5        # a bed run from an edge wider than this: LOOK AT


# THE CLIP IS RIGID: FILL ALL SIX PUNCHES, NOT THE ONES THE FINDER LISTED.
# MEASURED on 8701: 74 of 192 pages filled fewer than 6 punches.  18 had no
# hole fold at all (source none/colour) and filled 0; 56 had a fold but the
# finder had listed only 4 or 5 candidates (p077, p102, p105, p108: "4 filled of
# 4"), so the punch it missed stayed in the master -- 27 of them survive the
# PDF's 35 % threshold.  A clip punch is damage from our disbinding, like the
# bed: it is never the plate and never the owner's question.
# Detection's job is to LOCATE the clip.  Once located, the six positions are
# the template's (HOLE_TEMPLATE_MM from HOLE_TEMPLATE_Y0_MM, issue-wide), and
# each is filled from what is actually on the page there:
#   1. a hole the fold already carries within HOLE_FILL_NEAR_MM -- kept as is;
#   2. else a relaxed local search around the template position for a dark,
#      punch-sized blob on a LIGHT surround (PUNCH_*);
#   3. else nothing: no punch is visible there, and painting blind could cover
#      ink (a full-bleed page, a screened box at the fold).
# Where the page has no fold line, x comes from the issue's median hole-fold
# distance from the inner frame edge and y from the issue's median template
# shift, each widened by the search window -- the same clip on every sheet.
PUNCH_WIN_X_MM = 3.0         # search half-width across the fold
PUNCH_WIN_Y_MM = 2.5         # ...and along it, around the template row
PUNCH_DIP = 30               # darker than the local surround by this (finder: 45)
PUNCH_ABS_MAX = 150          # and absolutely this dark (finder: 120)
PUNCH_MIN_MM = 0.3           # longest extent
PUNCH_MAX_MM = 4.0           # longest extent (a torn teardrop runs to 2.84)
PUNCH_RING_MM = 1.5          # the surround: this far beyond the blob's box...
PUNCH_RING_DARK_MAX = 0.15   # ...may be at most this fraction dark, or it is ink
# A FOUND BLOB MUST SIT ON ITS TEMPLATE ROW -- and 0.75 mm was tighter than
# the clip is.  MEASURED on 8702's census, per box, against the row the fill
# would test it on: ten unfilled punches sit 0.98-6.3 mm off, and five of them
# (083, 086, 097, 102, 103 -- all pages whose fold IS from the holes) sit
# 0.98-1.09 mm off rows 4 and 5, i.e. just outside.  A clip's far rows drift
# against a template taken from its near ones; the near rows in the same table
# are all inside 0.7.
# WIDENING THESE TWO IS MEASURED, AND IT STILL DOES NOT SHIP.  8702's census
# says the clip's far rows drift ~1.1 mm against a template taken from its near
# ones, and that a punch may sit 2.3 mm from its page's own fitted fold line.
# Both are true, and 1.25 / 2.5 buys 5 real punches on that issue (091, 102,
# 103, 161 twice).  It also buys 4 that are not punches at all, every one on a
# contone colour page: the cover's torn crease in the spine strip, a spot
# inside the REX ad's solid black band with nothing visible at it, a 1 mm
# white-rimmed pinhole in a purple full-bleed ad, a torn notch at the blue
# card's edge.  Each would paint a white disc on printed colour, which is the
# one outcome worse than leaving our own punch in the gutter.
#
# A paper-surround guard was tried and MEASURED: the ring's median luminance.
# It fails in BOTH directions on the real pages -- the pinhole's white rim and
# the card edge's neighbouring paper pass it, while a genuine punch at the very
# edge of p091 fails it, because its ring runs off the page into the bed.
#
# So the tolerances stay where the evidence for each individual fill is strong,
# and the 27 remaining punches stay in the gutter, recorded in the census as
# OURS. They are our damage, small, at the gutter, and the owner is never asked
# about them. The remedy is not a constant: it is the census's own verdict --
# a punch someone has LOOKED AT -- fed back into the fill as a per-page list,
# which is a mechanism this step does not have and should get before the next
# spread issue.
PUNCH_ROW_TOL_MM = HOLE_TEMPLATE_TOL_MM   # a found blob must sit ON its template row
PUNCH_FOLD_TOL_MM = 1.0      # ...and on the fold line, where that line came
                             # FROM THE HOLES.  See fill_punches: on a page
                             # whose fold is a fallback placement this test
                             # rejects the very punches that would correct it.
PUNCH_GROW_MAX_MM = 4.0      # how far a torn punch may be grown from its centre
PUNCH_GROW_AREA_MAX = 6.0    # ...and how much bigger than its own disc it may get
PUNCH_PLACED_SLACK_MM = 2.0  # extra search reach where the fold line was PLACED
                             # rather than derived from the holes
PUNCH_FOLD_MARGIN_MM = 0.5   # how far past the fold the search may look: the
                             # fold line is where the page ends, and beyond it
                             # the bed makes every punch invisible (see
                             # fill_punches)
PUNCH_FILL_MIN_MM = 2.0      # fill at least this diameter: r = max(d/2, 1.0) + 0.4
# ACCEPT ON THE ROW, THEN SIZE TO COVER.  MEASURED in the 8701 dry run: on p192
# the found blob was the punch and the disc was too small; on p179 the found
# blob was a fragment 1.6 mm above the punch, and a bigger disc there would
# only paint white beside a punch that still shows.  So a candidate is
# accepted only within PUNCH_ROW_TOL_MM of its row (and PUNCH_FOLD_TOL_MM of
# the fold, if known), and an accepted one is filled at no less than
# PUNCH_FILL_MIN_MM.  A page with no fold line has no known row either, so its
# row is fixed by agreement: at least two candidates on rows whose shifts
# agree within the tolerance, or nothing is accepted.
# A WHITE DISC IS ONLY AN IMPROVEMENT WHERE THE SURROUND IS PAPER.  The ring
# test stays on art-to-the-fold pages: a punch that cannot be located with
# confidence there is left, and the page is recorded, not smeared.


def punch_priors(geoms):
    """(median fold distance from the inner frame edge in mm, median template
    shift in mm, p5 distance) over the pages whose fold came from the holes AND is
    certified (fold_certified): an uncertified hole fold does not set the priors."""
    dist, shift = [], []
    for g in geoms:
        f = g["fold"]
        if f["source"] != "holes" or not f["poly"] or not f["holes"]:
            continue
        # CERTIFIED ONLY (8704, 2026-12-10): a fold that failed certification must not set the priors that place everything else.
        # On 8704 seven uncertified out-of-band hole folds sat in this population: over every hole fold median 20.96 / p5 17.64 mm,
        # over the certified ones 21.08 / 18.36 (a 0.72 mm move on the 15 pages placed at the p5).
        if not fold_certified(g):
            continue
        w, h = g["sheet_px"]
        x = float(np.polyval(f["poly"], h / 2.0))
        dist.append((w - 1 - x) / MM if g["parity"] == "even" else x / MM)
        m, _, sh = template_score([c[1] for c in f["holes"]])
        if sh is not None:
            shift.append(sh)
    # AN EMPTY SET IS A CONDITION, NOT A CRASH.  With no hole fold anywhere,
    # np.median gives nan and np.percentile raises IndexError on the empty
    # list -- which is how 8702 met this, four lines into a `cut` whose real
    # problem was that its clip template had not been derived yet.  The window's
    # x is pinned on the fold, and a fold that did not come from the holes is
    # not a fold (see the comment block below, and 8701's p92/p178), so there
    # is nothing to fall back to and nothing to invent.  Say which, and stop.
    if not dist:
        sys.exit(
            "r005 cut: NO page in this geometry set has a fold from the holes.\n"
            "  The window's x is pinned on the fold, and a fold that did not come\n"
            "  from the holes is not a fold -- that is 8701's p92/p178 failure --\n"
            "  so cut cannot place the window for this issue.\n"
            "  Usual cause: this issue's clip template has not been derived yet and\n"
            "  the built-in one does not match its punches; the measure log then\n"
            "  reads 'fold none' or 'colour fold' on every page.  Derive the template\n"
            "  (>= 20 pages' stored candidates), re-run measure, then cut.\n"
            "  MEASURED on 8702, 2026-11-16.")
    if not shift:
        sys.exit(
            "r005 cut: %d page(s) have a hole fold, but template_score returned no\n"
            "  shift for any of them, so the punch template cannot be placed.  This\n"
            "  is a template/tolerance mismatch, not a missing fold: check the clip\n"
            "  template against the stored candidates before going further."
            % len(dist))
    return float(np.median(dist)), float(np.median(shift)), float(np.percentile(dist, 5))


PARITY_PRIORS_MIN = 20     # certified hole folds a parity needs before it gets priors of its own


def punch_priors_by_parity(geoms, fallback):
    """{"even": (median d, template shift, p5 d), "odd": (...)} over the CERTIFIED hole folds of each parity (8704, 2026-12-10).

    THE PRIOR IS PARITY-DEPENDENT AND A SINGLE MEDIAN IS THE AVERAGE OF TWO POPULATIONS.  MEASURED on 8704 (161 certified folds): even pages
    median 21.89 mm (sd 1.61, n=80), odd 20.30 (sd 1.63, n=81) -- the two sum to 42.19, the sheet constant expressing itself: a page's gutter
    distance and its conjugate's are complementary by construction.  Placing an even page at the global median was a known -0.8 mm error,
    an odd page +0.8 mm.  A parity with fewer than PARITY_PRIORS_MIN certified folds takes `fallback` (the global priors)."""
    out = {}
    for par in ("even", "odd"):
        sub = [g for g in geoms if g["parity"] == par]
        n = sum(1 for g in sub if g["fold"]["source"] == "holes" and g["fold"]["poly"] and g["fold"]["holes"] and fold_certified(g))
        out[par] = punch_priors(sub) if n >= PARITY_PRIORS_MIN else fallback
    return out


# A FOLD THAT DID NOT COME FROM THE HOLES IS NOT A FOLD.  MEASURED on 8701:
# the colour-boundary fallback put p092's fold 1.2 mm from the inner frame edge
# and p178's 0.8 mm -- it found the FAR side of the neighbour's white margin --
# and a page with no fold at all (p103, p111, p120, p147, p179) defaulted to
# the frame edge.  On a page anchored on its edges the window IS placed on the
# fold, so each of those masters was shifted about 10 mm into the neighbour's
# margin and lost the same at its outer trim (owner: "p92 cut wrong",
# "178/179 were cropped wrong. the black vs. white is the border").
# The clip is rigid, so where the holes did not give the fold, it is placed:
#   - on a FULL-BLEED page, where the ink stops (owner's ruling): per row, the
#     first run of FOLD_INK_RUN_MM that is >= FOLD_INK_FRAC ink, counted from
#     the inner frame edge; the neighbour's sparse type in its margin never
#     makes such a run.  MEASURED: p178 at x 5000 (ink ends 4984 by eye),
#     p179 at 237 (248), p147 8.4 mm in.
#   - otherwise, and wherever the ink stop or a colour fold lands outside
#     FOLD_BAND_MM of the issue's median hole-fold distance: AT that median.
#     MEASURED hole folds p5-p95 8.2-12.5 mm, median 10.26.
# A colour fold INSIDE the band is kept: p014/046/050 at 10.4-11.2 mm agree
# with the holes.  The ink stop reads 0 where the bed or the neighbour's own
# ink runs to the frame edge (p001, p029), which the band rejects.
FOLD_BAND_MM = 3.0           # accepted within this of the issue median hole-fold distance
FOLD_INK_BAND_MM = 25.0      # search this far in from the inner frame edge
FOLD_INK_RUN_MM = 3.0        # a run this long...
FOLD_INK_FRAC = 0.85         # ...this much ink is this page's art
FOLD_INK_LUM = 170           # ink: darker than this
FOLD_INK_CHROMA = 40         # ...or this saturated


def ink_stop_mm(rgb, par):
    """Median distance (mm) from the inner frame edge to where this page's ink starts, or None."""
    h, w = rgb.shape[:2]
    lum = rgb.mean(2)
    chroma = rgb.max(2).astype(int) - rgb.min(2)
    ink = (lum < FOLD_INK_LUM) | (chroma > FOLD_INK_CHROMA)
    b, run = int(FOLD_INK_BAND_MM * MM), int(FOLD_INK_RUN_MM * MM)
    strip = ink[:, w - b:][:, ::-1] if par == "even" else ink[:, :b]
    xs = []
    for y in range(int(h * .05), int(h * .95), 20):
        c = np.convolve(strip[y].astype(float), np.ones(run) / run, mode="valid")
        idx = np.flatnonzero(c >= FOLD_INK_FRAC)
        if len(idx):
            xs.append(idx[0])
    if len(xs) < 20:
        return None
    xs = np.asarray(xs, float)
    med = np.median(xs)
    return float(np.median(xs[np.abs(xs - med) < 1.5 * MM])) / MM


def logo_window_gutter_d(geom, fit, halves, n_pages):
    """Distance, mm, of a wordmark-placed window's GUTTER EDGE from the sheet's inner frame edge, for a page with a wordmark whose fold is
    NOT certified (so cut_page places its window by the wordmark, corrected by its half's offset); None otherwise.  Mirrors cut_page's x0."""
    if not geom.get("anchor") or fold_certified(geom) or geom["fold"].get("source") == "taken":
        return None
    w, _ = geom["sheet_px"]
    S_, _B = fit[geom["parity"]]
    x0 = int(round(geom["anchor"]["x"] - S_))
    k = (half_of(geom, n_pages), geom["parity"])
    if halves and k in halves:
        x0 = int(round(x0 - halves[k]))
    return (w - 1 - (x0 + MASTER_W_PX)) / MM if geom["parity"] == "even" else x0 / MM


def fold_fallback(g, rgb, priors, pair_d=None):
    """Re-place a fold that did not come from the holes; return a NOTE or None."""
    f = g["fold"]
    pf = f.get("pair_false")
    # A FOLD FROM THE HOLES HOLDS ONLY IF IT IS CERTIFIED (8704, 2026-12-10).  This used to read `source == "holes"` and stop: an
    # UNcertified hole fold (out of the band, or under 4 template rows) was treated as an answer because of where it came from rather than
    # whether it holds -- the converse of the rule that a fold NOT from the holes is not a fold.  The pair test flags a false column only when
    # the partner also has a hole fold, so on 8704 pp 120 and 154 (partners 65 and 31 have none; no wordmark either) the window was placed
    # on a false fold at 6.75 / 3.36 mm and each master carried ~17 mm of its NEIGHBOUR in the gutter.  A TAKEN fold, or one placed by a
    # previous cut, stays; anything else goes through the fallback below.
    certified_holes = f["source"] == "holes" and bool(f.get("poly")) and fold_certified(g)
    if (certified_holes or f["source"] in ("inkstop", "p5", "median", "pair", "taken")) and not pf:
        return None                                       # certified holes, TAKEN, or placed by a previous cut
    w, h = g["sheet_px"]
    dist_mm = priors[0]
    cur = None
    if f["poly"]:
        x = float(np.polyval(f["poly"], h / 2.0))
        cur = (w - 1 - x) / MM if g["parity"] == "even" else x / MM
    src, new = None, None
    if g["edges"]["source"] in ("fullbleed", "narrow"):
        d = ink_stop_mm(rgb, g["parity"])
        if d is not None and abs(d - dist_mm) <= FOLD_BAND_MM:
            src, new = "inkstop", d
    # THE PAIR (8704, 2026-12-10): a page with NO wordmark whose conjugate HAS one (and whose own fold is not certified, so nothing was TAKEN)
    # takes its fold from the sheet constant: d = PAIR_SUM_MM - the conjugate's wordmark-placed window gutter edge.  A wordmark window is
    # good to sd 1.05 mm against the fold; a parity-correct prior to sd 1.63; the constant (42.291, sd 0.028 over 82 pairs) carries it across.
    if new is None and pair_d is not None and not g.get("anchor"):
        src, new = "pair", pair_d
    if new is None:
        if cur is not None and abs(cur - dist_mm) <= FOLD_BAND_MM:
            return None                                   # a colour fold that agrees
        # WHERE THE LINE ONLY MASKS, GUESS ON THE REVERSIBLE SIDE.  On a page
        # anchored on its wordmark the window is already right and the fold
        # only decides the neighbour-side mask.  Too far IN paints this page's
        # own inner margin white -- invisible and irreversible; too far OUT
        # leaves a sliver of the neighbour's margin, which the strip and BED
        # checks can see.  So a logo-anchored page takes the p5 of the hole
        # folds; an edges-anchored page, where the line PLACES the window and
        # the error is symmetric, takes the median (control, 2026-11-03).
        if g.get("anchor"):
            src, new = "p5", priors[2]
        else:
            src, new = "median", dist_mm
    x = (w - 1 - new * MM) if g["parity"] == "even" else new * MM
    f["poly"] = [0.0, float(x)]
    f["tilt_deg"] = 0.0                                   # a placed line is vertical
    old = f["source"]
    f["source"] = src
    return (f"FOLD re-placed ({old} -> {src}): {new:.2f} mm from the inner frame edge"
            + ("" if cur is None else f", was {cur:.2f} mm")
            + (f" (issue median hole fold {dist_mm:.2f} mm, band +-{FOLD_BAND_MM})" if src != "pair" else
               f" (the conjugate has its wordmark: {PAIR_SUM_MM:.3f} - its window's gutter edge {PAIR_SUM_MM - new:.2f} mm)")
            + ("" if not pf else
               f" -- THE HOLE FOLD WAS A FALSE COLUMN: with p{pf['conjugate']:03d}'s its pair sum is "
               f"{pf['pair_dev_mm']:+.2f} mm off the constant (tol {pf['tol_mm']:.2f}); this fold is PLACED, not measured"))


def fill_punches(g, gray, priors):
    """Add every visible clip punch to g["fold"]["holes"]; return (kept, found, none)."""
    w, h = g["sheet_px"]
    f = g["fold"]
    dist_mm, shift_mm = priors[0], priors[1]
    # HOW FAR TO LOOK DEPENDS ON HOW WELL THE FOLD IS KNOWN, and only a fold
    # FROM THE HOLES is known well.  A placed line -- p5, a colour boundary,
    # an ink stop -- is a couple of millimetres out by construction, and the
    # punches sit wherever the clip put them.  MEASURED on 8702 p092, fold
    # re-placed p5: its six punch remnants sit 3.0-4.5 mm inside the placed
    # line, so a +-3 mm window saw NOTHING on all six rows while the census
    # found every one of them in the delivered PDF.  The same slack the
    # no-fold case has always used is the right slack for a placed one.
    from_holes = bool(f["poly"]) and f.get("source") in ("holes", "taken")   # a TAKEN fold is a hole line too (conjugate)
    slack = 0.0 if from_holes else PUNCH_PLACED_SLACK_MM
    if f["poly"]:
        fold_x = lambda y: float(np.polyval(f["poly"], y))
    else:
        x = (w - 1 - dist_mm * MM) if g["parity"] == "even" else dist_mm * MM
        fold_x = lambda y: x                            # the median, not this page's line
    win_x = PUNCH_WIN_X_MM + slack
    fold_margin = PUNCH_FOLD_MARGIN_MM + slack
    own = [c for c in f["holes"]]
    if own:
        _, _, sh = template_score([c[1] for c in own])
        shift = sh if sh is not None else shift_mm
        win_y = PUNCH_WIN_Y_MM
    else:
        shift = shift_mm
        win_y = PUNCH_WIN_Y_MM + HOLE_TEMPLATE_Y0_TOL_MM
    kept = found = none = 0
    picked = []                                  # (row, px, py, d) accepted so far
    cands = {}                                   # row index -> [(px, py, d)]
    for j, t in enumerate(HOLE_TEMPLATE_MM):
        ty = (shift + t) * MM
        if any(abs(c[1] - ty) <= HOLE_FILL_NEAR_MM * MM for c in own):
            kept += 1
            cands[j] = None
            continue
        tx = fold_x(ty)
        # THE WINDOW STOPS AT THE FOLD, ON THE PAGE'S SIDE OF IT.  Beyond the
        # fold is the neighbour half and the scanner bed, and a punch at the
        # gutter edge merges with that darkness: the local surround is as dark
        # as the blob, there is no dip, and NOTHING is detected -- 8702 p092
        # reported "nothing" in all six windows while the census found six
        # punch remnants on that page.  Looking only at the page side puts the
        # blob back on paper, where it is a dip again.
        x0, x1 = int(max(tx - win_x * MM, 0)), int(min(tx + win_x * MM, w))
        # ...AND ONLY WHERE THE FOLD LINE IS THE PAGE'S OWN.  A placed line is
        # as likely to sit INSIDE the page as outside it -- 8702 p092's p5
        # placement is 4.7 mm from where its colour boundary had the fold --
        # so clamping to it would exclude the punches it is meant to find.
        if from_holes:
            if g["parity"] == "even":
                x1 = int(min(x1, tx + fold_margin * MM))
            else:
                x0 = int(max(x0, tx - fold_margin * MM))
        y0, y1 = int(max(ty - win_y * MM, 0)), int(min(ty + win_y * MM, h))
        cands[j] = []
        if x1 - x0 < 10 or y1 - y0 < 10:
            continue
        win = gray[y0:y1, x0:x1].astype(np.float32)
        local = ND.uniform_filter(win, int(HOLE_BG_MM * MM) | 1)
        dark = (win < local - PUNCH_DIP) & (win < PUNCH_ABS_MAX)
        lab, _ = ND.label(dark)
        for i, sl in enumerate(ND.find_objects(lab), 1):
            if sl is None:
                continue
            # A BLOB THAT RUNS OUT OF THE WINDOW IS INK -- EXCEPT AT THE FOLD
            # EDGE, WHERE EVERY PUNCH DOES.  The window now ends at the fold,
            # so a remnant at the gutter touches that edge by construction:
            # 8702 p084 row 0 is a 48x94 px blob rejected as ink for exactly
            # this reason.  The other three edges still mean ink.
            touch_fold = (sl[1].stop == win.shape[1] if g["parity"] == "even"
                          else sl[1].start == 0)
            if sl[0].start == 0 or sl[0].stop == win.shape[0] \
                    or (sl[1].start == 0 and not touch_fold) \
                    or (sl[1].stop == win.shape[1] and not touch_fold):
                continue                                 # runs out of the window: ink
            hh, ww = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
            d = max(hh, ww) / MM
            if d < PUNCH_MIN_MM or d > PUNCH_MAX_MM:
                continue
            r = int(PUNCH_RING_MM * MM)
            ry0, ry1 = max(sl[0].start - r, 0), min(sl[0].stop + r, win.shape[0])
            rx0, rx1 = max(sl[1].start - r, 0), min(sl[1].stop + r, win.shape[1])
            ring = dark[ry0:ry1, rx0:rx1].copy()
            ring[sl[0].start - ry0:sl[0].stop - ry0, sl[1].start - rx0:sl[1].stop - rx0] = False
            if ring.mean() > PUNCH_RING_DARK_MAX:
                continue                                 # sits in ink, not on paper
            cy, cx = ND.center_of_mass(lab[sl] == i)
            # ...and how LIGHT that ring is, which is a different question from
            # how dark it is.  A punch is a hole in PAPER: its surround is
            # paper-white.  A dip in a dark ad or a coloured full-bleed page is
            # a dip in ink.  Carried per candidate and used only where the
            # tolerances below are stretched (see PUNCH_RING_PAPER_LUM).
            ring_lum = float(np.median(win[ry0:ry1, rx0:rx1])) if ring.size else 0.0
            cands[j].append((float(x0 + sl[1].start + cx), float(y0 + sl[0].start + cy),
                             float(d), ring_lum))
    # the row: this page's own shift where it has detected holes; otherwise
    # the shift two or more candidates agree on
    if not own:
        offs = [(c[1] / MM - HOLE_TEMPLATE_MM[j]) for j, cs in cands.items() if cs for c in cs]
        best = None
        for o in offs:
            n = len({j for j, cs in cands.items() if cs
                     for c in cs if abs(c[1] / MM - HOLE_TEMPLATE_MM[j] - o) <= PUNCH_ROW_TOL_MM})
            if n >= 2 and (best is None or n > best[0]):
                best = (n, o)
        shift = best[1] if best else None
    for j, cs in cands.items():
        if cs is None:
            continue
        ok = []
        if shift is not None:
            ty = (shift + HOLE_TEMPLATE_MM[j]) * MM
            for px, py, d, ring_lum in cs:
                if abs(py - ty) > PUNCH_ROW_TOL_MM * MM:
                    continue
                # A STRETCHED TOLERANCE NEEDS A PAPER SURROUND.  The widened
                # row and fold tolerances are measured and right -- and on a
                # dark or coloured full-bleed page they also admit things that
                # are not punches at all, because a dip below the local
                # surround is only evidence of a HOLE where the surround is
                # paper.  MEASURED on 8702: the widening bought 5 real punches
                # (091, 102, 103, 161 twice -- every one a dark remnant on
                # white paper) and 4 false ones, all on contone colour pages:
                # the cover's torn crease in the spine strip, a spot inside the
                # REX ad's solid black band with nothing visible at it, a 1 mm
                # pinhole in a purple full-bleed ad, and a torn notch at the
                # blue card's edge.  Each would have painted a white disc on
                # printed colour.  So a candidate inside the ORIGINAL
                # tolerances is accepted as before, whatever it sits on, and
                # one that needs the stretch must sit on paper.
                # (the paper-surround guard that belonged here is gone with
                # the widened tolerances; see PUNCH_ROW_TOL_MM for why)
                # THE FOLD TEST ONLY APPLIES WHERE THE FOLD CAME FROM THE
                # HOLES.  A page whose fold was PLACED -- the p5 fallback, a
                # colour boundary, an ink stop -- carries a line that is a
                # couple of millimetres from the punches by construction, and
                # this test then rejects the punches that would have corrected
                # it.  Circular, and silent: the page reports `none` for every
                # row and the holes survive into the master.
                #
                # MEASURED on 8702 p046 and p056, both `FOLD re-placed (none
                # -> p5)`: all SIX punches are found, pass the ring test and
                # sit 0.07-0.38 mm from their template row -- and every one is
                # 1.46-2.24 mm from the placed fold line, against a tolerance
                # of 1.0.  Nothing was filled, and the census found them in
                # the delivered PDF (51 unfilled punches over the issue).
                #
                # What replaces it on such a page is the candidates' own
                # agreement in x: real punches are one column, ink specks are
                # not.  The row match (six template rows, +-0.75 mm) is the
                # strong evidence here and it has already been made.
                if f["poly"] and f.get("source") == "holes" \
                        and abs(px - fold_x(py)) > PUNCH_FOLD_TOL_MM * MM:
                    continue
                ok.append((abs(py - ty), px, py, d))
        if ok:
            _, px, py, d = min(ok)
            picked.append((j, px, py, d))
        else:
            none += 1
    # ON A PLACED FOLD, THE COLUMN TEST: every picked punch within
    # PUNCH_FOLD_TOL_MM of their own median x.  One speck that happens to sit
    # on a template row cannot pass it, and the real punches -- which are a
    # single line of holes through the sheet -- always do.
    if picked and not (f["poly"] and f.get("source") == "holes"):
        med = float(np.median([p[1] for p in picked]))
        keep = [p for p in picked if abs(p[1] - med) <= PUNCH_FOLD_TOL_MM * MM]
        none += len(picked) - len(keep)
        picked = keep
    for _j, px, py, d in picked:
        f["holes"].append([px, py, max(d, PUNCH_FILL_MIN_MM)])
        found += 1
    return kept, found, none


# PIN THE WINDOW WHERE A WRONG EDGE COSTS CONTENT; LET THE SLACK FALL WHERE IT
# ONLY FABRICATES WHITE (owner, 2026-11-03).  At the gutter both directions of
# error cost content: short of the fold loses this page's own ink, past it
# brings in the neighbour's (8701 p178 carried 10.4 mm of p179 with readable
# type; p009/p010/p016 lost 1.3-2.7 mm of their inked gutter).  At the
# fore-edge a window placed from the fold can only OVERHANG -- it is a fixed
# 210 mm and no page is wider -- so its error there is white over blank paper.
# The wordmark does not remove the print-to-trim offset; it only chooses where
# the error lands, and it splits it across both edges including the costly one.
# MEASURED: the wordmark-to-fold distance is BIMODAL, split at the centre
# spread -- about 187.3 mm on pages of the front half, 183.5 mm on the back
# half, sd ~1 mm within each -- in 8701, 8611 and 8612 alike (8611/8612 from
# their cut-time sidecars under /Users/mist/DNB/861x/tmp/geometry, re-measured
# on 16 pages with this code to 0.00 mm).  One (S, B) per parity sits between
# the modes: on 8701, 92 of 115 pages with a certified fold were >= 0.5 mm off
# it under the wordmark; placed on the fold, 0 lost type at either edge, 39
# gained 0.5-4.2 mm of white beyond the scan frame at the fore-edge.
# So x comes from the fold wherever the fold is CERTIFIED; y stays on the
# wordmark (logo to bottom trim is unimodal, sd ~0.9 mm: head and foot are
# trimmed on the folded stack, common to both pages of a sheet).  A fold that
# is not certified keeps the wordmark's x, and the FOLD GATE says LOOK AT.
# 8609-8612 were cut on the wordmark and are NOT re-cut (owner: a pass over old
# issues is theirs to start).
FOLD_CERT_TEMPLATE = 4       # clip-template rows matched, at least
# The certification window is from the inner frame edge (hole folds measured
# 8.1-13.3) -- and, exactly as for HOLE_BAND_MM above, THAT EDGE IS WHERE THE
# OPERATOR CUT THE A3 SHEET, so the window is per-issue while the fold it
# certifies is a property of the magazine.  8702 was cut at H/2-360, 8703 at
# H/2-520, and 8703's folds lie 17-23 mm in: this 6-14 mm window would certify
# nothing there even once the band reaches the holes.  Hence overridable as the
# `clip` block's `fold_cert_mm`; absent, the measured pair holds.
FOLD_CERT_MM = ((6.0, 14.0) if ISS.clip is None or ISS.clip.fold_cert_mm is None
                else ISS.clip.fold_cert_mm)
FOLD_GATE_MM = 0.5           # master gutter edge vs the certified fold


def fold_mid_x(geom):
    w, h = geom["sheet_px"]
    return float(np.polyval(geom["fold"]["poly"], h / 2.0)) if geom["fold"]["poly"] else None


def pair_false_columns(geoms):
    """{page: {conjugate, pair_dev_mm, tol_mm}} for every UNCERTIFIED fitted hole fold whose conjugate also has a
    fitted hole fold and whose pair sum is off PAIR_SUM_MM by more than the tolerance -- a false column.
    fit_fold ranks by template matches, so an index page's text column can outrank its punches (8703 094/099,
    pair sum 14.84 against 42.291); certifying refuses such a fold, but cut used it anyway, masking a gutter
    strip along a text column.  TOLERANCE, declared before it was computed (LOG 8703 2026-12-06 22:14):
    max(1.0 mm, 6 sd) of the pair-sum deviation over the issue's pairs whose BOTH fitted hole folds are
    certified (8703: 87 pairs, sd 0.605 -> 3.63 mm).  Only where the issue DECLARES its band (PAIR_BAND):
    PAIR_SUM_MM is 8703's split, and 8611-8702 keep their behaviour (tests/r005_pair_false_check.py)."""
    if not PAIR_BAND:
        return {}
    by = {g["page"]: g for g in geoms}
    fitted = lambda g: g.get("fold_fitted", g["fold"])
    def dmm(g):
        f = fitted(g)
        if f.get("source") != "holes" or not f.get("poly"):
            return None
        x = float(np.polyval(f["poly"], g["sheet_px"][1] / 2.0)); w = g["sheet_px"][0]
        return (w - 1 - x) / MM if g["parity"] == "even" else x / MM
    cert = lambda g: fold_certified(dict(g, fold=fitted(g)))
    devs = [dmm(by[p]) + dmm(by[N_PAGES + 1 - p]) - PAIR_SUM_MM for p in range(1, N_PAGES // 2 + 1)
            if p in by and N_PAGES + 1 - p in by and dmm(by[p]) is not None and dmm(by[N_PAGES + 1 - p]) is not None
            and cert(by[p]) and cert(by[N_PAGES + 1 - p])]
    if len(devs) < 2:
        return {}
    tol = max(1.0, 6 * float(np.std(devs, ddof=1)))
    out = {}
    for g in geoms:
        q = N_PAGES + 1 - g["page"]
        if q not in by or cert(g):
            continue
        a, b = dmm(g), dmm(by[q])
        if a is None or b is None:
            continue
        dev = a + b - PAIR_SUM_MM
        if abs(dev) > tol:
            out[g["page"]] = {"conjugate": q, "pair_dev_mm": round(dev, 3), "tol_mm": round(tol, 3)}
    return out


def fold_certified(geom):
    """The fold is from the clip's holes, matches the template, and sits where folds sit."""
    f = geom["fold"]
    x = fold_mid_x(geom)
    if f["source"] not in ("holes", "taken") or x is None or (f.get("template") or 0) < FOLD_CERT_TEMPLATE:
        return False
    w, _ = geom["sheet_px"]
    d = (w - 1 - x) / MM if geom["parity"] == "even" else x / MM
    return in_cert_band(d)


def in_cert_band(d):
    """A fold distance inside the certification band -- AS A PAIR where the
    issue declares its band.  A sheet's two halves are one scan, so a true
    crease at d on one page sits at PAIR_SUM_MM - d on its conjugate.  A band
    that admits d but not PAIR_SUM_MM - d certifies one half of a sheet and
    rejects the other: 8703's declared 14-27 admitted a fold at 14 while the
    28.29 it forces was rejected, and rejected 27.5 while admitting its 14.79
    (instance 14).  So a fold is certified only if it AND its forced conjugate
    lie in the band -- no new number, the declared band read as a pair
    (14-27 -> 15.29-27.00).  PAIR_SUM_MM is 8703's measured split; an issue on
    the default band (no `fold_cert_mm` in its clip: 8611-8702) keeps its band
    as it was, since its split is not that one (tests/r005_foldcert_pair_check.py)."""
    lo, hi = FOLD_CERT_MM
    d = round(d, 6)          # to the micrometre: d comes back from a pixel x, and 27 must read 27 on both halves
    if not lo <= d <= hi:
        return False
    return not PAIR_BAND or lo <= round(PAIR_SUM_MM - d, 6) <= hi


# --- a fold TAKEN from the conjugate page ---------------------------------
# Files N and N_PAGES+1-N are crops of ONE raw scan of one sheet side, split
# by the operator with an overlap of exactly 4000 raw px (1000 px at 600 dpi).
# MEASURED on 8703: thumbs 096/097 and 025/168 correlate r 0.998/0.997 at
# exactly that overlap, 249 and 251 px fall to r 0.80-0.84.  So the crease is
# ONE line seen twice, and where one page's fit is certified and the other's
# is not (8703 p097: the index column outvoted the punches, d 2.33 mm), the
# certified line can be carried across instead of trusting the failed fit.
#
# THE TRANSFORM: each file is levelled on its own -- PIL rotate(angle) about
# its own centre, then reduced -- so a point is un-levelled in the source
# file, shifted by the split in raw (600-scale) coordinates, and levelled in
# the destination.  Rotation preserves lines, so the line is mapped as two
# points.  DESKEW_SIGN was SETTLED ON PIXELS, not reasoned: 8703 096 -> 097
# (angles +0.30/+0.36), 10 textured 61x61 patches in the overlap, NCC median
# 0.993 and residual 0.10/0.20 px (dx/dy) with +1; 0.497 and 3.9/6.0 px with
# -1.  SUPPORTED at a deskew difference >= 0.1 deg: T2b under the FINAL offset
# criterion is 24 PASS / 9 FAIL, and a wrong sign would displace a patch by
# about 2 * dtheta * its distance from the centre -- TENS of px at 0.1-0.3 deg,
# not one -- so 24 pairs landing within 1 px support +1.  The 9 failures are 2
# cross-copy pairs and 7 ambiguous halftone patches, unresolved.
# THIS IS THE POINT-MAPPING SIGN ONLY -- the sign of the tilt correction,
# tilt_B = tilt_A +- (skew_B - skew_A), is a DIFFERENT claim, untested, and
# HARVEST says so.
# Figures and their sources: issues/<ISSUE>/reviewed/r005-supplied-fold.txt,
# which is COMMITTED.  Do not cite the issue LOG.md here -- it is git-ignored,
# so a committed pointer to it points at nothing.
#
# SCOPE (control, 2026-12-03): per page, this issue's mechanism only -- not
# "fit the crease once per sheet side", which is the next clip-bound issue's
# design.  A fold is TAKEN only where this page's own fold is NOT certified
# and its conjugate's FITTED hole fold IS; a taken fold is never a source; it
# is applied AFTER the issue-wide fits (window, half offsets, punch priors),
# so it feeds none of them and no overlap estimate; it is stamped TAKEN with
# the source page and file; and a taken fold whose distance falls outside
# FOLD_CERT_MM is REFUSED LOUDLY and the page keeps its own (uncertified) fold.
OVERLAP_MM = 4000 / 2400 * 25.4   # the operator's split: 4000 raw px at 2400 dpi == 1000 at 600 == 42.33 mm
OVERLAP_PX_600 = int(round(OVERLAP_MM * MM))   # 1000, FROM MM so it holds for a 600 dpi page too (8704: PAD 2000@2400, 500@600, both 42.33 mm)
PAIR_SUM_MM = (OVERLAP_PX_600 - 1) / MM   # d(even) + d(odd) for one crease, by the d convention: 999 px
PAIR_BAND = ISS.clip is not None and ISS.clip.fold_cert_mm is not None   # only a DECLARED band is read as a pair
DESKEW_SIGN = +1               # settled on pixels, see above
DESKEW_SIGN_BASIS = ("pixels 096->097, deskew diff 0.06 deg: NCC 0.993 / residual 0.10-0.20 px with +1, "
                     "0.497 / 3.9-6.0 px with -1")


def _level_rot(x, y, w, h, deg):
    t = math.radians(deg) * DESKEW_SIGN
    cx, cy = w / 2.0, h / 2.0
    return (cx + (x - cx) * math.cos(t) + (y - cy) * math.sin(t),
            cy - (x - cx) * math.sin(t) + (y - cy) * math.cos(t))


def conjugate_point(x, y, gsrc, gdst):
    """A point of gsrc's levelled 600 dpi sheet, in gdst's levelled sheet."""
    ws, hs = gsrc["sheet_px"]
    wd, hd = gdst["sheet_px"]
    xr, yr = _level_rot(x, y, ws, hs, -gsrc["skew"]["angle"])
    xr = xr - (ws - OVERLAP_PX_600) if gsrc["parity"] == "even" else xr + (wd - OVERLAP_PX_600)
    return _level_rot(xr, yr, wd, hd, gdst["skew"]["angle"])


def take_fold(g, gsrc):
    """gsrc's fitted fold, carried into g's levelled sheet: a fold dict (source 'taken')."""
    fs = gsrc["fold"]
    _, hs = gsrc["sheet_px"]
    pts = [conjugate_point(float(np.polyval(fs["poly"], y)), y, gsrc, g) for y in (0.2 * hs, 0.8 * hs)]
    (x1, y1), (x2, y2) = pts
    a = (x2 - x1) / (y2 - y1)
    poly = [a, x1 - a * y1]
    holes = []
    for hx, hy, size in fs["holes"]:
        X, Y = conjugate_point(hx, hy, gsrc, g)
        holes.append([X, Y, size])
    return {"source": "taken", "poly": poly, "n": fs["n"], "residual_mm": fs.get("residual_mm"),
            "template": fs.get("template"), "template_rms_mm": fs.get("template_rms_mm"),
            "tilt_deg": math.degrees(math.atan(a)), "holes": holes,
            "taken_from": {"page": gsrc["page"], "file": f"{gsrc['page']:03d}.png",
                           "fitted_d_mm": None, "deskew_sign": DESKEW_SIGN, "deskew_sign_basis": DESKEW_SIGN_BASIS,
                           "overlap_px_600": OVERLAP_PX_600}}


def fold_d_mm(geom, fold=None):
    f = fold or geom["fold"]
    if not f["poly"]:
        return None
    w, h = geom["sheet_px"]
    x = float(np.polyval(f["poly"], h / 2.0))
    return (w - 1 - x) / MM if geom["parity"] == "even" else x / MM


def supply_folds(geoms, n_pages):
    """Give every uncertified page whose conjugate has a CERTIFIED HOLE fold that
    fold, carried across.  Idempotent: a previous cut's taken fold is put back
    first, so every cut decides afresh from the fitted folds.  Returns
    (taken, refused): lists of (page, source page, d_mm)."""
    for g in geoms:
        if "fold_fitted" in g:
            g["fold"] = g.pop("fold_fitted")
    by_page = {g["page"]: g for g in geoms}
    # decided on the FITTED folds only, before anything is changed: a taken
    # fold is never a source
    fitted_cert = {g["page"] for g in geoms
                   if g["fold"]["source"] == "holes" and fold_certified(g)}
    taken, refused = [], []
    for g in geoms:
        p = g["page"]
        q = n_pages + 1 - p
        if p in fitted_cert or q not in fitted_cert:
            continue
        gq = by_page[q]
        f = take_fold(g, gq)
        f["taken_from"]["fitted_d_mm"] = round(fold_d_mm(gq), 3)
        d = fold_d_mm(g, f)
        if not in_cert_band(d):
            refused.append((p, q, d))
            g.setdefault("notes", []).append(
                f"FOLD TAKEN FROM p{q:03d} REFUSED -- LOUD: the conjugate's certified fold lands at "
                f"{d:.2f} mm here, outside {FOLD_CERT_MM[0]:g}-{FOLD_CERT_MM[1]:g}; this page keeps its own "
                f"fold ({g['fold']['source']}, not certified)")
            continue
        g["fold_fitted"] = g["fold"]
        g["fold"] = f
        taken.append((p, q, d))
        g.setdefault("notes", []).append(
            f"FOLD TAKEN, NOT FITTED: from the conjugate p{q:03d} (file {q:03d}.png), whose hole fold is "
            f"certified at {f['taken_from']['fitted_d_mm']:.2f} mm; here {d:.2f} mm, tilt {f['tilt_deg']:+.2f} deg "
            f"(deskew {gq['skew']['angle']:+.2f} -> {g['skew']['angle']:+.2f}, sign {DESKEW_SIGN:+d}); own fit was "
            f"{g['fold_fitted']['source']} at {fold_d_mm(g, g['fold_fitted']) or float('nan'):.2f} mm")
    return taken, refused


def fold_gate(geom, x0, logo_x0):
    """(verdict, note): the master's gutter edge against the certified fold."""
    x = fold_mid_x(geom)
    if not fold_certified(geom):
        return "LOOK AT", (f"FOLD GATE: LOOK AT -- the fold is not certified "
                           f"({geom['fold']['source']}), so nothing checks the gutter edge")
    gutter = x0 + MASTER_W_PX if geom["parity"] == "even" else x0
    off = (gutter - x) / MM
    extra = "" if logo_x0 is None else f"; the wordmark would have put it {(logo_x0 - x0) / MM:+.2f} mm"
    if abs(off) <= FOLD_GATE_MM:
        return "PASS", f"FOLD GATE: pass, gutter edge {off:+.2f} mm from the fold{extra}"
    return "LOOK AT", (f"FOLD GATE: LOOK AT -- gutter edge {off:+.2f} mm from the "
                       f"certified fold (> {FOLD_GATE_MM}){extra}")


# THE GATE ABOVE MEASURES ITS OWN ARITHMETIC ON A CERTIFIED PAGE: x0 was set
# from the fold, so "gutter vs fold" is zero by construction (control,
# 2026-11-03).  It only says whether anything vouches for the gutter.  What
# reads the ARTEFACT is the gutter white margin of the cut master -- master
# edge to this page's first ink, the GUTTER_MARGIN_PCT percentile over rows --
# against the median of its own half's certified pages.  A window past the
# fold shows as too much white (8701 p110/p112 on the plain fit: 12.2 / 11.6 mm
# against the back half's 8.7); a window short of it eats the margin.  Ink to
# the gutter (art, a bleed) reads under GUTTER_ART_MM and is reported apart:
# it cannot be told from a cut margin by the master alone.
GUTTER_STRIP_MM = 30.0       # look this far in from the gutter edge
GUTTER_INK_LUM = 140         # ink: darker than this (grey of the master)
GUTTER_MARGIN_PCT = 5        # percentile over rows of the first-ink distance
GUTTER_ART_MM = 3.0          # a margin under this is ink to the gutter
GUTTER_MAD_K = 4.0           # LOOK AT beyond this many MADs of the certified pages


def gutter_margin_mm(master, parity):
    """Master edge to first ink at the gutter, mm (percentile over rows), or None."""
    g = master[::2, ::2].mean(2)                              # 300 dpi grey
    n = int(GUTTER_STRIP_MM * MM / 2)
    y0, y1 = int(g.shape[0] * .06), int(g.shape[0] * .94)
    strip = g[y0:y1, -n:][:, ::-1] if parity == "even" else g[y0:y1, :n]
    # a speck at the edge is not a margin: 8701 p014's 1 px mark at the gutter
    # read 0.17 mm against a 10.4 mm margin until opened away
    ink = ND.binary_opening(strip < GUTTER_INK_LUM, np.ones((3, 3), bool))
    has = ink.any(1)
    if has.sum() < 50:
        return None
    return float(np.percentile(np.argmax(ink, 1)[has], GUTTER_MARGIN_PCT)) / (MM / 2)


def gutter_verdicts(margins, certified, n_pages):
    """{page: verdict}, and the per-half baseline: median and MAD over the
    certified pages whose margin is not ink to the gutter."""
    base = {}
    for half in ("front", "back"):
        v = [m for s, m in margins.items() if s in certified and m is not None
             and m >= GUTTER_ART_MM and ((int(s) <= n_pages // 2) == (half == "front"))]
        if v:
            med = float(np.median(v))
            base[half] = (med, float(np.median(np.abs(np.asarray(v) - med))) * 1.4826)
    out = {}
    for s, m in margins.items():
        half = "front" if int(s) <= n_pages // 2 else "back"
        if m is None:
            out[s] = "no ink in the gutter strip"
        elif m < GUTTER_ART_MM:
            out[s] = "ink to the gutter"
        elif half in base and abs(m - base[half][0]) > GUTTER_MAD_K * base[half][1]:
            out[s] = f"LOOK AT: {m - base[half][0]:+.2f} mm off the {half} half's mode"
        else:
            out[s] = "ok"
    return out, base


def half_of(geom, n_pages):
    return "front" if geom["page"] <= n_pages // 2 else "back"


def half_offsets(geoms, fit):
    """Median (wordmark-placed x0 - fold-placed x0) in px per (half, parity),
    over the logo pages with a certified fold."""
    acc = {}
    for g in geoms:
        if not g["anchor"] or not fold_certified(g):
            continue
        fx = fold_mid_x(g)
        lx = g["anchor"]["x"] - fit[g["parity"]][0]
        f0 = fx - MASTER_W_PX if g["parity"] == "even" else fx
        acc.setdefault((half_of(g, N_PAGES), g["parity"]), []).append(lx - f0)
    return {k: float(np.median(v)) for k, v in acc.items()}


FACING_GUTTER_INK = 0.30     # ink fraction in the 10 columns at the gutter trim
FACING_OUTER_INK = 0.05      # ... and at most this at the outer trim (else full-bleed)
FACING_CHROMA = 80           # median max-min channel of that ink: colour, not bed/shadow
FACING_CLIFF_COLS = 100      # the band must end within this many columns ...
FACING_CLIFF_INK = 0.05      # ... onto white: ink fraction of the 40 columns past it


def edge_ink(master, parity):
    """(gutter, outer) ink fraction of the 10 columns at each trim, ink = min channel < 200."""
    left, right = master[:, :10], master[:, -10:]
    gut, out = (right, left) if parity == "even" else (left, right)
    return float((gut.min(2) < 200).mean()), float((out.min(2) < 200).mean())


def facing_page(master, parity):
    """The four-part facing-page test.  Returns its numbers when ALL FOUR hold, else None."""
    gi, oi = edge_ink(master, parity)
    if gi < FACING_GUTTER_INK or oi > FACING_OUTER_INK:
        return None
    gut = master[:, -10:] if parity == "even" else master[:, :10]
    gut = gut.astype(np.int16)
    m = gut.min(2) < 200
    ch = float(np.median((gut.max(2) - gut.min(2))[m]))
    if ch < FACING_CHROMA:
        return None
    cols = (master.min(2) < 200).mean(0)
    cols = cols[::-1] if parity == "even" else cols
    band = 0
    while band < FACING_CLIFF_COLS and cols[band] > 0.30:
        band += 1
    if band >= FACING_CLIFF_COLS or cols[band:band + 40].mean() > FACING_CLIFF_INK:
        return None
    return {"gi": gi, "oi": oi, "ch": ch, "band": band}


def gutter_pull():
    """issues/<ID>/reviewed/r005-gutter-pull.txt: `NNN  px  # reason` -- an owner-reviewed
    pull-in of the gutter edge, in master pixels, for a facing page in the window."""
    f = Path(__file__).resolve().parents[4] / "issues" / ISSUE / "reviewed" / "r005-gutter-pull.txt"
    out = {}
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            line = line.split("#", 1)[0].split()
            if len(line) >= 2:
                out[int(line[0])] = int(line[1])
    return out


OUTER_PULL_NAME = "r005-outer-pull.txt"
PULL_BED_MEAN_MAX = 60      # the bed test: smooth dark -- mean below this...
PULL_BED_SD_MAX = 6         # ...and sd along the edge below this...
PULL_BED_ALONG_MM = 2.0     # ...over this run along the edge (the band census/bed_pull_measure.json used)


def outer_pull_record():
    """issues/<ID>/reviewed/r005-outer-pull.txt: the DECLARED repair of scanner backing kept inside a
    full-bleed master (control, 2026-12-07; 8703 053055005).  Whitespace-separated, '#' comments:
        NNN  outer   envelope_px              -- the outer edge, at most this deep
        NNN  corner  x0 y0 x1 y1 (mm)         -- a box from the master's top-left
    {page: [(kind, values)]}.  The envelope is a MAXIMUM, never a paint: apply_outer_pull paints only
    the pixels inside it that pass the bed test.  WHY A DECLARATION: on a full-bleed page the edge trace
    falls back to the scan frame, so `unknown` holds nothing past the paper and cut_page paints nothing
    there -- deliberately, since a black full-bleed ad at the trim looks the same (the BED note below)."""
    f = Path(__file__).resolve().parents[4] / "issues" / ISSUE / "reviewed" / OUTER_PULL_NAME
    out = {}
    if not f.exists():
        return out
    for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
        w = line.split("#", 1)[0].split()
        if not w:
            continue
        if w[1] == "outer" and len(w) == 3:
            out.setdefault(int(w[0]), []).append(("outer", (int(w[2]),)))
        elif w[1] == "corner" and len(w) == 6:
            out.setdefault(int(w[0]), []).append(("corner", tuple(float(v) for v in w[2:6])))
        else:
            raise PageFailed(f"{OUTER_PULL_NAME}:{n}: need 'NNN outer PX' or 'NNN corner X0 Y0 X1 Y1', got {line!r}")
    return out


def apply_outer_pull(master, page, parity, record=None, bed_test=True):
    """Paint the declared scanner backing white.  Inside each declared region only the pixels that are
    SMOOTH DARK (mean < PULL_BED_MEAN_MAX and sd < PULL_BED_SD_MAX over PULL_BED_ALONG_MM along the edge)
    AND CONNECTED TO THE MASTER'S BORDER are painted, so print inside the envelope is never painted and
    bed outside it is never reached.  bed_test=False paints the whole region: the PLANT for the check,
    never used by cut().  Returns (master, notes, stats); stats per entry: painted px and the print the
    test REFUSED (region pixels left unpainted that are not paper white, < 240)."""
    rec = outer_pull_record() if record is None else record
    if page not in rec:
        return master, [], []
    H, W = master.shape[:2]
    lum = master.mean(2, dtype=np.float32)
    along = max(3, int(round(PULL_BED_ALONG_MM * MM)))
    notes, stats = [], []
    for kind, vals in rec[page]:
        region = np.zeros((H, W), bool)
        if kind == "outer":
            d = vals[0]
            if parity == "odd":
                region[:, W - d:] = True
            else:
                region[:, :d] = True
            axis, what = 0, f"outer edge, envelope {d} px ({d / MM:.2f} mm)"   # outer edge runs down: along = rows
        else:
            x0, y0, x1, y1 = (int(round(v * MM)) for v in vals)
            region[max(0, y0):min(H, y1), max(0, x0):min(W, x1)] = True
            axis, what = 1, f"corner box {vals[0]:g} {vals[1]:g} {vals[2]:g} {vals[3]:g} mm"   # along the top: columns
        if bed_test:
            mu = ND.uniform_filter1d(lum, along, axis=axis)
            sd = np.sqrt(np.maximum(ND.uniform_filter1d(lum * lum, along, axis=axis) - mu * mu, 0))
            bed = region & (mu < PULL_BED_MEAN_MAX) & (sd < PULL_BED_SD_MAX)
            lab, _ = ND.label(bed)
            border = np.zeros((H, W), bool)
            border[0, :] = border[-1, :] = border[:, 0] = border[:, -1] = True
            keep = np.unique(lab[border & bed])
            paint = np.isin(lab, keep[keep > 0])
        else:
            paint = region
        refused = region & ~paint & (lum < 240)
        master[paint] = 255
        st = {"kind": kind, "values": list(vals), "painted_px": int(paint.sum()),
              "refused_px": int(refused.sum()), "refused_mm2": round(float(refused.sum()) / MM ** 2, 2),
              "bed_test": bed_test}
        stats.append(st)
        notes.append(f"PULLED BY DECLARATION ({OUTER_PULL_NAME}): {what}; the bed test painted "
                     f"{st['painted_px']} px of scanner backing and refused {st['refused_mm2']} mm2 of "
                     f"non-white pixels inside it -- declared, not traced"
                     + ("; a 1-2 px line of backing remains against the paper's cut edge, where the skew "
                        "defeats the along-edge test" if kind == "outer" else ""))
    return master, notes, stats


PUNCH_FILL_NAME = "r005-punch-fill.txt"


def punch_fill_record():
    """issues/<ID>/reviewed/r005-punch-fill.txt: torn punches fill_punches did not fill, declared
    (control, 2026-12-07; 8703 72986dd7).  Data lines, whitespace-separated, '#' comments, lines that
    do not start with a page number are the previous row's note continued:
        NNN  hole  row_mm  X,Y (master px)  d_mm  r_mm  cause  note...
    {page: [(x, y, r_mm, row_mm, hole)]}.  A PLAIN WHITE DISC of radius r_mm is painted at (x, y) --
    no shaped paint: the shaped tests were measured and withdrawn (dark-and-connected ate printed
    ink, the withdrawn punch_remnants; dark-and-smooth refused every hole), see the file's head."""
    f = Path(__file__).resolve().parents[4] / "issues" / ISSUE / "reviewed" / PUNCH_FILL_NAME
    out = {}
    if not f.exists():
        return out
    for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
        w = line.split("#", 1)[0].split()
        if not w or not w[0].isdigit():
            continue
        try:
            x, y = (int(v) for v in w[3].split(","))
            r = None if w[5] == "shape" else float(w[5])     # "shape": the declared tear's own pixels (PUNCH_TEAR_NAME)
            out.setdefault(int(w[0]), []).append((x, y, r, float(w[2]), int(w[1])))
        except (IndexError, ValueError):
            raise PageFailed(f"{PUNCH_FILL_NAME}:{n}: need 'NNN hole row X,Y d r|shape tear cause', got {line!r}")
    return out


PUNCH_TEAR_NAME = "r005-punch-tear.txt"
PUNCH_SHAPE_GROW_MM = 0.2


def punch_tear_record():
    """issues/<ID>/reviewed/r005-punch-tear.txt (control, 2026-12-08): each declared punch's TEAR EXTENT, the pixels a
    look named as the tear -- bed seen through the torn paper, measured in the RAW scan on the master grid, never a
    darkness predicate (on 153 the touching dark is the page's printed panel).  Data lines, '#' comments:
        NNN  hole  y  x0-x1 [x0-x1 ...]      -- master px, one row of the tear, inclusive runs
    {(page, hole): (N, 2) int array of (x, y)}.  It sizes the disc (r = max(d/2, 1.0) + 0.4 mm, d = 2 x the extent's
    farthest pixel from the centre), it IS the paint of a hole declared `shape`, and the coverage gate asserts every one
    of its pixels is inside the paint and white in the master."""
    f = Path(__file__).resolve().parents[4] / "issues" / ISSUE / "reviewed" / PUNCH_TEAR_NAME
    out = {}
    if not f.exists():
        return out
    for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
        w = line.split("#", 1)[0].split()
        if not w:
            continue
        try:
            if len(w) < 4 or not (w[0].isdigit() and w[1].isdigit() and w[2].isdigit()):
                raise ValueError
            page, hole, y = int(w[0]), int(w[1]), int(w[2])
            for run in w[3:]:
                a, b = (int(v) for v in run.split("-"))
                if b < a:
                    raise ValueError
                out.setdefault((page, hole), []).extend((x, y) for x in range(a, b + 1))
        except ValueError:
            raise PageFailed(f"{PUNCH_TEAR_NAME}:{n}: need 'NNN hole y x0-x1 ...', got {line!r}")
    return {k: np.array(v, int) for k, v in out.items()}


def apply_punch_fill(master, page, record=None, radius=None):
    """Paint each declared hole's disc white.  `radius` (hole -> r_mm) overrides the declared r: the
    PLANT for the check, never used by cut().  Returns (master, notes, stats)."""
    rec = punch_fill_record() if record is None else record
    if page not in rec:
        return master, [], []
    H, W = master.shape[:2]
    notes, stats = [], []
    for x, y, r_mm, row, hole in rec[page]:
        if r_mm is None and not (radius and hole in radius):
            # DECLARED SHAPE (049 only, control 2026-12-08): the tear's own looked-at pixels, grown 0.2 mm. Not
            # punch_remnants: that grew by DARKNESS, a predicate, and ate plate ink; this paints a declared pixel list.
            tear = punch_tear_record().get((page, hole))
            if tear is None:
                raise PageFailed(f"{PUNCH_FILL_NAME}: hole {hole} on {page:03d} is declared 'shape' but {PUNCH_TEAR_NAME} has no tear for it")
            g = int(round(PUNCH_SHAPE_GROW_MM * MM)); pad = g + 2
            x0, x1 = max(int(tear[:, 0].min()) - pad, 0), min(int(tear[:, 0].max()) + pad + 1, W)
            y0, y1 = max(int(tear[:, 1].min()) - pad, 0), min(int(tear[:, 1].max()) + pad + 1, H)
            m = np.zeros((y1 - y0, x1 - x0), bool); m[tear[:, 1] - y0, tear[:, 0] - x0] = True
            yy, xx = np.mgrid[-g:g + 1, -g:g + 1]
            shape = ND.binary_dilation(m, structure=(yy ** 2 + xx ** 2 <= g * g))
            changed = int((master[y0:y1, x0:x1][shape] != 255).any(1).sum())
            master[y0:y1, x0:x1][shape] = 255
            far = float(np.hypot(*(np.nonzero(shape)[::-1] + np.array([[x0], [y0]]) - np.array([[x], [y]]))).max()) / MM
            stats.append({"hole": hole, "row_mm": row, "centre": [x, y], "r_mm": None, "shape_px": int(shape.sum()),
                          "reach_mm": round(far, 2), "changed_px": changed})
            notes.append(f"FILLED BY DECLARATION ({PUNCH_FILL_NAME}): punch on the {row:.2f} mm row at ({x}, {y}) px, "
                         f"the declared tear's own pixels ({PUNCH_TEAR_NAME}) grown {PUNCH_SHAPE_GROW_MM} mm, {changed} px "
                         f"changed -- declared, not detected")
            continue
        r = (radius.get(hole, r_mm) if radius else r_mm) * MM
        y0, y1 = max(int(y - r) - 1, 0), min(int(y + r) + 2, H)
        x0, x1 = max(int(x - r) - 1, 0), min(int(x + r) + 2, W)
        yy, xx = np.mgrid[y0:y1, x0:x1]
        disc = (yy - y) ** 2 + (xx - x) ** 2 <= r * r
        changed = int((master[y0:y1, x0:x1][disc] != 255).any(1).sum())
        master[y0:y1, x0:x1][disc] = 255
        st = {"hole": hole, "row_mm": row, "centre": [x, y], "r_mm": round(r / MM, 2),
              "disc_px": int(disc.sum()), "changed_px": changed}
        stats.append(st)
        notes.append(f"FILLED BY DECLARATION ({PUNCH_FILL_NAME}): punch on the {row:.2f} mm row at "
                     f"({x}, {y}) px, white disc r {r / MM:.2f} mm, {changed} px changed -- declared, not detected")
    return master, notes, stats


PAPER_EDGE_NAME = "r005-paper-edge.txt"
PAPER_EDGE_NOTE = ("PAPER EDGE BY DECLARATION ({name}): {side} edge, {kind} {lo:.1f}-{hi:.1f} mm, the master's band beyond "
                   "the paper's own edge (up to {dmax:.2f} mm) painted white, counted unknown -- {n} px changed -- declared, "
                   "not traced")   # no ';' inside a note: r005 joins notes with '; ' and every stamp reader splits on it


def paper_edge_record():
    """issues/<ID>/reviewed/r005-paper-edge.txt (control, 2026-12-08; 8703 3e55b61d): where the paper's own edge lies
    inside the master, declared per page and side; everything beyond it is the scanner's backing -- not the sheet --
    and so UNKNOWN (the owner's ruling).  Whitespace-separated, '#' comments, data lines start with a page number:
        NNN  side  line    a_mm  b_mm_per_mm  from_mm  to_mm   -- the paper's edge lies a + b * pos mm INSIDE the
                                                                 master's edge, pos = mm along the edge, from..to only
        NNN  side  depths  pos_mm:depth_mm,...                  -- per-height depths, linear between them, their span only
    side: top | foot | outer.  {page: [(side, kind, lo_mm, hi_mm, fn(pos_mm array) -> depth_mm array)]}.
    THREE CLAIMS ABOUT WHY A PIXEL IS WHITE ARE KEPT APART, in the code and in the stamps: this file (the paper's edge,
    a judgement, declared); the outer pull (r005-outer-pull.txt, a bed TEST inside a declared envelope); the no-source
    invariant (no scan under the pixel; no judgement, no list)."""
    f = Path(__file__).resolve().parents[4] / "issues" / ISSUE / "reviewed" / PAPER_EDGE_NAME
    out = {}
    if not f.exists():
        return out
    for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
        w = line.split("#", 1)[0].split()
        if not w or not w[0].isdigit():
            continue
        try:
            page, side, kind = int(w[0]), w[1], w[2]
            if side not in ("top", "foot", "outer"):
                raise ValueError(side)
            if kind == "line" and len(w) == 7:
                a, b, lo, hi = (float(v) for v in w[3:7])
                fn = (lambda a, b: lambda p: a + b * p)(a, b)
            elif kind == "depths" and len(w) == 4:
                pts = sorted(tuple(float(v) for v in q.split(":")) for q in w[3].split(","))
                ps, ds = np.array([p for p, _ in pts]), np.array([d for _, d in pts])
                lo, hi = float(ps[0]), float(ps[-1])
                fn = (lambda ps, ds: lambda p: np.interp(p, ps, ds))(ps, ds)
            else:
                raise ValueError(kind)
        except (IndexError, ValueError):
            raise PageFailed(f"{PAPER_EDGE_NAME}:{n}: need 'NNN side line A B FROM TO' or 'NNN side depths P:D,...', "
                             f"got {line!r}")
        out.setdefault(page, []).append((side, kind, lo, hi, fn))
    return out


def paper_edge_mask(page, parity, record=None):
    """The master pixels BEYOND the declared paper edge: (mask, notes-to-be [(side, kind, lo, hi, dmax, mask_side)]).
    Per position along the edge (1 master px), the declared depth d mm -> the outermost round(d * MM) pixels of that
    row/column, the same rounding census/rawedge.py used to count the new paint.  outer = the right edge of an odd page,
    the left edge of an even one."""
    rec = paper_edge_record() if record is None else record
    mask = np.zeros((MASTER_H_PX, MASTER_W_PX), bool)
    parts = []
    for side, kind, lo, hi, fn in rec.get(page, []):
        L = MASTER_W_PX if side in ("top", "foot") else MASTER_H_PX
        t = np.arange(L); pmm = t / MM
        inside = (pmm >= lo) & (pmm <= hi)
        d = np.where(inside, np.rint(np.clip(fn(pmm), 0, None) * MM), 0).astype(int)
        m = np.zeros_like(mask)
        if side == "top":
            m = np.arange(MASTER_H_PX)[:, None] < d[None, :]
        elif side == "foot":
            m = (MASTER_H_PX - 1 - np.arange(MASTER_H_PX))[:, None] < d[None, :]
        elif parity == "odd":
            m = (MASTER_W_PX - 1 - np.arange(MASTER_W_PX))[None, :] < d[:, None]
        else:
            m = np.arange(MASTER_W_PX)[None, :] < d[:, None]
        mask |= m
        parts.append((side, kind, lo, hi, float(d.max()) / MM, m))
    return mask, parts


def apply_paper_edge(master, page, parity, record=None):
    """Paint the master beyond the DECLARED paper edge white.  Returns (master, notes, mask)."""
    mask, parts = paper_edge_mask(page, parity, record)
    notes = []
    for side, kind, lo, hi, dmax, m in parts:
        n = int((m & (master != 255).any(2)).sum())
        notes.append(PAPER_EDGE_NOTE.format(name=PAPER_EDGE_NAME, side=side, kind=kind, lo=lo, hi=hi, dmax=dmax, n=n))
    master[mask] = 255
    return master, notes, mask


NO_SOURCE_NOTE = ("NO SOURCE: {n} px of the window ({mm2:.2f} mm2) have no pixel of the scan under them -- the "
                  "levelling rotation's fill (BICUBIC, fillcolor black, graded to {fill}) -- painted white, counted unknown "
                  "(the invariant, not a declaration)")


def no_source_mask(geom, x0, y0, scan_size, reduce=4):
    """THE INVARIANT (8703, control 2026-12-08): a master pixel is SOURCED only if every one of the 16 scan pixels the
    4x reduce averages into it lies inside the scan.  Measure levels the 2400 dpi scan with Image.rotate(BICUBIC,
    fillcolor black); the corners it uncovers hold no scan, and the grade renders that fill as a saturated YELLOW, RGB
    (255, 242, 45), on 8703 and on 8701 (its mean is ~223, which was first misreported as "a light grey 223").  cut_page paints only `unknown`, built from the traced edges, and on a FULL-BLEED page the edges fall back
    to the scan frame -- so the fill was kept as content (8703: 102/103/181 top), neither white nor counted.
    Exact, no threshold: the inverse of r005's own rotation (_level_rot, -angle) maps each sub-pixel to the scan; the
    scan's image is convex under an affine map, so the 4 corner sub-pixels of a block decide all 16.  THE COST, stated
    so nobody "optimises" it: a pixel that is part fill is unknown, so one boundary row of real paper (600 dpi:
    0.042 mm) is lost -- the right side to err on when the alternative is a pixel that is part fill colour.
    Returns a bool array (MASTER_H_PX, MASTER_W_PX), True = no full source."""
    w, h = geom["sheet_px"]; SW, SH = scan_size
    t = math.radians(-geom["skew"]["angle"]) * DESKEW_SIGN; c, s_ = math.cos(t), math.sin(t); cx, cy = w / 2.0, h / 2.0
    u = np.arange(MASTER_W_PX, dtype=np.float64)[None, :] + x0
    v = np.arange(MASTER_H_PX, dtype=np.float64)[:, None] + y0
    bad = np.zeros((MASTER_H_PX, MASTER_W_PX), bool)
    last = (reduce - 1.0) / reduce          # the block's far sub-pixel: 0.75 at 4:1, 0 at 1:1 (a block of one)
    for dx in (0.0, last):
        for dy in (0.0, last):
            X = reduce * (cx + (u + dx - cx) * c + (v + dy - cy) * s_)
            Y = reduce * (cy - (u + dx - cx) * s_ + (v + dy - cy) * c)
            bad |= (X < 0) | (Y < 0) | (X > SW - 1) | (Y > SH - 1)
    return bad


def cut_page(geom, fit, sheet600, halves=None, n_pages=N_PAGES):
    """The master: sheet600 with the unknown painted white, cut to the window."""
    notes = list(geom["notes"])
    w, h = geom["sheet_px"]
    source, ax, ay = anchor_of(geom)
    logo_x0 = None
    if source == "logo":
        S_, B_ = fit[geom["parity"]]
        x0, y0 = int(round(ax - S_)), int(round(ay - B_))
        if fold_certified(geom):
            logo_x0 = x0
            fx = fold_mid_x(geom)
            x0 = int(round(fx - MASTER_W_PX if geom["parity"] == "even" else fx))
        elif halves:
            # NO CERTIFIED FOLD: the wordmark, less its own half's offset.  The
            # one (S, B) per parity sits between the two modes, so a back-half
            # page placed on it alone is ~4 mm off (8701 p110/p112: gutter
            # margin 12.2/11.6 mm against the half's 8.7).
            k = (half_of(geom, n_pages), geom["parity"])
            if k in halves:
                x0 = int(round(x0 - halves[k]))
                notes.append(f"WINDOW x: no certified fold -- the wordmark, corrected by "
                             f"the {k[0]}-half {k[1]} median wordmark-to-fold offset "
                             f"{halves[k] / MM:+.2f} mm")
    else:
        x0, y0 = int(round(ax)), int(round(ay))
    verdict, gnote = fold_gate(geom, x0, logo_x0)
    notes.append(gnote)
    geom["_gate"] = (verdict, None if logo_x0 is None else (logo_x0 - x0) / MM)
    # WHERE THE MASTER SITS IN ITS SHEET, FOR THE STAMP.  r150's worklist and
    # r000 both say to read `sheet-box` from the stamp and add it to a master
    # coordinate to reach sheets600 -- the sheet variant has written it since
    # 8610, and this variant computed x0/y0 and threw them away, so on a
    # SPREAD issue the field the rules name was simply absent (8702).
    geom["_box"] = (x0, y0, x0 + MASTER_W_PX, y0 + MASTER_H_PX)
    u = unknown_mask(geom)
    painted = sheet600[:h, :w].copy()
    painted[u] = 255
    master = np.full((MASTER_H_PX, MASTER_W_PX, 3), 255, np.uint8)
    unk = np.ones((MASTER_H_PX, MASTER_W_PX), bool)
    sy0, sy1 = max(y0, 0), min(y0 + MASTER_H_PX, h)
    sx0, sx1 = max(x0, 0), min(x0 + MASTER_W_PX, w)
    if sy1 > sy0 and sx1 > sx0:
        master[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = painted[sy0:sy1, sx0:sx1]
        unk[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = u[sy0:sy1, sx0:sx1]
    frac = float(unk.mean())
    # WHAT THE PIXELS SAY, not what the trace thought.  `unknown` is built from
    # the traced edges alone, so it can only report the trace's own view: on
    # 8701 p003/p004 it certified 2 % for masters that were 44 % bed.  So the
    # window is also read for BED that survived as "known": a run of columns
    # from either side edge, or of rows from the foot, that is backing in more
    # than BED_RUN_FRAC of its pixels (over all rows, not only the known ones,
    # so it errs toward not firing).  Ink to the trim can do this too
    # (a black full-bleed ad), which is why it is a LOOK AT and not a fill.
    raw = np.zeros((MASTER_H_PX, MASTER_W_PX, 3), np.uint8)
    if sy1 > sy0 and sx1 > sx0:
        raw[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = sheet600[sy0:sy1, sx0:sx1]
    bed = backing_mask(raw) & ~unk
    def edge_run(fr):
        n = int(np.argmin(fr > BED_RUN_FRAC)) if not (fr > BED_RUN_FRAC).all() else len(fr)
        return n / MM
    col = bed.mean(0)
    bed_mm = {"left": edge_run(col), "right": edge_run(col[::-1]),
              "foot": edge_run(bed.mean(1)[::-1])}
    # THE FACING PAGE PAST THE FOLD (8702 p078/p079).  The sheet curves away at
    # the crease and the neighbour's paper is in frame: a band of its ink at the
    # GUTTER trim, punch holes in it, then this page's own white margin.  The
    # BED note above saw it and could only offer "bed, or ink to the trim", so
    # nobody could act.  Four parts, all needed (measured over 8702's 184):
    # ink at the gutter trim, none at the outer trim, HIGH CHROMA (a grey or
    # black band is the bed or a crease shadow -- 080), and a CLIFF onto white
    # within ~100 columns (a spread ad printed across the fold continues
    # inward -- 106/107 pass the first three and would have been trimmed).
    facing = facing_page(master, geom["parity"])
    pull = gutter_pull().get(geom["page"], 0)
    if facing and not pull:
        notes.append("FACING PAGE in the window: gutter ink {gi:.2f}, outer ink {oi:.2f}, "
                     "chroma {ch:.0f}, band {band} px then white -- the facing page's "
                     "paper past the fold; pull the gutter edge in by the band "
                     "(issues/<ID>/reviewed/r005-gutter-pull.txt). LOOK AT".format(**facing))
    if pull:
        # Applied AFTER the window is placed, so it cannot move the parity's
        # fit.  A straight band from the gutter trim, as deep as the facing
        # page reaches anywhere along the side (+ safety), painted as unknown.
        if geom["parity"] == "even":
            master[:, MASTER_W_PX - pull:] = 255
        else:
            master[:, :pull] = 255
        notes.append(f"GUTTER pulled in {pull} px: the facing page past the fold "
                     "(reviewed/r005-gutter-pull.txt)")
    if max(bed_mm.values()) > BED_RUN_LOOK_MM:
        gutter_side = "right" if geom["parity"] == "even" else "left"
        if facing and bed_mm.get(gutter_side, 0) > BED_RUN_LOOK_MM:
            says = "the facing page (see FACING PAGE)"
        elif facing is None and edge_ink(master, geom["parity"])[1] > 0.5:
            says = "ink to the trim (the outer trim carries ink too)"
        else:
            says = "unresolved -- bed if grey and ending in a cliff, ink to the trim if it continues inward"
        notes.append("BED in the window: " + ", ".join(
            f"{k} {v:.1f} mm" for k, v in bed_mm.items() if v > BED_RUN_LOOK_MM)
            + " of backing-coloured pixels the trace calls page -- bed, ink to the "
              f"trim, or the facing page; the numbers say: {says}. LOOK AT")
    # THE DECLARED OUTER PULL (reviewed/r005-outer-pull.txt), LAST: after the BED note, whose width reads
    # `raw` and whose verdict reads the master's outer ink -- so it still reports what the trace left -- and
    # the stamp says the edge was painted by declaration.  (Placed before the BED note, the verdict read the
    # painted master and changed from "ink to the trim" to "unresolved"; caught in the stamp diff, 2026-12-07.)
    master, pull_notes, _ = apply_outer_pull(master, geom["page"], geom["parity"])
    notes.extend(pull_notes)
    # THE DECLARED PUNCH FILL (reviewed/r005-punch-fill.txt), last with the pull and for the same reason.
    master, fill_notes, _ = apply_punch_fill(master, geom["page"])
    notes.extend(fill_notes)
    # THE DECLARED PAPER EDGE (reviewed/r005-paper-edge.txt): the master beyond the paper's own edge is the scanner's
    # backing, not the sheet -- unknown, by the owner's ruling (2026-12-08).  After the pull and the punch fill, for the
    # same reason as they (nothing before it may read the painted result), and BEFORE the no-source invariant, which is
    # last of all.  Counted in the unknown % below.
    master, edge_notes, pe = apply_paper_edge(master, geom["page"], geom["parity"])
    notes.extend(edge_notes)
    # THE NO-SOURCE INVARIANT, LAST OF ALL: nothing after it may write a pixel, and nothing before it may read the
    # painted result (the BED note's verdict reads the master's outer ink -- the outer pull's lesson, 2026-12-07).
    # It is an invariant, not a declaration: it holds on every page of every issue and lists no page.  (8703.)
    scan_png = SCAN_DIR / f"{geom['page']:03d}.png"
    ns = no_source_mask(geom, x0, y0, Image.open(scan_png).size, scan_reduce(scan_png))
    newly = ns & (master != 255).any(2)
    if newly.any():
        fill = int(np.median(master[newly].mean(1)))
        notes.append(NO_SOURCE_NOTE.format(n=int(newly.sum()), mm2=float(newly.sum()) / MM ** 2, fill=fill))
    master[ns] = 255
    frac = float((unk | ns | pe).mean())
    if source != "logo":
        notes.append("ANCHOR from the page edges (fold + bottom trim): the "
                     "wordmark was not found")
    check_master_mm(geom["page"], master.shape)
    return master, frac, notes


OWNER_ERASE_KEY = "owner-erase"


def owner_erase_guard(pages, out_master=None):
    """A MASTER THE OWNER HAS ERASED BY HAND IS NOT THIS STEP'S TO RE-CUT (control 2026-12-09, 8703 095/099).

    His erasure is a rectangle and a source (reviewed/r005-owner-erase.txt, rules/r005_owner_erase.py), not a
    mechanism: cut cannot re-derive it, so a re-cut brings the dirt back with every check green -- and
    r006_issue_pdf.md's routine repair for a master that disagrees with its stamp was "re-run r005 cut".  The stamp is
    the record, so the stamp is the guard (as r005_a4_window.cut's OVERRIDE guard): a page whose LIVE master carries
    an `owner-erase` line, in its .stamp.txt OR its PNG text chunk, is refused before anything is written.  The repair
    for such a page is RE-APPLYING the declaration, not re-cutting.  RECUT_ERASED=1 is the deliberate escape hatch --
    its own switch, never RECUT_OVERRIDE: one switch that waved both would be a gate disarming another gate.
    Returns the paths it read (the plant asserts it read the planted stamp, not the live one)."""
    d = Path(out_master or OUT_MASTER)
    pat = re.compile(rf"^{re.escape(OWNER_ERASE_KEY)}\s", re.M)
    hit, read = [], []
    for p in pages:
        st, png = d / f"{p:03d}.stamp.txt", d / f"{p:03d}.png"
        if st.exists():
            read.append(st)
            if pat.search(st.read_text(encoding="utf-8")):
                hit.append((p, st)); continue
        if png.exists():
            read.append(png)
            with Image.open(png) as im:
                if pat.search(im.info.get("r005", "")):
                    hit.append((p, png))
    if hit:
        names = ", ".join(f"{p:03d} ({f.name})" for p, f in hit)
        if os.environ.get("RECUT_ERASED") != "1":
            raise SystemExit(
                f"{VARIANT} cut: REFUSED -- {names} carr{'ies' if len(hit) == 1 else 'y'} an `{OWNER_ERASE_KEY}` line: "
                f"the owner erased dirt in that master by hand, and a re-cut silently brings it back.  The repair is "
                f"RE-APPLYING issues/{ISSUE}/reviewed/r005-owner-erase.txt to a fresh cut, not re-cutting.  "
                f"RECUT_ERASED=1 to proceed anyway, and record why in the issue's reviewed/.")
        print(f"{VARIANT} cut: RECUT_ERASED=1 -- re-cutting {names}: the owner's erasure is GONE from "
              f"{'it' if len(hit) == 1 else 'them'} until r005-owner-erase.txt is re-applied", flush=True)
    return read


def cut(pages=None):
    """Cut masters from the MEASURE records.  `pages`: cut only these; the
    issue-wide fits are still taken over every measure record, so a page cut
    alone is cut exactly as a full run would cut it, and no other master is
    touched (8703's second cycle: 094, 099, 103)."""
    geoms = [json.loads(p.read_text()) for p in sorted(OUT_GEOM.glob("[0-9][0-9][0-9].json"))]
    if not geoms:
        raise SystemExit(f"{VARIANT} cut: no geometry in {OUT_GEOM} -- run measure first")
    # Before ANY page is written: a run that refused at its 95th page would already have re-cut 94.
    owner_erase_guard([g["page"] for g in geoms if pages is None or g["page"] in pages])
    # A PARTIAL CUT SAYS SO.  Every issue-wide fit below -- the window, the
    # half offsets, the punch priors, the gutter baseline -- is a median over
    # the geometry on disk, so a sample's numbers are a sample's.  They are
    # legitimate for looking, never for publishing.
    if len(geoms) != N_PAGES:
        print(f"{VARIANT} cut: PARTIAL -- {len(geoms)} of {ISSUE}'s {N_PAGES} "
              f"pages have geometry.  The window fit, half offsets, punch "
              f"priors and gutter baseline are medians over THESE pages only; "
              f"the half split is still the issue's {N_PAGES}.  Re-cut the "
              f"whole issue before publishing any of these masters.", flush=True)
    foot_med, foot_replaced, foot_out = fit_foot(geoms)
    print(f"foot: issue median {foot_med:.2f} mm; frame-row feet replaced: "
          f"{['%03d' % p for p in foot_replaced] or 'none'}; LOOK AT (> "
          f"{FOOT_OUTLIER_MM} mm from the median): "
          f"{[('%03d' % p, d) for p, d in foot_out] or 'none'}", flush=True)
    fit = fit_window(geoms)
    halves = half_offsets(geoms, fit)
    print("wordmark-to-fold, median per half and parity (mm): " + ", ".join(
        f"{k[0]} {k[1]} {v / MM:+.2f}" for k, v in sorted(halves.items())), flush=True)
    priors = punch_priors(geoms)
    print(f"punches: issue fold distance {priors[0]:.2f} mm, template shift "
          f"{priors[1]:.2f} mm", flush=True)
    priors_par = punch_priors_by_parity(geoms, priors)
    print("punches by parity (placement priors): " + "; ".join(
        f"{k} fold distance {v[0]:.2f} mm, p5 {v[2]:.2f} mm, template shift {v[1]:.2f} mm" for k, v in priors_par.items()), flush=True)
    OUT_MASTER.mkdir(parents=True, exist_ok=True)
    report = {"fit": {k: list(v) for k, v in fit.items() if k != "stats"},
              "half_offsets_mm": {f"{a} {b}": v / MM for (a, b), v in halves.items()},
              "stats": fit["stats"], "pages": {},
              "foot": {"median_mm": foot_med, "replaced": foot_replaced,
                       "outliers": foot_out}}
    # FOLDS TAKEN FROM THE CONJUGATE -- after every issue-wide fit above, so
    # none of them sees a taken fold.  See supply_folds().
    taken, refused = supply_folds(geoms, N_PAGES)
    print(f"folds TAKEN from the conjugate (not fitted): "
          f"{[('%03d' % p, '%03d' % q, round(d, 2)) for p, q, d in taken] or 'none'}", flush=True)
    if refused:
        print(f"FOLD TAKE REFUSED -- LOUD, LOOK AT: {[('%03d' % p, '%03d' % q, round(d, 2)) for p, q, d in refused]}"
              f" -- the conjugate's certified fold lands outside {FOLD_CERT_MM}; those pages keep their own fold",
              flush=True)
    report["taken_folds"] = [{"page": p, "from": q, "d_mm": d} for p, q, d in taken]
    # A FALSE COLUMN THAT NOTHING REPLACED: an uncertified hole fold still in use after supply_folds (no
    # certified conjugate to take from) is marked, and fold_fallback places it like a page with no hole fold.
    false_cols = {p: v for p, v in pair_false_columns(geoms).items()
                  if next(g for g in geoms if g["page"] == p)["fold"]["source"] == "holes"}
    for g in geoms:
        if g["page"] in false_cols:
            g["fold"]["pair_false"] = false_cols[g["page"]]
    report["pair_false"] = {f"{p:03d}": v for p, v in false_cols.items()}
    print(f"FALSE COLUMNS (hole fold, pair sum out of tolerance, nothing to take): "
          f"{[('%03d' % p, v['pair_dev_mm']) for p, v in false_cols.items()] or 'none'} -- PLACED, LOOK AT", flush=True)
    report["taken_refused"] = [{"page": p, "from": q, "d_mm": d} for p, q, d in refused]
    look, margins = [], {}
    by_page = {g["page"]: g for g in geoms}
    OUT_CUT.mkdir(parents=True, exist_ok=True)
    for g in geoms:
        if pages is not None and g["page"] not in pages:
            continue
        stem = f"{g['page']:03d}"
        sheet = np.array(Image.open(OUT_SHEET600 / f"{stem}.png").convert("RGB"))
        pair_d = None
        q = by_page.get(N_PAGES + 1 - g["page"])
        if q is not None and not g.get("anchor") and not fold_certified(g) and g["fold"].get("source") != "taken":
            dq = logo_window_gutter_d(q, fit, halves, N_PAGES)
            if dq is not None:
                pair_d = PAIR_SUM_MM - dq
        fnote = fold_fallback(g, sheet, priors_par[g["parity"]], pair_d)
        if fnote:
            g.setdefault("notes", []).append(fnote)
        kept, found, none = fill_punches(g, sheet.mean(2), priors_par[g["parity"]])
        if found:
            g.setdefault("notes", []).append(
                f"PUNCHES: {kept} detected, {found} more found at the clip "
                f"template's rows and filled, {none} not visible")
        master, frac, notes = cut_page(g, fit, sheet, halves, N_PAGES)
        # A FIT ON FEWER THAN ALL THE PUNCHES SAYS SO, so a later reader knows what the line stands on: 8703's
        # 103 is fitted on 5 of 6, its bottom punch (1.524 mm across) rejected by HOLE_MAX_MM (LOG 8703 2026-12-06).
        fo = g["fold"]
        if fo.get("source") in ("holes", "taken") and 0 < (fo.get("template") or 0) < len(HOLE_TEMPLATE_MM):
            notes.append(f"FOLD on {fo['template']} of {len(HOLE_TEMPLATE_MM)} clip punches: the others were not "
                         f"seen by find_holes, so the line stands on {fo['template']}")
        source, ax, ay = anchor_of(g)
        stamp = stamp_text(VARIANT, grade_dpi=g.get("scan_dpi"), **{
            "page": f"{stem} of {ISSUE}", "phase": "cut",
            "master-px": f"{MASTER_W_PX} {MASTER_H_PX}",
            "skew": f"{g['skew']['angle']:+.2f} -> {g['skew']['residual']:+.2f} deg",
            "fold": (f"TAKEN from p{g['fold']['taken_from']['page']:03d} (file {g['fold']['taken_from']['file']}, "
                     f"the conjugate's certified hole fold, deskew sign {g['fold']['taken_from']['deskew_sign']:+d} "
                     f"[{g['fold']['taken_from']['deskew_sign_basis']}]) -- NOT fitted"
                     if g["fold"]["source"] == "taken" else
                     f"{g['fold']['source']} n={g['fold']['n']}")
                    + (f" template {g['fold']['template']}" if g["fold"]["source"] in ("holes", "taken") else "")
                    + (f" tilt {g['fold']['tilt_deg']:+.2f} deg" if g["fold"]["poly"] else ""),
            "holes": f"{len(g['fold']['holes'])} filled of {len(g['holes'])} candidates",
            # WHICH CLIP this page was fitted against, for the same reason the
            # grade-sha is here: a master carries no other record of it, and
            # applying the previous issue's clip fails silently at 4 of 6.
            # READ FROM THE GEOMETRY (recorded at measure), never from this
            # run's constants -- see clip_record().
            "clip": clip_line(g.get("clip")),
            "anchor": (f"logo ({ax:.0f}, {ay:.0f}) score {g['anchor']['score']:.2f}"
                       if source == "logo" else
                       f"edges: window top-left ({ax:.0f}, {ay:.0f}) from fold + bottom trim"),
            "window": f"S {fit[g['parity']][0]} B {fit[g['parity']][1]} ({g['parity']})"
                      + ("" if source != "logo" or not fold_certified(g)
                         else " -- x from the certified fold, y from S B")
                      + ("" if source == "logo" else " -- not used: edges anchor"),
            "unknown": f"{frac:.2%} of the window is fabricated white",
            # sheets600 = master + (x0, y0); same field and same order as the
            # sheet variant writes, so one reader serves both bindings.
            "sheet-box": " ".join(str(v) for v in g.pop("_box")),
            "notes": "; ".join(notes) or "(none)",
        })
        save_master(master, OUT_MASTER / f"{stem}.png", stamp)
        margins[stem] = gutter_margin_mm(master, g["parity"])
        (OUT_MASTER / f"{stem}.stamp.txt").write_text(stamp, encoding="utf-8")
        verdict, logo_off = g.pop("_gate")
        # THE CUT RECORD: everything this cut decided for the page, beside --
        # never in -- the measure record it read.
        (OUT_CUT / f"{stem}.json").write_text(json.dumps(dict(g, phase="cut"), indent=1))
        report["pages"][stem] = {"anchor": source, "fold": g["fold"]["source"],
                                 "unknown": frac, "fold_gate": verdict,
                                 "logo_minus_fold_x0_mm": logo_off}
        if verdict != "PASS":
            look.append(stem)
        print(f"p{stem}: anchor {source} | fold {g['fold']['source']} | "
              f"unknown {frac:.2%}" + "".join(f"\n      NOTE p{stem}: {n}" for n in notes),
              flush=True)
    certified = {s for s, v in report["pages"].items() if v["fold_gate"] == "PASS"}
    gv, base = gutter_verdicts(margins, certified, N_PAGES)
    for s, v in report["pages"].items():
        v["gutter_margin_mm"], v["gutter"] = margins.get(s), gv.get(s)
    report["gutter"] = {"baseline_mm": {k: {"median": a, "sd_mad": b} for k, (a, b) in base.items()},
                        "k_mad": GUTTER_MAD_K,
                        "look_at": [s for s, v in gv.items() if v.startswith("LOOK AT")],
                        "ink_to_gutter": [s for s, v in gv.items() if v == "ink to the gutter"]}
    offs = [v["logo_minus_fold_x0_mm"] for v in report["pages"].values()
            if v["logo_minus_fold_x0_mm"] is not None]
    report["fold_gate"] = {"look_at": look, "logo_minus_fold_x0_mm": {
        "n": len(offs), "median": float(np.median(offs)) if offs else None,
        "sd": float(np.std(offs)) if offs else None,
        "off_ge_0.5mm": sum(abs(o) >= FOLD_GATE_MM for o in offs)}}
    # A PARTIAL CUT'S REPORT IS NOT THE ISSUE'S: written beside it, so fit.json
    # stays the record of the last full cut.
    (OUT_GEOM / ("fit.json" if pages is None else
                 f"fit.partial-{'-'.join('%03d' % p for p in sorted(pages))}.json")
     ).write_text(json.dumps(report, indent=1))
    print("fit:", json.dumps(report["fit"]), json.dumps(report["stats"]), flush=True)
    print(f"FOLD GATE: {len(look)} page(s) LOOK AT: {' '.join(look) or 'none'}; "
          f"the wordmark would have been >= {FOLD_GATE_MM} mm off the fold on "
          f"{report['fold_gate']['logo_minus_fold_x0_mm']['off_ge_0.5mm']} of {len(offs)} "
          f"fold-placed pages", flush=True)
    gl = report["gutter"]
    print("GUTTER MARGIN (the master's pixels): baseline " + ", ".join(
        f"{k} {v['median']:.2f} mm (sd {v['sd_mad']:.2f})" for k, v in gl["baseline_mm"].items())
        + f"; {len(gl['look_at'])} page(s) beyond {GUTTER_MAD_K} sd LOOK AT: "
        + (" ".join(f"{s} ({report['pages'][s]['gutter_margin_mm']:.2f})" for s in gl["look_at"]) or "none")
        + f"; ink to the gutter: {' '.join(gl['ink_to_gutter']) or 'none'}", flush=True)


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("measure", "cut"):
        raise SystemExit(f"usage: {VARIANT}.py measure [pages..] | cut [pages..]")
    if not HAVE_PROFILE:
        print(f"r005: {ISSUE} has no colors profile -- grading with the built-in "
              f"anchor set and identity levels", flush=True)
    print(stamp_text(VARIANT, **{"run": sys.argv[1]}), flush=True)
    if sys.argv[1] == "measure":
        pages = [int(a) for a in sys.argv[2:]] or list(ISS.page_range)
        failed = []
        for page in pages:
            try:
                measure(page)
            except PageFailed as exc:
                print(f"p{page:03d} FAILED -- {exc}", file=sys.stderr, flush=True)
                failed.append(page)
        if failed:
            raise SystemExit(f"r005: {len(failed)} page(s) had no input: "
                             f"{', '.join('%03d' % p for p in failed)}")
    else:
        cut([int(a) for a in sys.argv[2:]] or None)
