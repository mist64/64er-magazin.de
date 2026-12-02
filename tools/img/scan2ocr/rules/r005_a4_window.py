#!/usr/bin/env python3
"""
Step 005b -- the A4 window, ANCHORED ON THE 64'er LOGO.

    <tmp>/sheets600/NNN.png   the wordmark is FOUND and the window FITTED here
    <tmp>/masters600/NNN.png  the window is APPLIED here, and its `sheet-box`
                              stamp is the translation between the two frames
      ->  <tmp>/a4600/NNN.png            every page exactly 4961 x 7016

See rules/r005_a4_window.md for the rule.  This program is a PORT of the process
that already solved it, `scan2mrc/03-crop` (`logo_detect.py`, `logo_clearance.py`,
`fit_window.py`, `crop_a4.py`).  scan2mrc is retired, so nothing here imports
from it; the template `template_64er_600.png` was COPIED beside this file.

WHY THE LOGO IS THE ANCHOR -- the principle, in the original's words:

    The "64'er" wordmark is print-registered to the page CONTENT.  The sheet
    edge is not: print-to-cut registration varies, so anchoring on the paper
    edge would align the paper and misalign the type.

Step 005 traces the paper edge, and that trace is the right answer to the
question it asks -- where is this sheet.  It is the wrong answer to the question
delivery asks -- where is the TYPE.  A window placed on the trim aligns the
paper and lets the type wander by however much the guillotine varied (1-3 mm on
SH8601).  This step places the window on the wordmark instead.

WHAT IS DIFFERENT FROM THE ORIGINAL, and why
--------------------------------------------
* The original detected on the RAW thumbs and then had to transform the anchor
  through the levelling rotation -- and its docstring lied about which frame it
  reported, which the rule records as a caution paid for once already.  THAT
  WHOLE CLASS OF BUG IS GONE HERE: detection runs on `<tmp>/sheets600`, the
  deskewed, graded, UNCROPPED 600 dpi sheet, which is the same frame the window
  lives in.  There is no transform to get wrong.
* The original cross-checked a weak match by probing for the page NUMBER just
  outboard of the wordmark.  MEASURED on SH8601: that probe does not apply --
  this Sonderheft puts the folio at the OUTER bottom corner and the wordmark at
  the INNER one (p056: folio "56" at x~250, wordmark at x~4390 of a 5107 px
  frame), so there is no number band beside the wordmark to find.  The match
  score is the only evidence, and the distribution is reported so the gate can
  be argued with rather than assumed.
* The original's "alpha" was a real alpha channel on an RGBA render.  sheets600
  is RGB, so the equivalent -- pixels inside the window that are NOT this page's
  own paper -- is measured here: scanner bed, the coloured prop, and anything
  off the scan frame.  See page_mask().
* The original fell back to the SPINE where there was no logo.  A glue-bound
  Sonderheft has no spine in frame, so the fallback order is the one the rule
  records for this chain (logo / paper-edge / traced-edge).  Fallbacks 2 and 3
  are the same arithmetic on step 005's traced box; what separates them is which
  of step 005's two edge finders traced it, which is a measurement it already
  records per page rather than a list of page numbers.  See place().

ONE NUMBER TO READ WITH CARE: `alpha`, the fit's objective, is measured with
page_mask(), which fails where a page's own ink runs to the trim and bridges to
the bed -- p001 reports 97 % alpha and is a perfectly cut cover.  On those pages
read `fabricated` in the stamp instead: it is measured against step 005's traced
box and does not depend on the mask.

THE WINDOW IS RIGID -- one (S, B) pair per PARITY, not per page:

    S = the anchor's distance from the window's LEFT edge
    B = the anchor's distance from the window's TOP  edge

fitted to minimise alpha inside the window over the pages that have their OWN
logo.  Pages with no detected logo are EXCLUDED FROM THE FIT -- placing them
first and then fitting to them would drag the optimum toward their own error --
and are placed afterwards from what those pages actually have.

THE TRAP, carried over verbatim from the original because it has been paid for:
S MUST BE SEARCHED ACROSS THE FULL PAGE WIDTH.  On the parity whose anchor sits
near the RIGHT edge S is ~4400, and on 8609 a range capped at 900 px pinned the
optimum to its own boundary and reported 71 % alpha -- a window mostly off the
page.  Both searches assert afterwards that the optimum is not on a boundary.

A4 DOES NOT FIT WITHOUT ALPHA, and that is expected.  The page is not 210x297 mm
of known pixels once bed, prop and the deskew wedge are removed, so the
objective is not "avoid alpha" but "minimise it".  Where the window overhangs
what is known, the output is FABRICATED PAPER WHITE and the amount is recorded
per page -- the window is NEVER clamped, because clamping silently shifts the
content and destroys the one property the anchor exists to provide.

RUN
---
    python r005_a4_window.py              measure every page, fit, cut every page
    python r005_a4_window.py 056 063 110  measure every page, fit, cut ONLY these

    FILL=mirror A4_OUT=<tmp>/a4600_mirror python r005_a4_window.py
        the same windows, with the fabricated band REFLECTED from the page
        instead of painted 255 -- see r005_masters_sheet.md, "The fill: MIRROR
        the page into the band".  FILL defaults to `paint`, which is what the
        delivery shipped, so the default output is unchanged byte for byte.

Positional pages restrict the CUT, never the measurement and never the fit: a
per-parity offset fitted on three pages is not the offset, and the original's
recorded footgun was exactly this -- running its detector on a subset REWROTE
its whole output file with only those pages.  The measurement cache here MERGES
and the fit always runs over the whole issue.
"""

import hashlib
import json
import os
import re
import sys
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import cv2
import numpy as np
from multiprocessing import Pool
from PIL import Image, PngImagePlugin
from scipy import ndimage as ND

import r000_issue
from r000_issue import ISSUE

Image.MAX_IMAGE_PIXELS = None

# ---------------------------------------------------------------------------
# CONSTANTS  (no CLI knobs, no env knobs -- see ../README.md)
# ---------------------------------------------------------------------------

DPI = 600
A4_W = int(round(210.0 / 25.4 * DPI))          # 4961
# An insert this much smaller than A4 in BOTH axes is delivered AT ITS OWN
# SIZE, not padded: SH8601's Zahlkarte is 144 x 205 mm, and an A4 page would
# be 53% fabricated and would tell the reader the card is A4.
INSERT_MARGIN_PX = int(round(5.0 / 25.4 * DPI))
A4_H = int(round(297.0 / 25.4 * DPI))          # 7016

# --- the template ----------------------------------------------------------
# 394 x 131 px at 600 dpi, cut from 8609 and COPIED here from the retired
# scan2mrc tree.  MEASURED on SH8601: it matches this Sonderheft UNCHANGED, at
# scale 1.0, on both parities -- 0.91-0.96 on the three pages it was checked
# against by hand (056, 063, 110), 0.917-0.981 over the 134 pages it is found on.
# The wordmark is the same glyph on every page and is NOT mirrored between
# parities, which is why one template serves both.
TEMPLATE = Path(__file__).resolve().parent / "template_64er_600.png"

# --- where the wordmark is looked for --------------------------------------
# MEASURED on SH8601: the matched template's top-left lands 325-456 px above the
# bottom of the 7188 px frame.  The band below is generous around that, and it
# is expressed as an offset from the BOTTOM because that is what the wordmark is
# registered to.
BAND_TOP_FROM_BOTTOM = 900
BAND_BOT_FROM_BOTTOM = 80
CORNER_FRAC = 0.48          # horizontal reach of each bottom corner, as a
                            # fraction of the frame width.  The two corners must
                            # not overlap by much or the parity vote is noise.
COARSE_REDUCE = 4           # coarse pass at 150 dpi, refine at 600
REFINE_PAD = 90             # +/- px @600 around the coarse hit
# The sheets are LEVELLED before they get here (step 005 asserts a residual
# under 0.10 deg), so the sweep is small.  It is not zero: levelling is measured
# on the type and the wordmark is 130 px tall, where a tenth of a degree is
# still a pixel.
MATCH_ANGLES = (-1.0, -0.5, 0.0, 0.5, 1.0)
INK_THRESH = 100            # grey < this = ink, for tightening the bbox
SCORE_MIN = 0.55            # below this -> found = False.  MEASURED over all
                            # 152 pages of SH8601 the score is BIMODAL and the
                            # gap is empty: 134 pages score 0.917-0.981 and 18
                            # score 0.077-0.347, with nothing whatever between.
                            # The gate sits in that void, so its exact value
                            # decides nothing -- which is the only condition
                            # under which a single-number gate is honest.

# --- the alpha the fit minimises -------------------------------------------
# sheets600 has no alpha channel, so "not this page" is measured.  Outside the
# sheet is the near-black scanner bed and, further out, a saturated prop (yellow
# on one side of the bed, red on the other -- BOTH, which is why saturation and
# not a yellow test).  Ink INSIDE the page is dark too, so a bare threshold
# would count black type as unknown and push the window away from the type; the
# component test is what separates them -- unknown is what is dark-or-saturated
# AND connected to the frame border.
BED_LUM = 70                # 0-255 mean channel
BED_SAT = 60                # max channel - min channel
MASK_REDUCE = 4             # the mask is built at 150 dpi; the objective's own
                            # granularity is DS below, four times coarser again
DS = 8                      # search granularity, px @600 dpi (8 px = 0.34 mm)

# --- the search ------------------------------------------------------------
# S spans the FULL page width.  Read the module docstring before narrowing it.
S_RANGE = (0, A4_W, DS)
# B is the anchor's distance from the window's TOP edge.  The wordmark sits in
# the bottom ~7 % of the page, so B is necessarily close to A4_H; the range is
# still wide enough that the optimum is interior, and it is asserted to be.
B_RANGE = (A4_H - 800, A4_H, DS)

# --- the fallbacks ---------------------------------------------------------
# Order, as the rule records it for this chain:
#   1  logo          the anchor proper
#   2  paper-edge    a body page whose wordmark was not detected
#   3  traced-edge   a page that carries no wordmark at all -- the cover leaf
#                    and the bound-in Zahlkarte, which are not body pages
# 2 and 3 place the window from the page's own measured box: centred, which is
# what this chain's delivery already did.  The one exception is a page box WIDER
# than A4.  On a COVER LEAF that surplus is the BUND -- the spine strip the
# scan catches beside the page -- and it comes off the BINDING SIDE, which is
# parity: a recto is bound on its left, a verso on its right.  On any other
# page an oversize box is a measurement failure with no side to it, and the
# surplus comes off both ends alike.  See r005_a4_window.md, THE SURPLUS IS
# THE BUND, for the four pages that settled this.
SRC_LOGO = "logo"
SRC_PAPER = "paper-edge"
SRC_TRACED = "traced-edge"

# --- HOW THE FABRICATED PART OF THE WINDOW IS FILLED -----------------------
# Two knobs, and they are knobs precisely so the DELIVERED behaviour stays
# reproducible byte for byte while the better one can be measured against it:
#
#   FILL=paint   (DEFAULT, and what shipped)  the fabricated part of the window
#                is a literal 255.
#   FILL=mirror  r005_masters_sheet.md, "The fill: MIRROR the page into the
#                band, do not paint a constant" -- the band is filled by
#                REFLECTING the page's own pixels across the page border into
#                it, capped at MIRROR_MAX_PX from the nearest known pixel;
#                beyond the cap the fill is the page's OWN measured paper.
#   A4_OUT=<dir> write somewhere other than <tmp>/a4600, so a comparison run
#                cannot touch the delivery.
#
# THE CAP IS THE WHOLE SECOND HALF OF THE RULE.  Mirroring assumes the page
# plausibly continues just past the crop, which is true for a matte band a
# millimetre or two wide and FALSE for a large void: reflecting across a void
# fabricates a mirrored copy of real content, which reads as real and is worse
# than the flat fill it replaced.  So the reflection is bounded and the rest is
# paper.  The constant below is the older process's, converted from its frame:
# 1200 px @2400 dpi = 12.7 mm = 300 px here.
# FILL_ENV distinguishes "the operator said paint" from "the operator said
# nothing", which `os.environ.get("FILL", "paint")` cannot.  See fill_for().
FILL_ENV = os.environ.get("FILL")
FILL = FILL_ENV or "paint"
if FILL not in ("paint", "mirror"):
    raise SystemExit(f"r005b: FILL={FILL!r} -- expected 'paint' or 'mirror'")
MIRROR_MAX_MM = 12.7
MIRROR_MAX_PX = int(round(MIRROR_MAX_MM / 25.4 * DPI))      # 300 @600 dpi
# The fallback colour is MEASURED, not assumed: the median of the KNOWN pixels
# in the lightest quartile, per page, so a cream stock or a colour cast fills
# with its own white rather than with 255.  Measured on a 4x-decimated grid --
# a page is ~35 Mpx and the quartile of a quarter-million samples is the same
# number to well inside the noise the fill is being judged against.
PAPER_LIGHTEST_Q = 75.0
PAPER_SUBSAMPLE = 4

# ---------------------------------------------------------------------------
# PATHS
# ---------------------------------------------------------------------------

ISS = r000_issue.load(ISSUE)
SHEETS = Path(ISS.tmp) / "sheets600"
# Read for its STAMP only, never for its pixels: step 005 records `sheet-box`
# (the traced page in the sheet frame) and `edge-finder` (which of the two edge
# finders traced it), and both are answers this step would otherwise have to
# guess at.  See sheet_box_of().
MASTERS = Path(ISS.masters600)
OUT_A4 = Path(os.environ.get("A4_OUT") or (Path(ISS.tmp) / "a4600"))
# The measurement cache: one record per page, MERGED never replaced.
CACHE = Path(ISS.tmp) / "a4win"
OUT_OVERLAY = CACHE / "preview"

# LANES, NOT A CONSTANT. r000's rule is HALF THE FREE RAM, always, measured at
# the moment the step runs -- this box regularly carries a 170-290 GiB model
# server for another user, and a 6 that was right with it resident leaves most
# of the machine idle without it. This is the same hardcoded 6 that r010 had,
# which left 26 of 32 cores idle for two hours. _measure_one holds one 2400 dpi
# page: measured peak ~4 GB.
def JOBS():
    import r000_issue
    return r000_issue.lanes(4)

# ---------------------------------------------------------------------------
# DETECTION
# ---------------------------------------------------------------------------


def _rot(t, ang):
    h, w = t.shape
    M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, 1.0)
    return cv2.warpAffine(t, M, (w, h), flags=cv2.INTER_LINEAR,
                          borderMode=cv2.BORDER_CONSTANT, borderValue=255)


def _match(region, tmpl, angles):
    """Best TM_CCOEFF_NORMED match of tmpl over `angles`; (score, x, y, angle)."""
    best = (-2.0, 0, 0, 0.0)
    if region.shape[0] < tmpl.shape[0] + 2 or region.shape[1] < tmpl.shape[1] + 2:
        return best
    for a in angles:
        t = _rot(tmpl, a) if a else tmpl
        res = cv2.matchTemplate(region, t, cv2.TM_CCOEFF_NORMED)
        _, mx, _, loc = cv2.minMaxLoc(res)
        if mx > best[0]:
            best = (float(mx), int(loc[0]), int(loc[1]), float(a))
    return best


def _tight_bbox(gray, x0, y0, x1, y1):
    """Shrink the matched footprint onto the ink actually in it."""
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(gray.shape[1], x1), min(gray.shape[0], y1)
    sub = gray[y0:y1, x0:x1]
    dark = sub < INK_THRESH
    ys = np.where(dark.sum(1) > 2)[0]
    xs = np.where(dark.sum(0) > 2)[0]
    if not len(ys) or not len(xs):
        return None
    return (x0 + int(xs.min()), y0 + int(ys.min()),
            x0 + int(xs.max()) + 1, y0 + int(ys.max()) + 1)


def detect(gray, tmpl):
    """Find the wordmark in either bottom corner of a LEVELLED 600 dpi sheet.

    Returns (found, side, score, angle, bbox) with bbox in sheet pixels.  Both
    corners are searched and the better score wins: the corner is EVIDENCE about
    the page, not an assumption from its number, so a mis-filed or mis-rotated
    sheet shows up as a parity disagreement instead of a silently wrong window.
    """
    H, W = gray.shape
    tmpl_c = cv2.resize(tmpl, (tmpl.shape[1] // COARSE_REDUCE,
                               tmpl.shape[0] // COARSE_REDUCE),
                        interpolation=cv2.INTER_AREA)
    y0b, y1b = H - BAND_TOP_FROM_BOTTOM, H - BAND_BOT_FROM_BOTTOM
    coarse = {}
    small = cv2.resize(gray, (W // COARSE_REDUCE, H // COARSE_REDUCE),
                       interpolation=cv2.INTER_AREA)
    hs, ws = small.shape
    for side in ("L", "R"):
        x0 = 0 if side == "L" else int(ws * (1 - CORNER_FRAC))
        x1 = int(ws * CORNER_FRAC) if side == "L" else ws
        reg = small[y0b // COARSE_REDUCE:y1b // COARSE_REDUCE, x0:x1]
        sc, mx, my, _a = _match(reg, tmpl_c, (0.0,))
        coarse[side] = (sc, (x0 + mx) * COARSE_REDUCE,
                        y0b + my * COARSE_REDUCE)

    side = max(coarse, key=lambda k: coarse[k][0])
    _sc, cx, cy = coarse[side]
    th, tw = tmpl.shape
    rx0, ry0 = max(0, cx - REFINE_PAD), max(0, cy - REFINE_PAD)
    rx1, ry1 = min(W, cx + tw + REFINE_PAD), min(H, cy + th + REFINE_PAD)
    sc, mx, my, ang = _match(gray[ry0:ry1, rx0:rx1], tmpl, MATCH_ANGLES)
    tx, ty = rx0 + mx, ry0 + my
    bbox = _tight_bbox(gray, tx, ty, tx + tw, ty + th) or (tx, ty, tx + tw, ty + th)
    return (sc >= SCORE_MIN, side, sc, ang, list(bbox))


def anchor_of(side, bbox):
    """The bbox corner the window is hung from: the FOOT, on the wordmark's side.

    Which corner is arbitrary as long as it is the same one on every page of a
    parity -- the offsets are fitted to whatever it is.  The foot corner is the
    original's choice and it is the sensible one: the wordmark's baseline is the
    least ambiguous edge of a drop-shadowed glyph.
    """
    x0, y0, x1, y1 = bbox
    return ([x0, y1] if side == "L" else [x1, y1])


# ---------------------------------------------------------------------------
# THE PAGE, AND WHAT IS NOT THE PAGE
# ---------------------------------------------------------------------------


def page_mask(rgb_small):
    """True where the 150 dpi sheet is this page; False for bed, prop, off-sheet.

    Dark-or-saturated pixels CONNECTED TO THE FRAME BORDER are outside.  The
    connectivity is the whole point: black type and a full-bleed dark ground are
    just as dark as the bed, and a bare threshold would count them as unknown
    and push the window off the type it is supposed to be registered to.

    It has a known failure and it is not hidden: on a page whose own ink runs to
    the trim -- the cover, p117's dark-ground ad -- the ink bridges to the bed
    and the component test eats the page.  Those are exactly the pages that
    carry no wordmark and take a fallback, and the fallback measures the page
    box from step 005's trace instead.  The measured page fraction is recorded
    per page so a bridge is visible rather than inferred.
    """
    a = rgb_small.astype(np.int16)
    lum = a.mean(2)
    sat = a.max(2) - a.min(2)
    bed = (lum < BED_LUM) | (sat > BED_SAT)
    lab, _n = ND.label(bed)
    edge = set(lab[0, :]) | set(lab[-1, :]) | set(lab[:, 0]) | set(lab[:, -1])
    edge.discard(0)
    if not edge:
        return np.ones(lum.shape, bool)
    return ~np.isin(lab, np.array(sorted(edge)))


def integral_of(page150):
    """Summed-area table of UNKNOWN pixels on the DS grid.

    The search costs ~78k offset pairs per page; four lookups each instead of a
    slice-and-sum is the difference between seconds and an afternoon.  A coarse
    cell counts as unknown if ANY source pixel in it is -- the pessimistic
    direction, so the fit cannot buy a low number by averaging a bad border away.
    """
    step = DS // MASK_REDUCE
    unk = ~page150
    h, w = unk.shape[0] // step, unk.shape[1] // step
    ds = unk[:h * step, :w * step].reshape(h, step, w, step).any((1, 3))
    ii = np.cumsum(np.cumsum(ds.astype(np.int32), 0), 1)
    return np.pad(ii, ((1, 0), (1, 0))), (h, w)


def alpha_at(entry, x0, y0):
    """Unknown COARSE cells in the A4 window whose top-left is (x0, y0) @600 dpi.

    Area falling OFF THE FRAME counts as unknown too -- it is exactly as unknown
    as the bed is, and not counting it is how a search learns to walk off the
    page.
    """
    ii, (h, w) = entry
    cx0, cy0 = int(round(x0 / DS)), int(round(y0 / DS))
    cx1, cy1 = cx0 + A4_W // DS, cy0 + A4_H // DS
    ax0, ay0 = max(cx0, 0), max(cy0, 0)
    ax1, ay1 = min(cx1, w), min(cy1, h)
    if ax1 <= ax0 or ay1 <= ay0:
        return (A4_W // DS) * (A4_H // DS)
    inside = int(ii[ay1, ax1] - ii[ay0, ax1] - ii[ay1, ax0] + ii[ay0, ax0])
    off = (cx1 - cx0) * (cy1 - cy0) - (ax1 - ax0) * (ay1 - ay0)
    return inside + off


CELLS = (A4_W // DS) * (A4_H // DS)


# ---------------------------------------------------------------------------
# MEASURE ONE PAGE
# ---------------------------------------------------------------------------


def sheet_box_of(page, gray):
    """Step 005's traced page box, IN THE SHEET FRAME, and which finder made it.

    Read from the master's stamp, where step 005 writes it.  A master rendered
    before step 005 recorded `sheet-box` is MIGRATED here instead of guessed at:
    the master is the sheet's own pixels moved to the canvas origin, so a patch
    of it locates itself in the sheet exactly -- 0.995-1.000 on every page of
    SH8601.  This branch exists only for masters that predate the field and can
    go once no such master is left.
    """
    st = (MASTERS / f"{page:03d}.stamp.txt").read_text(encoding="utf-8")
    finder = "ink/bed" if "ink/bed" in st else "paper/bed"
    # The class decides where an oversize box's surplus comes off -- see
    # place().  "cover leaf" is the only value that names a binding side.
    mc = re.search(r"^page-class\s+(.+)$", st, re.M)
    cls = mc.group(1).strip() if mc else ""
    m = re.search(r"sheet-box\s+(\d+) (\d+) (\d+) (\d+)", st)
    if m:
        return [int(v) for v in m.groups()], finder, 1.0, cls
    pw, ph = (int(v) for v in
              re.search(r"page-px\s+(\d+) (\d+)", st).groups())
    mg = np.asarray(Image.open(MASTERS / f"{page:03d}.png").convert("L"))[:ph, :pw]
    cy, cx = ph // 2, pw // 2
    pat = mg[cy - 256:cy + 256, cx - 256:cx + 256]
    _n, sc, _n2, loc = cv2.minMaxLoc(
        cv2.matchTemplate(gray, pat, cv2.TM_CCOEFF_NORMED))
    x0, y0 = loc[0] - (cx - 256), loc[1] - (cy - 256)
    return [int(x0), int(y0), int(x0 + pw), int(y0 + ph)], finder, float(sc), cls


def stamp_geometry(page):
    """The master stamp's geometry fields as they stand right now, or None."""
    st = MASTERS / f"{page:03d}.stamp.txt"
    if not st.exists():
        return None
    txt = st.read_text(encoding="utf-8")
    mc = re.search(r"^page-class\s+(.+)$", txt, re.M)
    mb = re.search(r"sheet-box\s+(\d+) (\d+) (\d+) (\d+)", txt)
    return {"page_class": mc.group(1).strip() if mc else "",
            "sheet_box": [int(v) for v in mb.groups()] if mb else None}


def source_fingerprint(page):
    """A digest of WHAT a measurement of this page would be taken FROM.

    A CACHED MEASUREMENT THAT CANNOT NAME ITS SOURCE IS NOT A CACHE, IT IS A
    GUESS.  This record set is keyed on the page number alone, and `todo` used
    to ask only whether a record and its .npz exist -- so a page re-mastered
    after it was measured kept its old window and the re-cut silently applied
    it.  MEASURED on SH11, 2026-11-25: 001, 002, 074 and 077 were re-mastered
    at 04:12-04:32 and re-cut at 04:39 with their 03:44 windows; 074 and 077
    were still trimmed as `'uncropped sheet'` against stamps that by then read
    `A4 sheet`, and `fabricated` read 0.00 % everywhere, so the step's own
    summary could not see it.  The builder caught it by reading the a4600
    stamp's trim line against the master's page-class.

    The stamp is the right thing to digest, and not a hash of the pixels: it is
    this chain's record of everything that produced the master -- grade-sha,
    field-sha, the traced box, the page class, the notes -- and `sheets600` is
    written by the same run of 005, so a change that moves either artefact
    moves the stamp too.  The sheet's byte size rides along to catch a
    truncated or half-written file, which a stamp cannot see.
    """
    h = hashlib.sha1()
    st = MASTERS / f"{page:03d}.stamp.txt"
    h.update(st.read_bytes() if st.exists() else b"(no stamp)")
    sheet = SHEETS / f"{page:03d}.png"
    h.update(b"|%d" % (sheet.stat().st_size if sheet.exists() else -1))
    return h.hexdigest()[:12]


def measure(page):
    """Detect the wordmark and measure the page, from ONE read of the sheet."""
    src = SHEETS / f"{page:03d}.png"
    im = Image.open(src).convert("RGB")
    W, H = im.size
    gray = np.asarray(im.convert("L"))
    tmpl = np.asarray(Image.open(TEMPLATE).convert("L"))
    found, side, score, ang, bbox = detect(gray, tmpl)
    box, finder, box_sc, page_class = sheet_box_of(page, gray)

    small = np.asarray(im.reduce(MASK_REDUCE))
    pm = page_mask(small)
    ii, shp = integral_of(pm)
    rec = {"page": page, "frame": [W, H], "found": bool(found), "side": side,
           "score": round(float(score), 4), "angle": ang, "bbox": bbox,
           "anchor": anchor_of(side, bbox), "finder": finder,
           "page_frac": round(float(pm.mean()), 4), "sheet_box": box,
           "sheet_box_match": round(box_sc, 5), "page_class": page_class,
           "source_fp": source_fingerprint(page)}
    np.savez_compressed(CACHE / f"{page:03d}.npz", ii=ii, shp=np.array(shp))
    return rec


def load_entry(page):
    z = np.load(CACHE / f"{page:03d}.npz")
    return z["ii"], tuple(int(v) for v in z["shp"])


# ---------------------------------------------------------------------------
# THE FIT
# ---------------------------------------------------------------------------


def fit(recs, entries):
    """One rigid (S, B) per parity, over the pages that have their OWN logo."""
    out = {}
    for par in ("even", "odd"):
        g = [r for r in recs
             if r["found"] and (r["page"] % 2 == 0) == (par == "even")]
        if not g:
            continue
        A = [(entries[r["page"]], r["anchor"]) for r in g]
        best = None
        for S in range(*S_RANGE):
            for B in range(*B_RANGE):
                v = 0
                for e, (ax, ay) in A:
                    v += alpha_at(e, ax - S, ay - B)
                if best is None or v < best[0]:
                    best = (v, S, B)
        _v, S, B = best
        # THE TRAP.  An optimum sitting on its own search boundary is not an
        # optimum, it is the edge of the box -- and that is precisely how the
        # original got 71 % alpha out of a search that reported success.
        if S <= S_RANGE[0] or S >= S_RANGE[1] - S_RANGE[2]:
            raise SystemExit(f"r005b: {par} S={S} is ON the boundary of "
                             f"{S_RANGE} -- widen the range, do not accept it")
        if B <= B_RANGE[0] or B >= B_RANGE[1] - B_RANGE[2]:
            raise SystemExit(f"r005b: {par} B={B} is ON the boundary of "
                             f"{B_RANGE} -- widen the range, do not accept it")
        v = np.array([100.0 * alpha_at(e, ax - S, ay - B) / CELLS
                      for e, (ax, ay) in A])
        out[par] = {"S": S, "B": B, "n": len(g),
                    "alpha_mean": round(float(v.mean()), 4),
                    "alpha_p50": round(float(np.percentile(v, 50)), 4),
                    "alpha_p95": round(float(np.percentile(v, 95)), 4),
                    "alpha_max": round(float(v.max()), 4)}
    return out


def place(rec, off, entry):
    """The window for one page, and which of the three fallbacks put it there."""
    page = rec["page"]
    trim = None
    par = "even" if page % 2 == 0 else "odd"
    if rec["found"] and par in off:
        ax, ay = rec["anchor"]
        x0, y0 = ax - off[par]["S"], ay - off[par]["B"]
        src = SRC_LOGO
    else:
        # No wordmark on this page.  Place from step 005's traced box for THIS
        # page -- measured on this sheet, so it carries no neighbour's error --
        # centred in the window, which is what this chain's delivery already
        # did with it.  Fallback 2 and fallback 3 are the same arithmetic on a
        # box found two different ways, and the LABEL is the difference: which
        # of step 005's two edge finders traced it says whether this is a body
        # page whose wordmark was missed (paper/bed) or a page that has no
        # wordmark to miss (ink/bed -- the cover leaf, the bound-in card).
        # THE ONE POINT WHERE THE RULE SAYS TWO THINGS.  r005_a4_window.md also
        # says a page with no detected logo gets "an anchor interpolated across
        # same-parity neighbours, marked as interpolated" -- a sentence carried
        # over from the original's README, where it is STALE: the original's
        # fit_window.py does not interpolate either, it places its no-logo pages
        # from the measured spine, and says in as many words that "an
        # interpolated logo anchor carried its neighbours' error into both
        # axes".  The fallback ORDER above is the newer statement and the one
        # the rule attributes to the issue owner, so it is what runs here.
        # MEASURED both ways on SH8601's 10 such pages: the two windows differ
        # by up to 160 px (6.8 mm), and the type-area probe cannot tell them
        # apart -- those pages are full-page ads whose layout is not the body
        # grid.  The choice is therefore recorded, not settled by this code.
        bx0, by0, bx1, by1 = rec["sheet_box"]
        bw, bh = bx1 - bx0, by1 - by0
        if bw > A4_W:
            # Wider than A4.  THE SURPLUS ON A COVER LEAF IS THE BUND, and the
            # Bund sits on the binding side: a recto is bound on its LEFT, a
            # verso on its RIGHT.  Trim it there and the outer trim stays flush.
            #
            # DO NOT TRY TO MEASURE WHICH SIDE IS BLANK.  The predecessor did,
            # with a 0.2 %-ink-per-column test, and got SH8607's 001, 002, 179
            # and 180 ALL FOUR WRONG.  A Bund is not blank -- it carries the
            # magazine's own vertical lettering -- a cover bleeds to both
            # trims, and the floor sat below the scanner's own noise, so
            # neither side ever scored as blank and the `>=` tie-break trimmed
            # the left every time.  On p002 the whole 10.5 mm crop came down to
            # one fabricated white column against a 0.47 % speckle.
            surplus = bw - A4_W
            if (rec.get("page_class") or "").startswith("cover"):
                x0 = bx0 + surplus if page % 2 else bx0
                trim = (f"{surplus} px off the "
                        f"{'LEFT (recto)' if page % 2 else 'RIGHT (verso)'}"
                        f" -- the Bund, by parity")
            else:
                # Not a cover leaf: step 005 did not find a trim edge, so the
                # box is not the page and nothing names a side.  Centre it.
                x0 = bx0 + surplus // 2
                trim = (f"{surplus} px, centred -- {rec.get('page_class')!r} "
                        f"is not a cover leaf, so no side is the Bund")
        elif (A4_W - bw > INSERT_MARGIN_PX) and (A4_H - bh > INSERT_MARGIN_PX):
            # AN INSERT KEEPS ITS OWN SIZE.  SH8601's Zahlkarte measures
            # 144 x 205 mm; an A4 page would be 53% fabricated and would tell
            # the reader the card is A4-sized.  A4 is the geometry of the
            # ISSUE'S LEAVES, not of everything bound between them.
            a = alpha_at(entry, bx0, by0)
            return {"x0": int(bx0), "y0": int(by0), "w": int(bw), "h": int(bh),
                    "src": SRC_TRACED, "anchor": None, "score": rec["score"],
                    "side": rec["side"], "insert": True,
                    "alpha_pct": round(100.0 * a / CELLS, 4)}
        else:
            x0 = bx0 - (A4_W - bw) // 2
        y0 = by0 - (A4_H - bh) // 2
        src = SRC_TRACED if rec["finder"] == "ink/bed" else SRC_PAPER
    a = alpha_at(entry, x0, y0)
    return {"x0": int(x0), "y0": int(y0), "w": A4_W, "h": A4_H,
            "src": src, "anchor": rec["anchor"] if rec["found"] else None,
            "score": rec["score"], "side": rec["side"], "trim": trim,
            "alpha_pct": round(100.0 * a / CELLS, 4)}


# ---------------------------------------------------------------------------
# CUT
# ---------------------------------------------------------------------------


def paper_of(known):
    """The page's OWN paper: median of the KNOWN pixels in the lightest quartile.

    MEASURED, never assumed.  255 is this issue's answer because this issue's
    grading maps its paper to pure white; a matte or cream stock answers with
    its own white, and that is the entire point of measuring it.
    """
    a = known[::PAPER_SUBSAMPLE, ::PAPER_SUBSAMPLE].reshape(-1, 3)
    if not len(a):
        return np.array([255, 255, 255], np.uint8)
    lum = a.astype(np.uint16).sum(1)
    sel = a[lum >= np.percentile(lum, PAPER_LIGHTEST_Q)]
    if not len(sel):
        sel = a
    return np.clip(np.median(sel, 0).round(), 0, 255).astype(np.uint8)


def mirror_cut(src, x0, y0, ow, oh, bw, bh, insert=False):
    """The window with every fabricated band filled by REFLECTION, not by 255.

    `src` is the master, (x0, y0) the window's origin IN THE MASTER FRAME, and
    (bw, bh) step 005's traced page box in that same frame -- the box starts at
    the master's origin because the master IS the traced page moved there.  So
    the KNOWN region of the output is one rectangle, and the fabricated region
    is the up-to-four bands around it plus the corners where two bands meet.

    The corners are handled by reflecting in BOTH axes, which is what a single
    `np.pad(mode="reflect")` on the known rectangle does: a corner is filled by
    the diagonal reflection of the page's own corner, which is the only answer
    consistent with the two bands that meet there.

    The cap is applied per band, from the page border -- the nearest known
    pixel.  Beyond it the fill is `paper_of()`.  Returns (out, report).
    """
    kx0, ky0 = max(0, -x0), max(0, -y0)
    kx1, ky1 = min(ow, bw - x0), min(oh, bh - y0)
    if kx1 <= kx0 or ky1 <= ky0:
        out = np.full((oh, ow, 3), 255, np.uint8)
        return out, {"known": [0, 0, 0, 0], "paper": [255, 255, 255],
                     "bands": {}, "capped_px": 0,
                     "note": "NO known pixels in this window -- nothing to "
                             "reflect; the whole page is 255"}
    K = src[y0 + ky0:y0 + ky1, x0 + kx0:x0 + kx1]
    paper = paper_of(K)
    out = np.empty((oh, ow, 3), np.uint8)
    out[:] = paper
    out[ky0:ky1, kx0:kx1] = K
    rep = {"known": [int(kx0), int(ky0), int(kx1), int(ky1)],
           "paper": [int(v) for v in paper], "bands": {}, "capped_px": 0,
           "note": ""}
    if insert:
        # AN INSERT IS NOT AN A4 LEAF WITH BANDS.  The window IS the traced
        # card, so there is nothing outside it in this output at all -- and if
        # the card were ever padded to A4 the void would be ~44% of the page,
        # exactly the case the rule forbids reflecting into.  Say so rather
        # than letting a zero-width band imply the question never came up.
        rep["note"] = ("insert: the window IS the traced card, delivered at its "
                       "own size -- there is no band and nothing is reflected")
        return out, rep
    kh, kw = ky1 - ky0, kx1 - kx0
    cap = MIRROR_MAX_PX
    pl, pt = min(kx0, cap, kw - 1), min(ky0, cap, kh - 1)
    pr, pb = min(ow - kx1, cap, kw - 1), min(oh - ky1, cap, kh - 1)
    if pl or pr or pt or pb:
        out[ky0 - pt:ky1 + pb, kx0 - pl:kx1 + pr] = np.pad(
            K, ((pt, pb), (pl, pr), (0, 0)), mode="reflect")
    for lab, band, pad in (("L", kx0, pl), ("R", ow - kx1, pr),
                           ("T", ky0, pt), ("B", oh - ky1, pb)):
        rep["bands"][lab] = [int(band), int(pad)]
        rep["capped_px"] += int(band - pad)
    return out, rep


def fill_for(page, out_dir):
    """Which fill this page gets -- the operator's word, else the page's own.

    MIRROR IS A PER-PAGE RULING AND `FILL` IS A WHOLE-RUN SWITCH, so the
    ruling used to survive only in whoever remembered to re-supply it.  A bare
    re-cut repainted a mirrored page's bands white, wrote a stamp that no
    longer mentioned mirror, and nothing anywhere said a decision had been
    dropped -- the page simply went back to a fill that r005_masters_sheet.md
    says is wrong for a full-bleed black advertisement.  MEASURED on SH11,
    2026-11-25: the builder re-cut 184 pages and had to run them in two passes,
    182 with the default and `74 77` with FILL=mirror, because a single bare
    run would have silently undone recovery C on both.  It got that right by
    remembering; the next person has nothing to remember it from.

    So when the operator says nothing, a page that was last delivered MIRRORED
    stays mirrored, and the step says so on the line.  The delivered stamp is
    the record -- the same reasoning as source_fingerprint(), and durable where
    an environment variable and a <tmp> cache are not.  `FILL=paint` set
    explicitly still means paint: this reads the operator's silence, never
    their instruction.
    """
    if FILL_ENV:
        return FILL_ENV
    prev = (out_dir or OUT_A4) / f"{page:03d}.stamp.txt"
    if prev.exists() and "fill     MIRROR" in prev.read_text(encoding="utf-8"):
        print(f"  p{page:03d} keeping MIRROR from its last delivery "
              f"(FILL unset; pass FILL=paint to change it)", flush=True)
        return "mirror"
    return "paint"


def cut(page, win, rec, out_dir=None):
    """Write the A4 page.  EXACTLY A4, and the window is NEVER clamped.

    THE PIXELS COME FROM THE MASTER, not from the sheet, and the window is
    translated into the master's frame by step 005's `sheet-box`.  The master is
    the same sheet with step 005's decision about what is page already applied:
    everything outside the traced edge is fabricated paper white.  Cutting from
    the sheet instead would deliver the scanner bed inside the A4 page wherever
    the window reaches past the trim -- which it does, by design, since A4 does
    not fit -- and would mean this step re-deciding, worse, a question 005 has
    already answered with a fitted line per edge.

    So there are two frames and one translation between them.  The window is
    FITTED in the sheet frame, because that is the frame the wordmark and the
    paper edge are both visible in; it is APPLIED in the master frame, because
    that is where the fill lives.

    Where the window reaches past the master canvas the output is paper white
    for the same reason and by the same fabrication.  Clamping the window to
    fit instead would shift the content by however far it had to move and
    destroy the one property this whole step exists to provide.
    """
    out_dir = Path(out_dir or OUT_A4)
    out_dir.mkdir(parents=True, exist_ok=True)
    # A RECOVERED PAGE IS NOT THIS STEP'S TO RE-CUT.  This script has no
    # per-page mode in the sense that matters: it recomputes every window from
    # the automatic rules, so a page a recovery script placed from its OWN
    # measured edges is silently reverted to the window the recovery existed to
    # replace.  r005_a4_window.md check 1a has said so since SH8608 (p009,
    # p142) and it happened again on SH8607 2026-10-30: the Bund fix re-cut
    # p001 and p158 and wiped recovery D and recovery C, moving p158 by 3.3 mm
    # in a PDF that had already been accepted.
    # The stamp is the record, so the stamp is the guard.  RECUT_OVERRIDE=1 is
    # the deliberate escape hatch, for when the automatic rule has genuinely
    # become better than the recovery -- and then the OVERRIDE line, and the
    # reason it is being dropped, go in the issue's reviewed/.
    st = out_dir / f"{page:03d}.stamp.txt"
    if st.exists() and "OVERRIDE" in st.read_text(encoding="utf-8"):
        if os.environ.get("RECUT_OVERRIDE") != "1":
            raise SystemExit(
                f"r005b: {page:03d} carries an OVERRIDE -- a recovery script "
                f"placed it from its own measured edges, and re-cutting would "
                f"revert that.  Read {st}.  RECUT_OVERRIDE=1 to proceed anyway, "
                f"and record why in the issue's reviewed/.")
        print(f"  p{page:03d} RECUT_OVERRIDE=1 -- dropping: "
              f"{[l for l in st.read_text(encoding='utf-8').splitlines() if 'OVERRIDE' in l][0]}",
              flush=True)
    src = np.asarray(Image.open(MASTERS / f"{page:03d}.png").convert("RGB"))
    H, W = src.shape[:2]
    bx0, by0 = rec["sheet_box"][0], rec["sheet_box"][1]
    ow, oh = win.get("w", A4_W), win.get("h", A4_H)
    bwm, bhm = rec["sheet_box"][2] - bx0, rec["sheet_box"][3] - by0
    x0, y0 = win["x0"] - bx0, win["y0"] - by0          # sheet frame -> master
    sx0, sy0 = max(x0, 0), max(y0, 0)
    sx1, sy1 = min(x0 + ow, W), min(y0 + oh, H)
    off = ow * oh
    if sx1 > sx0 and sy1 > sy0:
        off = ow * oh - (sx1 - sx0) * (sy1 - sy0)
    if fill_for(page, out_dir) == "mirror":
        out, fill_rep = mirror_cut(src, x0, y0, ow, oh, bwm, bhm,
                                   bool(win.get("insert")))
    else:
        fill_rep = None
        out = np.full((oh, ow, 3), 255, np.uint8)
        if sx1 > sx0 and sy1 > sy0:
            out[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = src[sy0:sy1, sx0:sx1]
    # What is FABRICATED: the part of the window that is not inside step 005's
    # traced page.  Not "how white is it" -- most of a text page is white paper
    # and that number says nothing.  Measured against the traced page's BOX, so
    # it is a lower bound: the wedges between the box and the fitted edge lines
    # are fabricated too, and `alpha` above is the measure that includes them.
    bw, bh = bwm, bhm
    ix = max(0, min(x0 + ow, bw) - max(x0, 0))
    iy = max(0, min(y0 + oh, bh) - max(y0, 0))
    fab = 1.0 - (ix * iy) / float(A4_W * A4_H)
    fab_own = 1.0 - (ix * iy) / float(ow * oh)
    meta = PngImagePlugin.PngInfo()
    stamp = (f"r005b a4_window  page {page:03d} of {ISSUE}\n"
             f"  anchor   {win['src']}"
             + (f" at {win['anchor']} in the sheet (corner {win['side']}, "
                f"template score {win['score']:.3f})" if win["anchor"] else
                f" -- no wordmark on this page; the best corner match was "
                f"{win['side']} at {win['score']:.3f}")
             + (f"\n  trim     {win['trim']}" if win.get("trim") else "")
             + f"\n  window   {win['x0']} {win['y0']} {A4_W} {A4_H}  in the sheet"
               f"\n           {x0} {y0} {A4_W} {A4_H}  in the master"
             # THE DELIVERED CUT NAMES THE MASTER IT WAS CUT FROM.  Without
             # this, "is this window stale?" can only be asked of the cache,
             # and a cache is exactly the thing that was wrong.  See
             # source_fingerprint() and Verification check 5a.
             + f"\n  source   {rec.get('source_fp') or '(not recorded)'}  "
               f"-- the master this window was measured from"
               f"\n  alpha    {win['alpha_pct']:.2f}% of the window is not this "
               f"page (bed, prop, off-frame)"
               f"\n  fabricated {100.0 * fab:.2f}% of the delivered page lies "
               f"outside the traced page, of which "
               f"{100.0 * off / (A4_W * A4_H):.2f}% is off the master canvas\n")
    # THE WINDOW'S OWN NOTE, which nothing used to emit.  unify_inserts() writes
    # it, and it went to <tmp>/a4win/a4_windows.json and nowhere a reader of the
    # DELIVERY would ever see it -- so an insert page that really had been padded
    # +19/+24 px carried a stamp that said nothing about it (SH8608).  The stamp
    # is what a later build can still read; the json is scratch.
    if win.get("note"):
        stamp += f"  {win['note']}\n"
    if fill_rep is not None:
        mm = 25.4 / DPI
        bands = "  ".join(
            "%s %.2fmm(%.2f mirrored)" % (k, v[0] * mm, v[1] * mm)
            for k, v in sorted(fill_rep["bands"].items()))
        stamp += (f"  fill     MIRROR, cap {MIRROR_MAX_PX} px = {MIRROR_MAX_MM} mm"
                  f"\n           bands (of the {ow}x{oh} delivered page): "
                  f"{bands or '(none)'}"
                  f"\n           beyond the cap: this page's OWN measured paper "
                  f"{tuple(fill_rep['paper'])} "
                  f"({fill_rep['capped_px']} px of band depth past the cap)"
                  f"\n           fabricated {100.0 * fab_own:.2f}% of the "
                  f"{ow}x{oh} page actually delivered"
                  + (f"\n           NOTE {fill_rep['note']}"
                     if fill_rep["note"] else "") + "\n")
    meta.add_text("r005b", stamp)
    Image.fromarray(out).save(out_dir / f"{page:03d}.png", pnginfo=meta,
                              dpi=(DPI, DPI))
    (out_dir / f"{page:03d}.stamp.txt").write_text(stamp, encoding="utf-8")
    return {"page": page, "src": win["src"], "fab_pct": round(100.0 * fab, 3),
            "offcanvas_pct": round(100.0 * off / (A4_W * A4_H), 3),
            "alpha_pct": win["alpha_pct"], "fill": FILL,
            "fab_own_pct": round(100.0 * fab_own, 3), "fill_rep": fill_rep}


def overlay(page, win, out_dir=None):
    """The window and the anchor drawn on the sheet, for a human to look at.

    green = own logo, blue = paper-edge, orange = traced-edge, magenta = anchor.
    Drawn OPAQUE so the line stays visible exactly where it matters -- where the
    window leaves the paper.
    """
    out_dir = Path(out_dir or OUT_OVERLAY)
    out_dir.mkdir(parents=True, exist_ok=True)
    a = np.asarray(Image.open(SHEETS / f"{page:03d}.png").convert("RGB")).copy()
    H, W = a.shape[:2]
    col = {SRC_LOGO: (0, 200, 0), SRC_PAPER: (40, 120, 255),
           SRC_TRACED: (255, 140, 0)}[win["src"]]

    def paint(y0, y1, x0, x1, c):
        y0, y1 = max(int(y0), 0), min(int(y1), H)
        x0, x1 = max(int(x0), 0), min(int(x1), W)
        if y1 > y0 and x1 > x0:
            a[y0:y1, x0:x1] = c

    if win["anchor"]:
        ax, ay = win["anchor"]
        paint(ay - 3, ay + 4, ax - 60, ax + 61, (255, 0, 255))
        paint(ay - 60, ay + 61, ax - 3, ax + 4, (255, 0, 255))
    x0, y0 = win["x0"], win["y0"]
    x1, y1 = x0 + A4_W, y0 + A4_H
    L = 6
    paint(y0, y0 + L, x0, x1, col)
    paint(y1 - L, y1, x0, x1, col)
    paint(y0, y1, x0, x0 + L, col)
    paint(y0, y1, x1 - L, x1, col)
    Image.fromarray(a).reduce(4).save(out_dir / f"{page:03d}.png")


# ---------------------------------------------------------------------------


def _measure_one(p):
    try:
        return measure(p)
    except FileNotFoundError:
        return None


def unify_inserts(wins):
    """ONE INSERT IS ONE OBJECT: every page of it gets ONE size.

    A bound-in card is a single physical thing, scanned once per side.  Tracing
    it four times produces four boxes that differ by tracing error, and
    delivering those verbatim tells the reader the same card is four different
    sizes.  MEASURED on SH8601's Zahlkarte (149-152): 3395x4829, 3404x4834,
    3410x4846, 3413x4808 px -- a spread of 0.76 x 1.61 mm across pages that are
    the front and back of one card.

    TAKE THE MAX, per axis, for the same reason the A4 rule pads a sheet that
    measures short: a box that traced short has CUT INTO the card, and content
    lost to a short trace cannot be recovered later, while padding costs at most
    the spread -- here 0.76 x 1.61 mm of the card's own paper.  The padding is
    symmetric so the card's content stays where it sits on the card.

    Insert pages are grouped by CONTIGUOUS RUN, not lumped together: an issue
    may bind in two different cards, and unifying across them would invent a
    size neither one is.
    """
    ins = sorted(p for p, w in wins.items() if w.get("insert"))
    if not ins:
        return
    runs = [[ins[0]]]
    for p in ins[1:]:
        if p == runs[-1][-1] + 1:
            runs[-1].append(p)
        else:
            runs.append([p])
    for run in runs:
        W = max(wins[p]["w"] for p in run)
        H = max(wins[p]["h"] for p in run)
        for p in run:
            w = wins[p]
            dw, dh = W - w["w"], H - w["h"]
            if dw or dh:
                w["x0"] -= dw // 2
                w["y0"] -= dh // 2
                w["w"], w["h"] = W, H
            # RECORD THE UNIFICATION EVEN WHEN NOTHING WAS PADDED.  The fact the
            # stamp has to carry is "this page is one object with its run, at an
            # agreed size", not "it was padded" -- and a run whose pages all
            # traced the same size needs no padding at all.  Writing the note
            # only when dw or dh were non-zero left such a run with NO record,
            # so the delivered page was off-A4 with nothing in its stamp to say
            # why, and r005_a4_window.md's check 1 failed on a correct build
            # (SH8608).  The builder's first instinct was to add the line to the
            # stamps by hand, which is the wrong direction: a stamp is the
            # record of what the program did, so the program says it.
            w["note"] = (w.get("note", "") + " UNIFIED (ONE INSERT IS ONE "
                         "OBJECT): padded %+d/%+d px to the insert's common "
                         "size %dx%d" % (dw, dh, W, H)).strip()
        print("insert pages %d-%d unified to %dx%d px (%.2f x %.2f mm)" % (
            run[0], run[-1], W, H, W * 25.4 / DPI, H * 25.4 / DPI), flush=True)


def main():
    pages = [int(a) for a in sys.argv[1:]]
    all_pages = [p for p in ISS.page_range if (SHEETS / f"{p:03d}.png").exists()]
    CACHE.mkdir(parents=True, exist_ok=True)

    # MEASURE EVERY PAGE, always.  Merged into the cache, never replacing it.
    recs = {}
    cache_json = CACHE / "measured.json"
    if cache_json.exists():
        recs = {r["page"]: r for r in json.load(open(cache_json))}
    # BACKFILL, DO NOT RE-MEASURE.  A cache written before `page_class` existed
    # has every other field right, and place() silently centred the Bund away
    # when the field came back None -- which is the SH8607 defect wearing the
    # new code's clothes.  The class is one line of the master's stamp, so read
    # it; re-measuring 184 pages to recover it would be an hour for a grep.
    for p, r in recs.items():
        if not r.get("page_class"):
            st = MASTERS / f"{p:03d}.stamp.txt"
            m = re.search(r"^page-class\s+(.+)$", st.read_text(encoding="utf-8"),
                          re.M) if st.exists() else None
            r["page_class"] = m.group(1).strip() if m else ""
    # AND A RECORD IS STALE WHEN THE MASTER IT WAS MEASURED FROM HAS MOVED.
    # See source_fingerprint().  A record written before the fingerprint
    # existed carries no `source_fp`, and it is ADOPTED rather than re-measured
    # only when the two geometry fields it already holds still agree with the
    # master's stamp -- page class and traced box are exactly what goes stale
    # when a page is re-mastered, so a record that matches on both was taken
    # from an equivalent stamp.  Anything else is re-measured.
    for p, r in recs.items():
        if r.get("source_fp"):
            continue
        cur = stamp_geometry(p)
        if cur and r.get("page_class") == cur["page_class"] \
                and list(r.get("sheet_box") or []) == (cur["sheet_box"] or []):
            r["source_fp"] = source_fingerprint(p)
    stale = [p for p in all_pages
             if p in recs and (CACHE / f"{p:03d}.npz").exists()
             and recs[p].get("source_fp") != source_fingerprint(p)]
    if stale:
        print(f"r005b: {len(stale)} cached measurement(s) are STALE -- the "
              f"master has been re-made since: {stale}", flush=True)
    todo = [p for p in all_pages if p not in recs
            or not (CACHE / f"{p:03d}.npz").exists()
            or p in stale]
    if todo:
        print(f"r005b: measuring {len(todo)} page(s) ...", flush=True)
        with Pool(JOBS()) as pool:
            for r in pool.imap_unordered(_measure_one, todo):
                if r:
                    recs[r["page"]] = r
                    print("  p%03d %s score %.3f %s" % (
                        r["page"], r["side"], r["score"],
                        "" if r["found"] else "<-- NOT FOUND"), flush=True)
        json.dump([recs[k] for k in sorted(recs)], open(cache_json, "w"), indent=1)

    order = [recs[p] for p in all_pages]
    entries = {p: load_entry(p) for p in all_pages}

    off = fit(order, entries)
    for par, o in off.items():
        print("%-5s n=%3d  S=%4d B=%4d   alpha in window: mean %.3f%%  "
              "p50 %.3f  p95 %.3f  max %.3f" % (
                  par, o["n"], o["S"], o["B"], o["alpha_mean"],
                  o["alpha_p50"], o["alpha_p95"], o["alpha_max"]), flush=True)

    wins = {r["page"]: place(r, off, entries[r["page"]]) for r in order}
    unify_inserts(wins)
    OUT_A4.mkdir(parents=True, exist_ok=True)
    json.dump({"A4": [A4_W, A4_H], "offsets": off,
               "windows": {str(k): v for k, v in sorted(wins.items())}},
              open(CACHE / "a4_windows.json", "w"), indent=1)

    from collections import Counter
    print("windows: " + "  ".join("%s %d" % (k, v) for k, v in
                                  sorted(Counter(w["src"] for w in wins.values()).items())))
    done = []
    print("fill: %s -> %s" % (FILL, OUT_A4), flush=True)
    for p in (pages or all_pages):
        r = cut(p, wins[p], recs[p])
        # The overlay draws the WINDOW on the sheet, and the fill does not move
        # the window -- so a comparison run writing elsewhere would rewrite 152
        # previews of the delivery with pixel-identical copies of themselves,
        # for minutes of I/O.  Only the delivery's own run refreshes them.
        if OUT_A4 == Path(ISS.tmp) / "a4600":
            overlay(p, wins[p])
        done.append(r)
        extra = ""
        if r["fill_rep"] is not None:
            mm = 25.4 / DPI
            extra = ("  bands " + " ".join(
                "%s%.2f/%.2f" % (k, v[0] * mm, v[1] * mm)
                for k, v in sorted(r["fill_rep"]["bands"].items()))
                + "  paper %s" % (tuple(r["fill_rep"]["paper"]),)
                + ("  [%s]" % r["fill_rep"]["note"]
                   if r["fill_rep"]["note"] else ""))
        print("p%03d %-11s alpha %5.2f%%  fabricated %5.2f%%  (off-canvas %.2f%%)%s"
              % (p, r["src"], r["alpha_pct"], r["fab_pct"],
                 r["offcanvas_pct"], extra), flush=True)
    for lab in (SRC_LOGO, SRC_PAPER, SRC_TRACED):
        g = [r["fab_pct"] for r in done if r["src"] == lab]
        if g:
            print("  %-12s n=%3d  fabricated p50 %.2f%%  p95 %.2f%%  max %.2f%%"
                  % (lab, len(g), np.percentile(g, 50), np.percentile(g, 95),
                     max(g)))


if __name__ == "__main__":
    main()
