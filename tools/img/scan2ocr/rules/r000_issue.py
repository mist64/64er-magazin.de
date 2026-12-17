#!/usr/bin/env python3
"""
The one place scan2ocr learns WHERE an issue lives.

Every step used to carry its own absolute paths -- five of them, hand-edited per
issue (`r010:51,52`, `r020_classify:35`, `r020_evaluate:46,47`,
`r020_collect:24`).  That was survivable while 8609 was the only issue and
became a trap the moment a second one appeared: the five had to be changed
together, in step order, and a half-edited chain does not fail.  It reads page
006 of one issue and writes it into another issue's `out/`.

So: one descriptor per issue, `issues/<ID>/issue.json`, next to the published
HTML it eventually becomes, and ONE knob for the whole chain -- the `ISSUE`
constant below.  Every program reads it from here:

    from r000_issue import ISSUE
    ISS     = r000_issue.load(ISSUE)
    SRC_DIR = ISS.masters600
    OUT_DIR = ISS.out_dir

That keeps scan2ocr's convention intact (constants at the top of the file, no
CLI knobs, no env knobs -- see CLAUDE.md): `ISSUE` IS the constant, and every
path below it is derived rather than typed.  What changed is WHERE it lives.
Seven programs each declaring their own copy meant seven edits per issue, and a
half-edited chain does not fail -- it draws one issue's boxes on another's page.
r020_classify carried a hand-written cross-check against r010's copy for exactly
that reason; that check is gone along with the duplication it guarded.  Two
issues cannot be half-swapped now, because there is only one thing to swap.

The descriptor holds what is genuinely a property of the ISSUE -- where its
scans landed, how many pages it has, whether the frame holds a spread or a
loose sheet.  It does NOT hold tuning: thresholds, dpi, model names and prompts
stay as commented constants in the step that uses them, where the comment
explaining the measured value can sit beside it.

    { "id": "SH8601", "kind": "sonderheft", "binding": "sheet", "pages": 152,
      "scan_dir": "/Volumes/S/png/SH8601",
      "thumb_150": "/Users/mist/DNB/SH8601/tmp/thumb150",
      "tmp":       "/Users/mist/DNB/SH8601/tmp",
      "paper": {
        "high": null,
        "low":  "/Users/mist/DNB/SH8601/master_2400/SH8601/colors.txt",
        "high_pages": [1, 2, 147, 148, 149, 150, 151, 152] },
      "pdf":       "64er_Sonderheft_1986-01.pdf" }

TWO of those keys are ANSWERS TO A QUESTION, not settings: `binding` and
`paper`.  Both are properties of the physical object that no measurement in the
chain can recover reliably, both silently produce a plausible-looking wrong
result when guessed, and both are therefore ASKED -- step 005 stops and asks for
them as the chain's first action, before a single page is graded.  They are
optional HERE, in the loader, precisely so that step 005 gets to ask the
question instead of the loader dying with "missing binding".  See
r000_orchestration.md, "The chain's FIRST action".

Everything under `<tmp>/` is DERIVED here and never spelled out in the
descriptor, because the layout of the working directory is a property of the
pipeline, not of the issue.  Adding an issue is therefore six paths and no
thought about where `ocr/out` goes.
"""

import json
import os

# ---------------------------------------------------------------------------
# CONSTANTS  (no CLI knobs, no env knobs -- see CLAUDE.md)
# ---------------------------------------------------------------------------

# THE per-issue knob, for the entire chain.  Steps 010, 020 (classify, collect,
# evaluate), 030 and 320 import this name instead of declaring one each, so
# switching issues is this one line and nothing else.  It belongs here because
# this is the module whose subject IS the issue: everything below derives from
# it, and nothing above it needs to be told which issue is meant.
#
# The value is both the directory name under <repo>/issues/ and the "id" inside
# issues/<ISSUE>/issue.json -- load() refuses to run if the two disagree.
#
#     "SH8601"   Sonderheft 1/86, 152 pages, loose sheets
#     "8609"     the September 1986 monthly, 176 pages, clipped spreads
#     "8610"     the October 1986 monthly, 200 pages, clipped spreads
#
# IT IS A VARIABLE, NOT A LITERAL, AND IT HAS NO DEFAULT.  It used to be a
# hardcoded string that each new issue had to remember to edit.  Forgetting did
# not crash: every step then read the PREVIOUS issue's descriptor and wrote the
# new issue's pages into the finished issue's directories, on top of shipped
# work, silently.  A build that cannot say which issue it is must stop, not
# guess -- so an unset value is an error with instructions, never a fallback.
#
# Two ways to set it, both one-time:
#     rules/ISSUE.txt      one line, e.g. "8612" -- survives across shells, and
#                          is what an issue build sets once at the start
#     ISSUE=8612 in the environment   overrides the file, for a one-off run
# ISSUE.txt is git-ignored: which issue a working tree is building is a local
# fact, not something to commit and then conflict over.

def _read_issue():
    env = os.environ.get("ISSUE", "").strip()
    if env:
        return env
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ISSUE.txt")
    try:
        val = open(path, encoding="utf-8").read().strip()
    except OSError:
        val = ""
    if val:
        return val
    raise SystemExit(
        "r000_issue: no issue selected.\n"
        "  The chain does not guess which issue it is building.\n"
        f"  Set it once:  echo 8612 > {path}\n"
        "  Or for a single run:  ISSUE=8612 <command>")


ISSUE = _read_issue()

# The descriptors live with the issues they describe: <repo>/issues/<ID>/.  That
# directory already IS the issue as far as the site generator is concerned (its
# HTML, its PDF, its toc.txt), so the scan chain's view of the same issue
# belongs beside them rather than in a private registry that can drift out of
# step with what actually got published.
#
# This file sits at <repo>/tools/img/scan2ocr/rules/, so the repo root is four
# directories above the one holding it.  Derived from __file__ and not from the
# working directory: the steps are run from rules/ (the .sh wrappers cd there,
# so the sibling modules import by bare name) while r320 is run from the repo
# root, and a relative path would mean different things to the two.
_RULES_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.dirname(_RULES_DIR))))
ISSUES_ROOT = os.path.join(REPO_ROOT, "issues")
DESCRIPTOR_NAME = "issue.json"

# Keys the descriptor MUST carry.  Checked as a set rather than read with
# .get(): a missing "tmp" would otherwise surface hundreds of lines later as a
# file written to a path beginning "None/", which is recoverable but only after
# a sweep has already run.
REQUIRED_KEYS = ("id", "kind", "pages", "scan_dir", "thumb_150", "tmp", "pdf")

# The two ANSWERS.  Absent is not an error here -- it is an UNANSWERED QUESTION,
# and step 005 refuses to run until the operator has answered it (see the module
# docstring).  Present-but-wrong is still fatal, right here, as loudly as ever:
# an unanswered question stops the chain with a question, a typo'd answer stops
# it with an error, and neither is ever guessed at.
def lanes(lane_gb, reserve_cores=4):
    """How many lanes a LOCAL-COMPUTE step should run. See r000_orchestration.

    THE RULE: parallelise to use HALF OF WHAT IS FREE -- half the free RAM,
    AND half the free cores. Half and not all, because the other half is the
    margin that keeps a long run off the swap when something else on the
    machine wants memory part-way through, and a run that starts swapping is
    slower than one that never grew.

    BOTH HALVES, because for a long time only the RAM one was here and the
    core cap was `cores - 4`, which on a 32-core box is 28 -- not half of
    anything, and no smaller at all when the machine is already busy. The
    cores are now taken from what is FREE (cores minus the 1-minute load),
    the same way the RAM is, so a step started beside a running build asks
    for less than one started on an idle box.

    `lane_gb` is that step's MEASURED peak for one lane, which is the only
    number a caller has to supply and the only one worth arguing about.

    Measured rather than written down because this box ran both ways inside
    one afternoon: with a 350 GB model server resident (116 GB free, 6 lanes
    was right) and without it (386 GB free, 10). Any constant would have been
    wrong in half the day.

    NOT for a step whose lanes are model calls -- those are bound by rate
    limits and by the credential race in r000_llm, not by this machine.

    `LANES` IN THE ENVIRONMENT OVERRIDES ALL OF IT, which is how an owner
    instruction reaches a step that computes its own width. 2026-11-15, SH10:
    "dont parallelize image work at all THIS TIME. we need to conserve RAM".
    The builder had no way to say so and monkey-patched this function from the
    command line (`r000_issue.lanes = lambda *a, **k: 1`) -- which worked, and
    which nothing in the chain had told it to do or would have recorded.
    `LANES=1` is the same instruction, visible in the shell history and in
    LOG.md. It is a CAP and a floor of 1: `LANES=1` means serial, and a value
    larger than this function would have chosen is still honoured, because the
    caller may know something about the machine that vm_stat does not.
    """
    import multiprocessing, os, subprocess
    env = os.environ.get("LANES", "").strip()
    if env:
        try:
            return max(1, int(env))
        except ValueError:
            pass               # a malformed LANES is ignored, never silently 1
    cores = multiprocessing.cpu_count()
    free_gb = 0
    try:
        load1 = os.getloadavg()[0]
    except Exception:
        load1 = 0.0
    try:
        out = subprocess.run(["vm_stat"], capture_output=True, text=True).stdout
        page = int(out.split("page size of ")[1].split()[0])
        pages = sum(int(l.split()[-1].rstrip("."))
                    for l in out.splitlines()
                    if l.startswith(("Pages free", "Pages inactive",
                                     "Pages speculative")))
        free_gb = pages * page / 1073741824
    except Exception:
        pass                       # not macOS, or vm_stat moved: fall back to cores
    free_cores = max(2.0, cores - load1 - reserve_cores)
    n = max(1, int(free_cores / 2))
    if free_gb:
        n = min(n, max(1, int(free_gb / 2 / lane_gb)))
    return n


ASK_KEYS = ("binding", "paper")


class Clip:
    """The binder clip's six punches, measured on this issue's scans."""

    def __init__(self, holes_mm, y0_mm, tol_mm,
                 hole_band_mm=None, fold_cert_mm=None):
        self.holes_mm = tuple(holes_mm)
        self.y0_mm = y0_mm
        self.tol_mm = tol_mm
        # The last two are OPTIONAL and None means "keep the step's own
        # measured value" -- see r005_masters_spread.py HOLE_BAND_MM and
        # FOLD_CERT_MM, which hold the defaults and the measurements behind
        # them.  They are not facts about the clip: both are distances from
        # the INNER FRAME EDGE, and that edge is wherever the operator cut
        # the A3 sheet (8702 at H/2-360, 8703 at H/2-520), so they move when
        # the cutting moves while the holes stay on the fold.  That is why
        # they are per-issue at all.
        self.hole_band_mm = hole_band_mm
        self.fold_cert_mm = fold_cert_mm

    def __repr__(self):
        return (f"<Clip {len(self.holes_mm)} holes "
                f"y0={self.y0_mm}+-{self.tol_mm}mm"
                f"{'' if self.hole_band_mm is None else f' band={self.hole_band_mm}mm'}"
                f"{'' if self.fold_cert_mm is None else f' cert={self.fold_cert_mm}mm'}>")


def _clip(d, path):
    """Validate a `clip` block, or None for the built-in template."""
    if d is None:
        return None
    if not isinstance(d, dict):
        raise SystemExit(f"r000_issue: {path} clip must be an object with "
                         f"holes_mm, y0_mm and tol_mm")
    unknown = set(d) - {"holes_mm", "y0_mm", "tol_mm",
                        "hole_band_mm", "fold_cert_mm"}
    if unknown:
        raise SystemExit(f"r000_issue: {path} clip has unknown key(s) "
                         f"{sorted(unknown)}")
    missing = {"holes_mm", "y0_mm", "tol_mm"} - set(d)
    if missing:
        raise SystemExit(f"r000_issue: {path} clip is missing {sorted(missing)}"
                         f" -- a partial clip is worse than none, because the "
                         f"half that is absent silently keeps another issue's")
    h = d["holes_mm"]
    if (not isinstance(h, list) or len(h) != 6
            or not all(isinstance(v, (int, float)) for v in h)):
        raise SystemExit(f"r000_issue: {path} clip.holes_mm must be 6 numbers, "
                         f"mm relative to hole 1, got {h!r}")
    if h[0] != 0:
        raise SystemExit(f"r000_issue: {path} clip.holes_mm[0] is {h[0]}, must "
                         f"be 0 -- the positions are RELATIVE to hole 1")
    if list(h) != sorted(h):
        raise SystemExit(f"r000_issue: {path} clip.holes_mm must ascend")
    for k in ("y0_mm", "tol_mm"):
        if not isinstance(d[k], (int, float)) or d[k] <= 0:
            raise SystemExit(f"r000_issue: {path} clip.{k} must be a positive "
                             f"number, got {d[k]!r}")
    # The two OPTIONAL keys, both mm in from the INNER FRAME EDGE and both
    # absent on every issue up to 8702.  Absent -- not 0, not null-as-zero --
    # means the step keeps its own measured value, so the only thing checked
    # here is that a key that IS written says something a distance can be.
    # 50 mm is the ceiling because nothing in step 005 looks further in than
    # the colour-boundary fallback's inner 50 mm strip; a larger number is a
    # px count typed into a mm field, which would make the band the whole page.
    band = d.get("hole_band_mm")
    if band is not None:
        if isinstance(band, bool) or not isinstance(band, (int, float)):
            raise SystemExit(f"r000_issue: {path} clip.hole_band_mm must be a "
                             f"number of mm in from the inner frame edge, got "
                             f"{band!r}")
        if not 0 < band <= 50:
            raise SystemExit(f"r000_issue: {path} clip.hole_band_mm is {band}, "
                             f"must be > 0 and <= 50 mm -- at 0 or less there "
                             f"is no strip to search, and past 50 the strip is "
                             f"the page")
    cert = d.get("fold_cert_mm")
    if cert is not None:
        if (not isinstance(cert, list) or len(cert) != 2
                or any(isinstance(v, bool) or not isinstance(v, (int, float))
                       for v in cert)):
            raise SystemExit(f"r000_issue: {path} clip.fold_cert_mm must be "
                             f"[lo, hi], 2 numbers of mm in from the inner "
                             f"frame edge, got {cert!r}")
        if cert[0] >= cert[1]:
            raise SystemExit(f"r000_issue: {path} clip.fold_cert_mm is "
                             f"[{cert[0]}, {cert[1]}] -- lo must be < hi, or no "
                             f"fold can ever be certified")
        if cert[0] < 0 or cert[1] > 50:
            raise SystemExit(f"r000_issue: {path} clip.fold_cert_mm is "
                             f"[{cert[0]}, {cert[1]}], must lie within 0-50 mm "
                             f"of the inner frame edge")
    return Clip(h, float(d["y0_mm"]), float(d["tol_mm"]),
                None if band is None else float(band),
                None if cert is None else (float(cert[0]), float(cert[1])))

# ...and the ones that may simply be absent or null.  `colors` is the LEGACY
# spelling of the paper map: one measured profile for the whole issue, from
# before an issue was known to be printed on more than one stock.  It still
# loads, and it still means what it meant; an issue that carries `paper` must
# not carry it as well (load() refuses both) because the two would eventually
# disagree about which numbers graded a page.
OPTIONAL_KEYS = ("colors", "masters600", "clip")

# `kind` is editorial (it decides how the issue is titled and dated downstream),
# `binding` is mechanical: it selects which variant of step 005 runs, and the
# two variants cut the page apart in incompatible ways.  Both are checked
# against a closed set here, because a typo in `binding` would not fail -- it
# would quietly match neither variant, or worse, be read as the other one.
KINDS = ("monthly", "sonderheft")
BINDINGS = ("spread",   # the frame holds a clipped SPREAD  -> r005_masters_spread
            "sheet")    # the frame holds one loose SHEET   -> r005_masters_sheet
# In the owner's terms, which is how step 005 asks the question: "spread" is
# CLIP-BOUND -- A3 sheets held with clips, scanned as facing pairs -- and
# "sheet" is GLUE-BOUND -- A4 sheets torn off a glued spine, one per frame.
BINDING_PROSE = {
    "spread": "CLIP-BOUND -- A3 sheets held with clips. The frame holds a "
              "facing pair; the inner edge is the facing page's colour "
              "boundary, with the clip holes as the fallback, and the holes "
              "get inpainted.",
    "sheet":  "GLUE-BOUND -- A4 sheets torn off a glued spine. The frame holds "
              "one loose sheet; there is no facing page and no clip hole, and "
              "the inner edge is a torn fringe (verso) or a flush cut (recto).",
}

# --- the paper map -----------------------------------------------------------
# A magazine issue is not printed on one stock, and one white point cannot serve
# two.  W is the DENSITY REFERENCE of the separation -- d = -log10(rgb/W) -- so
# grading a good white sheet against a yellowed reference reports every light
# tone as carrying less ink than it does (highlights clamp to zero) and skews
# mid-tone hue, because each channel is normalised by a differently wrong
# number.  MEASURED on SH8601: the interior profile's W is 209 175 157, the
# yellowed 5th percentile of the interior sheet; the cover wrapper and the
# bound-in Zahlkarte are a white stock sitting 100+ levels of city-block
# distance from it.  See r005_masters_sheet.md, "Two papers, two profiles".
#
# So the descriptor carries TWO profiles and the list of pages on the good one:
#
#     "paper": { "high": null,                       # or a colors.txt path
#                "low":  ".../colors.txt",           # or null
#                "high_pages": [1, 2, 147, 148, 149, 150, 151, 152] }
#
# `null` means THE BUILT-IN ANCHOR SET -- r005's BUILTIN_ANCHORS, W 201 195 188
# with identity levels -- which is the right profile for clean white stock and
# is what the owner chose for SH8601's cover and card.  A path that does not
# exist is an ERROR rather than a fallback: the whole point of the map is that
# nothing gets graded against numbers nobody chose.
#
# `high_pages` is a LIST OF PAGE NUMBERS and not a measurement, deliberately.
# The paper mask cannot see the other stock at all (that is the same fact that
# makes the grade wrong there), so there is no measurement to defer to; the
# operator has the physical copy in hand and this is their answer, recorded.
PAPER_CLASSES = ("high", "low")
PAPER_KEYS = ("high", "low", "high_pages")
PAPER_PROSE = {
    "high": "HIGH quality -- white stock that was white when new: the folded "
            "cover wrapper, a bound-in card or insert, a glossy signature",
    "low":  "LOW quality -- the cheap interior stock, yellowish-grey from the "
            "start and browner now",
}

# --- the derived layout under <tmp>/ -----------------------------------------
# Step 005 writes the 600 dpi masters here and steps 010 and 145 read them.  ONE
# directory, whichever variant of 005 ran: that is the contract that lets the
# rest of the chain not care whether the scan was a spread or a sheet.
#
# NOTE -- this is `masters600`, not the `master600/final` that the retired
# scan2mrc used to produce.  The rename is deliberate: `final` meant "the last
# of scan2mrc's several master renderings", a distinction that no longer exists
# now that step 005 owns everything between the raw scan and r010's input.
MASTERS_SUBDIR = "masters600"

# ...with ONE escape hatch, `masters600` in the descriptor.  8609's masters were
# rendered years before step 005 existed and sit in the old scan2mrc layout at
# <tmp>/master600/final.  Re-rendering 176 pages to satisfy a directory name
# would be silly, and worse, it would make the "8609 is unchanged" gate compare
# new pixels against an old corpus -- the gate's whole point is that the pixels
# did NOT move.  So an issue may name the directory its masters already live in.
# New issues never set this; they get the derived path and step 005 fills it.

# The OCR working directory and everything in it.  OUT_DIR is a working
# directory -- json, digests, per-page tsv leftovers, two kinds of overlay --
# so the human-facing collections (review/, the reports) sit BESIDE it rather
# than inside it.
OCR_SUBDIR = "ocr"
OUT_SUBDIR = "out"        # per-page blocks, digests, overlays, article text
TRUTH_SUBDIR = "truth"    # the vision reading, ground truth for r020_evaluate
REVIEW_SUBDIR = "review"  # r020_collect's flat pNNN.png + pNNN.txt triage pile
REPORT_NAME = "report.jsonl"
WORST_NAME = "WORST.txt"
ARTICLES_NAME = "articles.json"
HYPHENS_NAME = "hyphens.json"

# Loaded descriptors, keyed by id.  Steps import each other freely (r030 pulls
# constants out of r020_classify, which pulls them out of r010), so the same
# descriptor is asked for several times per process; caching makes the repeats
# free and, more usefully, guarantees they all see the same object.
_CACHE = {}


class Paper:
    """Which stock each page is printed on, and the profile for each stock.

    Two classes and no more, because the question the operator can actually
    answer by looking at the copy is "is this the good paper or the cheap
    paper?".  A third stock in some future issue is a third class here, added
    with the measurement that showed it was needed -- not a per-page profile
    table, which is a question nobody can answer 152 times.
    """

    def __init__(self, profiles, high_pages):
        # {"high": path|None, "low": path|None} -- None IS an answer: it means
        # the built-in anchor set, which is what a clean white stock wants.
        self.profiles = dict(profiles)
        self.high_pages = frozenset(high_pages)

    def klass(self, page):
        """"high" or "low" for one printed page number."""
        return "high" if page in self.high_pages else "low"

    def profile(self, page):
        """The colors.txt that grades this page, or None for the built-ins."""
        return self.profiles[self.klass(page)]

    def pages_of(self, klass, page_range):
        return [p for p in page_range if self.klass(p) == klass]

    def __repr__(self):
        return (f"<Paper high={len(self.high_pages)}pp "
                f"high={self.profiles['high'] or 'built-in'} "
                f"low={self.profiles['low'] or 'built-in'}>")


def _paper(spec, path, pages):
    """Validate the descriptor's `paper` block into a Paper, or None if absent.

    Every failure is a SystemExit for the same reason the rest of this module's
    are: a paper map that is half-read grades part of the issue against numbers
    nobody chose, and the result looks like a page.
    """
    if spec is None:
        return None
    if not isinstance(spec, dict):
        raise SystemExit(f"r000_issue: {path} `paper` must be an object with "
                         f"{PAPER_KEYS}, not a {type(spec).__name__}")
    missing = [k for k in PAPER_KEYS if k not in spec]
    if missing:
        raise SystemExit(f"r000_issue: {path} `paper` is missing "
                         f"{', '.join(missing)} -- all three are one answer, "
                         f"and half of it grades some pages against a stock "
                         f"nobody named")
    unknown = [k for k in spec if k not in PAPER_KEYS]
    if unknown:
        raise SystemExit(f"r000_issue: {path} `paper` has unknown key(s) "
                         f"{', '.join(sorted(unknown))} -- expected "
                         f"{', '.join(PAPER_KEYS)}")
    profiles = {}
    for k in PAPER_CLASSES:
        v = spec[k]
        if v is None:                      # deliberate: the built-in anchors
            profiles[k] = None
            continue
        if not isinstance(v, str):
            raise SystemExit(f"r000_issue: {path} `paper.{k}` must be a path to "
                             f"a colors.txt or null (= the built-in anchors), "
                             f"not a {type(v).__name__}")
        if not os.path.exists(v):
            raise SystemExit(f"r000_issue: {path} `paper.{k}` names {v}, which "
                             f"does not exist. Write null to mean 'grade this "
                             f"class with the built-in anchors' -- a path that "
                             f"is not there would do exactly that SILENTLY, "
                             f"which is what this map exists to prevent")
        profiles[k] = v
    hp = spec["high_pages"]
    if not isinstance(hp, list) or any(isinstance(p, bool) or
                                       not isinstance(p, int) for p in hp):
        raise SystemExit(f"r000_issue: {path} `paper.high_pages` must be a list "
                         f"of printed page numbers, e.g. [1, 2, 147, 148]")
    out = [p for p in hp if not 1 <= p <= pages]
    if out:
        raise SystemExit(f"r000_issue: {path} `paper.high_pages` has "
                         f"{', '.join(str(p) for p in sorted(out))} outside "
                         f"1..{pages} -- page numbers are the PRINTED ones, "
                         f"1-based, cover counted as 1")
    dupes = sorted({p for p in hp if hp.count(p) > 1})
    if dupes:
        raise SystemExit(f"r000_issue: {path} `paper.high_pages` lists "
                         f"{', '.join(str(p) for p in dupes)} twice -- a "
                         f"duplicate usually means two edits of the same answer")
    return Paper(profiles, hp)


class Issue:
    """One issue's identity and every path derived from it.

    Attributes are plain strings and ints, deliberately: they are assigned
    straight to the SRC_DIR / OUT_DIR constants at the top of each step, and
    those must stay greppable as the paths they have always been.
    """

    def __init__(self, d, issue_dir):
        # --- straight out of the descriptor ---------------------------------
        self.id = d["id"]
        self.kind = d["kind"]              # "monthly" | "sonderheft"
        # An ANSWER, and None while it is unanswered: "spread" | "sheet".  It
        # picks the variant of step 005, i.e. the edge maths, and step 005 asks
        # for it rather than assuming one -- see ASK_KEYS.
        self.binding = d.get("binding")
        self.pages = int(d["pages"])       # printed pages, cover counted as 1
        self.pdf = d["pdf"]                # file name inside issue_dir
        self.scan_dir = d["scan_dir"]      # raw 2400 dpi scans, NNN.png -- THE input
        # 150 dpi thumbs the CHAIN derived from scan_dir, under tmp -- never a
        # thumb/ directory found beside the scans. See r000_orchestration.md,
        # "A thumb/ you FIND beside the scans is NOT an input": two different
        # generator scripts exist on the scan volume, they disagree on scale and
        # on filter, one skips files that already exist so a directory can be a
        # mixture, and r005's thresholds were measured on one of the two.
        self.thumb_150 = d["thumb_150"]    # 150 dpi thumbs of the same
        self.tmp = d["tmp"]                # the working directory, everything below

        # The paper map -- the other ANSWER, and None while it is unanswered.
        # Step 005 refuses to grade anything without it.
        self.paper = _paper(d.get("paper"), os.path.join(issue_dir,
                                                         DESCRIPTOR_NAME),
                            self.pages)

        # `colors` -- THE ISSUE'S OWN PAPER, kept as an attribute because that
        # is what the name has always meant and what every reader of it wants.
        # With a paper map it IS the low-quality profile: the cheap interior
        # stock is what "this issue's paper" refers to, and the good stock is
        # the exception the map names page by page.  Without one it is the
        # legacy single profile, unchanged: declared-but-absent is treated as
        # absent rather than as an error, because that profile is MEASURED off
        # the scans by a later hand -- the descriptor names where it will land,
        # and the grade uses its built-in anchors until it does.  (Inside a
        # `paper` block the same spelling is an error; see _paper.)
        if self.paper is not None:
            self.colors = self.paper.profiles["low"]
        else:
            colors = d.get("colors")
            # A RELATIVE path is resolved against the descriptor's own
            # directory, never against the caller's cwd.  Otherwise
            # "issues/8611/colors.txt" -- the spelling every rule shows --
            # resolves only when you happen to stand in the repo root, and
            # from rules/ it simply does not exist, which is indistinguishable
            # here from "not measured yet" and grades the whole issue with the
            # built-in anchors while the descriptor says otherwise.  8611 lost
            # a three-page gate run to exactly that.
            if colors and not os.path.isabs(colors):
                here = os.path.abspath(os.path.join(issue_dir, colors))
                root = os.path.abspath(os.path.join(REPO_ROOT, colors))
                colors = here if os.path.exists(here) else root
            self.colors = colors if colors and os.path.exists(colors) else None

        # `clip` -- THE BINDER CLIP THIS COPY WAS HELD IN, measured off this
        # issue's own scans.  Six hole positions in mm relative to hole 1, the
        # template's y in the frame, and the tolerance on that y.  Absent means
        # the built-in template, exactly as an absent `colors` means the
        # built-in anchors -- and for the same reason: it is measured by a
        # later hand, and the descriptor names where the answer will go.
        #
        # It is here rather than in r005_masters_spread.py because it is a fact
        # about ONE PHYSICAL COPY.  As a module constant it silently applied
        # 8610's clip to 8611, whose clip has holes 3 and 4 sitting 3.3 mm
        # higher -- same to 0.1 mm on every page, so a different clip or the
        # same one re-set.  Nothing failed; every page just fitted 4 of 6 holes
        # and got a worse fold.
        self.clip = _clip(d.get("clip"), os.path.join(issue_dir, DESCRIPTOR_NAME))

        # --- where the issue lives in the repo -------------------------------
        self.issue_dir = issue_dir
        self.descriptor = os.path.join(issue_dir, DESCRIPTOR_NAME)
        self.pdf_path = os.path.join(issue_dir, self.pdf)

        # --- the derived working layout --------------------------------------
        override = d.get("masters600")
        self.masters600 = override or os.path.join(self.tmp, MASTERS_SUBDIR)
        self.ocr_dir = os.path.join(self.tmp, OCR_SUBDIR)
        self.out_dir = os.path.join(self.ocr_dir, OUT_SUBDIR)
        self.truth_dir = os.path.join(self.ocr_dir, TRUTH_SUBDIR)
        self.review_dir = os.path.join(self.ocr_dir, REVIEW_SUBDIR)
        self.report = os.path.join(self.ocr_dir, REPORT_NAME)
        self.worst = os.path.join(self.ocr_dir, WORST_NAME)
        # The assembled issue is named after the issue, so two of them in one
        # tree cannot overwrite each other even by accident.
        self.issue_md = os.path.join(self.ocr_dir, self.id + ".md")
        self.articles_json = os.path.join(self.ocr_dir, ARTICLES_NAME)
        self.hyphen_cache = os.path.join(self.ocr_dir, HYPHENS_NAME)

    # HOW THIS ISSUE NAMES ITSELF, derived from the id and nothing else.
    #
    # MEASURED, 2026-11-03: every classification prompt in the chain told the
    # model it was reading "issue 9/September 1986" -- 8609's string, hardcoded
    # in r020_classify.py, r020_evaluate.py and r145_judge_figures.py, and
    # carried forward into all 448 of 8701's calls and every issue built since
    # 8609. The folio example in a prompt is there so the model recognises the
    # foot of the page; naming the wrong month hands a judgement step a wrong
    # fact on every page of every issue.
    #
    # It is derived rather than stored because it is not a measurement: for a
    # monthly the issue number IS the month, so the id already says it, and a
    # second copy in the descriptor could only disagree with the first.
    MONTHS_DE = ("Januar", "Februar", "März", "April", "Mai", "Juni", "Juli",
                 "August", "September", "Oktober", "November", "Dezember")

    @property
    def label(self):
        """'1/Januar 1987' for a monthly -- how the folio line names it.

        None for a Sonderheft: its foot does not print this form, and the
        prompts that use this must say nothing rather than invent one. An
        INVENTED folio example is the defect this property exists to fix, so
        guessing here would reintroduce it one level down.
        """
        if self.kind != "monthly":
            return None
        digits = "".join(c for c in self.id if c.isdigit())
        if len(digits) != 4:
            return None
        yy, mm = int(digits[:2]), int(digits[2:])
        if not 1 <= mm <= 12:
            return None
        return f"{mm}/{self.MONTHS_DE[mm - 1]} {1900 + yy}"

    @property
    def self_phrase(self):
        """How a PROMPT should introduce this issue to the model.

        A Sonderheft gets a true description instead of a fabricated issue
        number, for the reason given on `label`.
        """
        return (f"issue {self.label}" if self.label
                else "a Sonderheft (a themed special issue, not a monthly)")

    @property
    def folio_hint(self):
        """The folio line as a prompt should describe it, label or no label."""
        return (f'the folio line at the foot (page number, "Ausgabe'
                f' {self.label}")' if self.label else
                'the folio line at the foot (page number and issue line)')

    @property
    def page_range(self):
        """1..pages inclusive -- what every per-page sweep iterates.

        A property rather than a stored range so that `pages` stays the single
        statement of how long the issue is.
        """
        return range(1, self.pages + 1)

    def __repr__(self):
        return (f"<Issue {self.id} {self.kind}/{self.binding or '?binding'} "
                f"{self.pages}pp>")


def load(issue_id):
    """Read issues/<issue_id>/issue.json and return an Issue.

    Every failure here is fatal and loud.  A step that cannot say where its
    input is must not start: the alternative is a sweep that runs to completion
    against the wrong issue's masters and reports a number for it.
    """
    if issue_id in _CACHE:
        return _CACHE[issue_id]

    issue_dir = os.path.join(ISSUES_ROOT, issue_id)
    path = os.path.join(issue_dir, DESCRIPTOR_NAME)
    if not os.path.exists(path):
        raise SystemExit(f"r000_issue: no descriptor at {path} -- "
                         f"ISSUE = {issue_id!r} names an issue that has none")

    with open(path, encoding="utf-8") as fh:
        try:
            d = json.load(fh)
        except json.JSONDecodeError as e:
            raise SystemExit(f"r000_issue: {path} is not valid JSON: {e}")

    missing = [k for k in REQUIRED_KEYS if k not in d]
    if missing:
        raise SystemExit(f"r000_issue: {path} is missing {', '.join(missing)}")
    unknown = [k for k in d if k not in REQUIRED_KEYS and k not in ASK_KEYS
               and k not in OPTIONAL_KEYS]
    if unknown:
        raise SystemExit(f"r000_issue: {path} has unknown key(s) "
                         f"{', '.join(unknown)} -- a typo'd key is silently "
                         f"ignored otherwise")
    # The id is stated twice -- in the directory name and in the file -- so that
    # a descriptor copied to seed a new issue and then not edited is caught here
    # rather than by writing 152 pages of SH8601 into 8609's out/.
    if d["id"] != issue_id:
        raise SystemExit(f"r000_issue: {path} says id={d['id']!r} but sits in "
                         f"issues/{issue_id}/")
    if d["kind"] not in KINDS:
        raise SystemExit(f"r000_issue: {path} kind={d['kind']!r}, "
                         f"expected one of {KINDS}")
    # NEVER `/tmp/...` -- spell it `/private/tmp/...` (the same directory on
    # macOS, where /tmp is a symlink to it).  Leptonica's genPathname() rewrites
    # every path that begins with `/tmp/` to `$TMPDIR/...`, so tesseract cannot
    # open a work file that r010 wrote under /tmp: it reports "image file not
    # found", falls back to the bare filename in its cwd, and then reads the
    # file's own bytes as a list of image names.  MEASURED on 8610 with
    # tesseract 5.5.1 / leptonica 1.85.0: `/tmp/64er_8610/ocr/out/017_tess_work.png`
    # fails, `/private/tmp/64er_8610/ocr/out/017_tess_work.png` -- the same
    # inode -- reads 6943 characters.
    if d["tmp"].startswith("/tmp/"):
        raise SystemExit(f"r000_issue: {path} tmp={d['tmp']!r} begins with /tmp/ "
                         f"-- leptonica rewrites that prefix to $TMPDIR and "
                         f"tesseract then cannot open r010's work files. Spell "
                         f"it /private/tmp/... (the same directory).")
    # An ABSENT binding is not an error here -- it is the unanswered question
    # step 005 asks (see ASK_KEYS).  A binding that is present and wrong is,
    # because it would quietly select the other variant's edge maths.
    if d.get("binding") is not None and d["binding"] not in BINDINGS:
        raise SystemExit(f"r000_issue: {path} binding={d['binding']!r}, "
                         f"expected one of {BINDINGS} -- binding selects which "
                         f"variant of step 005 runs")
    # One spelling of the paper map per descriptor.  `colors` is the legacy
    # whole-issue form; `paper` supersedes it.  Both would eventually disagree,
    # and the disagreement would look like a stale master.
    if "paper" in d and "colors" in d:
        raise SystemExit(f"r000_issue: {path} carries BOTH `paper` and the "
                         f"legacy `colors`. `paper.low` is where this issue's "
                         f"own measured profile goes now; delete `colors`")

    iss = Issue(d, issue_dir)
    _CACHE[issue_id] = iss
    return iss


if __name__ == "__main__":
    # Not a step: running the module prints what a descriptor resolves to, which
    # is the fastest way to check a new issue before a sweep touches anything.
    import sys
    for name in (sys.argv[1:] or sorted(
            n for n in os.listdir(ISSUES_ROOT)
            if os.path.exists(os.path.join(ISSUES_ROOT, n, DESCRIPTOR_NAME)))):
        iss = load(name)
        print(iss)
        if iss.paper is None:
            print("    paper          (unanswered -- step 005 will ask)")
        else:
            for k in PAPER_CLASSES:
                pp = iss.paper.pages_of(k, iss.page_range)
                print(f"    paper {k:<8s} {len(pp):3d} pp  "
                      f"{iss.paper.profiles[k] or '(built-in anchors)'}")
        for key in ("descriptor", "scan_dir", "thumb_150", "tmp", "colors",
                    "masters600", "ocr_dir", "out_dir", "truth_dir",
                    "review_dir", "report", "worst", "issue_md",
                    "articles_json", "hyphen_cache", "pdf_path"):
            print(f"    {key:14s} {getattr(iss, key)}")
