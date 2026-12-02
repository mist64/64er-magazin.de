# 005 — Scan to 600 dpi master, SHEET variant

**Applies to:** all — but only where the descriptor says `"binding": "sheet"`.
A `"binding": "spread"` issue runs `r005_masters_spread` instead, and this
variant is then recorded in that issue's `LOG.md` as **not applicable —
binding**.

**Goal:** turn the raw ~2400 dpi scan of one loose sheet into the deskewed,
matted, graded **600 dpi masters** that `r010` OCRs and `r145` cuts figures
from. This is the first step of the chain; it owns everything between the
scanner and `r010`'s input.

**The thumbs are DERIVED, not found.** `thumb_150` points into `<tmp>`; a
`thumb/` directory sitting beside the scans is not an input and is not trusted
(r000, *A `thumb/` you FIND beside the scans is NOT an input*). Every threshold
below was measured on thumbs made with `magick -scale 6.25%` from a 2400 dpi
master -- byte-identical to the set beside the scans, verified on 8610 p050 and
8612 p002/p050/p150 -- and does not transfer to a set made any other way.


This is a **program step**: the orchestrator runs it, checks the exit status and
runs the Verification block below. There is no editorial judgement in it and
nothing to dispatch.

## The first action — TWO QUESTIONS, asked before anything is graded

Step 005 is the chain's first step, and **its first action is to ask**. Two
properties of the physical copy decide everything below; neither can be
recovered from the pixels; and guessing either produces a **plausible-looking
wrong result that nothing downstream can see**:

| question, in the owner's terms | descriptor key | what it decides |
|---|---|---|
| **How is this issue bound?** A3 sheets held with **clips**, or A4 sheets torn off a **glued** spine? | `binding` | the **edge maths** — which variant of step 005 runs |
| **Which pages are printed on which paper?** the good white stock, or the cheap interior stock? | `paper` | the **grade**, per page |

If the descriptor carries no answer, the step prints the question — both options
in one line each, the evidence for answering it, and the JSON to paste back —
and **exits non-zero having written nothing**. No scan is opened, no output
directory is made. `first_action()` runs before the page list is even parsed.

**This is the ONE thing step 005 refuses over.** Everything else — parity, skew
residual, page class, canvas fit, every number the grade reports — it publishes
and *notes*, because everything else is a defect of a page that a human can see
in the artefact it published (see *A failed page leaves nothing publishable
behind*). An unanswered question is not a page defect and not a measurement: it
is a decision only the owner can make, with the copy in hand.

The two questions are asked **together**, and they are asked **before the
variant is chosen** — they are questions about the *issue*, they are the same
two whichever variant ends up running, and a descriptor with no `binding` cannot
be routed to a variant at all. The `binding != "sheet"` check ("this issue
belongs to `r005_masters_spread`") is the second half of the same function, and
runs after them.

### What the step offers as evidence

For the paper question it measures both of these on the 150 dpi thumbs, about
0.1 s a page — cheap enough to print for the whole issue, so the question comes
with the means to answer it rather than as a bare demand:

- **which pages took the ink-vs-bed edge finder** — the fraction of the frame's
  rows/columns that this issue's paper white can see, below
  `FULLBLEED_PAPER_FRAC`. This is the strongest signal the step has, and it is
  **one-sided**: it finds pages whose stock the paper mask is *blind* to, which
  is the same fact that makes the grade wrong on them. A good stock the mask
  happens to see will not show up, which is why the answer is the owner's and
  not this measurement's.
- **each page's own white** — the `STOCK_PCT` percentile of its non-bed pixels,
  printed against the low profile's `W`. On SH8601 the eight non-interior pages
  read 240–250 across the board; the interior reads 217 192 179.

**THE EDGE-FINDER PRE-FILL IS ONE WITNESS AND THE WEAKEST OF THREE.** It is
one-sided, and it produces both misses and false positives:

- SH8603: it offered `[1]` where the answer was eight pages.
- SH8604: it offered `[1, 60]`, and p060 is an INTERIOR page printed under a
  full-page salmon tint — its own white is 200 169 154, the interior's.
- SH8605: it did not offer p198 AT ALL — the bound-in Zahlkarte, whose paper
  fraction is 0.116 against `FULLBLEED_PAPER_FRAC` 0.10. The own-white gap
  offered it, at dist 91. A card the paper mask happens to SEE is invisible to
  this witness, which is the whole of the one-sidedness above, now with a page
  number attached.

**THIS PARAGRAPH IS NOT FOR SHORTENING.** Three issues, three different ways for
the pre-fill to be wrong: too few, a false positive, and a miss of a page that
is physically a different stock. On SH8605 the warning is what caught p198
before the grade did — the rule earned its length, and a harvest that trims it
back to "the pre-fill is a guess" throws away the three cases that say how.

Two stronger witnesses, both free:

1. **The own-white gap.** Pool each page's own white and sort. The wrapper and
   any bound-in card sit far from the interior with a clear gap: SH8604 reads
   163 (136), 002 (125), 164-166 (91), 168 (90), 167 (85), then NOTHING until
   p016 at 20.

   **READ THE GAP, NOT THE ABSOLUTE NUMBERS**, because own-white is the sheet's
   **p90** measured against the pool's **p2** — so the interior baseline is
   whatever that pair gives on this issue, not zero. On SH8608 (`W 188 169 158`)
   the 600 dpi interior sits at **60-70**, which makes SH8604's figures above
   unusable as thresholds.

   **And the gap does not separate a printed-tint back cover from 2400 dpi
   interior colour.** MEASURED on SH8608: 002 157, 165 136, 166 134 (wrapper and
   card), then 164 99, 034 95, 025 94, 021 92, **163 87**, 010 80, 004 77,
   015 77, 001 57 — the back cover leaf 163/164 lands INSIDE the 2400 dpi
   interior band. No contradiction arose because the binding was already
   settled, but this witness would not have found it. Where a leaf sits in that band,
   only the owner's answer places it on the good stock.
2. **The scan resolution marks COLOUR, not stock.** The owner scans COLOUR
   pages at 2400 dpi and everything else at 600 (owner, 2026-10-06: *"several
   pages were color, for which i was using 2400 dpi. but you dont have to treat
   them differently other than through dpi"*). On SH8602, SH8603 and SH8604 the
   only colour pages WERE the wrapper and the card, so the witness looked like a
   stock marker and this rule used to say it was one. It is not: SH8605 has 24
   pages at 2400 dpi — the 8 good-stock pages AND 16 interior colour pages
   (006, 007, 017-021, 024-026, 028-030, 032-034), and taken as a stock marker
   the witness puts all 24 on the good stock. SH8608's scans read the same way
   before it was built: 12 at 2400 (001, 002, 163-166 wrapper, plus interior
   004, 010, 015, 021, 025, 034). **A colour interior page is `low` like any
   other; dpi is its only difference.** Print the per-page dpi beside each
   candidate, and read it as "this page is colour", never as "this page is on
   the good stock".

   **And not even quite that: read it as "the owner SAW colour here".** A page
   the owner's copy carries a felt-tip or highlighter MARKING on looks colour to
   the eye and so was scanned at 2400 — owner, priming SH8608: *"careful, some
   pages have manual color markings, these pages dont count as color!"* The
   marking is not the plate (r000, *WHAT WE PUBLISH IS THE ORIGINAL PRINTING
   PLATE, NOT THIS COPY*), so such a page is `low` stock AND bilevel; r006 has
   the plate-vs-hand table and the `FORCE_BILEVEL` consequence. For THIS step it
   changes nothing — the page was `low` either way — but it is the reason the
   witness must not be re-promoted to "2400 means colour" the next time it looks
   convenient.

   **AND THE WITNESS MISSES IN BOTH DIRECTIONS, so it is not the instrument for
   finding either colour or markings.** MEASURED on SH8608 by a census over all
   166 pages: five **600 dpi** pages carry genuine plate colour (009, 020, 026,
   031, 162), and the issue's one hand MARKING — green highlighter over three
   lines of p003 — is on a **600 dpi** page too, while all six of its 2400 dpi
   interior pages are real plate colour and none is a marking. So a marking is
   not a 2400 dpi phenomenon and the dpi witness will never point at one. Sweep
   for colour and for markings over EVERY page, independent of dpi; read dpi
   only as "the owner saw something here".

   **THAT CENSUS RUNS ON THE THUMBS, BEFORE ANY MASTER EXISTS.** This used to
   say "r006 has the measure" and stop, but r006's measure opens `masters600`
   and no master exists yet — the census is wanted this early because a marking
   goes to the owner with the binding and paper evidence. On the 150 dpi thumbs, cropped
   3-93 % x 4-96 % to stay off the bed and the prop: the fraction of pixels
   with chroma `max-min > 80`, then an OVERLAY montage of every page above
   0.015 %, attributing each hit PLATE / HAND / FOXING by eye. **A number
   cannot tell a highlighter from a logo** — SH8608's p003 marking scores
   0.80 % and its p162 rainbow logo 0.74 %. The overlay can.

   MEASURED on SH8606: chroma > 80 is 0.000 % on all 176 interior pages and
   4.7-19.1 % on the four wrapper pages; the chroma >= 60 tail (0.2-0.38 % on
   006, 009, 020, 022, 023, 120) is frame border plus halftone fringing in
   p009's dithered title art. No hand marking.

   **And know what this measure misses**, or it becomes another claim about a
   set nobody scoped: chroma > 80 finds saturated ink and saturated MARKINGS.
   It misses a pale printed tint — SH8608 p019's blue is chroma ~40 — and the
   bed at the frame edge fools it, which is where p162's 0.74 % came from.
   r006's classifier, on the A4 page with the edge band guarded, is the second
   pass and decides COLOUR. A **dark** hand mark neither of them finds: see
   r006, *AND A COLOUR CENSUS CANNOT FIND A DARK MARKING AT ALL*.

   **Read the dpi from the PNG header, not from `identify`.** These scans carry
   `pHYs` in pixels per METRE, and `identify -format '%x'` converts to pixels
   per CENTIMETRE: a 2400 dpi page prints `944.88`, a 600 dpi page `236.22`. A
   census written as `%x >= 2000` therefore matches NOTHING and reports zero
   colour pages without failing — measured here on SH8608. Walk the chunks
   instead, which also costs one read of 200 bytes a page rather than a decode
   of a 100 MB image:

   ```python
   import struct
   def dpi(path):                      # None if the file carries no pHYs
       with open(path, 'rb') as fh:
           fh.seek(8)
           while True:
               hdr = fh.read(8)
               if len(hdr) < 8: return None
               ln, typ = struct.unpack('>I4s', hdr)
               if typ == b'pHYs':
                   px, _, unit = struct.unpack('>IIB', fh.read(ln)[:9])
                   return round(px * 0.0254) if unit == 1 else None
               if typ in (b'IDAT', b'IEND'): return None
               fh.seek(ln + 4, 1)
   ```

   **And a 2400 dpi scan contaminates witness 1.** The same paper reads ~30
   city-block whiter at 2400 than at 600. Proved per LEAF on SH8605, where both
   sides are one physical sheet: 21/22 reads dist 29 on the 2400 side and 3 on
   the 600 side; 27/28 36 vs 2; 23/24 31 vs 4; 31/32 31 vs 9. So on a mixed-dpi
   issue the own-white gap has a second population at 27-39, and SH8605's cover
   p001 — whose "own white" is full-bleed art — lands at 41, INSIDE that band:
   sorted by distance alone it does not separate from the 2400 dpi interior
   pages. **Read the gap per dpi, and settle any page still in doubt against its
   leaf partner (n/n+1): one sheet of paper cannot be two stocks.** That is what
   settled p001, whose partner p002 reads 166.

**THE CODE DOES NOT DO THIS YET.** `r005_masters_sheet.py` pre-fills from the
edge finder alone (`from_ink = paper_frac < FULLBLEED_PAPER_FRAC`), which is
the one-sided witness described above. Until that changes, compute the
own-white gap and the per-page dpi BY HAND before accepting a pre-fill, and
treat what the program offers as one of three witnesses rather than as the
answer. Flagged rather than silently prescribed, because a rule that describes
behaviour the code does not have reads as a missing step rather than an error.

Pre-fill from the UNION of the own-white gap and the edge-finder set, print
the dpi beside each, and say which witness produced each page. A page named by
only the edge finder is a candidate to check, not an answer. The derivation is
recorded with its evidence regardless (*BINDING IS DERIVED FROM THE SCAN*).

The step pre-fills `high_pages` with what the edge-finder evidence points at and
says, in the output, that it is a guess to be checked against the copy. **That
pre-fill is the one-sided witness the paragraph above tells you not to trust**,
so read it as one of the three and not as the procedure — this sentence used to
sit here reading like the step's answer.

**MEASURE `colors.txt` BEFORE `r005_field.py` RUNS, not after.** The own-white gap is the
strongest of the three witnesses, and the figures the step prints come from
`ask_text()`, which needs `PAPER_RGB` / `LOW_GRADE` — i.e. a measured low
profile. A fresh issue has none, so without this the gap is computed against
the built-in `W` and compares the issue's pages to another issue's paper. The
measuring method is in `r005_masters_spread.md`; run it on this issue's own
interior first, then put the three witnesses to the owner together.

**BUT TAKE THAT RECIPE'S IMPORT FROM THIS VARIANT, NOT THAT ONE — AS WRITTEN IT
IS CIRCULAR.** It opens `import r005_masters_spread as R`, and that module
REFUSES TO LOAD while `binding` is absent (*"SH8608 has binding=None, not
'spread'"*), while `binding` is exactly what the derivation settles. So the rule
ordered a measurement before the binding was written through a recipe that
cannot run before it is, and SH8608 had to write its own script. The recipe needs only `R.ISS` and
`R.THUMB_DIR`, and **`r005_masters_sheet` imports fine with `binding` absent**,
so use this module:

```python
import r005_masters_sheet as R          # NOT _spread: that one refuses
```

and skip the owner's `high_pages` in the pool. Verified on SH8608 before its
binding was written: 124.8 M interior paper px, `p2 = [188 169 158]`, which is
the profile the builder had measured with its own script — same number, by a
recipe the rule can now actually hand over.

### The answer, recorded

```json
"binding": "sheet",
"paper": {
  "high": null,
  "low":  "/Users/mist/DNB/SH8601/master_2400/SH8601/colors.txt",
  "high_pages": [1, 2, 147, 148, 149, 150, 151, 152] }
```

`null` means **the built-in anchor set** (`BUILTIN_ANCHORS`, `W 201 195 188`,
identity levels) — not "missing". A path that does not exist is a **loud
error**, not a fallback: the whole point of the map is that nothing is graded
against numbers nobody chose. Validation lives in `r000_issue.py` and every
failure is a `SystemExit` — unknown key, wrong type, a page number outside
`1..pages`, a duplicate, or a descriptor carrying both `paper` and the legacy
`colors`.

SH8601's answer is above: **1, 2, 147, 148** (the folded A3 cover wrapper) and
**149–152** (the bound-in Zahlkarte) are high quality; the other 144 pages are
the interior stock.

### BUT "HIGH" IS ONE PROFILE, AND AN ISSUE MAY HAVE TWO HIGH STOCKS

`PAPER_CLASSES = ("high", "low")` and each class carries exactly **one**
profile. That is a real limit, not an omission to be worked around: an issue
whose good pages are two different stocks cannot be described by the map as it
stands.

SH11 is such an issue. Its eight `high_pages` are the cover leaf (1, 2, 183,
184) and four bound-in cards (179–182), and measured on 10 × 10 mm unprinted
windows they are not the same paper:

| | p2 of unprinted stock | city-block from the built-in `W 201 195 188` |
|---|---|---|
| cover leaf (002, 183) | 239 219 209, warm | 83 |
| cards (179–182) | 216 212 212, neutral | 56 |
| the two high stocks from each other | — | **33** |

(The interior `W 188 174 168` is 137 from the cover and 110 from the cards, so
the two of them being lumped together as "high" was always the smaller error.)

**So when the high side measures as two stocks, the choice put to the owner is
three-way, and the third option is a change to this map:** one built-in `W` for
all of them (`high` stays `null`); one measured `W` for all of them, and which
one is part of the question; or the class splits, which needs a code change.
**Do not quietly average the two** and do not present the first two as if they
were the whole choice — 33 apart is a number, and whether it is visible is the
owner's to see, which means a panel that puts one stock graded by the other
beside itself graded by its own.

### A PAGE WITH NO UNPRINTED WINDOW BORROWS ITS LEAF PARTNER'S W, AND SAYS SO

A full-bleed page has no paper to measure: every white area on it is printed
white, which carries ink. SH11's p001 and p184 are both such pages. Their `W`
can only come from the other side of the same physical leaf — p002 and p183 —
and that is sound, because it is one sheet of stock.

What is NOT sound is letting the borrowed number look measured. **Any panel,
table or log line carrying a borrowed `W` names the page it was borrowed from,
at the place the number appears.** A measured value and an inherited one must
not be indistinguishable to whoever is deciding from them; the inheritance is
an assumption about the leaf, and the owner may know the leaf is coated on one
side only.

### AND A MEASURED W CAN LOSE TO THE BUILT-IN ONE. SHOW BOTH, LET THE OWNER LOOK

The measurement tells you **what the stock is**. It does not tell you what to
grade with. The anchor is a decision, and it is the owner's, made with the copy
in hand.

SH11, 2026-12-02: both measured candidates lost. The panels put the built-in
`W 201 195 188` beside each stock's own 2nd-percentile white, at whole-page
scale and with the cards' blue tint at 100 %, and the owner ruled *"left looks
right"* — the built-in, on both the profile panel and the split panel.
`paper.high` stayed `null` and nothing was re-rendered.

The panel's own analysis had said the opposite in as many words: the built-in
`W` **is** the washout, the card tint sitting 72 from white where the measured
candidate put it at 96. That analysis was correct and it was not the answer.
A grade that measures closer to the stock can still look wrong, and the owner
had seen exactly the crop the number came from. **So never present a measured
candidate as the conclusion with the built-in as the thing it corrects.**
Present them as two readings of the same page, label which is which, and leave
the ranking empty.

Record the numbers anyway, in `issues/<ID>/reviewed/colour.txt`, including the
candidate that lost. The next issue's builder needs to find the measurement and
the ruling in the same place, and needs to see that measuring the paper is not
the same act as choosing the anchor.

### ORDER THE PANELS SO THE ELIMINATING QUESTION COMES FIRST

SH11's option set was three-way — built-in for all the high pages, one measured
`W` for all of them, or the high class split in two — and the panels were built
in that order by subject rather than by what each could settle. The profile
panel eliminated **both** measured candidates, which made the split panel moot
the moment it was answered: option C only ever mattered if a measured `W` were
being adopted.

The split panel was not wasted — it is the record of a question that will come
back on the next issue with two high stocks, and its asymmetry is a real finding
(graded with the other stock's `W`, the cover leaf moved 6.9 city-block and 13 %
of its pixels, the card **19.7 and 81 %** — the card is far more sensitive to
the cover's white than the reverse). But it cost a render of three pages plus
details to answer a question that was already closed.

**So ask first the question whose answer can close a branch**, and say in the
brief which branch each panel closes. Here that was simply: does anything
measured beat what we already ship?

## The two variants, and why the suffix is not an insertion

Step 005 exists in two **mutually exclusive** variants, chosen by the issue
descriptor's `binding` — which is **asked for** as the first action above, never
assumed. The field existed before the question did, and an absent or wrong value
selected the wrong edge maths in silence:

| variant | the frame holds | inner boundary |
|---|---|---|
| `r005_masters_spread` | a clipped **SPREAD** (8609, the monthlies) | facing-page colour boundary, clip holes as fallback, holes inpainted |
| `r005_masters_sheet` | one loose **SHEET** (SH8601) | the torn fringe: traced on a verso, a flush vertical cut on a recto |

**The suffix names the variant. It is not a step inserted after another one.**
This directory's history has suffixes (`9b`) as the symptom of bad numbering, so
it is worth saying plainly: these are alternatives at ONE step, exactly one of
them runs for a given issue, and neither is ever "005 then 005b". Both write
the same contract, `<tmp>/masters600/NNN.png`, and `r010` and `r145` read that
directory without knowing which variant filled it.

## What the paper actually is — measured, not assumed

SH8601's sheets were **torn off a glued spine**, one sheet per scan — 144 of
them A4 interior pages, and eight of them not (see *The eight pages that have no
paper to trace from*):

| | |
|---|---|
| residual skew | up to **1.08 deg** (`092`), typically 0.1–0.7 — the pages are NOT levelled |
| edge tilt AFTER levelling on the text | 0.14–1.12 deg — the sheet was guillotined at its own angle, so the paper edges are NOT parallel to the type |
| outer edge | guillotine-clean, straight, hard contrast against a near-black bed |
| inner edge | **torn** — a fringe of fibres standing proud of the paper body, wandering down the page |
| torn side | follows parity: a **verso** tears on the right, a **recto** on the left |
| beyond the sheet | black bed, and a saturated **yellow prop** further out |
| paper white | **uniform** across the sheet (a 3×3 grid of paper p90 varies by ≤4 levels) — no vignette to correct; the cast is global, R/B 1.163 |
| the other stock | the folded A3 **cover leaf** (001, 002, 147, 148) and the bound-in **Zahlkarte** (149–152) are a coated white, 100+ city-block from the interior's `W`. Neither the paper mask nor the grade's level lines describe them |

There are **no binder-clip holes and no neighbour page in frame**. The spread
variant's inner-boundary method has no input here and hole inpainting has
nothing to fill, which is why the two variants exist at all.

## Inputs

- the issue descriptor, `issues/<ISSUE>/issue.json`, read through
  `r000_issue.py` — `scan_dir`, `thumb_150`, `tmp`, `pages`, and the two
  **answers**, `binding` and `paper` (`paper.low` replaces the old whole-issue
  `colors`, which still loads for an issue that has not been migrated)
- one **field file per paper class**, beside that class's `colors.txt` —
  `field_low.txt`, `field_high.txt` — written by `r005_field.py`. A missing one
  is not an error: that class gets no flat-field correction and every stamp
  says so. See *The paper has not browned evenly*
- `tools/img/cmyk_reconstruction/target/release/cmyk_reconstruction`, built
  (`cargo build --release` in `tools/img/cmyk_reconstruction`)
- the ICC pair in `tools/img/`: `USWebCoatedSWOP.icc`, `AdobeRGB1998.icc`
- `magick` (ImageMagick 7)
- Python 3.11+ with `numpy`, `scipy`, `pillow` — use the repo venv
  (`.venv/bin/python`, CLAUDE.md). On this box `/usr/bin/python3`
  has all three

### Not every scan is 2400 dpi

The scan's resolution is READ per page from its PNG pHYs (`scan_dpi()`), and
the reduction to 600 follows from it: 4 at 2400, 1 at 600. SH8602's interior
(003–162) was scanned at 600 dpi and only its wrapper and card at 2400; the raw
TIFFs agree, so there is nothing higher to go back to. A 600 dpi page is
levelled, separated and graded at 600 and has **no `masters2400/NNN.png`**;
its `cmyk2400/NNN.tif` is the separation at 600, and its stamp says
`scan-dpi 600`. Measured on SH8602: the 2400 dpi path is pixel-identical to
the code before the change (p163); the 600 dpi path went from a 53 × 76 mm
trace to 209.2 × 296.9 mm (p050). Derive that issue's thumbs at
`150 / dpi`, i.e. `-scale 25%` for a 600 dpi master, not 6.25 %.

## Run

```bash
cd tools/img/scan2ocr/rules
PY=${PYTHON:-../../../../.venv/bin/python}   # the repo venv; never bare "$PY"
$PY r005_field.py                    # ONCE, first after binding is written
$PY r005_masters_sheet.py 6 41 56 92 # named pages

# EVERY PAGE -- AND FAN IT OUT, because the program has no pool of its own.
# `r005_masters_sheet.py` with no arguments is ONE serial process (no `lanes(`,
# no pool), while r000 requires every step that fans out over pages locally to
# size its lanes and forbids hardcoding a number.  Page order below is plain
# ascending, which is fine; on an issue with many 2400 dpi pages, feed THOSE
# first instead (19 GB is their peak, a 600 dpi page needs far less, so the big
# ones running early keeps the tail short).  Their list comes from the pHYs
# walk in witness 2 -- not from `identify -format '%x'`, which reports
# pixels per CENTIMETRE.
# TWO PASSES, SPLIT BY THE PAGE'S OWN dpi.  `lanes(19)` is one number for the
# whole issue and 19 GB is the 2400 dpi peak, so on a mixed issue it makes the
# 600 dpi pages -- most of the issue -- as serial as the big ones for no
# reason.  MEASURED on SH10, 2026-11-15, where 25 of 168 pages are at 2400:
# those 25 were 69 % of a 4 h sweep.
# `-P` IS THE LANE COUNT HERE, because this program has no pool: an inherited
# LANES does nothing unless it is passed to xargs, so spell it `${LANES:-...}`.
P24=$($PY -c 'import r000_issue; print(r000_issue.lanes(19))')     # 2400 dpi
P06=$($PY -c 'import r000_issue; print(r000_issue.lanes(3.5))')    # 600 dpi
# <list600> and <list2400> come from the pHYs walk in witness 2 -- NOT from
# `identify -format '%x'`, which reports pixels per CENTIMETRE.
printf '%s\n' <list600>  | OMP_NUM_THREADS=1 xargs -P "${LANES:-$P06}" -n 1 $PY r005_masters_sheet.py
printf '%s\n' <list2400> | OMP_NUM_THREADS=1 xargs -P "${LANES:-$P24}" -n 1 $PY r005_masters_sheet.py
```

**THE LANE PEAKS, MEASURED, because `lanes()` asks the caller for exactly this
number and a guess at it is the whole ballgame.** SH10, 2026-11-15, serial
timings from the masters600 mtimes: a **600 dpi page 31 s**, a **2400 dpi page
5 min 21 s to 8 min 37 s**. Resident peaks: **one 2400 dpi page 19-21 GB**;
**three 600 dpi lanes together 10.5 GB** and **two together 7.4 GB** — i.e.
**~3.5-3.7 GB a lane**, measured twice at different widths, which is why
`lanes(3.5)` above is a number and not a guess.

**And 3.5 was MEASURED only after a prediction of 2 was acted on.** Control
estimated "~6 GB for three lanes" from one page's figure; the real number was
10.5. What saved it was that the instruction carried a BOUND and not a point
estimate -- *if three lanes exceed ~10 GB together, drop to two and say so* --
so the builder measured 10.5 in the first 90 s and dropped to 2 lanes without
asking. State the cap, not the expectation (HARVEST: *hand over the
distribution, not its centre*).

**`$PY` is that line, in every fence in this file.** It is spelled relative to
the rules directory, so a fence that uses it `cd`s there first; pasted from
anywhere else it resolves four levels above the wrong place. `$PY` used to
appear in three fences here with no definition in any of them, so two of them
ran `- <<'PY'` as a command and the Verification block ran on the system python
(SH8605).

**`r005_field.py` runs first after the binding is written, once per issue** — FIRST of the
005 programs, not first of the step: it ends in `R.first_action()`, which
refuses an issue whose `binding` is not yet `sheet`, so it cannot run until the
derivation has written one (SH8608). It measures the
paper-yellowing field for each paper class — about 0.6 s a page on 28 lanes for
a 600 dpi issue, 119 s for SH8605's 192 interior pages. It writes
`field_<class>.txt` beside that class's `colors.txt` and nothing else. Run it
again only if the scans or the paper map change.

**IT IS NOT OPTIONAL, AND THIS RULE USED TO SAY IT WAS.** The sentence here
read *"Skipping it is not an error: every class then gets an identity field"* —
which is true of the PROGRAM (a class with no field file gets identity and the
stamp says so) and false of the STEP: **check 7a asserts that every paper class
has a field file**, so a build that skips this fails its own Verification with
`no field file for paper class 'low' -- run r005_field.py`. The two halves of
this rule disagreed, and the prose is the half a builder reads first (r000,
*WHEN A RULE'S HEADER AND ITS BODY DISAGREE*). The correction is ON by the
owner's decision of 2026-10-08 (`FIELD_CORRECTION = True`), and **the inner
pages are what it is for** — the cheap yellowed interior stock is the class that
browns, so `field_low.txt` is the one that is actually fitted.

A class that CANNOT support a fit still gets a file: fewer than
`FIELD_MIN_PAGES` = 24 pages of that class and `r005_field.py` writes an
IDENTITY field for it, by name, with its own digest. That is why a wrapper class
of 6 or 8 pages is not a problem and not a question — SH8605's `high` (8 pages)
came out identity `038549436824` while its `low` (192) was fitted
`59bbbe19fc02`. Running the program is what produces both; skipping it produces
neither.

**The repo venv, not `python3`** — CLAUDE.md requires it, and *Inputs* above
used to say "`/usr/bin/python3` has all three", which is a claim about one box.

**There is no per-issue knob in the program.** This said "the only per-issue
knob is `ISSUE = "SH8601"` at the top of the program"; the issue comes from
`ISSUE.txt` or `$ISSUE` through `r000_issue.py` (r000, *BEFORE ANYTHING
ELSE*), and the program reads it from there. A reader of r005 alone would
have edited the source to build their issue. No CLI
flags, no environment knobs beyond `$ISSUE` — every path is derived from the
descriptor. Page
numbers are positional purely so the work can be split across processes, exactly
as in `r010`.

~45 s per page SERIAL **on an all-600 dpi issue**, so ~2 h for 152 pages that
way; on `lanes(19)` — 9 on an idle box — a fraction of that. **A mixed issue is
a different sum and the 45 s does not describe it:** SH10 measured 31 s for a
600 dpi page and 5-9 MINUTES for a 2400 dpi one, so its 168 pages are ~4 h
serial, of which the 25 big pages are ~2 h 40. Deterministic and local: no model is
called, which is why fanning it out is free of the concurrency limits that
constrain the model-calling steps.

**After any change to this step, wipe `<tmp>/masters600` and start again from
page 1.** `r010`'s block ids and `r020`'s cache are keyed on the masters, and a
directory mixing two runs is not something any downstream check can see. **A new
field file is such a change** — it has a new `field-sha`, which is exactly how
Verification 7b finds the masters it did not make.

## Outputs

```
issues/<ID>/field_low.txt        the paper-yellowing field, per paper class
issues/<ID>/field_high.txt       ...beside that class's colors.txt  (r005_field.py)
<tmp>/masters600/NNN.png         the OCR master — r010 reads this   (the contract)
<tmp>/masters600/NNN.stamp.txt   which profile and which curve made that master
<tmp>/sheets600/NNN.png          the uncropped graded sheet
(NO figures600/ — see below)
<tmp>/cmyk2400/NNN.tif            the CMYK archival form, deflate-compressed
<tmp>/cmyk2400/NNN.colors.txt     the profile the separator was actually run with
<tmp>/debug600/NNN.png           the overlay: the four traced lines, in green
<tmp>/title_source_150.png       the cover crop for the owner  (see below)
```

## HAND THE OWNER THEIR TWO FILES NOW — and do not stop

Two of the four owner inputs are ready the moment this step is, and both
are work the owner does **by hand**. Owner, 2026-10-05: **as soon as either is
available, tell me and `open` it — and do not stop.** See r000, *An OWNER
DELIVERABLE is handed over the MOMENT it exists*.

```bash
cd tools/img/scan2ocr/rules
PY=${PYTHON:-../../../../.venv/bin/python}   # the repo venv; never bare "$PY"

# 1. the uncut, deskewed, colour-corrected 600 dpi pages -- for review
open "$TMPDIR_ISSUE/sheets600"

# 2. the 150 dpi cover crop, from which the owner makes issues/<ID>/title.png.
#    sheets600 is the graded sheet BEFORE the cut, so the crop comes off the
#    MASTER, which is the page: a plain /4 reduction of masters600/001.png.
"$PY" - <<'PYEOF'
import os
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
t = os.environ['TMPDIR_ISSUE']
src = f'{t}/a4600/001.png'          # binding=sheet; spread -> masters600/001.png
im = Image.open(src).convert('RGB')
w, h = im.size
W, H = round(w * .25), round(h * .25)
im.resize((W, H), Image.LANCZOS).save(f'{t}/title_source_150.png')
print(f'title_source_150.png  {W}x{H}  (25% of {src}, {w}x{h})')
PYEOF
open "$TMPDIR_ISSUE/title_source_150.png"
```

**Make the FILE, not a recipe.** SH8602 wrote the source master, the traced
page box, the target size and an export warning into its crop worklist and
produced no file, so the owner had to ask where it was. SH8603 produced
`title_source_150.png`, and that is the name.

**The cover comes from the SAME directory the PDF reads, reduced 25 %.** On a
`sheet` binding that is `a4600` (the A4 cut 005b makes), not `masters600` (the
traced-trim canvas, 5457×7181 on SH8604). `make_issue_pdf.sh` computes the
size it will accept as 25 % of `<A4>/001.png` and exits 1 on anything else.
Both `a4600` and a spread issue's `masters600` are 4961×7016, so the answer
is 1240×1754 today — as a consequence, not a constant. Compute it, and see
r006, *PIXEL SIZE DOES NOT PROVE A COVER WAS RETOUCHED*.

**On a sheet issue this means 005b must have run first**, since `a4600` is its
output. If you reach this hand-over before 005b, hand over `sheets600` now and
the cover crop when 005b finishes.

Then say, in one message: which directory holds the pages and how many, where
the title crop is, and that **nothing is blocked** — the chain is already on
the next step.

`<tmp>/masters600` is derived by `r000_issue.py`, because it is the contract the
rest of the chain depends on. The other three directories are this step's own
workings and are named in this step. `r010` and `r145` build their paths from
the page number, so the two sidecars sit beside the images they describe without
disturbing anything that counts files.

Every master is the **same size** — 231 × 304 mm at 600 dpi, 5457 × 7181 px —
because `r010`'s block geometry and `r145`'s figure crops share one coordinate
system. If each page had its own width, a block's page-fraction would mean
something different on every page. The traced page is anchored at its own
top-left **trim corner** and the shortfall is paper white.

The canvas is **derived** from the widest and tallest entry in `PAGE_CLASSES`,
not measured separately, so a page that passes the size gate cannot overflow it
— for **any** class, not only for A4. Two independent numbers there would
eventually disagree and truncate a page quietly; as it is, an overflow is
impossible and the step refuses one anyway rather than cropping. The price is
15 mm of extra fabricated white on the right of the 145 pages that are A4: the
cover leaf's fold flap has to fit, and a canvas per class would break the one
thing `r010` and `r145` rely on.

## The procedure

```
scan_dir/NNN.png
  -> measure skew on the 150 dpi THUMB (projection variance; scale-invariant)
  -> paper mask: distance from the profile's paper white
  -> is there enough paper here to trace from?          [picks the edge finder]
  -> check the torn side against parity                     [the parity gate]
  -> rotate to level, then RE-MEASURE the residual and assert it is ~0
  -> TRACE each page edge as a line, robustly:
       PAPER vs BED, 144 pages:
         clean edges  -> band MEDIANS of the per-row/col paper boundary
         verso fringe -> band 5th PERCENTILE of the per-row paper ends
         recto fringe -> NOT traced: one vertical line at p95 of the paper
                         starts plus ~1 mm
       INK vs BED, the 8 pages not printed on this issue's paper:
         all four edges -> band MEDIANS of the sheet's own boundary against
                           the bed, the sheet found as one connected region
  -> fill everything outside the traced page with paper white
  -> drop bed components that touch the frame AND lie mostly outside the page
  -> the traced page must match one of PAGE_CLASSES          [the size gate]
  -> separate to CMYK with tools/img/cmyk_reconstruction     [not reimplemented]
  -> ONE render off that ONE separation, UNCURVED (the curve was removed; see
     below -- there is no second render and nothing to compare against)
  -> masters600/NNN.png + NNN.stamp.txt, sheets600/NNN.png,
     cmyk2400/NNN.tif + NNN.colors.txt, debug600/NNN.png
```

### The fill: MIRROR the page into the band, do not paint a constant

**This is the older process's rule, ported here because it never was.** The
scan2mrc crop step fills a band that reaches the page border by **reflecting the
page's own pixels into it**, and only paints where reflection is not defensible.
Its two constants are the whole rule:

```
MIRROR_MAX_PX = 1200        # @2400 dpi = 12.7 mm
```

> *Beyond this distance from any known pixel, DO NOT MIRROR — fill with the
> page's own paper. Mirroring assumes the page plausibly continues just past the
> crop, which is true for a matte band. It is false for a large void: p003/p004
> are bound-in reply cards narrower than A4, so ~44% of the page has no sheet
> behind it at all, and reflecting there fabricates a mirrored copy of the card
> — which reads as real content and is worse than the black it replaced.*

And the fallback colour is **measured, not assumed**: the median of the KNOWN
pixels in the lightest quartile, per page, so a cream stock or a colour cast
fills with its own white rather than with 255.

**Both halves matter, and the second one is the one this chain gets wrong
today:** step 005 fills outside the traced page with the profile's `W` and the
A4 window pads with a literal `255`.

**Why SH8601 was NOT re-run to change this, measured rather than argued.** On
the delivered 150 dpi pages the fabricated strip is **0.0–1.4 mm**, and the real
graded paper immediately inside it sits at **p50 255, sd 2.3–4.8** — this
issue's grading already maps its paper to pure white, so a mirrored strip and a
painted strip differ by under three grey levels on a band a millimetre wide, and
the issue's 48 bilevel pages threshold both to the same white. Re-grading,
re-cutting and rebuilding a 152-page PDF for that is not worth it.

**It is worth it where the paper still has tone.** A matte or cream stock, a
band left by a deep cut into the fringe (this issue's deepest real cut is ~8 mm,
well inside the 12.7 mm cap), or any issue delivered without this issue's
aggressive white point will show a flat band against textured paper. Implement
the mirror there, with the cap and the measured-paper fallback, and record which
of the two filled each band.

### THE MASTER KEEPS THE PAPER'S OWN SIZE — A4 IS A DELIVERY CONVENTION

**DECIDED 2026-08 by the issue owner: keep.** `masters600/NNN.png` stays at
whatever the sheet physically measures; exact A4 is imposed later, by step 005b's
window, and only on what ships.

The question was whether to make the master itself exact A4 so every later step
inherits one geometry. It is tempting — it would remove a class of downstream
arithmetic — and it is wrong, for the same reason print typos stay: **the master
is the record of the paper.** SH8601's interior sheets run 209.2-212.1 x
296.0-298.6 mm, the cover leaf is 223 mm wide with its fold flap, and the
Zahlkarte is 144 x 205 mm. "This sheet measures 211.4 mm" is a fact about the
object; A4 is a decision about the delivery. Overwriting the first with the
second discards evidence to save arithmetic.

It would also have cost a re-run of r010, r020 and r030 on an issue already
verified — a real price for a change that improves nothing the reader sees.

### Why the edges are TRACED and not cropped to

Levelling the text leaves the paper edges tilted, so an axis-aligned crop
inscribed in the page gives up **0.5–3.6 mm per edge** (measured on 041, 056,
092). Cropping to the page was tried first and cost too much. So each edge
becomes a **line**, and everything outside it is filled with paper white.

**The fill IS fabrication, and it is deliberate and explicit:** the wedge outside
a traced edge is paper that the scan frame did not contain. It is stated here so
that nobody later reads a clean margin as evidence about the copy.

### Traps, each one paid for during the prototype

- **The rotation sign.** `scipy.ndimage.rotate` (which measures) and
  `PIL.Image.rotate` (which applies) turn in opposite directions. Getting the
  sign wrong **doubled** the skew on p056, to −1.28 deg, and every downstream
  geometry check still passed because nothing re-measured. The step therefore
  re-measures the residual on the levelled page and fails if it exceeds
  `SKEW_RESIDUAL_MAX`.
- **Per-column extremes are not an edge.** "The last paper row in this column"
  is dragged outward by a few paper-coloured pixels in the bed transition and
  left **3.8 mm of bed** at the foot of p056. Clean edges come from the band
  **median** of the boundary, which those few pixels cannot move; only the
  fringe uses a low percentile.
- **Rows that cross full-bleed art are not edge samples.** Their "last paper
  pixel" collapses hundreds of px inward, and unfiltered they tilted p056's
  traced fringe by **+2.56 deg**. Samples more than `TRACE_OUTLIER_MM` (12 mm)
  off the median are dropped before the bands are formed.
- **A recto's torn edge must not be traced.** On a verso the tear sits inside
  the frame and wanders, so it has to be traced. On a recto it is flush with the
  frame edge: a few px cut perfectly vertically is always enough, and a fitted
  line there fits noise — it claimed **+0.62 deg** on p041, where the true edge
  is the frame.
- **The prop is not paper, and a distance ball cannot say so.** City-block
  distance from paper white has no notion of hue, and the yellow prop under the
  sheet reads (237,205,111) on p006 — distance **104** from the current
  W(209,175,157) and **108** from the W as first found, i.e. *inside* a 110 ball
  either way. The foot trace then ran into the prop and left **7 mm of
  prop and bed shadow** standing at the bottom of the master; the prototype's
  own p006 output has the same 7 mm. The separating measurement is **G − B**:
  among pixels the distance test calls paper it is 11 at p50 and 22–26 at p99,
  and across the prop it is 99–107, so the threshold sits in the middle of a
  70-level gap. It must **not** be the looser test the prototype used for the
  bed flood (`R+G > 300 AND B < 160 AND bright`) — that also matches ordinary
  warm paper, (215,174,154) passes it, which cost nothing where it was used but
  takes 6 % of the sheet out of the paper mask if reused here.
- **…but the prop test belongs to the PAPER mask and nowhere else.** It was
  also OR-ed into the two BED masks — `find_sheet()`'s flood and the bed drop —
  and there the same false positives are not free. That mask decides what the
  SHEET IS: the flood runs in from the frame through everything bed-like, and
  whatever it fails to reach is the page. A test that also matches printed
  orange therefore hands the flood a road into the paper. **MEASURED on SH11
  p001**, the back cover: 109,566 px of its own orange ground (R 224 G 145
  B 57, G−B 85, against the test's G−B ≥ 50 and lum ≥ 120) in the last 25 mm
  alone were read as prop; the flood climbed the orange from the real bed at
  the trim, and the detected foot fell from a level 298.8 mm to 295.2 at
  x 140 mm, 279.0 at 160, 262.9 at 180 and 246.9 at 200. `trace()` dropped the
  worst as outliers and fitted a line through what was left, which is the
  −1.10 deg foot that sliced up to 3.3 mm of print off the fore-edge corner —
  the corner `title_source_150.png` is cut from. **A tighter prop test cannot
  fix it**: on SH09, the issue this rule was written on, `prop_mask` matches
  179 interior components totalling 958k px of printed ink against three
  frame-touching components totalling 2.9k px, R−G 38–86 for the ink against
  38–68 for the prop-like, the hues on top of each other. So the prop came out
  of both bed masks, and nothing is lost by it: the prop lies BEYOND the bed,
  it is its own component and never wins the largest-component test,
  `box_open()` is already there to stop a thin bridge annexing it (p151), and
  everything outside the traced page is filled with paper white regardless.
  A/B over all eight ink/bed pages, each levelled once and traced both ways:
  six identical to the last digit, p002 moved 0.08 mm, and p001's foot went
  from −1.10 to −0.06 deg with its right edge's worst error halved from 0.60
  to 0.34 mm. 074 and 077 were identical too, so neither was rescued.
- **And the backing is the prop's twin.** SH11's owner changed what lay under
  the sheet partway through the scan: pages 003–072 are on the black bed (foot
  5–35 DN), and from p126 the foot is a flat light **neutral grey**, 186 DN
  fading to 133. At p128 it reads (167,174,173) — city-block **26** from
  W(188,174,168), as deep inside the ball as the page's own margin. The foot
  trace ran to the bottom of the frame and **44 pages matched no page class**;
  the thumb-measured size spread went to 7.6 mm against an allowance of 10, on
  pages whose 600 dpi box was fine. No threshold reaches it from either side:
  `PAPER_DIST` cannot come down to 26 and still admit a lightly screened tint,
  and `BED_LUM` cannot come up to 186 without eating the print. The separating
  measurement is **R − B**, how *warm* a pixel is — the prop's test with a
  different channel pair. MEASURED over seven grey-foot thumbs, percentiles
  0.1 / 50 / 99.9: backing **−8 / −5 / −2**, paper **+12 / +25 / +44**. Nothing
  lives between, so the threshold sits in a 14-level gap.
- **And the test is a BAND on R − B, which is set at the bottom by a page that
  is not backing at all.** The first cut was `|R − G| ≤ 8 AND R − B ≤ 5`, taken
  from thumb medians, and it took **78.96 %** of p128's backing: part of the
  same backing is GREEN-tinted, and at 600 dpi its `|R − G|` runs 7 at p50 and
  **14 at p99.9**, so the rest fell back into the paper ball and seven more
  pages matched no page class. Widening `|R − G|` is worse, because that is the
  axis the bound-in **blue reply card** lives on — p180's stock reads `R − G`
  −27 at p50, and at a bound of 10 the paper/bed finder loses it (16 usable edge
  samples of 24 bands; 4 at 12). **A cool stock is not a backing.** `R − B`
  alone separates all three, p0.1 / p50 / p99.9: backing **−12 / −5 / +3**, card
  **−86 / −37 / +4**, paper **+12 / +25 / +44**. Hence
  `BACKING_COOL_MIN`/`BACKING_WARM_MAX`, closed at both ends: at −16 the card
  loses enough of its own near-neutral tail to land in a dead zone (paper
  fraction 0.1227, above `FULLBLEED_PAPER_FRAC` so it keeps the paper finder,
  with 6 usable edge samples to fit), and at −12 it reads 0.1394, the figure it
  traced through before any of this. MEASURED at 600 dpi over the eight
  grey-foot pages: **99.94–100 %** of the backing and **0.16–1.28 %** of paper,
  and the latter cannot move a box, because an edge sample needs a row that is
  `BODY_PAPER_FRAC` paper and the box is the min/max over rows.
  Verified on the scans: p126 traced 213.3 × 304.9 *uncropped sheet* before and
  209.3 × 297.4 *A4 sheet* after, while p010/p050/p090/p110 are unchanged to
  0.1 mm. **Keep the black bed under the sheet** — this is a scanning habit the
  tracer should not have to survive, and now does.
- **A bed flood must not eat a photo.** p006's board picture bleeds into the
  torn edge and connects to the bed through its own black chips; an
  unconstrained connectivity pass erased a third of it. A component is dropped
  only if **most of it lies outside** the traced page (`BED_OUTSIDE_FRAC`).
  **This paragraph used to end "A bed sliver is ~all outside; a photo is ~all
  inside." That is the assumption, and SH09 broke it — see the next section.**
  The fraction is per COMPONENT, so it is not a statement about the photo at
  all: it is a race between the photo and whatever it touches.

### AND ON SH09 THE BED WON THE RACE — THE DROP TOOK 2.79 % OF A PAGE

**A page-turn photograph is printed hard to the edge ON PURPOSE**, because it
continues on the facing page. So the one case the guard cannot survive is also
a case every magazine contains.

MEASURED on SH09 p030. The 1541's near-black chassis runs off the gutter, meets
the bed beyond the fold, and the two are **one component**. The bed half is the
larger, `outside/total > 0.5` holds, and `t.keep &= ~np.isin(lab, doomed)`
removes the whole of it — including **1716.5 mm² lying deep inside the traced
page**, which `process()` then writes as pure 255. The drive became a white
silhouette in `masters600`, in `a4600` and in the delivered PDF. `sheets600`,
written before the mask is applied, still holds it, which is why the owner's
crops are correct and the PDF was not, and why this surfaced as *"the PDF is
lighter than the master"* rather than as anything resembling its cause.

Two more in the same issue, and the second is the other half of the bug:

| page | removed inside | branch | what was lost |
|---|---|---|---|
| p030 | 1716.5 mm² | dark | the lead photo's chassis |
| p167 | 186.2 mm² | dark | an ad's olive ground, bleeding off the foot |
| p168 | 15.5 mm² | **prop** | yellow PRINT at the right bleed, read as the yellow prop |

**So `prop_mask` has the same hole as `lum < BED_LUM`.** Print that bleeds off
an edge can match what lies beyond it by colour just as easily as by darkness,
and `bedlike` is the union of both tests.

**And p031 was never safe either — it was lucky twice.** The drop would have
taken 2947.7 mm² from inside its box, 2552 of it the other half of that same
photograph. Before its yellowing repair the trace had failed and the whole
sheet was published, so the drop's result was discarded; after it,
`regrade_031.py` replaces `keep` with the hand box AFTER the drop runs, so it
is discarded again. **A correct page that is correct by accident will stop
being correct the first time somebody tidies the accident**, so say so beside
the override, not only here.

**THE FIX HAS TWO HALVES, AND THE SECOND IS NOT OPTIONAL.**

**Limit the drop's REACH, do not loosen its test.** The removal is legitimate
outside the traced page and in the fringe just inside the trim; it is never
legitimate deep in the page. Drop a doomed component's pixels that lie outside
`keep` or within a measured margin of it, and leave the rest. MEASURED on SH09,
and there is clean air between the two populations: every correct removal
inside the box is **≤ 12.6 mm²** and sits at the trim (p130 12.6, p001 14.1 at
the foot edge, p125 11.1, p017 8.0, p132 4.5, everything else under 2.5), while
the three defects are **15.5, 186.2 and 1716.5 mm²** reaching inward. **Choose
the predicate on DISTANCE from the traced box, not on area** — area is the
symptom and distance is the cause.

**MEASURED, and the number is `DEPTH_MAX_MM = 10`.** Over all 49 dropped
components that reach inside the line box anywhere in SH09: the deepest
legitimate one is p017's bed notch at the foot, **4.45 mm** (then p092 1.82,
p001 1.48, p132 1.48, p130 1.27, p125 0.51, the rest under 0.8), while the
defects reach **23.66 mm** (p167), **48.68 mm** (p030) and **64.5 mm** (p031,
latent). Ten sits in that gap with about 2.2× of margin either side.

**The test is PER COMPONENT, not per pixel.** A per-pixel depth cap would still
eat the outer 10 mm of a photograph that bleeds — p167's inside part has a
*median* depth of 5.3 mm. So: a doomed component whose inside part reaches more
than `DEPTH_MAX_MM` from the line box is **spared whole**; everything else about
the drop is unchanged, and the trim bed still goes.

**Area alone would not have worked**, which is why this paragraph once proposed
it: p168's prop bite is 15.3 mm² against a largest legitimate 13.8 mm² — a
margin of 1.5 mm², against a factor of five for depth on the dark branch.

**AND THE PROP BRANCH IS NOT SOLVED.** p168's bite is only 3.64 mm deep and is
not separable by depth from p017's 4.45 mm of real bed. No predicate defensible
on this data catches it without risking legitimate bed, and SH09 offers just two
prop samples (p018 0.34 mm legitimate, p168 3.64 mm defect) — too few to set a
number. It did not matter there only because the bite sits at master x 5158–5244
while the delivered window ends at 4961, so it never reached a published pixel.
**That is a window away from mattering**: record it as open, and if the prop
branch is ever to be fixed it wants a test on saturation shape, not on depth.

**And the step must SAY what it removed.** p030's stamp records nothing: 2.79 %
of the page was deleted in silence, and nothing downstream looks for a
pure-255 patch inside a picture — not the mixed PDF build, not the marks
census, which both read the damaged file and passed it. `t.dropped` counts
components and is not written out at all. The stamp must carry the area removed
INSIDE the traced box, per branch, and Verification must refuse past the
margin. See check 4b.

### Accepted loss, decided explicitly

Where the tear ran into the type area, those characters are gone. Accepted — it
is a fact about this copy, not a defect of this step.

### Known defect, closed by the prop fix

The prototype left a sliver of bed and prop in p092's corner, where two fitted
lines meet and the bed component read as mostly inside the page. Excluding the
prop from the paper mask moved the foot trace onto the real trim and the sliver
is gone. Re-measured after the profile was re-measured, over a 6 mm band inside
each traced edge: p092 reads 0.55 % at the top and 0.25 % at the foot, p041
1.0 % at the top, and every run of it sits **inside** the trim, on the printed
section banner and the footer rule. No bed, no prop — see Verification step 4.

### KNOWN DEFECT, OPEN — THE SKEW MASK MUST EXCLUDE THE BED

**A sheet much smaller than the scan frame is levelled on the bed's outline
instead of on its type.** `measure_skew` thresholds ink at
`mean - 0.4·std` over `SKEW_CROP`, which is the whole array it is handed; on a
small sheet most of that array is near-black bed, so the threshold lands inside
the bed and the projection score is scoring a rectangle, not baselines.

### THE BED IS BEHIND THE PAGE, SO IT CANNOT BE DETECTED INSIDE THE EDGE

OWNER, 2026-11-15: *"why does the bed correction bleed so far into the page,
EVER? the bed is behind the page, and the page has straight edges. we can
detect the bed on the other side of the edge only."*

He is right, and the code disagreed with him. `t.keep` is built geometrically
and correctly — per-row traced left/right, per-column top/bottom, the page as a
quadrilateral. Then the block that follows, "drop the bed that a line fit
cannot clear", labels every bed-coloured component touching the scan frame and,
where **more than half of a component lies outside the traced page**, deletes
**the whole component** — every pixel of it, at any depth inside the page.
There was no depth cap anywhere in the file.

MEASURED, SH10 p031: the M&T book ad's grey-blue tint panel (L 61, B−R 6.5) is
within a hair of the bed's own signature, runs to the fore edge and connects
through it to the bed outside. The bed beyond that edge over the full height
outweighs the panel, so the component was doomed and 1359.5 mm² of the panel
died **30.7 mm inside the page**, destroying the reversed text printed on it.

**The vote was never the right instrument.** It had been added after a real
near-miss — p006's board photo connects to the bed through its own black chips,
and an unconstrained flood erased a third of it — so the reach into the page
was already known, and was bounded by *how big the blob is* rather than by
*how far it goes*. A vote turns on how much bed happens to lie beyond the edge,
which says nothing about whether the pixels inside are print.

`BED_REACH_MM = 5.0`: a doomed component may delete pixels only within 5 mm of
the traced line. **The value is measured.** Over all 168 SH10 pages and 1,493
lost regions, the deepest genuine bed inside the page box is 3.4 mm (p147),
then 3.1 (151), 2.7 (143), 2.6 (145), 2.5 (149/088/001) — and that depth is
taken from the axis-aligned box, which lies at or outside the traced line, so
true depth past the line is no greater. The losses the cap exists for sit at
7.5 mm (p167) and 30.7 mm (p031). 5 mm separates them with 1.6 mm below and
2.5 mm above.

Tested four ways on a synthetic sheet at 031's real geometry (73 % of the
component outside, so genuinely doomed): the deep interior survives whole
(127,900/127,900 px), the near-edge band is still dropped whole
(31,941/31,941), a pure bed sliver poking 2 mm past the line still goes whole
(10,568/10,568), and the old code loses 159,841 px of page where the new code
loses 31,941. **The first run of that test was a false PASS** — the toy sheet
had too little bed outside the edge for the component to be doomed at all, so
nothing exercised the cap. A test that cannot reach the branch it is testing
reports PASS.

**AND THIS DOES NOT FIX A WRONG TRACE.** SH10 p002's white top band is not a
component at all: measured per 500 px column it is 0, 203, 174, 149, 123, 97,
71, 46, 20, 0 px deep — a straight line falling 25.8 px per 500, i.e. −2.95°.
That is the fitted top line itself, taken off an ink/bed edge where print runs
to the scan edge, and no cap on the bed drop touches it. Two different defects
with one symptom; the one that yields to a depth cap is the one whose lost
region is ragged, not linear.

### A REPAIR THAT WIDENS A KEEP MASK IS TESTED ON THE PIXELS IT WOULD NEWLY KEEP — BEFORE IT RUNS

Every repair here widens `keep` to stop the step erasing print, and the risk
runs the other way: p023's hand box restored a photograph AND admitted the bed,
needing a second repair the same evening for 125,512 px of gutter, fore-edge
and foot. So the question "does this box admit bed" has an answer BEFORE the
box is applied, and asking it then costs one pass over pixels that already
exist.

MEASURED on SH10 p002, 2026-11-15, over the exact 1,445,603 px that
`regrade_002.py` would newly keep — the box's top 400 rows and left 150
columns, where the pre-fix master is fabricated white:

| what the sheet holds there | px | reading |
|---|---|---|
| white (lum 255) | 923,145 | white for white, no change |
| dark (lum 11) | 404,275 | **B−R +1.0, blue-cast frac 0.008** |
| mid-tone (lum 119) | 118,183 | B−R −139 — the red print |

**The control is the same statistic on print the step already keeps**: rows
400–1200 give a blue-cast fraction of **0.008**, identical to the new pixels.
Bed carries the torn fringe's blue cast (B−R ≥ 12 on 85 % of strip mid-tones);
these pixels do not. **No bed is admitted.**

Two profiles finished it: the TOP is a 4 px (0.17 mm) light line at rows 0–3 —
the trimmed paper edge — with print from row 5 (lum 32, B−R −30), and
**r005b's window starts at y = 9, so rows 0–8 never ship anyway**; the LEFT is
print to the scan's edge with no bed column at all.

**Test before, not after.** Control asked for this check AFTER the regrade; the
builder ran it BEFORE, which is the same work and prevents the defect instead
of detecting it.

**AND THE SAME TEST IS WHAT CLEARED THE 0.5 mm CAP.** Cutting `BED_REACH_MM`
widens `keep` on every page at once, so the question "what exactly does this
newly keep" is the whole of the verification. MEASURED, 2026-11-16, by running
`level_and_trace` at 5.0 and 0.5 in the same frame with the trace asserted
identical (`tmp/fitres/gain.py`):

| page | newly kept | depth | restored lum / B−R | that page's bed | what it is |
|---|---|---|---|---|---|
| 031 | 112,847 px | 0.5–5.0 mm | 54.9 / −10.4 | 39.8 / −0.3 | the slate panel |
| 163 | 5,823 px | 0.5–4.97 mm | 49.7 / −25.0 | 33.9 / +1.3 | the olive field's dots |
| 001 | 2,566 px | 0.5–1.14 mm | 41.6 / −3.4 | 32.3 / +2.6 | **colour cannot say** |
| all other 165 | 0 px | — | — | — | byte-identical by sha256 |

Three things this says that the p002 measurement above does not:

**The reference is the page's own bed, not a constant.** Bed luminance runs
32.3 to 39.8 across three pages of one issue. A fixed threshold would have
called 001's restored pixels bed and 031's panel bed as well.

**Colour does not always separate, and the failure is quiet.** 001 is nine
luminance and six B−R from its own bed — not a separation. It was cleared
instead by the window: the pixels lie at sheet x 19–361 and r005b's window for
001 starts at x 383, so none of them ship. **Have the second question ready;
the first one will fail on some page.**

**Look at the crop before calling it.** `gain_031_look.png` settles in one
second what the table argues: the magenta carries the panel's halftone grain,
and the flat bed is plainly separate beside it. The before-half shows the
panel truncated at a straight edge, which is the defect in one picture.

### TWO PRINTED STRAIGHTS THAT AGREE ARE A SCAN ROTATION; TWO GROUPS THAT DISAGREE ARE THE PASTE-UP

The measurement that decides whether to level a page is not one angle, it is
**how many printed straights agree with each other.** MEASURED on SH10's
wrapper sheet, 2026-11-15, four pages by the same method:

| page | the straights | reading |
|---|---|---|
| **001** | the rule under `SONDERHEFT 10 … DM 14,-` **+0.58** (peak 19.8), the photo frame's top border **+0.54** (peak 28.4), whole-page red rows +0.54 | two independent straights agree within 0.04 — **a scan rotation, levelled at +0.56** |
| **002** | the `Funktion garantiert!` box top **+0.00** (peak 10.5), whole-page +0.02 — but the bottom-right coupon lines **+0.16** (peak 18.1) and the MACROTRON footer box **+0.18** (peak 8.6) | the minority pair agrees with ITSELF and disagrees with the page — **one block of the ad's own paste-up sitting ~0.17° off. NOT levelled** |
| 168 | all four frame edges turning the same way, +0.37 to +0.57 | **a rotation**, levelled at +0.44 |
| 167 | type level on edges running T +0.54 / B +0.58 | the TRIM is out of square, the print is not — **not levelled** |

**So: level the page only when straights from DIFFERENT PARTS of it agree.**
When a minority group agrees with itself, that group is crooked on the plate —
the magazine pasted it up that way — and rotating the page to straighten it
would tilt everything else. A paste-up block is the plate, and the plate stays.

**And a weak peak is not a reading.** 002's sweep said `+0.02` everywhere at
peaks of 1.4–2.8 before anyone measured a straight; 001's said `+0.00` at
`ink 3, filled 1.17 %`. Both were blindness. Quote the peak with the angle, or
the angle means nothing.

**AND ON A CYAN-ONLY CARD THE INK MASK SEES NOTHING AT ALL, WHICH IS WHY SH09
READ ALL FOUR AS TILTED.** MEASURED on SH10's own Zahlkarte, 2026-11-15: the
cards are printed in cyan alone, so a DARK-ink mask reads **0 % ink** and the
angle it returns describes nothing. Read on the **red channel**, where cyan is
dark, with a 0.04° sweep, and measure rows AND columns so the two can agree:

| page | rows | cols | verdict |
|---|---|---|---|
| 163 | +0.00 | +0.08 (peak 12–15) | level, left alone |
| 165 | 0.00 | 0.00 (peak 18–24) | level, left alone |
| 164 | **+0.32** | **+0.28** | a real tilt, overridden |
| 166 | **+0.20** | **+0.20** | a real tilt, overridden |

Check 3 agreed independently (+0.32, +0.18). **So only TWO of the four were
tilted on SH10, not all four** — and the SH09 table below, which found all four
off, was measured with a dark mask on the same cyan stock. Whether SH09's p163
and p165 were really rotated by the step or were another blind reading is now
open; the method to settle it is the red channel.

MEASURED, SH09, the bound-in Zahlkarte at p163–166 — a card filling about half
the frame. On the p164 thumb the ink threshold is 81.7, covering 49.5 % of the
crop, and 99.9 % of that ink is below lum 40. The result, read on the page box:

| page | the step's own line | the card, measured on its page box |
|---|---|---|
| p163 | `+0.54 -> -0.02` | **−0.48** — near 0 before the step, rotated off true BY the step |
| p164 | `-0.02 -> -0.02` | **+0.54** — measured blind, left alone, carries its own tilt |
| p165 | `+0.58 -> -0.02` | **−0.48** — as p163 |
| p166 | `-0.10 -> -0.10` | **+0.34** — as p164 |

**So the step both misses a tilt and introduces one, on neighbouring pages of
one physical card.** Where the bed's outline happens to read level the card's
own skew survives unmeasured; where it reads tilted the step rotates the card by
that amount. Four pages 0.3–0.6 deg out for two opposite reasons.

**Why it has not been fixed here:** the correction belongs in the step's mask —
build the ink mask inside the traced page, or inside the paper mask, rather than
over the whole frame — and that changes the geometry of every page of every
`sheet` issue. It was found with SH09's 005 already final and 010 run. Changing
it under a live build would mean a re-run of 005 could not reproduce the masters
beside it. **Do it before the next `sheet` binding starts, not during one.**

**What the delivered pages were judged on, and it is not the residual figure.**
0.3–0.6 deg sits inside this issue's 0.1–0.7 spread, but that spread is a
description of pages levelled on their own type and says nothing about a page
levelled on a bed. The test that matters for a reader is **whether the print is
parallel to the page's own trim**: a card rotated with its traced edges reads
straight, and absolute tilt against the canvas is invisible. Confirm parallelism
on every affected page before accepting one — on SH09 that was confirmed on
p163 and p164.

**Published pages are not re-made for this** (*published PDFs are not re-made*).
A `sheet` issue already out carries whatever its bed read.

**A PAGE WHOSE SKEW MEASUREMENT FAILS IS STILL LEVELLED ON ITS TYPE.** The
fallback is a hand override, not an unlevelled page. Leaving it is tempting
under a code freeze and it is wrong: the convention of this step is *level on
the type and let the trim fall where it falls* (*What the paper actually is* —
edge tilt after levelling runs 0.14–1.12 deg on this issue), so a page left
unlevelled is the only page in the issue not following it, created by a defect.
SH09's four card pages were corrected as a `reviewed/` override in the p031
shape, which leaves 005 frozen. Requirements, in order of what gets forgotten:

- take the angle from the orientation whose peakiness clears `SKEW_PEAK_MIN`,
  and **record which orientation it came from** — on the SH09 cards it was
  rot90 for p163/p165 and horizontal for p164/p166;
- **rotate the page in `a4600` AND in `masters600`.** Fixing one leaves the PDF
  image and the page image half a degree apart;
- **re-run 010 for those pages.** Blocks derived before the rotation are stale,
  and a text layer left at the old geometry misregisters by ~1.8 mm at the
  extremes of a 210 mm page;
- re-run Verification check 3 on them: page-box residual ≤0.1 deg **at check
  3's own scale**, which is `reduce(4)`, with peakiness NOT falling. The
  threshold is meaningless without the scale: `measure_skew`'s own docstring
  says the angle is scale-invariant and the MEASUREMENT is not, and the gap
  between a thumb and a full-resolution reading runs to 0.22 deg on this step's
  own measured examples (p116, and SH8606 p147 on a grade change alone). SH09's
  p165 finishes at 0.00 reduced and +0.12 full-resolution; that is agreement,
  not a miss. **Peakiness RISING is the confirmation** — all four SH09 cards
  roughly doubled it. Peakiness dropping means the rotation found the wrong
  axis; stop rather than accept it.

**Choose the override angle by peakiness, not by `measure_skew`'s refine.**
Sweep candidate corrections in 0.04 deg steps and take the one whose resulting
peak is highest. On SH09 that agreed with the reading on three cards and
corrected the fourth: p165's full-resolution refine said −0.44, which left
−0.12 residual at peak 25.93, against peak 50.81 at −0.56. The refine maximises
the projection score about a coarse guess; on a page the coarse guess was wrong
about, peakiness is the better discriminator. **This is the override path's
method only** — it is not a change to `measure_skew`, which runs on every page
and is not in question here.

**The override leaves EARLIER artefacts at the pre-levelling geometry**, and
that must be recorded page by page. `sheets600` and `cmyk2400` are not re-made,
so for an overridden page they hold the card as the bed read it. Two
consequences: the `sheet-box` recovery fallback in `r005_masters_sheet.py`
(correlating a master back against `sheets600`, good to 0.995+) does **not**
apply to those pages, and any later geometric comparison against `sheets600`
must exclude them or it will report the override as a defect. A grade
comparison is unaffected — rotation does not move glyph p50.

### A MEASUREMENT TAKEN ON A FABRICATED EDGE IS NOT A MEASUREMENT

The step's own log line reports four edge angles, and on a sheet smaller than
the frame some of those edges **are the frame**. SH09's cards sit at the canvas
origin — `x0=0, y0=0` — so their L and T "edges" describe the scanner, carry no
information about the card, and read as reassuringly near zero. An early reading
of the SH09 cards as "print parallel to the trim" came from exactly those two
columns; only R and B are the card.

This is the bed defect above, one step further out: in both cases a number that
looks like a measurement of the page is a measurement of the apparatus. **Before
believing an edge angle, check the edge is not at the canvas boundary** — the
`sheet-box` field in the stamp says where the traced page sat, and a 0 there is
the warning. The same test applies to any later check that reads edges.

## The eight pages that have no paper to trace from

Tracing by paper colour needs paper. **Measured over all 152 thumbs** — the
fraction of the frame's rows (and columns) that are more than `BODY_PAPER_FRAC`
paper, the smaller of the two, sorted:

```
001 0.000   002 0.001   147 0.001   148 0.015
150 0.018   151 0.024   149 0.026   152 0.027
--------------------------------------------- and then nothing until
067 0.167   079 0.181   007 0.247   006 0.317  ...  146 0.968
```

Eight pages, and a gap of 0.14 to the ninth. They are the folded **A3 cover
leaf** (001, 002, 147, 148) and the bound-in **Zahlkarte** (149–152).

The reason is not only full bleed — 148 has ordinary white margins. It is that
**neither is printed on this issue's paper**: the cover leaf and the card are a
coated white stock, and the profile's `W` (209 175 157) describes the interior's
yellowed sheet, so a coated white sits 100+ levels of city-block distance away
and the paper mask does not see it as paper at all.

For those eight the edge comes from **ink vs bed** instead: the bed is
near-black, uniform and connected to the frame; a printed sheet is not; and the
sheet is **one connected region touching nothing else**. Same `BED_LUM`, same
prop test, same `trace()` — what changes is only which mask the boundaries are
read off, and that all four edges are traced as clean ones (a cover leaf's inner
edge is a **fold**, not a tear, and the card was cut on all four sides).

**The switch is that measurement, not a page number.** A page number would be a
lie about *why* the page is different and would not survive a re-scan;
`FULLBLEED_PAPER_FRAC` sits at 0.10, in the middle of a gap five times its own
width.

The **grade** on those eight pages is a page number, and deliberately so: it
comes from the descriptor's `paper.high_pages`, which is the owner's answer and
not a measurement. There is nothing to defer to — the paper mask cannot see that
stock at all, which is the same fact that makes the grade wrong there. The two
are cross-checked every page: a page that takes the ink-vs-bed finder while the
map calls it `low` (or the reverse) gets a `PAPER MAP:` note in its log line and
in its stamp. A **note**, never a refusal — the map is the answer and this step
does not overrule it.

Two things had to be got right:

- **Fill the holes.** A photograph's own blacks are as dark as the bed. They are
  not connected to the frame, so they are holes in the sheet, and they are
  filled before the largest component is taken.
- **A one-pixel bridge is not part of a sheet.** On p151 the card connects to
  the lit top edge of the yellow prop through a **3 px strip** at the frame's
  left margin, and the traced foot then lands 94 mm below the card — a 205 mm
  card measured as 299. An opening of `SHEET_OPEN_MM` (1 mm) breaks every such
  bridge; measured on all eight pages, p151 is the only one whose traced size
  moves by more than 1 mm.

Where the sheet runs off the side of the frame the samples are a constant 0 (or
`w-1`) and the fitted line is that frame edge. That is the honest answer: the
scan does not contain the trim, so the traced width is a **lower bound** on the
leaf, not a measurement of it.

## The size gate — three classes, measured

A traced page must come out one of the sizes **this issue actually has**. A page
that matches none of them means a traced line ran away, and the fill would then
be eating type rather than bed.

| class | window | what lands there |
|---|---|---|
| **A4 sheet** | 210 × 297 ± 6 mm | the interior pages — 142 of the 144 that trace from paper land in 208.9–212.0 × 294.0–298.5 mm at thumb scale — and three of the four cover-leaf pages: 001 at 210.1 × 296.0, 147 at 215.0 × 296.0, 148 at 209.3 × 296.4 |
| **cover leaf** | 224 × 297 ± 7 mm | 002 at 223.2 × 295.7 |
| **Zahlkarte** | 146 × 205 ± 6 mm | 149–152 at 143.7 × 204.4, 144.1 × 204.6, 144.4 × 205.1, 144.5 × 203.5 |

**The cover is a folded A3 sheet**, so 001/002 and 147/148 are its two halves.
002 is the inside of the front half, and its scan holds the whole page **plus
~14 mm of the fold flap** — paper, part of this sheet, and kept. 001 and 147
have the same flap; their scan frames simply cut it off, which is why they
measure A4. The frame widths are 218.1 mm for 001 and 223.9 for 002, against
211.5–217.6 for the interior: it is the **frame** that is wider on those two
scans, and on both the sheet runs off the side of it.

**The Zahlkarte is a payment card** (Zahlkarte/Postüberweisung) printed blue on
a white card, bound into the back of the issue. It is an A5 leaf (148 × 210 mm)
with the frame cutting a few mm off two of its edges. It is genuinely not an A4
page and **not a defect**, so it passes as its own class rather than failing a
gate written for a different piece of paper.

The tolerance is per class because the evidence behind each is: ~145 pages for
A4, four for the card, one for the cover leaf. Two interior pages fall outside
every window — 007 and 117 — and both are trace failures rather than sizes this
issue has; see *Known outliers*.

### A SIZE IS NOT A SHAPE — the gate above cannot see a wedge

The size gate reads the traced box's **extent**, and an extent has no opinion
about whether the four lines that produced it form a rectangle. **MEASURED on
SH11 p180**, the bound-in Zahlkarte: the paper/bed tracer put the left line at
+3.08 deg and the right at −6.64, i.e. **9.72 deg out of parallel**, and the
wedge's own extent — 150.1 × 207.3 mm — sat comfortably inside the Zahlkarte
window above. The gate passed it, nothing else looked, and the published master
is a wedge: the right column of the order table (`= Gesamtpreis`) and the
vertical *Postscheck-Zahlkarte* line are cut away.

Why the tracer went wrong there is the backing's story again. The card is
printed blue on white and the owner graded it `paper 250 (own paper)`, so its
printed blue sits partly inside the paper ball — the card's bare paper is only
the white strip at its left — and the paper mask found an edge in the middle of
the printing. Its frame paper fraction, 0.139, is above `FULLBLEED_PAPER_FRAC`,
so it kept the paper finder. Forced to ink/bed it gives 149.7 × 207.6 mm with
every edge within 0.27 deg, which is the card.

So a trace is now checked for **parallelism** as well as size, and a wedge is
treated exactly like a box that matches no class — see `EDGE_DIVERGE_MAX` and
`trace_page()`. The bound is on OPPOSITE edges and never on one edge's tilt,
because a sheet's own tilt is real: it was guillotined at its own angle to the
TYPE the page is levelled on, 0.14–1.12 deg on SH8601, so a limit on a single
edge would fight the paper. A rectangle's opposite edges are parallel whatever
the guillotine did, and levelling is a rigid rotation that cannot change that.
Over SH11's 184 traced pages the widest divergence after p180 is 0.88 deg —
p001's folded cover-leaf foot — and no paper/bed page exceeds 0.66, so the two
populations do not touch and the bound is not fitted to a hair.

**And the step had already said so, in writing, and nothing acted on it.** p180
carried `PAPER MAP: the map calls this page HIGH quality, but the paper mask
sees 0.139 of the frame as this issue's own paper`. That note is the
cross-check between the owner's paper map and the photometry, and it was right.
It stays a note — the map is the answer and this step does not overrule it —
but a note that only a human can act on is exactly why the gate itself had to
learn the shape.

## The grade — call the converter, render twice

The separation is **not reimplemented here**.
`tools/img/cmyk_reconstruction` already does the hard part and `colors.txt` was
written for it: 8 RGB anchors (W C M Y R G B K) plus 4 per-ink level lines. It
works in the DENSITY domain — `d = -log10(rgb/W)`, six polynomial features, a
least-squares solve against the seven ink targets, then full GCR
(`K = min(C,M,Y)`, subtracted from each). Because the paper white is the density
reference, the scan's global R/B 1.163 cast falls out for free.

```
cmyk_reconstruction --colors <profile> <in.png> <out.tiff>
magick <out.tiff> -profile USWebCoatedSWOP.icc -profile AdobeRGB1998.icc <rgb.png>
```

### Two papers, two profiles

**One white point cannot serve two stocks.** `W` is the *density reference*:
`d = -log10(rgb/W)`. Grade a good white sheet against a profile measured off
yellowed paper and every light tone is reported as carrying **less ink than it
does** — highlights clamp to zero — and mid-tone hue skews, because each channel
is normalised by a differently wrong number.

SH8601 was graded end to end with one profile, measured off the **interior**
stock: `W 209 175 157` with `LC 5 100 / LM 4 100 / LY 5 100 / LK 3 100`. That
white point is the *yellowed 5th percentile* of the interior paper and was
chosen to stop yellow corners — the right answer for 144 pages and the wrong one
for the other eight. Measured on p151, the white Zahlkarte, under that profile:
**ink kept 0.36, dark contrast 91**, on a master that is excellent by eye. The
step already said so in every log line; what it could not do was fix it, and the
note in the code said the fix was *a second measured profile for that stock — a
decision, not a looser constant here*.

**That decision was taken.** The descriptor names a profile per paper class and
`grade_for(page)` picks it per page:

| class | what it is | profile |
|---|---|---|
| `high` | white stock that was white when new — the folded cover wrapper, a bound-in card or insert | the **built-in anchor set**: `W 201 195 188, C 38 140 165, M 192 37 66, Y 201 159 61, K 16 17 17` and its overprints, with **identity levels** |
| `low` | the cheap interior stock, yellowish-grey from the start and browner now | this issue's **measured** `colors.txt` |

**For a NEW issue, measure it** — the procedure lives in
`r005_masters_spread.md`, *The profile is MEASURED for this issue's paper*
(pool the interior thumbs, take the low percentile per channel) and the result
goes to `issues/<ID>/colors.txt`. This rule used to say only that the file is
"measured" and then point at SH8601's existing one, so a new issue had nowhere
to look; SH8602 had to take the method from the spread rule.

The built-in anchors are the eight the old separation compiled in, copied into
`BUILTIN_ANCHORS` rather than imported (`scan2mrc` is retired and `scan2ocr` must
not reference it). They are not a fallback here — they *are* the high-quality
paper's profile, by the owner's decision: `W 201 195 188` is a white sheet, which
is what a cover wrapper and a card are. The levels stay the identity because
nobody has measured that stock; a level line is a per-ink contrast decision that
must be measured, not guessed. Either class may name a `colors.txt` of its own
once one is measured — `"high": null` is an answer, not a gap.

**The paper mask is a different question with a different answer.** It uses the
**low** class's `W` on every page, including the high-quality ones, because its
job is to find *this issue's own paper* against the bed and to notice the pages
that are not on it — which is exactly what the ink-vs-bed switch reads. A mask
that could see both stocks would see no difference between them and the switch
would have nothing to switch on.

An issue whose descriptor has no `paper` map is not graded at all: see *The
first action*. **That is not the same as a descriptor that is incomplete on
purpose.** r000's first action describes exactly that state — `binding` written and
`paper` still absent — and `first_action()` handles it by
asking only the unanswered key. So "no `paper` map" here means an issue that
will never have one, not an issue that has not got there yet; do not read it as
a reason to invent one before the derivation has run. The legacy whole-issue `colors` key still loads, for an issue not
yet migrated, and means what it always meant.

### One separation, two renders

The two consumers want different images, so both come off **one** separation:

| render | for | wants |
|---|---|---|
| `masters600/NNN.png` | `r010` OCR, `r145` figure cuts | the straight ICC render, **uncurved**. It was to carry a black-point curve for the OCR's sake; `undo_gcr()` fixes the problem the curve existed for, at the source, so there is nothing left for it to do — and one render serves both readers |
| ~~`figures600/NNN.png`~~ | — | **DOES NOT EXIST.** The code writes no `figures600` and has no `OUT_FIGURE`; this row described a second, UNCURVED render that was to feed the figure cuts. **It is void because THE CURVE ITSELF WAS REMOVED** (`r005_masters_sheet.py`: "there is no OCR contrast curve, and that is deliberate"; every stamp reads "ONE master, uncurved"). So there is one render and nothing to compare it against. MEASURED on SH8603: `sheets600` and `masters600` give the same glyph p50 (21/24/19/20 on 050/100/120/150) — because NEITHER is curved, not because both are. Reported on SH8602, reported again on SH8603, harvested 2026-10-05, corrected 2026-10-05 after SH8604 caught the inverted reading. |

**And checks 4 and 6 read `masters600`, not `sheets600`.** `sheets600` is the
UNCROPPED sheet and is offset from the master by the stamp's `sheet-box`
(SH8604 p041: offset `40 5`, 5071x7188 against the master's 5457x7181), so
slicing `[:ph, :pw]` off it reads the wrong region. The master is the canvas
every band in these checks is expressed in.

Ink at ~66 is not a bug, it is honesty: 100 % SWOP black is not RGB 0, and
tesseract binarises, so it does not need to be.

### THERE IS NO BLACK-POINT CURVE — the sections that described one are gone

This rule used to carry three of them: *The curve is one issue-wide constant*
with its `-level 30%,100%` arithmetic, the 30 %-chosen-on-the-worst-page table,
and *And the figure render must not have it*. **All three described code that
no longer exists** (`r005_masters_sheet.py`, *there is no OCR contrast curve,
and that is deliberate*): the curve was there to fix contrast that GCR had
flattened, `undo_gcr()` now fixes that at the source, and a curve on the OCR
master would be a curve on the only master `r145` has to cut figures from.
Every stamp reads `render ONE master, uncurved`.

They are deleted rather than left with a note, because a rule that describes a
transfer function nobody applies invites the next build to look for it — and
because this is the third issue to report them (SH8602, SH8603, SH8604). The
numbers are in the commit history if a curve is ever wanted again.

**Verification 6 goes with them.** It compared the curved master against the
uncurved figure render; neither term exists, so it measured nothing and read
as a passing check. If a contrast check is wanted, it is "glyph p50 on
`masters600`", one render, no comparison.

### THE LEVELS ARE NOT TRUSTED, THEY ARE PROVEN

SH8601's `colors.txt` as written has `LK 90 95`, which maps K's 229–242 window
onto the full range: ordinary black text falls **below** the low point and is
clipped toward zero ink, and 93 % of the page snaps to pure white. The result
still looks like a page, which is what makes it dangerous — nothing downstream
can tell a washed-out master from a clean one.

So the grade is measured against the ungraded page it came from, and the step
**fails the page** rather than publishing it. Two independent checks:

| check | measured on p056 |
|---|---|
| the graded page must keep `GRADE_INK_KEEP` (0.70) of the scan's ink | ungraded 17.1 % inked; levels neutralised keeps 15.3 % (0.90), `colors.txt` as written keeps 5.7 % (**0.34**) |
| the darkest ink's p50 must sit `MIN_INK_CONTRAST` (120) below paper white | 201 with the levels neutralised, 162 with them as written |

The level lines have since been re-measured (`LC 5 100 / LM 4 100 / LY 5 100 /
LK 3 100`, against a re-measured white point `W 209 175 157`), and both checks
now pass on every page that is printed on this issue's paper. The profile as
first found is kept beside the current one as `colors_asfound.txt`; do not
neutralise the levels to get past a failure — re-measure them and re-run.

**Both checks are statements about the level lines, and the level lines were
measured on this issue's paper.** They cannot judge a page that is not printed
on it, because the two sides of the ratio then use two different papers: the raw
side measures ink as a distance from the *sheet's own* white (`STOCK_PCT`) and
the graded side from what the profile's `W` grades to. Measured on p149: the
card's pale cyan field sits 52 city-block from its own stock — ink, by the raw
test — and grades to 254, because relative to a `W` that is yellower and darker
than this card it has almost no density. The ratio reads **0.31** and the master
is, by eye, excellent: crisp blue type, the pale field gone to paper.

That was the state of it while **one** profile graded the whole issue. With the
paper map both sides of the ratio use the same paper on every page, because
every page is graded with its own stock's profile — see *Two papers, two
profiles*. The numbers still **report and never gate**: a gate on ink-keep
failed 10 of 152 pages on the first full sweep and was wrong on all 10 (they
were the issue's most tint-heavy pages, and a screened tint demodulating into a
flat fill is the pipeline working, not ink loss). Both numbers go in every log
line, because the failure they were built for — the old `LK 90 95` turning black
type into blank paper — is loud enough for a human to see in a thumbnail.

### The paper has not browned evenly — the flat-field correction

**The grade has one white point and the paper has many.** `W` is the density
reference, `d = -log10(rgb/W)`, so the same number is the reference at the page
centre and 2 mm from the trim. MEASURED on SH8605, on 190 of its 192 interior
pages, on the **raw** levelled scans: the clean substrate needs these gains to
read as the same paper as that page's own centre —

| distance from the edge | gutter | fore | top | bottom |
|---|---|---|---|---|
| 2 mm | R 1.025 G 1.063 B 1.074 | 1.052 / 1.147 / 1.186 | 1.044 / 1.169 / 1.226 | 1.036 / 1.229 / 1.340 |
| 12 mm | 1.004 / 1.024 / 1.037 | 1.005 / 1.030 / 1.043 | 1.011 / 1.059 / 1.081 | 1.019 / 1.111 / 1.152 |
| 50 mm | 1.004 / 1.010 / 1.012 | 1.005 / 1.005 / 1.005 | 1.002 / 1.003 / 1.004 | 1.000 / 1.005 / 1.008 |

*(SH8605's `low` class, 190 pages, `field_low.txt`.)*

A third of a stop of blue at the foot of the sheet, nothing at the centre, and
`R` almost flat. Three channels moving by different amounts is the signature of
**yellowing** — a scanner vignette is grey and moves all three together.

So the page is flattened **before** the separation, and the grade then works on
a page whose paper is one colour everywhere, which is what it has always
assumed. `r005_field.py` measures the field; this step reads it and applies it.
`r005_field.py`'s own docstring is the method and carries the measurements
behind each of its five decisions; the short version is:

1. **Measured on the raw scans, never on the graded page.** The grade clips
   66–84 % of each page to pure 255; the signal is not attenuated there, it is
   gone.
2. **Anchored on each page's own traced box.** The registered A4 window is
   placed on the 64'er wordmark, and the paper's own edge wanders over an
   **11.0 mm** range inside it — wider than the whole steep part of the field.
   This was the single biggest error in the first pass.
3. **The ink is regressed out as a covariate, not filtered out.** Within one
   page, "distance from the trim" and "inside the text block" are nearly the
   same variable, and the ink really does darken the paper around it: holding
   the block position exactly constant and comparing the pages where that block
   carries ink against the pages where it is clean, the paper level falls
   −0.70 DN at 7–12 % coverage, −2.02 at 12–20 %, −3.56 at 20–30 %, −14.12 above
   45 %. **No percentile removes it** (−3.85 at p85, −3.77 at p95, −3.78 at p98,
   −3.65 taken inside the ink-free population only): the first pass blamed the
   selector and was wrong. So `log paper = c + page + v_row + h_col + b(ink)`
   with `b` non-parametric, and the field is read at `b(ink = 0)` — clean
   substrate.
4. **Separable and monotone**: `log gain = gx(x) + gy(y)`, four half-profiles
   (gutter, fore, top, bottom), each non-decreasing outward from the page centre
   and exactly 0 there. Monotone because browning is a diffusion front from an
   edge and cannot contain a bright ring; a free fit grows one out of the ink
   collinearity above. The constraint costs: whole-page mean |residual| rises
   from 0.60/0.50/0.48 DN (free additive fit) to 2.07/1.18/0.93 (monotone), paid
   in the corners where the separable product over-predicts the browning by
   2–4 DN. Worth paying rather than inventing a ring.
5. **Mirrored by parity** at application time — an odd page is a recto (fore
   edge right), an even page a verso.
6. **The `page` term of that same fit is kept**, as one scalar per page per
   channel — see the next section.

#### Two terms: the shape within a page, and the page's own level

The four profiles are the **shape** of the browning, and one shape serves the
whole class. For its first two issues that was the whole correction: `polish4`
estimated a page factor beside the positional ones — it has to, or a page that
is browner overall bends the shape — and `fit_class()` **threw it away**. So
the field flattened every page about **its own** level and left the pages still
disagreeing with each other.

**The front of a magazine is browner than its middle.** Air and light reach the
outside of the stack. MEASURED over all 346 pages of SH8606 and SH8608, the raw
paper cast (R − B) of the first ~15 % of the book against the middle:

| | raw scans, front − middle | surviving into the masters, profiles only |
|---|---|---|
| SH8606 | **+2.64 DN** | +1.88 |
| SH8608 | **+2.47 DN** | +1.14 |

A shape cannot say *how much*, so 30–55 % of it was all the profiles could
remove. The field file therefore also carries one line per page —

```
page-gain NNN R G B
```

— in the same linear-gain convention as the `gain` lines, and
`FlatField.apply()` multiplies that page's scalar in on top of the profiles,
through the same `FIELD_ALPHA`. Because the affine map's fixed point is the
page's own measured `Pc`, a gain of *g* lifts that page's paper to `Pc·g` to
first order: the page is moved onto the class's level, which is what the one
white point in the grade has always assumed.

**The class's MEDIAN page is 1.0 by construction**, and that normalisation is
not cosmetic. This term must move the pages *relative to each other* and must
not touch the class's overall level: the level is the grade's job, it is
anchored on the measured white point, and a field that quietly shifted it would
be a tone change nothing downstream could attribute. It follows that the
per-page term **cannot** fix a class whose interior sits at the wrong level
overall — that is the grade under-lifting a darker stock, a separate defect.

**A page with no `page-gain` line of its own gets the profiles alone**, exactly
as before this term existed: a page the fit rejected, a page outside the fitted
set, and every field file written before these lines. All three are the same
statement — nobody measured this page's level — and the lines are emitted only
when there are any, so an older field file's `field-sha` is unchanged by the
addition. A field file that *does* carry them is legitimately a different field
and gets a different digest, so a class that gains them has every master of
that class to rebuild.

#### MEASURED, AND IT IS 89 % NOT BROWNING — do not ship a re-fitted field without reading this

The term was carried through and then measured, on SH8608's `low` class refitted
over its 158 fittable pages against the **158 existing stamps' own `Pc`** — each
page's raw centre paper, measured by the production code before this term
existed. It is a real per-page measurement: `corr(log page-gain, −log Pc)` is
**+0.76 / +0.82 / +0.86** in R/G/B. What it is *not* is browning.

**Browning is chromatic.** The profiles' own signature is B moving about 30× as
far as R (1.37 against 1.01 at the foot of the sheet). Split each page's gain
into its grey part (the geometric mean over RGB) and the rest:

| | measured, SH8608 `low`, 158 pages |
|---|---|
| grey share of the log-gain variance | **0.89** |
| grey part, sd | 0.0267 (robust/MAD 0.0119) |
| chromatic part, sd of log(gB/gR) | 0.0223 |
| corr(log grey, raw ink coverage) | **+0.42** |
| corr(log grey, the page's darkest-ink level) | **−0.43** — a darker page gets a bigger lift |
| corr(chromatic part, raw ink coverage) | −0.05 |

So `b(ink)` absorbs coverage *within* a page, where it is identified, and does
**not** absorb how heavily inked one page is against another — that lands in the
page factor. Nine pages are beyond ±5 % on the **grey** part (fourteen on any
one channel, which is what 7f lists), and they name themselves: **063, 064, 065, 066**
(consecutive, coverage 37–41 %, darkest-ink level 14–16 against the issue's
typical 49) would be lifted **+20 to +44 DN**, and **003, 020, 021, 025, 034**
are the other end. None of those four dark pages has a bad box, a bad trace or a
bad skew; they are simply pages whose "brightest 15 % of each block" is not clean
paper any more.

**What the term does deliver**, front of the book against the middle, taking the
stamps' `Pc` as the page's level and applying the gain to it:

| | raw | full gain | chromatic part only |
|---|---|---|---|
| cast (R−B) front − middle | **+3.07 DN** | −1.38 | −1.75 |
| page-to-page cast spread, sd | 3.68 | 1.81 | **1.57** |
| class mean level | 192.22 | **192.96** | 192.19 |
| front band level | 191.23 | **193.38** | 191.15 |

The +3.07 confirms the diagnosis — the front of this book *is* browner, and
+2.47 was measured independently on the raw scans. But the full gain
**overshoots it through zero**, and it moves the class's mean level by +0.74 DN
and the front band's by +2.15, which is the one thing this term was normalised
not to do. The **chromatic part alone** does better on every column *and* leaves
the level alone, because it is the half that is uncorrelated with the ink.

**So: the numbers are written to the file and applied, and a field re-fitted
today will apply all of it.** Before re-fitting a live issue's field, the owner
has to rule on whether the term is restricted to its chromatic part. Check 7f
reports the grey share and names every page beyond ±5 % for exactly this
reason. *(Measured 2026-10-08, SH8608.)*

#### It is not a multiply

A multiply scales the ink with the paper, and **dense ink does not brown with
the substrate**: measured, the solid-black floor is flat with position, while
the paper around it is 33 % darker in blue at the foot of the page. A plain
multiply lifts that floor by up to 0.65 DN — small, but it is the one number on
the page known to be position-independent, so moving it is a measurable
fabrication. What is applied instead holds **both** ends fixed:

```
p_local = Pc / g
v'      = Pc - (Pc - K) * (p_local - v) / (p_local - K)
```

`p_local` → `Pc` (the browned paper here reads as the centre's paper), `K` → `K`
(the ink floor does not move), linear in between, with a soft knee above 235 so
that a highlight gradient rolls into 255 instead of clipping flat on it.

`Pc` and `K` are **measured on the page**, not taken from the class — over the
seven validated pages the centre paper runs R 184.0–211.2 and the ink floor
R 24.1–32.5 — and both are written into the page's stamp, because the field
file alone does not reproduce the pixels. A page that cannot measure one of its
own (a full-bleed colour page has no paper at its centre) falls back on the
class median, which is in the field file for exactly that reason, and **says so
in its note**.

#### The amplitude is 1.0, and that is a measurement

| alpha | paper \|R−B\| gap to the page's own centre |
|---|---|
| none | 16.42 DN |
| **1.00** | **3.31 DN** |
| 1.25 | 4.25 |
| 1.50 | 7.97 |
| 2.00 | 17.64 — *worse than no correction at all* |

Over-correcting does not trade neutrality for punch; past 1.0 the fitted field
keeps rising where the paper has stopped browning. 1.0 is the owner's decision
(2026-10-08) and the measured optimum, and it is a named constant,
`FIELD_ALPHA`, so the number is in the source rather than implied by its
absence.

#### One field per paper class — and a class that cannot have one

The field is a property of a **stock**, so it is measured and applied **per
paper class**, through the same `grade_for(page)` lookup that picks the anchors.
`field_low.txt` sits beside `colors.txt`; a class with no profile of its own
(`"high": null`) has its field beside the issue descriptor.

A class that cannot support a fit gets an **identity** field — gain 1.0
everywhere — and it is **written down** rather than skipped, because "no file"
and "a stock that cannot be fitted" are different facts and a master has to be
able to say which of them made it. Two explicit tests, both of which fire on
SH8605's `high` class:

| test | constant | SH8605 `high` |
|---|---|---|
| enough pages | `FIELD_MIN_PAGES` = 24 | **8 pages** |
| one piece of paper | `FIELD_SIZE_SPREAD_MM` = 10 | **88.8 mm** of interdecile spread — the wrapper traces 210–214 × 296–298 mm, the Zahlkarte 150 × 208 |

The page floor is **measured, not chosen.** SH8605's own field was refitted on
random subsets of *n* pages, six draws each, and the gain 2 mm from each edge
compared against the full fit — `|dgain|` over the twelve (side, channel) pairs:

| n pages | 6 | 12 | 18 | **24** | 32 | 48 | 96 |
|---|---|---|---|---|---|---|---|
| mean worst pair | .0291 | .0191 | .0109 | **.0085** | .0113 | .0086 | .0042 |
| max worst pair | .0475 | .0344 | .0191 | **.0116** | .0245 | .0120 | .0065 |

0.01 of gain is about 2 DN of paper — the point below which the correction is
better than nothing at *every* edge and not only on average — and 24 is where
both rows first sit under it. At 12 the worst edge is out by 0.034, a tenth of
the whole bottom-edge correction applied in the wrong direction. Between 18 and
48 the curve is flat, so the floor is not sensitive to where in that range it is
put. It is a statement about the **ink covariate** and not about pixel counts:
one page already gives ~3000 blocks, but `b(ink)` is identified only by pages
putting their ink in different places, and that is what runs out first.

The size test is the **interdecile** spread and not min–max, and is made on the
150 dpi thumbs with the production tracer, because the question is whether the
class has two modes and not whether one page's trace failed: SH8605's `low`
class contains p035, whose trace locks onto the interior of a dark-ground ad and
reads 173.6 × 254.6 mm, and min–max would therefore be 45 mm and the whole
interior would lose its correction over one bad page.

#### The guard on a bad traced box

`field_box_ok()` is **one** test, read by both halves: `FIELD_PAGE_MM` =
205–212 × 293–301 mm, tighter than `PAGE_CLASSES` on purpose, because the size
gate's ±6 mm asks *"would the fill eat type"* and a few mm of fabricated margin
is survivable, while the field asks *"where is the edge"* and the fitted gain
moves 13 % of its range over 4 mm there.

**And the honest size of what it buys, measured rather than asserted.**
Refitting SH8605's field with p193's bad box included moves the fitted gain
2 mm from the edges by at most **0.00016** — one bad box in 190 pages cannot
bend a median-polished fit, and this rule's first draft claimed it could. The
gate earns its place on the other side: the **application** is not an average
over pages, so a page whose box is not its page has its *whole* gain field
placed where the page is not, and nothing downstream can see it. On a class at
the 24-page floor one bad box is also 4 % of the fit, which is no longer
nothing.

`r005_field.py` **rejects such a page by name** and counts it in the field
file's own provenance; `r005_masters_sheet.py` leaves such a page uncorrected
and stamps it `field-sha` = the identity digest, so that the stamp is never a
claim about pixels the field did not touch. Measured on SH8605, exactly two
pages:

```
REJECT p035: the trace matched no page class, so there is no traced page to anchor a field on
REJECT p193: traced page 204.2 x 297.1 mm is outside the 205-212 x 293-301 mm a field can be anchored on
```

#### The switch, and the default

`FIELD_CORRECTION = True` in `r005_masters_sheet.py` — **on** is the default and
the owner's decision. `False` applies nothing on any class and says so in every
stamp (`field  identity -- switched off at FIELD_CORRECTION`). A module constant
and not a CLI flag, for the same reason nothing else here is one; it exists
because this correction is the one thing in this step that invents a tone the
scanner did not record, so it has to be possible to make the page without it
and compare.

A class with no field file at all is **not** a refusal, and that is deliberate
and consistent: a missing `colors.txt` is not a refusal either. The run prints
one line per class saying so and every stamp of every page of that class reads
`field  identity -- not measured -- <path>`. This step refuses over exactly two
things — see *The first action* — and "nobody has measured this stock's field
yet" is not one of them.

## MEASURE THE LEVEL LINES AT THE THREE-PAGE GATE, NOT AFTER THE SWEEP

*"The levels stay the identity because nobody has measured that stock"* says
what the default is, not WHEN the measurement falls due. It falls due at the
gate pages, before the full sweep — because the symptom appears at
Verification 6, by which time the sweep has already run.

MEASURED on SH8606: identity levels were shipped as every sister issue does,
the 17-minute sweep ran, and the paper graded to **236-248 instead of 255** on
every window. The cause was bare-paper ink p99 of 11/11/13/7 %, leaving 4-7
levels of headroom, so the paper could not clamp. Cost: about an hour, five
measurement scripts, and a SECOND full sweep plus 005b and 010 again.

So, at the gate:

> After the three gate pages are rendered, measure the **p99 of C/M/Y/K over
> three bare-paper patches** of their `cmyk2400/NNN.tif`. If any ink's p99 is
> above ~5 %, the paper will not clamp: set that ink's level low point to its
> p99 and re-render the gate pages. Then check the paper p50 reaches 255 **and**
> that the glyph p50 stays inside the sister issues' range — SH8606 went 27-33
> before, 38-43 after.

**And a W percentile does not fix grey paper.** The W section below is long and
the levels sentence is one line, which is why SH8606 reached for W first. A W
whose joint clamp is already ~97 % has nothing left to give; the levels are the
knob.

## The stamp — every artefact says which grade made it

A finished master used to carry no record of the numbers that produced it, and
this issue paid for that: `colors.txt` was re-measured, the four masters
standing in `masters600/` were now stale, and it took a **human eye noticing
yellow corners** to find out. Nothing mechanical could have.

**A FIX'S BLAST RADIUS IS A PAPER CLASS, NOT AN ARTEFACT.** When a grade
changes, name the class that changed and check the artefact you are worried
about is IN it — `grep paper-class <tmp>/masters600/NNN.stamp.txt` — before
telling anyone it is stale. A profile edit to `colors.txt` touches the **`low`**
class only; the wrapper and any bound-in card are `high`, graded with the
built-in anchors and identity levels, and nothing in LC/LM/LY/LK reaches them.
MEASURED on SH8606: the re-sweep rewrote the cover with identical pixels
(`paper-class high`, `grade-sha cec3ff863b36`) and the owner was nearly asked to
re-crop a title page for nothing. See r000, *A CLAIM ABOUT A SET MUST STATE
WHICH MEMBERS IT COUNTED*.

So everything this step writes carries the grade's fingerprint — the 8 anchors,
the 4 level lines, and a 12-hex `grade-sha` over exactly those — plus
**`paper-class`**, the name of the class whose profile made this page, plus what
was decided about the page's geometry.

**And `field-sha` beside it, carried exactly the same way.** Two things decide a
pixel now: the profile, and the paper-yellowing field. A master that names one
of them cannot say what produced it. The digest is over the field's numbers
alone, as `grade-sha` is over the profile's alone; the `field` line says which
file they came from, whether it is fitted or identity, and at what alpha, and
`field-anchors` gives the page's own two ends of the affine map, which are
measured per page and are therefore not in the field file:

```
grade-sha    f02fda38752c
field-sha    59bbbe19fc02
field        .../issues/SH8605/field_low.txt (fitted, step 0.5 mm, 190 per-page gain(s), alpha 1.00)
field-anchors Pc 211.2/190.8/179.3  K 24.8/22.3/21.5  (Pc own centre, K own floor)
field-page-gain 1.00412 0.99834 0.98716
```

`field-page-gain` is this page's own line out of the field file. It *is* inside
`field-sha`, unlike the anchors — but the digest is over all of a class's
hundred-odd lines at once, and *"which of them was mine"* is not a question a
digest answers. A page with no line of its own says so in words.

A page the field could **not** be anchored on carries the *identity* digest and
`field  identity -- NOT APPLIED -- <why>`, never the fitted one: the stamp must
not be a claim about pixels the field did not touch.

The class is deliberately **not** in the digest. `grade-sha` answers *"were
these pixels made with these numbers?"*, which is a string comparison;
`paper-class` answers *"why those numbers?"*. A mixed-stock issue has **two
current grades**, and "is this master stale?" is only answerable once you know
which of them was supposed to make it — so both lines sit in the head of every
stamp:

```
grade-sha    cec3ff863b36
paper-class  high
profile      (none -- the built-in anchors, identity levels)
```


| where | how |
|---|---|
| `masters600/NNN.png` | a PNG `tEXt` chunk keyed `r005` |
| `masters600/NNN.stamp.txt` | the same text, readable without opening a 110 megapixel PNG |
| `sheets600/NNN.png` | PNG `Comment` |
| `cmyk2400/NNN.tif` | TIFF `ImageDescription` |
| `cmyk2400/NNN.colors.txt` | the profile file the separator was **actually run with**, kept rather than deleted with the scratch directory |
| `field_<class>.txt` | the field's own numbers, beside the class's `colors.txt`, with its provenance in `#` comments — which pages were fitted, which were rejected and why |
| the run's log | the whole block once at the top, and `grade <sha>` on every page line (it used to read `grade <sha> level 30%`, from the curve that is gone) |

Three copies because each survives a different accident: the chunk survives the
file being copied out of `masters600/`, the sidecar survives not wanting to
decode the image, and the log survives the files being deleted.

Detecting a stale master is now a string comparison — see Verification step 5.

### A failed page leaves nothing publishable behind

A page that fails a gate is skipped, its four **publishable** artefacts are
deleted, its number is printed on stderr, and the process exits non-zero with
the list. The sweep does not abort at the first failure — 152 pages is two
hours, and losing it to page 002 means nobody ever sees what pages 003–152 do.
What the step never does is publish the page anyway.

`debug600/NNN.png` is the exception and is **kept**: nothing counts it, nothing
publishes it, and it is the one artefact that says why the page failed. It is
also written *before* the size gate rather than at the end of the page, because
a page that fails that gate never reaches the end — the message has always said
"look at `debug600/NNN.png`", and until now that file had just been deleted, if
it was ever written at all.

## The parity gate

The torn side must match parity on all 152 pages. A disagreeing page is
misfiled or mis-rotated, and finding that after a full-resolution sweep is
expensive, so it is checked on the **thumb**, before the 800 MB scan is opened.

A guillotined edge is straight to within a pixel row; a torn edge jitters from
row to row. So parity decides, and a **confident** disagreement
(`ratio >= TORN_CONFIDENT_RATIO`) is **NOTED on the page, not failed**.
Ambiguity passes silently.

**This rule used to say it "fails the page". The code has never done that** —
`r005_masters_sheet.py:1082` appends to `notes` and publishes — and the code is
right. Making it fail would have stopped SH8604 on **93 of its 160 interior
pages**, none of them misfiled: see *THESE NUMBERS ARE FROM 2400 dpi FRAMES*
below. The overlay and the size gate are the checks that can say what is
actually wrong with a page; this one can only say that something is worth a
look. Where a rule and its code tell two stories the build follows the code,
so the story that costs a reader time is the rule's.

**Re-measured over all 152 thumbs after `colors.txt` was re-measured**, because
this gate reads the paper mask and a new paper white is a new mask. Of the 144
pages that have a paper edge to read — the other 8 go to the ink/bed finder and
are not asked — **143 agree with parity, and they agree loudly**: the smallest
ratio among them is **2.73**, the median 11.98. Exactly one disagrees, p117 at
**1.64**, which is below every single agreeing page.

| | old W (214 195 186) | current W (209 175 157) |
|---|---|---|
| agreeing pages start at | 1.6 | **2.73** |
| disagreements | 002 at 1.33, 116 at 1.45 | 117 at 1.64 |
| floor | 1.6 | **2.5**, in the gap |

Leaving the floor at 1.6 would fail p117 for being misfiled, which it is not:
p117's paper mask sees only the cream panel inside a full-bleed dark ground, so
its jitter measurement means nothing. It fails the **size** gate two steps
later, which is the check that can say what is actually wrong with it.

### SH8604 READS THE OPPOSITE SIDE FROM SH8601 — AN OPEN QUESTION, NOT A BUG

**This paragraph used to blame the 600 dpi frame, and the numbers do not
support that.** It said the tighter frame cuts through the torn fringe at
x = 0, so the torn side shows no jitter and the clean edge wins. Two things
were then tried in `torn_side()` on that theory and **both are reverted**;
what follows is why, so that nobody re-derives them.

The gate fired on **93 of SH8604's 160** interior pages — 75 odd reading
"right", 18 even reading "left", ratios 2.6-8.5 — against **0 of SH8601's
150**. Frame-to-paper margins, median / p95 in mm:

| issue | pages | left p50 / p95 | right p50 / p95 |
|---|---|---|---|
| SH8601 | 150 | 0.34 / 1.02 | 4.23 / 7.45 |
| SH8602 | 165 | 0.00 / 0.17 | 4.06 / 5.42 |
| SH8603 | 181 | 0.17 / 0.34 | 5.59 / 7.11 |
| SH8604 | 165 | 0.17 / 0.64 | 5.25 / 7.25 |

**Every issue is near-flush on the left, SH8601 included** — and SH8601's gate
agrees with parity on 149 of 150. So the margin is not the variable, and
suppressing the gate on a flush frame would silence a working check on three
issues to quieten one.

The jitter is the variable, and it points the other way. Even pages, where
parity expects *right*:

| issue | left jitter p50 | right jitter p50 | reads | parity |
|---|---|---|---|---|
| SH8601 | 0.06 px | 0.29 px | right — torn | agrees |
| SH8604 | **0.35 px** | 0.20 px | **left** — torn | disagrees |

SH8604's left edge is not a clipped edge with no jitter. It is **six times
jitterier than SH8601's** and it is the torn one. So SH8604's sheets really do
present the opposite side, consistently across the issue, and the gate is
reporting something true.

**IT IS NOT AN OWNER QUESTION — THE PAGE ANSWERS IT. READ THE FOLIO.**
(Owner, 2026-10-06, when it was put to them: *"i dont have an answer for you,
there is no way for me to know this."* Quite right: nobody can tell from a
copy in the hand which way a scanner saw it. The print can.)

A 64'er page foots with the **folio at the OUTER edge** — so a recto carries it
bottom-right and a verso bottom-left — and the **`64'er` logo in the opposite
corner**, with `SONDERHEFT N/YY` centred between them. That is a fact about the
typesetting, independent of the scan, so it tells you directly whether a page
is the parity its number claims. Cut the bottom ~4 % of the A4 page full width
and look at it:

```bash
cd tools/img/scan2ocr/rules
PY=${PYTHON:-../../../../.venv/bin/python}   # the repo venv; never bare "$PY"
$PY - <<'PY'
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
for pg in (40, 41):                      # one even, one odd
    im = Image.open(f"<A4>/{pg:03d}.png").convert("L")
    w, h = im.size
    im.crop((0, int(h * .955), w, h)).reduce(3).save(f"/tmp/foot_{pg}.png")
PY
```

MEASURED on SH8604: p040 foots `40` left / `64'er` right, p041 foots `64'er`
left / `41` right. Swept over the whole issue by OCR'ing the four outer
corners and keeping only pages where exactly one corner reads the page's own
number — **odd: 57 right, 0 left; even: 64 left, 1 right**, 28 of 150 not
readable. **121 of 122 put the folio at the outer edge, so the scans are
correctly oriented and nothing is misfiled or rotated.** Which means the gate's
own sentence is the thing that is wrong here: what it measures is which
physical edge is rougher, and that is a property of how THIS issue's sheets
were separated — SH8601's rough edge is the gutter side, SH8604's is the fore
edge. Neither is evidence about filing.

**So, when the gate fires on a run of pages: check the folio once, on one odd
and one even page.** If the folio is at the outer edge, record "orientation
confirmed from the folio, torn side is the fore edge on this issue" in
`LOG.md` and carry on — the disagreement is a NOTE and nothing more. If the
folio is at the INNER edge, you really do have mirrored or rotated scans, and
THAT goes to the owner.

Do not re-tune `TORN_CONFIDENT_RATIO` to make the count go down — the ratios
are 2.6-8.5, i.e. the measurement is confident, not marginal — and do not
suppress the gate; it is cheap and one day it will catch a real misfile.

**Do not use a corner ink-fraction as a shortcut for the folio.** It reads
BACKWARDS: the `64'er` logo is a dense black blob and the folio is a few thin
digits, so the corner with more ink is the LOGO's. Measured over SH8604's 150
interior pages, median foot-corner ink: odd pages left 0.0381 / right 0.0173,
even pages left 0.0182 / right 0.0379 — consistent across the issue, and
exactly inverted from where the numbers are. Look at the strip.

The SH8601 numbers above remain correct for SH8601.

## The debug overlay

One per page, always: the four traced lines drawn in green on the **levelled,
unfilled** page, at 1/5 scale. This is the artefact the user reviews, so it
deliberately shows the page as the tracer saw it — bed, fringe and all — with
the decision drawn on top.

## Verification

```bash
cd tools/img/scan2ocr/rules
PY=${PYTHON:-../../../../.venv/bin/python}   # the repo venv; never bare "$PY"

# 1. every page produced all six artefacts, and nothing else did
$PY - <<'PY'
import os, r000_issue, r005_masters_sheet as R
iss = r000_issue.load(R.ISSUE)
for d, ext in ((R.OUT_MASTER, ".png"), (R.OUT_MASTER, ".stamp.txt"),
               (R.OUT_SHEET600, ".png"), (R.OUT_CMYK, ".tif"),
               (R.OUT_CMYK, ".colors.txt"), (R.OUT_DEBUG, ".png")):
    have = sorted(f[:3] for f in os.listdir(d) if f.endswith(ext))
    want = ["%03d" % p for p in iss.page_range]
    miss = [p for p in want if p not in have]
    print(f"{d.name:12s}{ext:12s} {len(have):3d}/{len(want)}  missing:",
          (miss[:12] + ["..."] if len(miss) > 12 else miss) or "none")
PY

# 2. every master is the expected size (231 x 304 mm), and any page that is
#    NOT must SAY SO in its own stamp.  This check used to be a flat
#    `assert list(sizes) == [want]`, and it fails on a CORRECT build: when a
#    page's trace fails, the step publishes the whole levelled sheet and grows
#    the canvas to fit it, which it records as "CANVAS grown" in the stamp.
#    SH8605 shipped two such pages (035, 198, both 5457x7187 against the
#    uniform 5457x7181) and this check was red at the end of that build --
#    unnoticed, because the block it lives in could not be run at all (the
#    `$PY` above was defined nowhere).  So the question is not "are they all
#    the same size" but "is every exception a DOCUMENTED one".
$PY - <<'PY'
from collections import Counter
from PIL import Image
import os, r005_masters_sheet as R
Image.MAX_IMAGE_PIXELS = None
want = (round(R.MASTER_W_MM * R.MM), round(R.MASTER_H_MM * R.MM))
sizes, bad = Counter(), []
for f in sorted(os.listdir(R.OUT_MASTER)):
    if not f.endswith(".png"): continue
    sz = Image.open(R.OUT_MASTER / f).size
    sizes[sz] += 1
    if sz == want: continue
    stamp = (R.OUT_MASTER / f).with_suffix(".stamp.txt")
    note = stamp.read_text(encoding="utf-8") if stamp.exists() else ""
    if "CANVAS grown" not in note:
        bad.append((f, sz, "no 'CANVAS grown' in the stamp"))
    else:                      # print the CLAUSE, not the whole notes line
        line = next(l for l in note.splitlines() if "CANVAS grown" in l)
        print(f"  {f[:3]} {sz[0]}x{sz[1]} -- documented:",
              next(c.strip() for c in line.split(";") if "CANVAS grown" in c))
print("expected", want, "| found", dict(sizes))
assert not bad, f"off-size masters with nothing in the stamp to explain them: {bad}"
PY

# 3. RESIDUAL SKEW of the published masters is ~0 -- re-measured, not trusted.
#    This is the check the rotation-sign trap defeats when it is skipped.
#
#    AND IT READS THE GRADED MASTER, SO A CHANGE OF GRADE READS AS A ROTATION.
#    The STEP measures skew on the raw levelled sheet and asserts the residual
#    there; this re-measures on masters600, where contrast changes the
#    projection profile.  MEASURED on SH8606 p147: +0.00 deg after the first
#    sweep, +0.22 deg after the second -- same scan, same traced edges
#    (L +0.00 R -0.21 T +0.02 B -0.24), same page size, same step log line
#    `skew +0.00 -> +0.00`; the only change between passes was the level lines.
#    004/072/115 at +-0.12 deg are the same effect, smaller.
#    So a non-zero reading here means "read the step's own `skew a -> b` line
#    for this page", not "the page is tilted".  Compare the two before calling
#    a page tilted.
#
#    AND IT READS THE PAGE BOX, NOT THE CANVAS.  It did not until 2026-11-06,
#    which made it useless on exactly the pages that need it.  The master is the
#    traced page moved to the canvas origin inside a fabricated margin; measuring
#    skew over the whole canvas puts that margin, and on a small sheet the BED
#    OUTLINE, into the ink mask.  Check 4 below has always read `page-px` for
#    this reason.  Check 3 now does too.
#
#    MEASURED, SH09, the bound-in Zahlkarte at p163-166, a card filling about
#    half the frame:
#
#      page   step's line        canvas peak   page box          page box rot90
#      p163   +0.54 -> -0.02      6.41         -0.48, peak 2.81  -0.50, peak 22.23
#      p164   -0.02 -> -0.02     10.94         +0.54, peak 11.15 +0.44, peak  5.78
#      p165   +0.58 -> -0.02      6.11         -0.48, peak 2.43  -0.58, peak 23.42
#      p166   -0.10 -> -0.10      9.59         +0.34, peak 14.18 +0.42, peak  5.33
#      p100 (control)            18.62                            peak  4.09
#
#    On the page box the two orientations agree within 0.1 deg per page, so the
#    reading is not noise.
#
#    BUT AGREEMENT BETWEEN THE TWO ORIENTATIONS IS NOT INDEPENDENT EVIDENCE,
#    and this paragraph used to say it was.  Rows and columns are the SAME
#    projection-variance algorithm run twice over the same pixels; they share
#    their failure mode, so a strong non-type structure -- a dashed
#    perforation, a dense block of vertical type, the card's own cut edge
#    inside the box -- can carry both.  MEASURED on SH11 p180, 2026-11-25:
#    check 3 read +0.32 and rot90 +0.34, agreeing beautifully, while the TYPE
#    on that card is at +0.110 deg.  That number is the median of the twelve
#    horizontal rules of its order table, each spanning 104-112 mm, range
#    +0.099 to +0.139, with p181 run through the identical fitter as a control
#    at +0.005 (five rules) and 179/182 at -0.002 and +0.030.  The card carries
#    vertical type down its whole length and a dashed perforation, which is
#    what the projection found.
#
#    SO A NON-ZERO READING HERE IS SETTLED ON PRINTED STRAIGHTS, never on the
#    two orientations agreeing -- the rule for that is already in this file
#    under TWO PRINTED STRAIGHTS THAT AGREE ARE A SCAN ROTATION.  Fit the long
#    printed rules, quote how many and their spread, and run a known-level page
#    through the same fitter in the same breath.  SH11 p180 at +0.11 deg is
#    0.29 mm of drift across a 150 mm card: measured, recorded, and ACCEPTED
#    without a re-level, because re-levelling costs a 2400 dpi re-run and an
#    override to buy back a third of a millimetre.  The STEP's number is the blind one: on the
#    p164 canvas the ink threshold is 81.7 covering 49.5 % of the crop, 99.9 % of
#    it below lum 40 -- the step levelled on the bed's outline, not on the type.
#
#    THE STEP THEREFORE ROTATED TWO PAGES OFF TRUE.  p163 and p165 read near 0
#    before the step and -0.48 after, by the same amount the step says it
#    corrected.  p164 and p166 were measured at -0.02, left alone, and carry
#    their own +0.54 / +0.34.  Four pages 0.3-0.6 deg out, for two opposite
#    reasons.  See *THE SKEW MASK MUST EXCLUDE THE BED* for the fix, which is in
#    the step and not in this check.
#
#    PEAKINESS IS PRINTED, AND IS NOT A GATE.  `skew_peakiness` against
#    SKEW_PEAK_MIN would have stayed QUIET on p164: the bed has a sharp profile,
#    so the contaminated canvas reading passes at 10.94.  A gate that is silent
#    on the page it exists for is not a gate (HARVEST 7).  The number is printed
#    so a reading can be weighed; nothing fails on it.
$PY - <<'PY'
import numpy as np, os, re
from PIL import Image
import r005_masters_sheet as R
Image.MAX_IMAGE_PIXELS = None

# Peakiness, from the SHEET module's own skew_score and constants.  r005_masters
# has a skew_peakiness and this module does not import it: the two modules each
# carry their own copy of measure_skew (sheet 1462, masters 395) with constants
# that happen to agree today.  Computing it here from R.skew_score cannot drift
# away from the angle printed beside it.  SKEW_PEAK_MIN is 6.0, and this is a
# number to weigh, not a gate -- see the note above.
def peak(gray):
    h, w = gray.shape
    t, b, l, r = R.SKEW_CROP
    crop = gray[int(h * t):int(h * b), int(w * l):int(w * r)]
    ink = (crop < crop.mean() - R.SKEW_INK_SIGMA * crop.std()).astype(np.float32)
    lo, hi, st = R.SKEW_COARSE
    sc = np.array([R.skew_score(ink, a) for a in np.arange(lo, hi + st / 2, st)])
    return float(sc.max() / np.median(sc))

for f in sorted(os.listdir(R.OUT_MASTER)):
    if not f.endswith(".png"):
        continue
    s = (R.OUT_MASTER / f.replace(".png", ".stamp.txt")).read_text()
    pw, ph = (int(v) for v in re.search(r"^page-px\s+(\d+) (\d+)$", s, re.M).groups())
    # the TRACED PAGE only -- the master is that page at the canvas origin, so
    # the box is [:ph, :pw]; the rest is fabricated margin (and, on a small
    # sheet, bed).  Crop at full resolution, then reduce.
    im = Image.open(R.OUT_MASTER / f).convert("L").crop((0, 0, pw, ph))
    a = np.array(im.reduce(4), float)
    print(f, "residual %+.2f deg  peak %5.2f  (rot90 %+.2f deg  peak %5.2f)"
          % (R.measure_skew(a), peak(a), R.measure_skew(np.rot90(a)),
             peak(np.rot90(a))))
PY

# 4. NO BED SURVIVES: a 6 mm band inside the TRACED PAGE's own four edges holds
#    no bed and no prop -- except where full-bleed art legitimately reaches the
#    trim.  Two things this check has to get right:
#      - the page's box inside the canvas is READ FROM THE STAMP, not guessed
#        from the pixels.  The fabricated margin and the page's own paper are
#        both white, and a bbox of "not quite white" guesses wrong on a master
#        whose paper the curve has pushed to 255.
#      - it reads MASTERS600.  This said "it reads sheets600 (there is no
#        uncurved render)" and gave the reason as the curve: BED_LUM was
#        measured on unclipped pixels, and on a curved master a printed RED
#        banner (lum 101) would land at 35 and read as bed.  THERE IS NO CURVE
#        ANY MORE -- the code removed it and every stamp reads "ONE master,
#        uncurved" -- so the reason is void, and sheets600 is the wrong file
#        for a different reason: it is the UNCUT sheet, offset from the page by
#        the sheet box, so a band measured inside the traced page lands
#        somewhere else.  See "checks 4 and 6 read masters600, not sheets600".
$PY - <<'PY'
import numpy as np, os, re
from PIL import Image
import r005_masters_sheet as R
Image.MAX_IMAGE_PIXELS = None
b = int(6.0 * R.MM)
for f in sorted(os.listdir(R.OUT_MASTER)):
    if not f.endswith(".png"):
        continue
    s = (R.OUT_MASTER / f.replace(".png", ".stamp.txt")).read_text()
    pw, ph = (int(v) for v in re.search(r"^page-px\s+(\d+) (\d+)$", s, re.M).groups())
    rgb = np.array(Image.open(R.OUT_MASTER / f).convert("RGB"))[:ph, :pw]
    lum, prop = rgb.mean(2), R.prop_mask(rgb)
    cells = []
    for k, sl in (("top", (slice(None, b), slice(None))),
                  ("bot", (slice(-b, None), slice(None))),
                  ("left", (slice(None), slice(None, b))),
                  ("right", (slice(None), slice(-b, None)))):
        cells.append("%s dark %6.3f%% prop %6.3f%%"
                     % (k, 100 * (lum[sl] < R.BED_LUM).mean(), 100 * prop[sl].mean()))
    print(f, "%-11s %s |" % (re.search(r"^page-class\s+(.*)$", s, re.M).group(1),
                             re.search(r"^page-size\s+(.*)$", s, re.M).group(1)),
          " | ".join(cells))
PY

# 4a. READING CHECK 4: `dark` WITHOUT `prop` IS PRINT, NOT BED.
#     A dark band with 0 % prop is ink that legitimately reaches the trim, and
#     on this corpus it usually is.  MEASURED on SH8608: the bottom band reads
#     2-9 % dark on most pages (p032 8.7 %, p044 8.2 %, both 0 % prop) because
#     the black "SONDERHEFT 8/86" footer BAR itself ends about 5 mm above the
#     trim, inside the 6 mm band.  This rule used to account for "the printed
#     footer rule, 5-6 mm inside the trim" on SH8601 only, so a whole issue of
#     correct pages read as a finding.  Crop one page's foot to confirm the
#     shape, then move on.
#
#     AND "DARK WITH PROP" IS NOT THE DISCRIMINATOR EITHER -- this rule used to
#     end by saying that dark WITH prop is bed or the prop shadow.  On a
#     full-bleed COLOUR page both are print and zero was never available.
#     MEASURED on SH11 p001, the back cover, 2026-11-25: the foot band reads
#     0.193 % dark and 2.326 % prop, and every pixel of both is ink -- the dark
#     is the photo's blue, the prop is the yellow lettering of the "Alle
#     Programme ... Diskette" banner that runs to the trim.  Since b12bb1f3
#     that yellow is no longer treated as bed by the tracer, but it still
#     answers prop_mask here, because this check asks the colour question.
#
#     WHAT SEPARATES THEM IS DEPTH, NOT COLOUR.  Bed comes in from the TRIM, so
#     if a line let bed through it is in the outermost fraction of a
#     millimetre; print that reaches the trim sits inboard of it.  So profile
#     the band by depth instead of counting it.  On p001, by depth from the
#     foot: 0-0.51 mm ZERO dark px, 0.51-1.02 zero, 1.02-1.99 zero, 1.99-3.98
#     zero, and 3.98-5.97 mm 457 px at mean 39/49/55 -- blue-leaning, only 72
#     of them neutral.  Nothing at all in the outer 4 mm, which is where bed
#     would be and the only place it could be.  That reading closed p001 after
#     its foot line moved outward by about a millimetre; a count alone could
#     not have, and neither could the colour test.

# 4b. AND NO PRINT WENT WITH IT.  Check 4 asks whether any bed SURVIVED.  This
#     one asks the opposite question, which nothing asked until SH09: how much
#     of the PAGE did the bed drop take?  The two failures are not symmetric --
#     surviving bed is a grey smudge at a trim, and a drop that overreaches
#     deletes a photograph and writes pure white in its place, with no trace
#     anywhere in the artefacts.
#
#     MEASURED on SH09: p030 lost 1716.5 mm² inside its traced page (2.79 % of
#     it), p167 186.2 mm², p168 15.5 mm² on the PROP branch.  All three shipped.
#     The stamp said nothing, the mixed PDF build read the damaged master and
#     encoded it, the marks census read it and censused it, and the owner found
#     it by eye on the delivered page.  `t.dropped` counts COMPONENTS and is
#     never written out, so even the count was invisible.
#
#     The legitimate removals inside the box, same issue, same instrument: 12.6,
#     14.1, 11.1, 8.0, 4.5 mm², every one a fringe at the trim.  So the
#     populations do not overlap and a threshold is honest here -- but set it on
#     the ISSUE being built, and state it, rather than inheriting SH09's.
#
#     Run the step's own `level_and_trace(page)` read-only and measure
#     `line-box & ~keep`: area inside the traced box, its largest component,
#     mean lum, and the prop-mask share so the branch is named.  Report BOTH
#     before and after `locate()`, because an override can replace `keep` and
#     discard the drop entirely -- which is the only reason SH09 p031 is intact,
#     and is not a thing to rely on.
#     `R.drop_area_inside_mm2(t)` IS NOT A FUNCTION AND NEVER WAS.  This fence
#     called it from the day it was written and nothing noticed until the SH10
#     builder read the check before running it (AttributeError, 2026-11-15) --
#     the second unrunnable check of control's in one day.  What the trace
#     object really carries is below.
#
#     AND IT MUST ASK trace_page(), NOT level_and_trace().  The two differ on
#     exactly the pages this check matters on: when a paper/bed trace is
#     refused and the INK/BED RETRY lands a box, `level_and_trace(page)`
#     returns the REFUSED trace, so the check measures a page nobody published.
#     MEASURED on SH11 p180, 2026-11-25: 4b reported `box 124.4 x 206.7 mm,
#     dropped inside 0.00 mm2`, where 124.4 is the median width of the crossed
#     wedge lines and the published card is 149.7 mm from the ink/bed trace.
#     The check had been wrong this way since trace_page() was written and
#     nothing saw it, because until that day no page had ever been rescued --
#     a check cannot be wrong about a case that has never occurred, and that is
#     not the same as being right.  Found by the builder reading the figure and
#     not recognising the box.
#
#     AND THE PAGE IS A QUADRILATERAL, NOT A RECTANGLE.  `t.xl`/`t.xr` are
#     per-ROW arrays and `t.yt`/`t.yb` are per-COLUMN arrays, so "inside the
#     page" is the INTERSECTION of both conditions. Control's first attempt did
#     `int(t.xl)` and died on "only 0-dimensional arrays can be converted".
$PY - <<'PY'
import os, sys
import numpy as np
from scipy import ndimage
import r005_masters_sheet as R
MARGIN_MM2 = 15.0          # per page, inside the traced box; SH09: correct <=12.6, defects >=15.5
pages = [int(a) for a in sys.argv[1:]] or [int(f[:3]) for f in sorted(os.listdir(R.OUT_MASTER))
                                           if f.endswith(".stamp.txt")]
bad = []
for page in pages:
    t = R.trace_page(page)                           # read-only; writes nothing
    keep = np.asarray(t.keep, dtype=bool)
    H, W = keep.shape
    rows_i, cols_i = np.arange(H)[:, None], np.arange(W)[None, :]
    inside = ((cols_i >= t.xl[:, None]) & (cols_i <= t.xr[:, None]) &
              (rows_i >= t.yt[None, :]) & (rows_i <= t.yb[None, :]))
    dropped = inside & ~keep
    px = 1.0 / (R.MM * R.MM)
    area = dropped.sum() * px
    w_mm = (np.median(t.xr) - np.median(t.xl)) / R.MM
    h_mm = (np.median(t.yb) - np.median(t.yt)) / R.MM
    if dropped.any():
        lab, n = ndimage.label(dropped)
        sizes = np.asarray(ndimage.sum(dropped, lab, range(1, n + 1)))
        k = int(sizes.argmax())
        largest = float(sizes[k]) * px
        ys, xs = np.where(lab == k + 1)
        at = f"{xs.mean()/R.MM:6.1f},{ys.mean()/R.MM:6.1f} mm"
    else:
        largest, n, at = 0.0, 0, "      -       "
    if area > 0.5:
        print(f"{page:03d}  box {w_mm:6.1f}x{h_mm:6.1f} mm  dropped inside {area:9.2f} mm2"
              f"  largest {largest:8.2f} mm2 at {at}  comps {n:4d}"
              f"  {'<== OVER MARGIN' if area > MARGIN_MM2 else ''}", flush=True)
    if area > MARGIN_MM2:
        bad.append(page)
assert not bad, (
    f"the bed drop removed more than {MARGIN_MM2} mm² inside the traced page on "
    f"{bad}.  Look at each one against sheets600 before accepting it: "
    f"a dark or prop-coloured area of PRINT that bleeds off an edge joins what lies "
    f"beyond it and is dropped whole.  Record the owner's ruling per page if any of "
    f"them is genuinely bed.")
# AND A NUMBER FROM THIS CHECK IS NOT A VERDICT ABOUT THE DELIVERED PAGE.
# It measures level_and_trace()'s drop against the AUTOMATIC trace.  A page
# repaired by a reviewed/ override -- SH09 p031, SH10 p023 -- has had `keep`
# REPLACED by a hand box, so the drop reached no delivered pixel and 4b still
# reports the automatic figure.  MEASURED on SH10 p023: 4b says 933.19 mm2
# inside a 173.9 mm box, and masters600 is 100.0000 % identical to sheets600
# inside the hand box, i.e. nothing was removed at all.  Before repairing
# ANYTHING on the strength of this check, compare the two renders through the
# stamp's `sheet-box` offset with a control window -- the method and the trap
# are in r006, AND NO PICTURE SHIPS WITH A HOLE PUNCHED IN IT.
#
# AND WHEN IT FIRES ON PRINT IN THE BUND, MEASURE THE TRIM INSTEAD OF TRUSTING
# IT.  The drop takes a dark area of print that bleeds off an edge WHOLE, and
# on a wrapped cover that area lies in the Bund, which 005b trims away -- so
# the figure can be real and the harm still nil.  "Can be".  MEASURED on SH11
# p001, 2026-11-25: 4b reports 35.98 mm2 against the 15.0 margin, and 33.91 of
# it is ONE component at x 2.5 mm, y 157.6 -- the back cover's wrap beyond the
# spine text, already ruled print.  What makes it harmless is that the re-cut
# trims 333 px = 14.1 mm off that edge, and THAT is a number to read off the
# a4 stamp and compare against the component's own x, never a standing fact:
# it was 312 px an hour earlier, because the window is re-measured whenever
# the master moves.  SH11's whole population, recorded as this rule asks: 074
# and 077 at 0.00, 180 at 0.30, 002 at 0.88, p001's remainder at 2.07.  The
# margin stays at 15.0, and this is the check WORKING -- it fired, a human
# looked, and the finding was explained instead of waved through.
PY

# 5. THE STAMP: every master names the grade that made it, and it is the CURRENT
#    one.  This is the check that would have caught the three silently stale
#    masters -- a string comparison, not a judgement about colour.
$PY - <<'PY'
import os, re
from PIL import Image
import r005_masters_sheet as R
Image.MAX_IMAGE_PIXELS = None
for f in sorted(os.listdir(R.OUT_MASTER)):
    if not f.endswith(".png"):
        continue
    side = (R.OUT_MASTER / f.replace(".png", ".stamp.txt")).read_text()
    chunk = Image.open(R.OUT_MASTER / f).info.get("r005", "")
    sha = re.search(r"^grade-sha\s+(\S+)$", side, re.M).group(1)
    # PER PAGE, not per issue: a mixed-stock issue has one current grade per
    # paper class, and the page's class decides which one this master owes.
    want = R.grade_for(int(f[:3]))
    print(f, sha, want.klass,
          "CURRENT" if sha == want.sha else "*** STALE -- re-run this page ***",
          "| chunk == sidecar" if chunk == side else "| *** CHUNK DISAGREES ***",
          "|", re.search(r"^edge-finder\s+(.*)$", side, re.M).group(1))
PY

# 6. CONTRAST, on the one render there is.  This check used to compare the
#    curved OCR master against the uncurved FIGURE render -- and BOTH of its
#    Image.open() calls already read OUT_MASTER, so it compared a file to
#    itself and the two columns were identical by construction.  Neither term
#    exists now (there is no curve and no figures600), so there is nothing to
#    compare: what is left worth measuring is whether the type is dark enough
#    and the paper floor untouched, ABSOLUTELY, on masters600.
#
#    Pick the windows on THIS issue -- they are mm from the traced page's
#    top-left corner and they must land on body text.  "glyph" is the INTERIOR
#    of the strokes (eroded), which is what an OCR threshold sees.
$PY - <<'PY'
import numpy as np
from PIL import Image
from scipy import ndimage as ND
import r005_masters_sheet as R
Image.MAX_IMAGE_PIXELS = None
WINDOWS = {"041": (16, 60, 60, 140)}      # <- this issue's body-text windows
for stem, mm in sorted(WINDOWS.items()):
    box = tuple(int(v * R.MM) for v in mm)
    a = np.array(Image.open(R.OUT_MASTER / f"{stem}.png").crop(box)
                 .convert("L"), float)
    glyph = ND.binary_erosion(a < 128, np.ones((3, 3)))
    paper = a > 200
    if not glyph.any():
        print(f"p{stem}: NO GLYPHS in {mm} mm -- wrong window"); continue
    print(f"p{stem} window {mm} mm | ink {glyph.mean():5.1%} | "
          f"glyph p50 {np.median(a[glyph]):5.1f} | "
          f"paper p50 {np.median(a[paper]):5.1f}")
    # The gate: tesseract binarises, so ~66 for 100 % SWOP black is fine;
    # what must not happen is the PAPER moving off its floor.
    if np.median(a[paper]) < 250:
        print(f"  FAIL p{stem}: paper p50 {np.median(a[paper]):.0f} < 250 -- "
              f"something is eating the paper")
PY

# 7. THE PAPER-YELLOWING FIELD.  Six checks, and each of them has been seen to
#    FAIL against a deliberately planted fault before it was trusted -- the
#    faults and what they printed are recorded under "What check 7 read" below.
#
# 7a. EVERY PAPER CLASS HAS A FIELD FILE, IT PARSES, AND IT ROUND-TRIPS.
#     FlatField re-emits the body through field_text() instead of digesting the
#     bytes it read, so this also catches a file this reader cannot reproduce
#     exactly -- which is the only way `field-sha` can lie.  The per-page gains
#     go through the same re-emission, so a `page-gain` line this reader
#     half-understands fails HERE: it is counted below, and a file with none
#     (one written before they existed) is legitimate and says 0.
$PY - <<'PY'
import r005_masters_sheet as R
for klass, f in sorted(R.FIELDS.items(), key=lambda kv: str(kv[0])):
    p = R.field_path(R.GRADES[klass])
    print(f"{str(klass):6s} {p}")
    print(f"       exists {p.exists()} | mode {f.mode} | field-sha {f.sha}")
    print(f"       {f.summary}")
    assert p.exists(), (f"no field file for paper class {klass!r} -- "
                        f"run r005_field.py")
    if f.mode == "fitted":
        body = "version 1" + p.read_text().split("version 1", 1)[1]
        assert body == f.text, "the field file does not re-emit identically"
        print(f"       half-page {f.half[0]:.2f} x {f.half[1]:.2f} mm, step "
              f"{f.step:g} mm, {len(f.gain['R']['bottom'])} samples/profile, "
              f"{len(f.page_gain)} per-page gain(s), round-trips")
PY

# 7b. THE STAMP: every master names the FIELD that made it, and it is the
#     current one for that page's paper class -- or the IDENTITY digest, which
#     is what a page whose traced box the field could not be anchored on must
#     carry.  A string comparison, like check 5, and for the same reason.
#
#     AT THE FIELD WINDOW'S BOUNDARY, TRUST THE STAMP'S OWN `field` LINE OVER
#     THIS RE-DERIVATION.  The step tests the UNROUNDED page size; the stamp
#     prints it rounded, and re-deriving field_box_ok() from the rounded number
#     can disagree.  MEASURED on SH8606 p168: the stamp says `page-size
#     209.3 x 301.0 mm` and `FIELD not applied: 301.0 mm is outside the
#     205-212 x 293-301 mm` -- the real height is a hair over 301 -- while this
#     check read 301.0 as anchored and asserted the master was STALE.  It was
#     not; the step's own decision is in the stamp.  Where the page size is
#     within 0.05 mm of a FIELD_PAGE_MM bound, the stamp's "NOT APPLIED" wins.
#     (Same family as check 3: a check that reads a different artefact from the
#     step it checks.)
$PY - <<'PY'
import hashlib, os, re
import r005_masters_sheet as R
ident = hashlib.sha1(R.field_text("identity").encode()).hexdigest()[:12]
bad = []
for f in sorted(os.listdir(R.OUT_MASTER)):
    if not f.endswith(".stamp.txt"):
        continue
    s = (R.OUT_MASTER / f).read_text()
    page = int(f[:3])
    sha = re.search(r"^field-sha\s+(\S+)$", s, re.M).group(1)
    w, h = (float(v) for v in
            re.search(r"^page-size\s+([\d.]+) x ([\d.]+) mm$", s, re.M).groups())
    anchored = R.field_box_ok(w, h)
    want = R.field_for(page).sha if anchored else ident
    ok = sha == want
    bad += [] if ok else [f]
    print(f"{f[:3]} {sha} {'anchored    ' if anchored else 'NOT ANCHORED'}",
          "CURRENT" if ok else f"*** WRONG or STALE (want {want}) ***",
          "|", re.search(r"^field\s+(.*)$", s, re.M).group(1))
assert not bad, f"{len(bad)} master(s) do not name the current field: {bad}"
PY

# 7c. THE PROFILES' CENTRE GAIN IS EXACTLY 1.0, per channel and either parity.
#     The whole correction is defined relative to the page's own centre -- Pc is
#     measured there -- so a centre gain other than 1.0 is a global tone shift
#     wearing a flat field's clothes, and nothing downstream could see it.
#
#     It is asked WITHOUT a page (`page=None`), deliberately: this is the
#     question about the SHAPE of the field.  A real page's centre gain is its
#     own `page-gain` and is NOT 1.0 -- that is the point of it -- and 7f is
#     the check on that term.
$PY - <<'PY'
import numpy as np
import r005_masters_sheet as R
for klass, f in sorted(R.FIELDS.items(), key=lambda kv: str(kv[0])):
    if f.mode != "fitted":
        print(f"{str(klass):6s} identity -- gain is 1.0 everywhere")
        continue
    for recto in (True, False):
        g = f.gain_at([0.0], [0.0], recto)[0, 0]
        print(f"{str(klass):6s} {'recto' if recto else 'verso'} centre gain "
              f"R {g[0]:.6f} G {g[1]:.6f} B {g[2]:.6f}")
        assert np.allclose(g, 1.0, atol=1e-6), "centre gain is not 1.0"
PY

# 7d. ALL FOUR HALF-PROFILES ARE MONOTONE outward from the page centre, and
#     start at exactly 1.0.  Monotonicity is the constraint that keeps the ink
#     collinearity (see the rule) from putting a bright RING into the field,
#     and it is imposed by a cumulative maximum inside the fit -- so if it ever
#     stops holding, something between the fit and the file has reordered or
#     re-rounded the samples.
$PY - <<'PY'
import numpy as np
import r005_masters_sheet as R
for klass, f in sorted(R.FIELDS.items(), key=lambda kv: str(kv[0])):
    if f.mode != "fitted":
        print(f"{str(klass):6s} identity -- no profiles")
        continue
    for cn in "RGB":
        for side in R.FIELD_SIDES:
            g = f.gain[cn][side]
            d = np.diff(g)
            print(f"{str(klass):6s} {cn} {side:7s} centre {g[0]:.5f} -> edge "
                  f"{g[-1]:.5f}   worst step {d.min():+.5f}")
            assert g[0] == 1.0, f"{cn} {side} does not start at 1.0"
            assert d.min() >= 0.0, f"{cn} {side} is not monotone outward"
PY

# 7e. PAPER NEUTRALITY AT THE EDGES, MEASURED ON THE PUBLISHED MASTER.  This is
#     the check that the correction did what it is for: the ink-free paper in a
#     band 2/6/12/25 mm inside each traced edge must read as the same colour as
#     the page's own centre.  Bands are taken 20 mm clear of the corners, and a
#     band whose "paper" does not come out at 230 or above is full-bleed art and
#     is skipped -- otherwise a photograph running to the trim is measured as
#     yellowed paper.
#
#     THE 230 CUT ADMITS PALE PRINTED TINT, AND A ROBUST STATISTIC DOES NOT
#     RESCUE IT.  MEASURED on SH10 p011, bottom 25 mm: 29.73 DN mean against a
#     6.0 ceiling, on a band crossing a printed pale-yellow figure box at RGB
#     251/246/221 -- above the cut, so not skipped, and its R-B IS 30 by
#     construction.  Control proposed a median instead of a mean; the builder
#     measured it and DISPROVED that: over the band's top-15 % luminance
#     pixels, n=41812, mean 29.73 and MEDIAN 39.00, p25 0.0, p75 58.0.  The box
#     is most of the bright pixels in the band, so every centre statistic reads
#     the box.
#
#     BROWNING AND PALE INK ARE THE SAME COLOUR; THE DIFFERENCE IS SPATIAL.
#     Browning rises monotonically toward the trim and is present on EVERY page
#     of a class; printed art has a sharp edge and is a per-page event.  So the
#     next form of this check compares each band against THAT BAND'S
#     DISTRIBUTION ACROSS THE CLASS -- p011's bottom 25 mm against the other
#     160 bottom 25 mm bands -- and flags an outlier, which is then looked at.
#     That is the language p031's proof already used ("against a class median
#     of 0-1 % tinted"), it would have caught p031, and it would have passed
#     p011.  NOT BUILT: it was found mid-build on SH10 and a check is not
#     rewritten under a running issue.  Until it is, a band that fails here is
#     diagnosed by eye and recorded with the art's RGB, as SH10 p011 was.
#
#     MEASURED on SH8605's 099 120 114 162 008, built both ways: mean
#     |d(R-B)| to the page centre 6.12 DN with the field off and 0.58 with it
#     on, worst band 28.83 -> 2.87.  The ceilings below are ~3x the measured
#     value and under a third of the uncorrected one, so they sit in the middle
#     of a gap an order of magnitude wide.
$PY - <<'PY'
import re, sys
import numpy as np
from PIL import Image
import r005_masters_sheet as R
Image.MAX_IMAGE_PIXELS = None
PAGES = ["099", "120", "114", "162", "008"]   # <- this issue's sampled pages
BANDS, GUTTER_MM, HALF_MM, PAPER_MIN = (2, 6, 12, 25), 20.0, 1.5, 230.0
MEAN_MAX, WORST_MAX = 2.0, 6.0

def paper(rgb):
    C = rgb.reshape(-1, 3).astype(np.float64)
    L = C @ R.FIELD_LUM
    sel = C[L >= np.percentile(L, 85)]
    if len(sel) < 500:
        return None
    m = sel.mean(0)
    return m if m @ R.FIELD_LUM >= PAPER_MIN else None

gaps = []
for stem in PAGES:
    s = (R.OUT_MASTER / f"{stem}.stamp.txt").read_text()
    pw, ph = (int(v) for v in
              re.search(r"^page-px\s+(\d+) (\d+)$", s, re.M).groups())
    a = np.array(Image.open(R.OUT_MASTER / f"{stem}.png").convert("RGB"))[:ph, :pw]
    g, hw, c = int(GUTTER_MM * R.MM), int(HALF_MM * R.MM), int(18 * R.MM)
    ctr = paper(a[ph // 2 - c:ph // 2 + c, pw // 2 - c:pw // 2 + c])
    if ctr is None:
        print(f"p{stem}: no paper at the page centre -- skipped"); continue
    for name in ("bottom", "top", "gutter", "fore"):
        for d in BANDS:
            lo, hi = int(d * R.MM) - hw, int(d * R.MM) + hw
            sl = {"top": (slice(lo, hi), slice(g, pw - g)),
                  "bottom": (slice(ph - hi, ph - lo), slice(g, pw - g)),
                  "gutter": (slice(g, ph - g), slice(lo, hi)),
                  "fore": (slice(g, ph - g), slice(pw - hi, pw - lo))}[name]
            v = paper(a[sl])
            if v is None:
                continue
            gaps.append((stem, name, d,
                         (v[0] - v[2]) - (ctr[0] - ctr[2]),
                         (v @ R.FIELD_LUM) - (ctr @ R.FIELD_LUM)))
for name in ("bottom", "top", "gutter", "fore"):
    for d in BANDS:
        v = [x for x in gaps if x[1] == name and x[2] == d]
        if v:
            print(f"  {name:7s} {d:3d} mm   |d(R-B)| "
                  f"{np.mean([abs(x[3]) for x in v]):6.2f}   dL "
                  f"{np.mean([x[4] for x in v]):+7.2f}   n={len(v)}")
mean = np.mean([abs(x[3]) for x in gaps])
worst = max(gaps, key=lambda x: abs(x[3]))
print(f"  ALL BANDS: mean |d(R-B)| {mean:.2f} DN (max {MEAN_MAX}), "
      f"worst band p{worst[0]} {worst[1]} {worst[2]} mm "
      f"{abs(worst[3]):.2f} DN (max {WORST_MAX})")
assert mean <= MEAN_MAX, (f"the paper at the page edges is {mean:.2f} DN off "
                          f"the page's own centre -- the field is not working")
assert abs(worst[3]) <= WORST_MAX, f"band {worst[:3]} is {abs(worst[3]):.2f} DN off"
PY

# 7f. THE PER-PAGE TERM, AND HOW MUCH OF IT IS BROWNING.  The profiles are the
#     SHAPE of the browning; this is how browned each page is -- or so the term
#     is meant to be, and on SH8608 it measurably is not, which is what this
#     check is for.  Five things, and each is a way the term could be something
#     else:
#
#       * the class MEDIAN page is exactly 1.0 -- otherwise the field is
#         shifting the class's whole level, which is the grade's job and is
#         anchored on the measured white point;
#       * every page named belongs to this class -- a line for a page of the
#         other stock would scale it by a level measured on paper it is not
#         printed on;
#       * BROWNING IS CHROMATIC.  The profiles' own signature is B moving ~30x
#         as far as R (1.37 against 1.01 at the foot).  Split each page's gain
#         into its grey part (the geometric mean over RGB) and what is left,
#         and report the GREY SHARE of the variance.  A term that is mostly
#         grey is a per-page LEVEL term, and on this corpus a level term is
#         partly the page's ink: MEASURED on SH8608, grey share 0.89,
#         corr(log grey, raw ink coverage) +0.42, corr with the page's
#         darkest-ink level -0.43.  See "Two terms", above;
#       * HARD_BAND bounds a LEVEL error, NOT browning.  SH8608's own worst
#         page needs 1.21 in R (+44 DN) and is a mismeasured page -- but
#         SH8607's 170-176 need B 1.252-1.303 against R 1.04-1.06 and are
#         simply the back of the book.  BEFORE treating an over-band page as
#         mismeasured, test all three: are the over-band pages the issue's
#         OUTERMOST interior leaves, is the gain CHROMATIC (B moving ~5x R),
#         and is it MONOTONE in page number?  SH8607: median B gain 0.99 at
#         pp3-40 rising to 1.22 at pp151-178, corr(page, log gB/gR) +0.79, the
#         thumbs' own white R-B 38 at p003 to 68 at p178.  That is browning;
#         accept it if 7e on the published masters is clean (it was: mean
#         |d(R-B)| 0.90 DN, worst band 4.39 against 6.0);
#       * the stamp beside each master carries that page's own line, so a
#         master and the field file cannot disagree about which scalar made it.
#
#     A class with NO per-page gains is reported and skipped, not failed: an
#     identity field has none by definition, and a field file written before
#     these lines existed is legitimate (see "Two terms", above).
$PY - <<'PY'
import os, re
import numpy as np
import r005_masters_sheet as R
HARD_BAND, FLAG = 0.25, 0.05     # refuse / list for inspection
for klass, f in sorted(R.FIELDS.items(), key=lambda kv: str(kv[0])):
    if f.mode != "fitted" or not f.page_gain:
        print(f"{str(klass):6s} {f.mode}, {len(f.page_gain)} per-page gain(s) "
              f"-- nothing to check")
        continue
    pages = sorted(f.page_gain)
    G = np.array([f.page_gain[p] for p in pages])
    LG = np.log(G)
    for c, cn in enumerate("RGB"):
        q = np.percentile(G[:, c], (0, 10, 50, 90, 100))
        print(f"{str(klass):6s} {cn} min/p10/p50/p90/max "
              + " ".join("%.5f" % v for v in q)
              + f"   sd {G[:, c].std():.5f}")
        assert abs(np.median(G[:, c]) - 1.0) < 5e-6, \
            f"{cn}: the class median page is {np.median(G[:, c]):.6f}, not 1.0"
        # ONE FENCE MUST NOT HIDE ANOTHER.  As a bare assert this killed the
        # stamp-agreement half of 7f too, so a browned issue lost both checks.
        # Report, and fail only what is not adjudicated as browning above.
        worst = np.abs(G[:, c] - 1.0).max()
        if worst > HARD_BAND:
            print(f"  OVER BAND {cn}: a page needs {worst:.4f} of gain -- "
                  f"test outermost/chromatic/monotone before calling it a "
                  f"level error, and record the verdict in reviewed/")
    wrong = [p for p in f.page_gain if R.grade_for(p).klass != klass]
    assert not wrong, f"pages of another class in {klass}'s field: {wrong}"
    lgrey = LG.mean(1)
    print(f"{str(klass):6s} GREY SHARE of the variance "
          f"{lgrey.var() * 3 / LG.var(0).sum():.2f}  "
          f"(1.00 = a pure level term, 0 = pure browning); grey sd "
          f"{lgrey.std():.4f}, chromatic log(gB/gR) sd "
          f"{(LG[:, 2] - LG[:, 0]).std():.4f}")
    loud = [p for p, g in zip(pages, G) if np.abs(g - 1.0).max() > FLAG]
    print(f"{str(klass):6s} {len(f.page_gain)} page(s), median 1.0, all in "
          f"class; {len(loud)} beyond {FLAG:.0%}: {loud}")
    print(f"{str(klass):6s} ^ CHECK THOSE PAGES BY EYE before publishing them: "
          f"on SH8608 they were the darkest, heaviest-inked pages and the "
          f"gain was an ink artefact, not browning.")
bad = []
for fn in sorted(os.listdir(R.OUT_MASTER)):
    if not fn.endswith(".stamp.txt"):
        continue
    s = (R.OUT_MASTER / fn).read_text()
    page = int(fn[:3])
    said = re.search(r"^field-page-gain\s+(.*)$", s, re.M)
    if said is None:
        continue                      # a master built before this line existed
    g = R.field_for(page).page_gain.get(page)
    want = ("(none -- this page has no `page-gain` line)" if g is None
            else "%.5f %.5f %.5f" % tuple(g))
    # A page the field was not applied to at all stamps identity, and then the
    # per-page gain it does NOT carry is the honest answer too.
    if "identity" in re.search(r"^field\s+(.*)$", s, re.M).group(1):
        want = "(none -- this page has no `page-gain` line)"
    if said.group(1) != want:
        bad.append((fn, said.group(1), want))
print(f"{len(bad)} stamp(s) disagree with the field file about the page gain")
for fn, got, want in bad:
    print(f"  {fn}: stamp {got!r}, field file {want!r}")
assert not bad
PY
```

### What it read, on the twelve pages verified

**1, 2, 3.** All twelve masters are 5457 × 7181 px, and every one re-measures
**+0.00 deg** of residual skew — including 092, whose scan is 1.08 deg out, and
152, whose scan is 0.62 deg out.

**4.** The bands, and every non-zero one accounted for:

| page | class | traced | non-zero bands | what it is |
|---|---|---|---|---|
| 001 | A4 sheet | 210.1 × 296.0 | top 7.9 %, left 18.6 % dark; 7.8–21.6 % "prop" on all four | the **full-bleed cover**: teal border and black photo to the trim, and the orange corner banners, which trip the prop test (see below) |
| 002 | cover leaf | 223.2 × 295.7 | left 14.0 % "prop", 0.13–0.17 % dark | the yellow `SOFTWEAR-SERVICE` panel running to the left trim |
| 006 | A4 sheet | 208.6 × 298.5 | right 27.4 % dark, bot 1.4 % | the C128 board photo bleeding to the torn edge; the foot is the printed rule, 2–3 mm **inside** the trim |
| 041 | A4 sheet | 208.2 × 296.8 | top 1.0 % "prop" | the printed section banner |
| 056 | A4 sheet | 210.7 × 297.7 | bot 0.53 % | the printed footer rule, 5–6 mm inside the trim |
| 092 | A4 sheet | 212.1 × 298.3 | top 0.55 %, bot 0.25 % | the same two |
| 147, 148 | A4 sheet | 215.0 × 296.0, 209.3 × 296.4 | ≤ 0.17 % | the footer rule |
| 149–152 | Zahlkarte | 143.7–144.5 × 203.5–205.1 | **0.000 % on every band** | — |

Every dark run was located before it was accepted: on 006, 056, 092 and 147 the
dark rows sit 2–6 mm **inside** the foot, which is where a printed rule is and
not where a paper edge is. **No bed and no prop survives on any of the twelve.**

**The prop column reads printed ink on a full-bleed page, and that is a
limitation of the check, not of the master.** `prop_mask` is "yellow and
bright", which is true of the physical prop under the sheet and equally true of
a printed orange banner. On the ink/bed pages the real prop cannot be there at
all: it is part of the bed mask that found the sheet in the first place.

**5.** Twelve of twelve masters carry `grade-sha 2b29e17a6be4`, the sha of the
`colors.txt` of the day plus `OCRLEVEL 30 100`; the PNG chunk equals the
sidecar on all twelve. (The `OCRLEVEL` term is gone from the fingerprint with
the curve, so a master built today has a different sha for the same
`colors.txt` — which is correct: the fingerprint answers "were these pixels
made with these numbers".)

**6.** — **HISTORICAL. This row recorded the black-point curve, which no
longer exists**, and the figures below cannot be reproduced by the check as it
now stands (nor, as it turns out, by the check as it stood: both of its
`Image.open()` calls read `OUT_MASTER`, so the two columns were the same file).
Kept as the record of what the curve did when there was one:

| page | ink in window | glyph p50 figure → master | paper p50 figure → master |
|---|---|---|---|
| 006 | 5.1 % | 87 → **15** | 255 → 255 |
| 041 | 5.1 % | 95 → **26** | 255 → 255 |
| 056 | 10.3 % | 79 → **3** | 255 → 255 |
| 092 | 4.0 % | 87 → **15** | 255 → 255 |

**p117 fails, and nothing was published for it** — see below.

### What check 7 read, and the fault each check was seen to catch

**A check that has never been seen to fail is not a check.** Every one of 7a–7f
was run twice: once against a real build, and once against a deliberately
planted fault. Measured on SH8605 — `field_low.txt` fitted on 190 pages,
`field_high.txt` identity, and masters built for 099, 120, 114, 162, 008 and
193 both with the field and with `FIELD_CORRECTION = False`.

| check | on the real build | planted fault | what it printed |
|---|---|---|---|
| **7a** exists / parses / round-trips | `low` fitted `59bbbe19fc02`, 298 samples per profile, round-trips; `high` identity `038549436824` | `field_low.txt` removed | `AssertionError: no field file for paper class 'low' -- run r005_field.py` |
| | | `gain G top` renamed to `gain G middle` | `r005: …/field_low.txt: bad gain line gain G middle` |
| | | one sample respelled `1.00000` → `1.0` (same number) | `AssertionError: the field file does not re-emit identically` |
| **7b** the stamp names the current field | all six masters CURRENT; 193 `NOT ANCHORED`, carrying the identity digest | one digit of p120's `field-sha` changed | `120 59bbbe19fc03 … *** WRONG or STALE (want 59bbbe19fc02) ***` then `AssertionError: 1 master(s) do not name the current field: ['120.stamp.txt']` |
| **7c** centre gain is 1.0 | `1.000000 / 1.000000 / 1.000000`, both parities | the whole `gain B fore` profile × 1.003 | `AssertionError: centre gain is not 1.0` |
| **7d** four monotone profiles | worst step `+0.00000` on all twelve | one mid-profile sample of `gain B bottom` pushed down by 0.004 | `B bottom  centre 1.00000 -> edge 1.35234  worst step -0.00400` then `AssertionError: B bottom is not monotone outward` |
| **7e** paper neutrality at the edges | mean \|d(R−B)\| **0.58 DN**, worst band 2.87 | the same five pages built with `FIELD_CORRECTION = False` | `ALL BANDS: mean |d(R-B)| 6.12 DN (max 2.0), worst band p099 bottom 2 mm 28.83 DN` then `AssertionError: the paper at the page edges is 6.12 DN off the page's own centre -- the field is not working` |
| **7f** the per-page term *(measured on SH8608's refitted `low`, 158 pages)* | median 1.000000 per channel, all pages in class, grey share 0.89, 14 pages beyond ±5 % listed | every `page-gain` × 1.01 | `AssertionError: R: the class median page is 1.010000, not 1.0` |
| | | p063 (already the class's highest, so the median cannot move) pushed to 1.30 | `AssertionError: R: a page needs 0.3000 of gain` |
| | | a correctly spelled unit-gain line added for p001, which is on the `high` stock | `AssertionError: pages of another class in low's field: [1]` |
| | | one `page-gain` line respelled, duplicated, left with two channels, or given a negative gain | `r005: …/field_low.txt: bad page-gain line …` / `… page 077 has two page-gain lines` / `… page-gain 077 is not positive` / 7a's `the field file does not re-emit identically` |

A centre gain other than 1.0 is necessarily a profile that does not start at
1.0, so 7c's fault trips 7d as well; the reverse is not true, which is what the
7d fault shows.

**7e, band by band, on the published master** — five pages, mean over them:

| band | OFF \|d(R−B)\| | ON \|d(R−B)\| | OFF dL | ON dL |
|---|---|---|---|---|
| bottom 2 mm | 22.93 | 0.57 | −9.70 | +3.34 |
| bottom 6 mm | 20.75 | 0.57 | −8.32 | +3.34 |
| bottom 12 mm | 8.52 | 0.57 | +1.06 | +3.34 |
| top 2 mm | 16.59 | 0.57 | −5.79 | +3.34 |
| top 6 mm | 9.54 | 0.57 | −0.39 | +3.34 |
| gutter 2 mm | 5.95 | 0.57 | +1.79 | +3.34 |
| fore 2 mm | 4.50 | 0.57 | +1.86 | +3.34 |
| **all 16 bands** | **6.12** | **0.58** | +0.63 | +3.38 |

0.57 is the floor of the measurement, not a residual: on the graded master the
paper is at 255 and `R − B` of a clipped white is 0, so a band that reads 0.57
is a band that has become paper white like the centre. That is also why the
**raw** figures in *The amplitude is 1.0* (16.42 → 3.31 DN) are the ones to
quote for the method and these are the ones to quote for the artefact.

**And the bad-box guard, planted the other way round.** With `FIELD_PAGE_MM`
widened to 160–220 × 250–310 mm, p193 is accepted into the fit and
`field_box_ok(204.2, 297.1)` returns `True`, i.e. the application would correct
it too. p035 is *still* rejected, by the independent `uncropped sheet` test —
two guards, and only one of them is a millimetre range.

### The switch, proved against the masters that were already there

A one-off measurement, recorded because it cannot be re-run once this change is
the only code there is. SH8605's `masters600/` was built by the code *before*
this correction existed. Rebuilding 099, 120, 114, 162, 008, 193, 001 and 197
with `FIELD_CORRECTION = False`:

| page | field off | field on |
|---|---|---|
| 099 120 114 162 008 | **bit-identical** to the published master | 22–41 % of pixels move, max \|d\| 85–107 |
| 193 (box not anchorable) | bit-identical | **bit-identical** — the guard really does leave it alone |
| 001 197 (`high`, identity field) | bit-identical | **bit-identical** |

So the switch is a true switch: off, this step produces the same masters it
produced before `level_and_trace()`, `Traced.locate()`, `FlatField` and the
extra stamp lines existed. That is the check that the refactor moved code and
nothing else — including on the `ink/bed` pages, which the sampled low-class
pages never exercise.


(This block is FENCED SEPARATELY on purpose: it used to sit after the closing
``` of the Verification block above, so anyone extracting that fence dropped 7g
without noticing. SH10 added it back by hand, 2026-11-15.)

```bash
# 7g. NO PAGE GOES OUT WITHOUT ITS FIELD.  Checks 7a-7f all ask whether the
#     field is RIGHT.  None of them asks whether it was APPLIED AT ALL, and the
#     step is allowed to skip it: a page whose traced box falls outside
#     FIELD_PAGE_MM gets FlatField(identity) and the honest stamp line
#     `field  identity -- NOT APPLIED -- <why>`.  That line is true, and 7b
#     verifies that it is true.  It is also the whole of the record.
#
#     MEASURED on SH09 p031, and it reached the OWNER before it reached a
#     check.  The tracer read the sheet as 149.0 x 297.4 mm, which matches no
#     page class, so the step published the whole levelled sheet at
#     213.3 x 305.0 mm; field_box_ok() said no; and the page was graded with NO
#     yellowing correction -- no fallback geometry, no window anchor, nothing.
#     reviewed/recover_031.py then rescued the A4 window out of that master and
#     did not apply the field either, so the delivered page has the right
#     geometry and the wrong paper.  On the delivered image the fore edge runs
#     +14.6 DN R-B across its whole length in the outer 3 mm with 99 % of the
#     paper visibly tinted, and the top edge +16.1 DN at 100 %, against a class
#     median of 0-1 % tinted and |R-B| <= 1.2.  Every other page of the issue
#     carries the correction; this one page shows the browning the chain exists
#     to remove.
#
#     The note sat in ONE stamp of 168 and nothing aggregated it.  How rare is
#     it?  Not knowable from here, and say so rather than guess: a sweep of
#     every masters600 stamp ON DISK found this one page, but SH09 is the only
#     issue whose tmp survives -- the rest were cleaned.  What IS known is that
#     trace failures are not unique to SH09: "Known outliers" below records two
#     of 152 on an earlier issue.  Whether those pages also went out without
#     their field, nobody checked, because until now nothing asked.  THE STEP
#     CANNOT ALWAYS ANCHOR A FIELD; IT CAN ALWAYS REFUSE TO PASS WITHOUT SAYING
#     HOW MANY PAGES IT GAVE UP ON.
#
#     The only way past is a RULING, recorded by page in
#     issues/<ID>/reviewed/field-not-applied.txt, one `NNN <reason>` per line.
#     A page listed there is a page somebody has actually looked at.
#
#     AND THE RULING HAS TWO SHAPES.  p031 made this read as "repair it", and
#     SH10 p023 is the other kind: a FULL-BLEED AD, where the trace may be
#     perfectly right and there is no paper to correct at all.  Diagnose before
#     disposing, because the two want different evidence:
#
#     (a) THE TRACE IS WRONG -- the box is outside FIELD_PAGE_MM but the leaf
#         really is ~210 x 297.  This is p031.  Hand-trace the box, apply
#         field_low with it, and record the proof: per cent of paper tinted at
#         0-3 / 3-6 / 6-10 mm, fore edge and top, BEFORE and AFTER.  Shipping
#         it uncorrected is the owner's call and nobody else's -- his words on
#         SH09 were that we cannot just say we did not de-yellow this page.
#
#     (b) THE TRACE IS RIGHT AND THERE IS NO PAPER -- the ink covers the leaf
#         to the trim.  The identity field is then the CORRECT answer and not a
#         failure.  The entry must still carry a number: the uninked paper area
#         on the page, in mm2 and as a per cent, with the threshold it was
#         judged against.  This is control's ruling, not the owner's; he is
#         asked about ink on paper, not about arithmetic on an ad.
#
#     The check exists so that the page is SEEN, not so that it is always
#     repaired.  A line in field-not-applied.txt that says "no paper to
#     correct, 0.4 % uninked, measured" is a pass; the same line without the
#     number is not.
$PY - <<'PY'
import os, re, pathlib
import r005_masters_sheet as R
import r000_issue
# ANCHOR THE PATH ON THE REPO, NOT ON THE CWD.  This read
#     pathlib.Path("issues") / R.ISSUE / ...
# and every fence in this file `cd`s to tools/img/scan2ocr/rules first (that is
# what $PY's spelling requires), where `issues/` does not exist.  So `accepted`
# was ALWAYS EMPTY and 7g could not be made green by any ruling: a page stamped
# NOT APPLIED stayed "NOT RULED ON" for ever.  A CHECK THAT CANNOT PASS, in the
# check written to stop pages going out unseen -- caught by the SH10 builder
# reading it before running it, 2026-11-15.
#
# WHY IT SURVIVED ITS OWN TWO-WAY TEST: `R.OUT_MASTER` is absolute (it comes
# from the issue descriptor), so the stamp sweep worked from any directory and
# only the ruling file was relative; and control tested the pass branch from
# the REPO ROOT with a planted file, not from the cwd the fence prescribes.
# SH09's issues/SH09/reviewed/field-not-applied.txt was never created at all --
# p031 was repaired instead, so SH09 ends with zero NOT APPLIED stamps and 7g
# passes it trivially. The defect needed an issue with a genuinely unrepaired
# page to show, and SH10 p023 is the first.
#
# THE LESSON, for every fence in this file: in a block that `cd`s, any path not
# derived from the descriptor is suspect. Derive it.
acc = pathlib.Path(r000_issue.ISSUES_ROOT) / R.ISSUE / "reviewed" / "field-not-applied.txt"
accepted = {}
if acc.exists():
    for line in acc.read_text(encoding="utf-8").splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            # A LIST PER PAGE, NOT ONE LINE. `accepted[page] = line` silently
            # dropped a second ruling for the same page, so a revised or
            # contradictory ruling could sit in the file unread. Same shape as
            # SH10's override check, where a dict keyed by page let the second
            # record REPLACE the first and the check went green over a missing
            # override (r005_a4_window, 2026-11-15).
            accepted.setdefault(line.split()[0].zfill(3), []).append(line)
skipped = []
for f in sorted(os.listdir(R.OUT_MASTER)):
    if not f.endswith(".stamp.txt"):
        continue
    s = (R.OUT_MASTER / f).read_text()
    fl = re.search(r"^field\s+(.*)$", s, re.M).group(1)
    kl = re.search(r"^page-class\s+(.*)$", s, re.M).group(1).strip()
    if "NOT APPLIED" in fl or kl == "uncropped sheet":
        skipped.append((f[:3], kl, fl))
for p, kl, fl in skipped:
    print(f"{p}  page-class {kl!r}  |  {fl}",
          ("<= ACCEPTED (%d line%s): %s" % (len(accepted[p]),
                                            "" if len(accepted[p]) == 1 else "s",
                                            " | ".join(accepted[p]))
           if p in accepted else "<= NOT RULED ON"))
print(f"pages delivered without the paper-yellowing field: {len(skipped)}; "
      f"ruled on by the owner: {sum(1 for p, _, _ in skipped if p in accepted)}")
unruled = [p for p, _, _ in skipped if p not in accepted]
assert not unruled, (
    f"these pages were graded with NO paper-yellowing correction and nobody has "
    f"ruled on them: {unruled}.  Either give the page a traceable box and "
    f"re-grade it, or record the owner's decision in {acc}.")
PY
```


## Known outliers — two pages of 152 do not trace

Seven pages used to fail. Six of them were not outliers at all, only pages
printed on the **other stock** in this issue, and they now trace from ink vs bed
and pass as their own classes: 001, 002, 147 and 148 (the folded A3 cover leaf)
and 149–152 (the Zahlkarte). Two pages still fail, and **both are trace
failures, not size classes** — there is nothing about the paper that is
different, only about what the tracer can see.

### p117 — the tracer follows the panel, not the sheet

An ordinary A4 ad page — a te-wi book advertisement on a **full-bleed dark-brown
ground**. Both edge finders fail on it:

| finder | what it traces | why |
|---|---|---|
| paper vs bed (the one it takes: its paper fraction is 0.545, far above `FULLBLEED_PAPER_FRAC`) | **165.6 × 267.9 mm** | the paper mask sees only the ad's cream **panel** inside the dark ground, and traces that. `debug600/117.png` shows all four green lines sitting inside the printed border |
| ink vs bed, at the `BED_LUM` every other page uses | **170 × 115 mm** | the ad's brown ground measures lum 45–72 against a bed at 21–40; the flood walks straight into the page |

A bed threshold that does trace p117 exists — at `lum < 40` the ink/bed finder
returns 209–210 × 296 mm — but it is 30 levels below the one that works
everywhere else, and at that level the bed on 001, 006, 056 and 092 stops being
caught. It would be a constant tuned to one page, which is the thing this step
does not do.

### p007 — a foot traced from too narrow a base

**208.7 × 304.0 mm**, 7 mm too tall. The page is a full-page circuit-board
photograph with text only at the foot and in a caption column, so only **25 % of
the frame's columns** are more than `BODY_PAPER_FRAC` paper and the top and
bottom lines are fitted from that narrow base. The sheet is also **flush with
the frame at the top** (nothing above the red banner), so the head trace lands
at 0 and every millimetre of error at the foot goes straight into the height.
`debug600/007.png` shows it: three lines on the trim, and the foot line down in
the prop.

This one is worth re-measuring rather than deciding — the fix is a better rule
for which columns carry a top/bottom sample, not a looser gate — but it is one
page and the constants that would change are the ones 006, 041, 056 and 092 were
verified against.

### What happens to a failed page

Its four publishable artefacts are deleted, `debug600/NNN.png` is **kept** (it
is the artefact that explains the failure, and the size gate's message points at
it), the page is named on stderr, and the process exits non-zero with the list.
The disposition of 007 and 117 — crop by hand, re-trace, or accept the issue
without them — belongs in the issue's `LOG.md`. "The step refused it" is not a
decision.

### The tally

Fourteen pages have been run through the current code: **12 published, 2
failed**. The remaining 138 were traced at thumb resolution only, where all of
them land inside the A4 window (208.9–212.0 × 294.0–298.5 mm). A full sweep is
still the thing that settles the count, and it has not been run.

## Notes

- Constants live at the top of `r005_masters_sheet.py`, heavily commented, and
  everything describing paper is written in **millimetres**. No CLI knobs, no
  env knobs — different agents used an env surface differently once and produced
  numbers for files that never existed.
- **Read `FINDINGS.md` before changing anything here.**
- The prototype this step was verified against traced 006, 041, 056 and 092. Any
  change to the tracing constants should be re-measured on all four before a
  full sweep: 006 is the full-bleed-photo case, 041 the recto flush cut, 056 the
  bed-at-the-foot case, 092 the worst skew and the open corner defect.
- Since the ink/bed finder exists, **eight** more pages belong to that set:
  001 (a cover printed to all four trims), 002 (the fold flap, the only page in
  its class), 148 (white margins but the wrong stock — the case that proves the
  switch is about the stock and not about bleed) and 151 (the one-pixel bridge
  to the prop). Any change to `BED_LUM`, `SHEET_OPEN_MM` or
  `FULLBLEED_PAPER_FRAC` has to be re-measured on those four as well.
- A change to `PAGE_CLASSES` changes `MASTER_W_MM`/`MASTER_H_MM`, and therefore
  every master's pixel size and every page-fraction downstream of it. Wipe
  `masters600/` and start from page 1, as above — this is not a change that can
  be made for one page.
- **The flat-field correction is in this variant only.** `r005_masters_spread`
  shares nothing with this file — it imports its constants and its grade from
  `r005_masters.py` — so a *spread*-bound issue gets no field, and its stamps
  carry no `field-sha`. Measuring a field for a clipped spread is a different
  geometry problem (two pages per frame, one of them with the facing page's
  gutter) and nobody has measured it.
- Levelling, masking and tracing now live in `level_and_trace()` /
  `Traced.locate()` rather than inline in `process()`, because `r005_field.py`
  needs **the same** four traced lines the master will be cut on — the field is
  anchored on that box. Two spellings of "where is the paper" would drift page
  by page and the drift would be invisible.

## NEVER `| tail` A LONG VERIFICATION BLOCK

r000 says never pipe a check's findings into `head`. **The same is true of
`tail`.** SH8607's first run of this block was piped into `tail -120` and lost
checks 1-6 entirely — the output that was read began in the middle of 7.
Write the whole output to a file and read the file.
