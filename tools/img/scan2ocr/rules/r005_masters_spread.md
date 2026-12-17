# 005 — Scan to 600 dpi master, SPREAD variant

**Applies to:** all — but only where the descriptor says `"binding": "spread"`.
A `"binding": "sheet"` issue runs `r005_masters_sheet` instead, and this
variant is then recorded in that issue's `LOG.md` as **not applicable —
binding**.

**Goal:** turn the raw ~2400 dpi scan of one half of a clipped A3 spread into
the levelled, graded, **logo-anchored exact-A4** 600 dpi master that `r010`
OCRs and `r145` cuts figures from. This is the first step of the chain; it
owns everything between the scanner and `r010`'s input.

**The thumbs are DERIVED, not found.** `thumb_150` points into `<tmp>`; a
`thumb/` directory sitting beside the scans is not an input and is not trusted
(r000, *A `thumb/` you FIND beside the scans is NOT an input*). Every threshold
below was measured on thumbs made with `magick -scale 6.25%` from a 2400 dpi
master -- byte-identical to the set beside the scans, verified on 8610 p050 and
8612 p002/p050/p150 -- and does not transfer to a set made any other way.


This is a **program step**: the orchestrator runs it, checks the exit status and
runs the Verification block below. There is no editorial judgement in it and
nothing to dispatch.

## The two variants

Step 005 exists in two **mutually exclusive** variants, chosen by the issue
descriptor's `binding` (`r000_orchestration.md`, *VARIANTS*; and
`r005_masters_sheet.md`, *The two variants, and why the suffix is not an
insertion*, for why this is not a `9b`):

| variant | the frame holds | the inner boundary | the master |
|---|---|---|---|
| `r005_masters_spread` | half of a clipped **SPREAD** (8610, the monthlies) | the **fold**, found from the binder-clip holes on it | exact A4, anchored on the printed wordmark |
| `r005_masters_sheet` | one loose **SHEET** (SH8601) | the torn fringe, traced | the traced trim, on a shared canvas |

Both write the same contract, `<tmp>/masters600/NNN.png`, and `r010` and
`r145` read that directory without knowing which variant filled it. What the
two share in code — the skew measurement, the paper and prop masks, `trace()`,
the separator call, the GCR undo, the archive writers, the stamp — lives in
`r005_masters.py`, the step's library (no suffix: it is not a third variant),
and the sheet variant's output was checked byte-identical across the move.

## What the paper actually is — measured on 8610's thumbs, not assumed

The monthly was disbound into **A3 sheets**, held in a rigid 6-hole binder
clip, and each sheet scanned twice — one A4 half per frame, with some overlap.
So every frame holds, measured on the 150 dpi thumbs of pages 10/11, 50/51,
100/101, 150/151 and 199/200, and the holes on p100/p101's `sheets600`:

| region | what | measured |
|---|---|---|
| top | a grey bed strip | mean RGB ~(130–190, …), lum ~130–185 — NOT the near-black bed of SH8601 (`BED_LUM` 70 does not see it; the paper-distance mask does, at city-block ~200 from `W`) |
| bottom | the yellow prop | (250, 218, 113), ~40 px at 150 dpi = ~7 mm deep; on `sheets600` its top starts 6.6–6.8 mm above the foot |
| outer side | usually **off-frame** — the paper runs to the frame edge | the border strip reads paper (190–210) on most pages |
| inner side | the **fold**, then the neighbour half of the same sheet | p100 ↔ p101 is the centre spread; the neighbour is blank margin on some pages, content on others |
| on the fold | **6 clip holes** — 3 vertical pairs, dark teardrops on a faint crease | 8.3–10.5 mm in from the inner frame edge on p100, 10.1–12.2 on p101 (NOT the ~20 mm the thumbs suggested); 0.42–1.06 mm **across** the crease and 0.51–2.84 mm **along** it (the punch tore the paper along the fold; two of the six are over 2 mm long), aspect up to 3.72, filled 0.51–0.71 of their box; 155–184 grey levels below their surround on the graded sheet, where paper is ~230 and the holes 16–31 at their darkest |
| the nearest type to the holes | an ad column on p100 | 19.2 mm in on p100, ~22 on p101 — a 7 mm gap between the farthest hole and the nearest type |

The grey levels above were read off `sheets600`, the **graded** PNG, because
that is what is visible on disk; the fold and logo finders themselves run
earlier, in `measure()`, on the levelled **UNGRADED** 600 dpi sheet (*The two
variants*, and `measure_geometry`'s own comment). The full 200-page sweep
proved the thresholds hold there, on the ungraded grey the finders actually
read: fold found on 196/200 pages, wordmark on 145/200, with no false
positive found among the 62 pages looked at (*What it read, on the full sweep*).

Sheet pairing is `k ↔ 201−k`. Parity: **even page → neighbour on the RIGHT,
odd → LEFT** (the same as 8609).

Consequences, and the reason this variant exists:

- There is no torn fringe and no paper edge on the inner side; the sheet
  variant's inner-edge logic has no input. The inner boundary is the fold, and
  the paper mask cannot see a fold — the neighbour half is paper too. The
  holes are the one physical mark of the fold that survives on every sheet.
- The outer trim is often not in the frame, so a trace-based page box would be
  a **lower bound** on the page there, and print-to-trim registration varies
  from page to page: a box that aligned the paper would misalign the type.
  That is why the master is anchored on the **printed wordmark** — the
  "64'er" glyph in the outer-bottom corner, the same on every page, registered
  to the content — and not on the paper. 8609's masters were made this way,
  exact A4 with one rigid offset per parity, and the corpus was measured on
  them.
- **Corrected 2026-11-03 (8701): the premise "print-to-trim varies, so align
  the type" is half true, and the half that is false cost content.** The
  wordmark-to-fold distance is not one value with jitter; it is **two**, split
  at the centre spread, and the same in 8701, 8611 and 8612. Since 8701 the
  window's **x comes from the certified fold** and only its **y** from the
  wordmark — see *Where the window is pinned, and why* under `cut`. 8609–8612
  were cut on the wordmark alone and are not re-cut (owner: a pass over old
  issues is theirs to start).
- Everything else the sheet variant does — skew, grade, stamps, the debug
  overlay, "publish and NOTE, never refuse" — transfers unchanged.

## This variant takes ONE profile, and `paper` high/low is not available here

`r005_masters.py` holds `ANCHORS`, `LEVELS`, `HAVE_PROFILE` and `GRADE_SHA` as
**module-level constants**: one profile per run, chosen when the module loads.
The sheet variant's per-page paper class is built on top of that in
`r005_masters_sheet.py` and **does not exist here**. A spread descriptor that
carries `paper` with `high_pages` is not honoured — every page is graded with
the single profile, silently.

So a spread issue uses the **legacy whole-issue `colors` key**, and the answer
to "which pages are on which paper" is *all of them are low*:

```json
"binding": "spread",
"colors": "/Users/mist/Documents/git/64er-magazin.de/issues/<ID>/colors.txt"
```

**The profile lives in the REPO, not beside the scans.** 8610, 8611 and 8612
all point at `issues/<ID>/colors.txt`. **SH8601 points at
`/Volumes/S/png/SH8601/colors.txt`** — inside the scan directory, which r000
says is never written to. That is the odd one out and must not be copied by
the next Sonderheft: the scan volume holds the only copy of the masters, and a
build that writes there has written into its own input.

**The path is ABSOLUTE.** Every real descriptor carries one — 8610, 8611 and
8612 all do — because the steps run from `rules/` and a relative path's
resolution is specified nowhere. Earlier versions of this example were
relative, which is the one form no descriptor actually uses.

A monthly's wrapper (the cover leaf and its inside pages, typically 1-4 and
the last two) IS a different, whiter stock, and on 8611's thumbs it reads
`244 237 235` against the interior. Grading it with the interior profile
leaves those four to six pages very slightly grey. **8610 shipped that way and
was signed off**; 8611 follows it (decided 2026-09-27) so the two issues read
alike. Changing it means giving this variant a per-page class first, which is
a code change, not a descriptor edit.

## What the grade is FOR: the plate, not the paper

See `README.md`, *THE CORE IDEA*. Step 005 is not making a faithful photograph
of a 1986 copy; it is recovering what the plates laid down. The paper is the
substrate, and the substrate is not the deliverable.

That is the standard every number below is held to, and it is stricter than
the one this file used to apply:

- **Where the plate laid no ink the answer is `255 255 255`.** Not "close",
  not "99.7 %". MEASURED on 8611's gate crops at 600 dpi 1:1: a clean interior
  blank band is **95.5 %** pure white — the other 4.5 % is fibre, mostly 1-6
  levels down but reaching L 115. At 1:1 that reads as texture, and it is
  texture no plate printed.
- **Browning at the trim is substrate, so it goes.** It is tempting to call it
  the artefact's patina and ship it. On 8611 the top 10 mm of every page
  renders `253 249 239` (B 14 under R), 11 levels at 2 mm, 6.5 at 6 mm, ~3
  from 12 mm in. The plate laid nothing there. It should be white.
- **`W` is not the paper's colour.** It is the threshold above which we
  declare that no ink was laid. A joint clamp of 95 % is not a good `W`; it is
  5 % of blank paper reported as ink the plate never laid. 8610's 94.8 % was
  the same error, unnoticed because nothing asked the question this way.

**One global `W` cannot meet that standard, and this is the open design
problem of step 005.** The paper is not uniform: it browns towards the trim
and varies fibre to fibre, so a single reference low enough to clamp the worst
paper is also low enough to dissolve the lightest ink. What the plate reading
asks for is a **per-page paper field** — the local paper white estimated as a
smooth, low-frequency surface and used as the density reference in place of
one constant — **and a floor under it**. Two mechanisms, not one. MEASURED on
8611, raw, no grading, nothing in the chain touched:

| clamp-to-white fraction | interior blank band | trim band (0.8-15 mm) |
|---|---|---|
| one global `W` | 99.7 % | 57.7 % |
| local field, q=p2, radius 2 / 5 / 10 mm | 96.6 / 96.7 / 96.7 % | 81.3 / 80.5 / 80.4 % |

**The field fixes browning and does NOT fix fibre.** +23 points at the trim,
and *worse than one constant* on clean interior paper, because a local low
percentile there sits above the global `W`. Radius makes no difference from 2
to 10 mm. The reason is definitional: fibre is high-frequency and sits just
below its local paper, which is the same signature as a light halftone dot, so
no smooth surface can separate them. An earlier version of this section
claimed the field removes both. It does not.

**The second mechanism is a floor, and it is safe only at 2400 dpi.** Ink
below `k × field` is zero. Measured on the interior blank band **at 2400 dpi**,
min-channel: paper p50 **187**, p5 175, p1 167, p0.1 150 — and only **0.078 %**
of the band falls below `0.78 × paper`. At 600 dpi the same band looks
hopeless, because a 133 lpi screen is 4.5 px per cell there and every dot is
blurred into a partial grey indistinguishable from fibre. At 2400 dpi the cell
is ~18 px, the dot is resolved and near-solid, and the gap between "fibre, 9-22 %
below paper" and "dot, 80-100 % below paper" is wide open. **The separator
already runs at 2400, which is the only reason this works** — measure the floor
there, never on the 600 dpi reduction.

What a floor costs is anything genuinely lighter than `1-k` in density. In a
1986 magazine at 2400 dpi that is not a light tint — a light tint is dots plus
paper, and the dots survive — it is dot EDGES, which are antialiasing rather
than plate.

**IMPLEMENTED**, in `r005_masters.py`: `FLATFIELD`, `FLOOR_K = 0.78`,
`FIELD_BLOCK_MM = 5`, `FIELD_PCT = 2`, `FIELD_DPI = 300`. It is a pre-pass on
the SCAN inside `separate_and_render`, so `cmyk_reconstruction`, the GCR undo
and the ICC pair are untouched and both variants get it without changing a
call site. The five constants are in `GRADE_TEXT`, so a master graded the old
way does not read as current.

MEASURED on 8611 p010 through the real separator, pure white among paper
pixels: **29.5 % → 94.4 %**.

**The passing reference for the gate, accepted by the owner on 8611
(2026-09-27) and the number a new issue is held to:**

| band | pure white |
|---|---|
| interior blank, p067 | **99.94 %** (was 95.5 with one global `W`) |
| interior blank, p158 | **99.96 %** |
| trim band, p010 — the one that was rejected as "too yellow" | **99.92 %** (was 16.5) |

`p1` is `255 255 255` on all three, and `glyph p50` moved 37→36, 30→28,
51→50 — *darker*, because the paper around the type stopped contributing
density. **That is what a passing grade looks like: three nines on blank
paper and the ink where it was.** Read pure white, not "p1 ≥ 250" — under the
plate standard the old threshold is not the question.

What survives the floor, since there is no despeckle: on the p067 band ~190
blobs over 63 × 40 mm, median 2 px, the largest **0.27 mm** across (33 px at
600 dpi, min L 132). Real marks on the paper — press dirt, foxing, a deep
fibre — and at that size nothing but geometry could separate them from a
genuine ink speck. Visible if you look for them, invisible at reading size.
They are accepted. Halftone untouched — p5 9→10, p25 72→75,
p50 116→119, p95 218→239, the top end cleaner because paper now shows through
the screen correctly. The remaining ~6 % is antialiasing on the edges of type
and rules, which is real ink meeting real paper.

**Cost: ~33 s a page**, on six lanes about 18 minutes on a 200-page sweep.
Estimate the field on a REDUCTION (`FIELD_DPI`) — it is low-frequency by
construction — and upsample only the grid rows each stripe needs. Resizing the
full-page field once per stripe per channel is 81 full-page resizes on an A3
sheet and cost 129 s a page before it was caught.

**The corpus has a seam at 11/86.** Adopted from 8611 onward by the owner's
decision (2026-09-27). 8610 and everything before shipped with one global `W`
and the same fibre, and are not being re-run. A back-catalogue page and an
8611 page are graded to different standards; the `grade-sha` in every stamp
says which.

## The profile is MEASURED for this issue's paper, never defaulted

8610 ran its first sweep on `"colors": null`, and that is not "no profile": it
is `BUILTIN_ANCHORS` with identity level lines, whose `W 201 195 188` describes
somebody else's paper. `W` is the **density reference** — the separation works
in `d = -log10(rgb/W)`, paper lighter than `W` clamps to zero ink and **paper
darker than `W` in any channel IS ink**. Set above the real paper it does not
cast the page, it greys it, and the stock's grain prints through as a tint.
Measured on this issue's own 150 dpi thumbs:

| | darker than the built-in `W` in some channel |
|---|---|
| p036 paper pixels | **62 %** |
| p150 paper pixels | **80 %** |

**Measure `W` before the sweep, not after it.** Pool paper pixels over every
interior thumb — `lum > 170` and `max − min < 40`, inside the body box so the
grey bed strip at the top and the yellow prop at the foot are out of it — and
read a low per-channel percentile off the pool:

```bash
cd tools/img/scan2ocr/rules
PY=../../../../.venv/bin/python
$PY - <<'PY'
import numpy as np
from PIL import Image
import r005_masters_spread as R
pool = []
for p in R.ISS.page_range:         # INTERIOR pages only -- the cover and any
    a = np.asarray(Image.open(     # bound-in leaf are a different stock
        R.THUMB_DIR / f"{p:03d}.png").convert("RGB"), float)
    h, w, _ = a.shape
    b = a[int(.12 * h):int(.88 * h), int(.10 * w):int(.90 * w)].reshape(-1, 3)
    pool.append(b[(b.mean(1) > 170) & (b.max(1) - b.min(1) < 40)])
pool = np.concatenate(pool)
for q in (0.5, 1, 2, 5, 10, 50):
    print("p%-4s" % q, np.percentile(pool, q, axis=0).round().astype(int))
PY
```

8610's pooled paper, all 196 interior thumbs:

| | p0.5 | p1 | p2 | p5 | p10 | p50 |
|---|---|---|---|---|---|---|
| R G B | 173 170 165 | 176 172 167 | **180 174 170** | 187 180 174 | 193 184 178 | 204 194 190 |

**The percentile is a measurement too, not a constant carried over.** SH8601
settled at **p5** (`209 175 157` on its own stock) — and only after a mid-build
re-measurement that stranded four already-graded masters and moved the parity
gate's floor with it (`r005_masters_sheet.md`, *The stamp* and *The parity
gate*). Read as a constant, p5 is wrong here: on 8610 it still left the darkest
tenth of the paper standing as ink — over bare paper the separation's residual
read **C 27 % M 14 % Y 6 % K 5 % at p99**, a cyan-biased speckle. **p2**
(`180 174 170`) took the same band to white, and did not touch the type:

| | p5 | p2 |
|---|---|---|
| p006 blank band, pure-white share | 90 % | **99.9 %** |
| p006 blank band, paper p1 | 239 239 244 | **255 255 254** |
| glyph p50, pages 1–10 | 26–33 | **26–33** |
| solid-black share, pages 1–10 | 7–17 % | **7–17 %** |

### A MIXED-RESOLUTION OR MIXED-STOCK ISSUE: MEASURE THE PAPER PER BLOCK, DECIDE BY A TOLERANCE FIXED BEFOREHAND

The spread variant holds ONE profile (no `paper` high/low; that key exists only on the Sonderhefte). When an issue is two
blocks — 8704: pp 053-132 at 600 dpi, the rest at 2400 — **pool each block's paper separately, on the chain's own thumbs,
and compare before writing `colors.txt`.** This section did not exist and the comparison was asked for by control, not by
the rule (2026-12-09).

1. **Fix the tolerance BEFORE the measurement** and write it down: 8704's was 6 levels per channel on the pooled p2 (proposed
   by the builder before the outcome was known, accepted by control). A tolerance chosen after the numbers is a negotiation.
2. **Both branches are decided in advance, so the number decides:**
   - within the tolerance on every channel -> one profile, measured over both blocks pooled; record the comparison;
   - outside on any channel -> **one profile STILL, taken at the DARKER (lower) per-channel p2 of the two blocks, never
     averaged.** Under-correcting leaves a block slightly grey; over-correcting erases faint tone, and faint tone is content.
     Record the departure and which block gave each number.
3. Run the JOINT CLAMP on each block's own pool with the chosen `W`; ~95 % is what a good `W` looks like **for a block whose `W` and
   pool come from one population** -- and the rule never said which block it means when there are two (a gap, found on 8704). Report all
   three figures for each candidate `W`: 8704 under the lighter `W` 184 175 170: 600 block 97.67 %, 2400 block 72.53 %, pooled 86.03 %;
   under the darker `W` 179 171 159: 99.32 / 95.55 / 97.58. **A LOWER `W` BRIGHTENS AND CLIPS MORE** (density is `-log10(rgb/W)`, paper at
   or above `W` grades to zero ink): the block whose own p2 lies ABOVE the chosen `W` is the OVER-corrected one (8704's 600 block, 1.2 % of
   its pixels, density <= 0.029), not the under-corrected one. The first draft of this step, and the ruling behind it, had that backwards.
   What decides is the cost on each side: the lighter `W` leaves 23 % of the 2400 block's paper-class pixels graded as ink (the 8611
   failure); the darker one erases the faintest 1.2 % of the 600 block.
4. **Thumbs of a mixed issue are scaled per page (`150 / the page's own dpi`) and are the chain's own** — the operator's `thumb/`
   differs from `-scale` by a mean 1.7-2.4 grey levels on 8704 (pp 54, 100, 131), which is comparable to the tolerance.
5. **MEASURED, 8704:** pooled p2 600 block `184 175 170`, 2400 block `179 171 159`; differences 5 4 11 -> OUTSIDE on B ->
   `W 179 171 159`. 8703 recorded the same step on the same page ranges (inner sheets 53-140 against the outer 5-52 and
   141-188): in these issues the split in paper follows the stock, and the 600/2400 split happens to follow it, so a
   difference between blocks is a finding about the paper, not about the scanner.

### THE FLOOR AT 600 dpi — WHAT IT IS, WHAT `0.82` IS FOR, AND WHAT IT IS NOT

`r005_masters.py` says the flat-field FLOOR "is safe ONLY because the separator runs at 2400 dpi ... At 600 dpi ... the two [dot and
fibre] are one measurement. Never calibrate this on the reduction." Those numbers were measured on 8611. On 8704 — the first
mixed-resolution SPREAD issue, where the separator runs at 600 dpi on pp 053-132 — they were re-derived on the issue's own pages
(`issues/8704/reviewed/floor-at-600-dpi.txt`, with every n):

- On this stock **fibre is not 9-22 % below paper**: blank paper's shortfall below the local field has p99 +0.8..+2.7 %, and a margin of 5 %
  already floors 99.6 % (2400 dpi) / 99.8 % (600 dpi) of it. A gap exists at 600.
- The coded margin (22 %, `FLOOR_K` 0.78) sits INSIDE a light tint's own distribution. On 2400 dpi pages it already erodes about **40 %** of a
  grey tint's ink; at 600 it erodes 11-18 % MORE (kept 0.84 / 0.89 / 0.82 of the 2400 result on pp 163 / 162 / 164).
- **`FLOOR_K_600 = 0.82` (margin 18 %) is used when the separator runs at 600 dpi.** It reproduces the 2400 result at 600 to within
  +3..+14 % in tint ink mass (1.03 / 1.07 / 1.14), with blank paper still 100 % floored.

**WHAT 0.82 IS FOR — READ THIS BEFORE YOU READ THE NUMBER.** It is chosen to REPRODUCE AT 600 dpi THE RESULT THE CODED FLOOR GIVES AT
2400 dpi, because an issue must look like itself and like every published issue. **It is NOT "the margin that preserves tint"**: matching
the 2400 result means reproducing a known loss, ~40 % of a light tint's ink. It is the best of seven margins tried (22, 18, 15, 12, 10, 8,
6 %) on ONE tint family (the Marktübersicht grey rows, pp 162-164) plus one screened photo (p120) — not a fitted optimum.

**WHAT CHANGED IN THE CODE.** `flatfield(rgb, dpi)` and `separate_and_render(..., dpi)` take the separator's resolution; `None` is 2400
and changes nothing. The spread variant passes `scan_dpi` per page. A page graded at 600 dpi carries `GRADE_SHA_600` (the 2400 fingerprint
`GRADE_SHA` is unchanged, so every published issue's stamps still compare equal) and the geometry records `scan_dpi`.

**THE LATENT DEFECT FIXED ALONGSIDE (not historical).** `flatfield()` called `paper_field(rgb)` with no dpi, so a 600 dpi page got step 8 —
a 75 dpi field of 20 mm blocks where 300 dpi / 5 mm were meant. It never produced a wrong pixel in a published issue: `flatfield` is reached
only from `r005_masters.separate_and_render`, which only the SPREAD variant uses; every spread issue before 8704 was 2400 dpi throughout,
where the default is right; the sheet variant (SH8602, SH09, SH10, SH11, the mixed-resolution issues) has its own `separate_and_render`
and no flatfield or floor. No earlier issue needs re-checking for it.

**THE 40 % EROSION AT 2400 dpi IS A CORPUS-WIDE FINDING AND IS NOT ACTED ON HERE** — see HARVEST, 8704. Every published issue since 8611
went through `FLOOR_K` 0.78, and published masters are not re-made.

**Before any of it, preflight the free space** — and take the figure from
`r000_orchestration.md`, *PREFLIGHT the free space*, never from here. It is
**~0.9 GB a page** at 2400 dpi, MEASURED across four issues (8701 172 GB/192 pp,
8612 174 GB/200 pp). This sentence said 2.25 GB until 8702 and the number was
never measured; r000 carries the erratum that replaced it. At 2.25 a 184-page
issue books 414 GB instead of 166 and reports a false "fits nowhere" — which
8701 nearly acted on. The three gate pages below measure the real footprint, so
the budget is only ever a preflight.

**Run `cut` after the sample `measure`, before the gate.** The gate's snippet
opens `R.OUT_MASTER / f"{stem}.png"`, and a `measure` alone leaves `masters600`
empty — the sample fit is throwaway (an indicative 9-10 page fit per parity),
and the sweep's own wipe-and-cut supersedes it. Without this the gate reports a
missing file and reads like a grading failure.

**On a NEW issue the clip sample comes before this `cut`.** `cut` needs a hole
fold somewhere in the set, and the built-in clip on a new issue's first pages
usually finds none — 8702's three gate pages measured fold colour / none / none,
and 8701 behaved the same. `punch_priors` now stops by name when the set has no
hole fold (it used to die in `np.percentile` on an empty list, and
`np.median([])` would have returned nan in silence instead). Naming the stop
does not remove the ordering: derive the clip from a 20+ page sample first, then
`cut`, then the gate. The rule used to list two stop conditions for `cut`; this
is the third.

**The gate — three test pages, before the four hours.** A sweep is ~4.3 h wall
clock over 200 pages on 6 lanes; the profile is settled on three graded pages
first:

> **blank-paper p1 ≥ 250 AND glyph p50 ≤ 40.**

**Those two numbers are 8610 p006's, and so is the 99.9 % pure-white figure
below. They are a REFERENCE, not a threshold another issue must meet.** This
file spends a page telling you the percentile is a measurement and not a
constant carried over, and then states the gate that checks it as a constant.
8611 failed it on paper that is graded as well as 8610's.

**The pool comes off the 150 dpi thumbs, and that is not a compromise.** The
obvious worry — a 16:1 reduction averages the grain away, so the thumb's
percentiles describe a smoother paper than the one the grade actually sees at
2400 dpi — is reasonable and is WRONG. MEASURED, same page, same paper mask,
thumb against the raw scan reduced 4:1 to 600 dpi:

| | thumb p2 | 600 dpi p2 |
|---|---|---|
| 8610 p006 | `177 177 172` | `171 176 173` |
| 8611 p010 | `182 172 164` | `181 171 162` |

Two to six levels apart. Pool on the thumbs; it costs 0.1 s a page instead of
a minute and it tells you the same thing. Do not re-derive this hypothesis —
8611 spent a cycle on it.

**Before grading anything, take the one number that predicts the grade.**
`W` exists to make paper clamp to zero ink, so measure exactly that, on the
pool you already have and for nothing but arithmetic:

> **JOINT CLAMP** — the fraction of pooled paper pixels with **all three
> channels ≥ `W`**. Those are the pixels that grade to zero ink.

```bash
$PY -c 'import numpy as np
p = POOL            # the same paper pool W came from, N x 3
W = np.array([181, 173, 165], float)
print("joint clamp %.2f%%" % (100 * np.all(p >= W, axis=1).mean()))'
```

MEASURED, whole-page paper pool off the raw scans at 600 dpi:

| issue | `W` | joint clamp |
|---|---|---|
| 8610 p006 | `180 174 170` (p2) | **94.80 %** |
| 8611 p010 | `181 173 165` (p2) | **95.37 %** |

Two things follow, and both cost four hours to learn the other way. **A joint
clamp near 95 % is what a good `W` looks like** — that is the number to hold a
new issue to, not another issue's rendered band. And **the percentile is a
weak knob**: p0.5 buys about 3.5 points over p2 on both issues and costs ink
density at the other end. If the clamp is already ~95 % and the rendered page
still looks wrong, **`W` is not the defect** and moving it is wasted hours.
Look downstream — the separation, the GCR undo, the ICC render — by reading
the same band in both domains, `cmyk2400/NNN.tif` (ink %) and
`masters600/NNN.png` (rendered RGB).

**The ICC render is not the suspect; it has been cleared once, by arithmetic.**
On 8611 p010 the separation's all-four-inks-zero fraction over a band was
**54.4 %** and the 2400 dpi master's all-channels-255 fraction over the same
band was **54.4 %** — the same number, so the render adds nothing of its own.
When a rendered band carries a cast, the cast is already in `cmyk2400`, and
the question is why the separator put it there: either the paper under that
band really is that colour, or `W` is wrong. Read the RAW scan over the band
before blaming either.

**`pure white %` and `solid black %` are DIAGNOSTICS, never gates.** Both are
exact-equality tests on a continuous quantity and neither survives a change of
stock. 8611 read `solid black 0.00 %` on pages whose ink sits at L 1-10 —
5-6 % of the page under L 10, and not one pixel at exactly 0. Nothing was
wrong. Use `L <= 10` and `L >= 250` if you want the numbers to mean anything
across issues.

**The gate ends with a CROP, not a number.** 8610 passed every number it was
given and was still wrong: the issue had been graded, all 200 pages, before
anyone looked at a page at 600 dpi and saw the grain. That cost the whole
sweep. So the last step before the four hours is to put a 600 dpi crop of a
blank area and a body-text area in front of the operator, and wait.

"Blank paper" is a band the page has no ink on at all; "glyph" is the pixels
under lum 100 in a body-text window. Both read off the 600 dpi master:

```bash
$PY - <<'PY'
import numpy as np
from PIL import Image
import r005_masters_spread as R
Image.MAX_IMAGE_PIXELS = None
BLANK = {"006": (600, 900, 3600, 1500)}    # px -- PICK a band this page has
TYPE  = {"006": (600, 2400, 3600, 3600)}   # no ink on, and a body-text window
for stem in sorted(BLANK):
    m = Image.open(R.OUT_MASTER / f"{stem}.png")
    a = np.asarray(m.crop(BLANK[stem]).convert("RGB"), float).reshape(-1, 3)
    print(f"p{stem} blank paper p1", np.percentile(a, 1, axis=0).round().astype(int),
          "| pure white %.1f%%" % (100 * (a.min(1) == 255).mean()))
    g = np.asarray(m.crop(TYPE[stem]).convert("L"), float)
    g = g[g < 100]
    print(f"p{stem} glyph p50 %5.1f | solid black %.1f%%"
          % (np.median(g), 100 * (g == 0).mean()))
PY
```

Failing the first half means `W` sits above the paper (grain graded as ink);
failing the second means it sits below the ink (type dissolving into paper).
Both halves have to pass on all three pages before the sweep starts.

**Failing BOTH at once does not mean either.** `W` moves the two numbers in
opposite directions, so no value of it can fix both, and iterating is wasted
time. It means the windows are wrong, or the grade never ran with the profile
you think it did. 8611 hit this and lost a gate run to it. Before touching
`W`, take the two readings that cannot be confounded by a window:

```bash
# 1. WHICH PROFILE ACTUALLY RAN.  This file is written by the separator, so
#    it is the grade's own account of itself, not the descriptor's claim.
diff <tmp>/cmyk2400/010.colors.txt issues/<ID>/colors.txt
# 2. THE WHOLE PAGE, not a band: if solid black is 0.0 % over 34.8 M pixels
#    the grade is wrong; if it is normal there but 0.0 % in your window, the
#    window is.
$PY -c 'import numpy as np; from PIL import Image
Image.MAX_IMAGE_PIXELS = None
a = np.asarray(Image.open("<tmp>/masters600/010.png").convert("L"))
print("black %.2f%%  white %.2f%%  p1 %d  p50 %d"
      % (100*(a==0).mean(), 100*(a==255).mean(),
         np.percentile(a,1), np.percentile(a,50)))'
```

**The windows are the hard part and the rule cannot name them for you.** The
thresholds above were measured on **8610 p006** and the band constants in the
snippet are that page's. On another issue they point at nothing in particular:

- **The blank band must lie INSIDE the body box the pool was measured over**
  — 12-88 % of the height, 10-90 % of the width. This is the one that cost
  8611 three cycles. Its first band sat 7-16 mm below the top trim, i.e.
  outside the pool, and the trim edge of this stock is BROWNED: raw p50 there
  read `206 184 170` against the pool's `203 191 184` (G −7, B −14), and its
  joint clamp was **73 %** against the pool's **95 %**. `W` was fitted to
  interior paper and the gate was pointed at edge paper, so the gate reported
  a yellow cast that the grade had not caused. The second band, at 36-48 mm —
  just inside the 12 % line — read `247 245 244` and nearly passed.
- **The blank band must also be verified blank.** A band that clips a printed
  rule, a page number or a halftone reports the ink, not the paper. Look at
  the crop, do not trust the coordinates.
- **The type window must be body text in the ISSUE'S BODY FACE**, and weight
  matters as much as size. Classified ads, tabular matter at 6 pt and halftone
  captions have no solid black in them to find — but so does body text set in
  a light face. MEASURED on 8611, all three windows genuinely body-shaped:
  `glyph p50` read **30.0** on p158's body text, **37.0** on p010's, **51.0**
  on p067's small sans ad copy, and **47.0** on a p151 window that *was* body
  text, in a light serif. A 20-level spread across windows that all look right.
  So the number says as much about the face as about the grade, and it is only
  evidence when the window is the same kind of type on every page you compare.
- **Pick the three pages for what is ON them**, not by spacing them through the
  issue: one page with a real blank band, one ordinary body-text page, one
  ink-heavy page. A classifieds page is the worst possible choice for both
  halves at once.
- **Not every page owes you both numbers.** The two halves test different
  things and neither needs all three pages. A body-text page often has NO
  blank band inside the body box at all — 8611's p010 has none, and its p158
  band was a 1.4 mm gap between a heading and its standfirst, the only one on
  the page. So: **at least one page with a genuinely clean blank band**, and
  **at least one window of the issue's body face**. Report which page gave
  which; do not hunt for a passing window on a page that does not have one,
  and do not fail a page for lacking a band it never had.

A useful sanity number while placing them: pure white over the blank band ran
**99.9 %** on 8610. Anything in the 20-80 % range is a band with ink in it, not
a `W` that needs moving.

**The ink anchors stay the built-in set** — same scanner, same stock family —
unless a colour is visibly wrong on the page; an anchor moved without a
measurement is the same mistake pointing the other way.

**EXCEPT K: measure it on THIS issue's darkest solid black.** A black darker
than the built-in `K 16 17 17` has no anchor beneath it, so the solver
extrapolates and returns extra M and Y — **it comes out as a hue.**

MEASURED on SH8602 p3: the banner bars are the darkest black in the issue (raw
19.8 / 16.2 / 15.6, against ~29-35 elsewhere) on lighter-than-usual paper (p50
raw 225 201 188 vs ~205 186 176). G and B sit below the anchor; the graded bars
came out **43.2 / 18.8 / 16.6 — red-brown**. Step 006's classifier then measured
chroma 0.019 against a 0.002 threshold and shipped a black-and-white page as a
colour JPEG. Exactly one page in the issue crossed the line, which is why
nothing else caught it.

So, when measuring `W`, also take the darkest solid black across the interior
and move the `K` anchor to it if it sits below the built-in.

**AND CROP TO THE SHEET, NOT TO A FRACTION OF THE FRAME.** The `W` snippet's
body box (10-90% x 3-97%) is safe for paper but NOT for black: on a SHEET
variant the frame holds the near-black scanner bed around the sheet, and the
bed (raw ~21-40) reads in the same range as printed black. MEASURED on SH8603:
that box reported ~40 000 "solid black" px at 31 27 27 on every one of 176
pages -- the bed, not the ink. Restricting to the sheet's own paper bbox (rows
and columns more than 30% paper, 2.5 mm inset) put it on the printed banner
bars at 30 27 27, above the built-in K 16 17 17. The two answers agreed by
luck on that issue; on one with a darker black the first would have moved the
anchor to the bed.

```python
# K candidate: darkest solid ink INSIDE the sheet, not inside the frame
pap  = paper_mask(rgb)                      # the traced sheet
rows = np.where(pap.mean(1) > 0.30)[0]; cols = np.where(pap.mean(0) > 0.30)[0]
ins  = int(2.5 / 25.4 * dpi)                # 2.5 mm inset off the trimmed edge
box  = rgb[rows[0]+ins:rows[-1]-ins, cols[0]+ins:cols[-1]-ins]
lum  = box @ [.299, .587, .114]
m    = (lum < 70) & ((box.max(2) - box.min(2)) < 40)
m    = ndimage.binary_erosion(m, np.ones((3, 3)))
k    = np.percentile(box[m], 50, axis=0) if m.sum() > 5000 else None
```

**And LOOK at the mask on the darkest page before trusting the number.** This
is the step where a wrong answer is invisible: a bed-derived K anchor grades
every page of the issue.

**ON A SPREAD, THE PAPER BBOX IS THE WHOLE SHEET — BOTH HALVES.** The recipe
above was written for the sheet variant, where "the sheet's own paper bbox" is
one page. Here it is a page *and its neighbour*, so the box runs past the fold
and the mask can land on the facing page's ink. MEASURED on 8701 p017: the box
reaches the neighbour strip on the left and a few mask pixels sit on p016's
printed globe.

That particular spill is harmless — it is **ink, not bed**, and a few thousand
pixels cannot move the median of 173 000 — but it is harmless by luck, not by
construction, and the next issue's neighbour may be a black ad. **Cut the box
at the fold**: `fit_fold()` already knows where it is, and on a page where the
fold has not been fitted yet, the neighbour boundary does.

A spill that lands on the FOLD itself is a different matter and is not
harmless: the clip holes are dark teardrops at 16–31 grey on graded paper, well
under the mask's `lum < 70`, and six of them inside the box would drag K toward
a hole, not toward ink.

This requirement applies to `r005_masters_sheet.md` too, which does not mention
the K anchor at all. **The level lines stay
identity** until they are measured as the **p99 of each ink over bare interior
paper**. That measurement is still OPEN on 8610: its `colors.txt` ships
`LC/LM/LY/LK 0 100` and says in a comment that it is waiting for the
separation to exist.

Worked example: **`issues/8610/colors.txt`**, which carries its own
measurement — the date, the 196 thumbs, the percentile table and why `W` is the
2nd and not the 5th. Write the next issue's the same way; a profile that does
not state how it was measured is a constant again.

## Two phases

The window offsets are an **issue-wide fit** over per-page anchors, so this
step cannot be one pass per page. Two sub-commands, positional, no flags, no
environment knobs:

```bash
cd tools/img/scan2ocr/rules
../../../../.venv/bin/python r005_masters_spread.py measure          # every page in the descriptor
../../../../.venv/bin/python r005_masters_spread.py measure 10 11 100 101   # named pages
../../../../.venv/bin/python r005_masters_spread.py cut              # the whole issue
./r005_masters_spread.sh                                             # measure all pages, 6 lanes, then cut
./r005_masters_spread.sh 1 50                                        # measure pages 1..50, then cut
```

- **`measure [pages…]`** — per page, heavy (~4–5 min a page in one lane: the
  900 MB PNG decode, the rotation at 2400 dpi, the separator), idempotent, and
  parallel. It levels the scan, measures the geometry on the levelled sheet,
  then grades it, and writes `geometry/NNN.json` and the debug overlay. It is
  what a change to the grade or to any of the finders re-runs — on the
  affected pages only, since every page's measurement is independent of every
  other's.
- **`cut`** — issue-wide, seconds a page. It reads every `geometry/*.json`,
  fits the window, and cuts every master off `sheets600`. It is re-run alone
  after a change to the fit or the fills, and it is re-run after **any**
  `measure`, because the fit is over all pages: one re-measured page can move
  the window for its whole parity.
- **`r005_masters_spread.sh [FIRST [LAST]]`** — `measure` over the page range
  through `xargs -P 6 -n 5`, then `cut` once. The lane count is a fact about
  this box (32 cores, 550 GB; each lane holds a ~1.7 GB 2400 dpi sheet plus
  the separator's copy), and is in the wrapper's comment. The wrapper's
  `cut` is over **every** geometry file present, not the range given; and a
  lane that ends with a `FAILED` page exits 1, `xargs` then exits 123, and
  the wrapper (`set -e`) stops **before** `cut` — run `cut` by hand once the
  missing input is settled.

Inputs: the issue descriptor `issues/<ISSUE>/issue.json` via `r000_issue.py`
(`scan_dir`, `thumb_150`, `tmp`, `colors`, `binding`, `pages`; 8610's `colors`
is `issues/8610/colors.txt`, measured off its own thumbs — see *The profile is
MEASURED for this issue's paper*. A descriptor with `"colors": null` grades
with the built-in anchor set and identity levels instead, and the program says
so at the top of its log — once per process, so once per `xargs` lane
invocation of 5 pages, ~40 times in a sweep log, each time followed by the run
stamp);
`tools/img/cmyk_reconstruction/target/release/cmyk_reconstruction`, built; the
ICC pair in `tools/img/`; `magick`; the wordmark template
`tools/img/scan2ocr/template_64er_600.png` (a 394 × 131 px grey crop of the
wordmark at 600 dpi — kept beside `rules/`, which admits only `rNNN_` files);
and the repo `.venv` (Python 3.12 with `numpy`, `scipy`, `pillow`). The only
per-issue knob is `ISSUE` at the top of `r000_issue.py`, which `r005_masters.py`
imports. A page whose scan
or thumb is missing is the one thing that fails a page (`FAILED` on stderr,
the other pages done, exit status 1 at the end of the run); a separator that
is not built stops the process on its first page — inside
`separate_and_render`, after that page has been levelled and measured — and a
separator or `magick` failure on a page is an uncaught error. `cut` stops only when there is no
geometry at all, or when a parity has no page with a wordmark to fit on.
Deterministic and local — no model is called.

**After any change to this step, wipe `<tmp>/masters600` and run `cut` again
over every page** — after `measure` on the affected pages, for a change to the
finders or the grade. `r010`'s block ids and `r020`'s cache are keyed on the
masters, and a directory mixing two fits is not something any downstream
check can see.

## `measure` — per page

```
scan_dir/NNN.png
  -> measure skew on the 150 dpi THUMB (projection variance; scale-invariant)
  -> rotate the 2400 scan to level; reduce 4:1; RE-MEASURE the residual on
     the 600 dpi reduce; over SKEW_RESIDUAL_MAX, re-level once from the
     corrected angle; still over, NOTE it and publish anyway
  -> the GEOMETRY, on the levelled 600 dpi sheet BEFORE the grade:
       top, bottom, outer edge  <- paper vs backing, traced (or the full-bleed case)
       the fold                 <- a line through the clip holes (or the colour fallback, or none)
       the anchor               <- the wordmark, by normalised cross-correlation
  -> the measure stamp (page, phase, skew, fold source, anchor score, notes)
  -> separate to CMYK with tools/img/cmyk_reconstruction at 2400, UNDO its GCR,
     ONE render, uncurved -> masters2400, reduced 4:1 -> sheets600
  -> geometry/NNN.json, debug600/NNN.png
```

Every measurement is a number in the JSON; **nothing is decided here** —
no cut, no fill, no window. That is `cut`'s job, once it can see every page.

### A "RE-SCAN" IS USUALLY A RETOUCH — DIFF THE RAWS BEFORE RE-DOING ANYTHING

When the owner says a page or a batch was re-scanned, **compare the raws against
what you built from before re-running anything.** MEASURED on 8702: the owner
reported a re-scan, and only the pages with the retouched hair differed at all —
everything else was byte-for-byte the previous scan. Re-measuring 184 pages
would have cost hours and changed nothing, and the sweep's own re-level can move
a page that was already right.

```sh
# per page, against whatever you still hold (an archive, or <tmp>/recovery)
compare -metric AE "$SCAN/NNN.png" "$HELD/NNN.png" null: 2>&1
```

Two things follow. **Re-cut only what changed** — and check whether a changed
page feeds a CROP as well as its own master, which is how 162's retouched hair
reached `162-x2` and needed both the PDF and the crop redone. And **the raws
have no snapshots** (`/Volumes/S` is not backed up), so the comparison copy is
the only record of the pre-retouch state: take it before, not after.

### Skew and grade — verbatim from the sheet variant

The skew is measured on the thumb, applied to the 2400 dpi scan, and
re-measured on the levelled 600 dpi reduce; a residual over
`SKEW_RESIDUAL_MAX` (0.10 deg) re-levels once from the corrected angle, and a
residual still over it after that is NOTED and the page publishes anyway. The
two-pass arrangement, and the rotation-sign trap it exists for, are the sheet
rule's (*Traps*); nothing differs.

**A REFUSED SKEW IS NOT A FAILED LEVELLING, AND ITS RESIDUAL IS EXEMPT.** A
page whose skew score has no peak (`SKEW_PEAK_MIN`, r005_masters) and which
asked to move further than `SKEW_WEAK_MAX_DEG` is NOTED `SKEW refused`, left at
0 and **not re-levelled** — re-levelling would put the same question to the same
blind instrument. Its recorded `residual` is then the refused measurement on
the *unrotated* page, i.e. what the instrument asked for, not an error in the
levelling: 8701 p051 carries `angle 0.00, residual -3.06`, and the page is
level. **Such a page is exempt from the residual check; the NOTE is what flags
it.** Do not zero the residual — it is the most interesting number on the page,
and it is the only record of what was rejected.

The reason the guard exists at all is that the residual CANNOT catch a bad
measurement: it re-measures with the same instrument, so on p051 the coarse
sweep said -3.06 and the levelled page reported -0.02, confirming itself. The
eye caught it. See HARVEST (8701) — this is one of four checks in the chain
found to be keyed on the belief they were meant to question.

**AND A SECOND PASS THAT MOVES AWAY FROM ZERO REFUSES BOTH PASSES.**
Correcting by the residual must REDUCE it. When it grows instead, the
projection is not measuring the sheet: it is following artwork printed at an
angle, and each pass follows it further. The page is levelled to **0**, NOTED
`SKEW diverged`, and LOOKED AT; its residual is the measurement on the
unrotated page and is exempt, exactly as for a refused skew.

MEASURED on 8702 p137, a Star NG-10 ad whose banners are printed at an angle:
-0.36 → residual -0.76 → corrected -1.12 → residual **-1.60**, and the master
carried ~30 px of the neighbour top-left and ~60 px of bed bottom-right.
p139, the only other re-levelled page in the issue, went +0.12 → 0.00. Neither
existing guard could see it — `SKEW_PEAK_MIN` does not fire, because the
profile HAS a peak, the banners' own.

### THE PAPER IS NOT SQUARE TO ITS OWN PRINT, SO THE FOLD IS NOT THE REFERENCE

The obvious remedy for p137 — level by the certified fold, which is physical
evidence — is **wrong**, and the census that proves it is worth keeping.
MEASURED on 8702, 184 pages, 152 certified folds:

| | |
|---|---|
| `fold.tilt_deg` against the applied angle | slope -1.03 against `-angle`, r -0.86, scatter 0.15° (n 152); over the 87 pages with \|angle\| > 0.05: slope -1.00, r -0.92 |
| the fold BEFORE levelling (`fold.tilt_deg - angle`) | median -0.05°, sd 0.15, p1/p99 -0.47/+0.38, max 0.56 |
| \|angle\| on certified pages | median 0.14°, p95 0.48, largest 0.66 — and p137's -1.12 |
| certified folds with \|fold.tilt\| > 0.30 on the levelled sheet | **43 of 152** |

Read in order: the clip holds the sheet square to about 0.15°, the projection
then rotates each page by its own PRINT-to-paper angle, and that angle is real
— up to 0.7°. p008 is the proof: angle -0.66, fold -0.53, both trims +0.6, and
the master's type is dead level. **We level to the type, and the paper is off
its own print.** A fold reference would tilt the type on all 43.

Two consequences, both used above: the fold cannot be the levelling reference,
and an UNROTATED page is within ~0.15° of its sheet's geometry — which is why
`levelled to 0` is a measured fallback here and not a shrug. The bottom trim
tracks the same rotation with twice the fold's noise (slope +0.86 against the
angle, r 0.51, scatter 0.34), so a fold-vs-trim disagreement of a few tenths
is the trim's noise, not two witnesses contradicting each other — on a
full-bleed page the trim comes from the prop, not from paper at all.

**Why the trigger is the divergence and not the size of the angle.** The
census offers both: p137 is the only certified page past the issue's envelope
(\|angle\| ≤ 0.66), and the only page whose second pass diverged. The envelope
is an issue-specific number that would have to be calibrated per issue and
would move with the printing; the divergence is the instrument contradicting
itself, which needs no constant at all.

The grade is the sheet variant's too: the whole levelled 2400 dpi sheet goes
through `cmyk_reconstruction`, its GCR is undone (`c = c_final + k`), the
result is ICC-rendered once to AdobeRGB with no curve, and the 600 dpi sheet
is a 4:1 reduce of that render — grading first and averaging afterwards is
what antialiases thin type. **There is one master and no contrast curve**, for
the sheet rule's reason: `r145` cuts figures from the file `r010` OCRs.

The geometry, on the other hand, is measured on the levelled sheet **as
`level_page` hands it over, before the grade**: that is where `paper_mask` and
`prop_mask` were calibrated (the built-in `W` is the raw scan's paper), and
the hole and logo finders read its grey. The graded sheet exists only to be
cut into the master.

### The three outer edges — traced, or the full-bleed case

Top, bottom and the **outer** side are paper-vs-backing boundaries and are
traced exactly as the sheet variant traces a clean edge: per-row and per-column
first and last paper pixel over the page body (rows and columns more than
`BODY_PAPER_FRAC` paper), samples more than 12 mm off the median dropped, 24
bands, the band **median**, a straight line through the bands. Parity says
which side is outer: an even page's neighbour is on the right, so its outer
edge is the **left** one. Backing is whatever the paper mask does not see —
the grey bed strip at the top, which the paper-distance mask sees at
city-block ~200 from `W`, and the yellow prop at the foot (`prop_mask`,
G − B, the sheet rule's measurement). Where the paper runs off the frame the
samples are a constant 0 (or `w−1`) and the line is the frame edge: the scan
does not contain the trim, and the **window** — not this trace — decides the
page there.

**A full-bleed page has no paper for the mask to see, and a page is never
refused: the covers are art to the trim.** Measured, the fraction of rows /
columns whose paper fraction passes `BODY_PAPER_FRAC`, the smaller of the two
(the mask is colour-only, so the scale is immaterial):

```
p001 0.023   p200 0.005      the two covers
p010 0.879   p011 0.872      ordinary pages
p100 0.414   p101 0.724      the centre spread, an ad
```

`FULLBLEED_BODY_FRAC` sits at 0.15, in the gap between 0.023 and 0.414. The
switch is the measurement, not the exception: before it existed p200's trace
raised "12 usable edge samples for 24 bands", but p001's did not raise — it
traced the cover's title band as the "top", 67 mm down the page. Below the
threshold — or if the trace still raises `PageFailed` above it — the **frame
is the edge** on top and outside, and the bottom is the
**prop's top boundary**, which `prop_mask` sees on any page whatever its ink:
per column, the top of the prop run that **touches the foot** (starts within
`PROP_AT_FOOT_MM` = 2 mm of the frame's last row, looked for within
`PROP_FOOT_MM` = 15 mm of it), a `trace()` through those columns. The run
that touches the foot and not the first prop-coloured row: on p001 the cover's
orange banner sits inside the foot and pulled a first-row line 4.7 mm up on
the left. Fewer than 24 columns seeing the prop leaves the bottom at the
frame's last row. The source — `paper` or `fullbleed` — and the measured body
fraction go into the JSON, the overlay (orange lines instead of green) and a
NOTE.

**A page that is not full-bleed can still carry ink to the trim on one side**,
and there the trace follows the ink's inner boundary. The sweep showed it:
p027, a purple ad ground, traced its top 27.2 mm down and its bottom 15.7 mm
up at −4.05°; p092, a 0.80-paper page with a red band across its top, its top
15.2 mm down at +2.49°; p149, a black column, its outer edge 13.5 mm in at
+0.96°; p177 its bottom 16.4 mm up at −5.97°; p057 its outer edge at −1.49°
into a photo — and the masters were painted white there. The body fraction
cannot see this (p092 is 0.80 paper); the **frame** can. It is 304.3 mm high
for 297 of page and 7 of prop, so on the 195 sound pages the top trim sits
0–1.1 mm below the frame's top, the bottom 6.4–9.4 mm above its foot, the
outer trim 0–5.7 mm in (the frame's slack over A4 beyond the fold is at most
8 mm), and no sound edge tilts more than 0.82° on a levelled page. So each
traced edge is checked against the frame — `EDGE_TOP_MAX_MM` 3,
`EDGE_BOT_MAX_MM` 12, `EDGE_OUTER_MAX_MM` 8, `EDGE_TILT_MAX` 1° — and an
edge beyond that is ink: **that edge alone** takes the full-bleed line (the
frame row or column, the prop's top), the other two traces are kept, the
source stays `paper`, and the JSON's `edges.replaced` and a NOTE say which
edge, how deep the trace ran and how tilted. The safe direction: a page
narrower than A4 whose trim really is 9 mm in would show bed in its outer
margin, and never lose ink.

The **inner** side is not traced. The neighbour half of the sheet is paper
too, and the paper mask cannot see the fold.

### THE OUTER LIMIT IS ONE FRAME'S SLACK, SO THE BAND BEYOND IT DECIDES

`EDGE_OUTER_MAX_MM` is 8 because 8610's frame has at most 8 mm of slack over A4
beyond the fold. **A frame is not a constant.** MEASURED on 8702: the operator
split each A3 at `H/2-360`, so every odd half carries +720 px — 7.6 mm at 2400
dpi — and its outer trim sits 4.5–6.8 mm in where an even page's sits 0.0–0.3.
On 4 of 12 odd sample pages the correct paper trace ran 9.0–12.7 mm in, crossed
the 8 mm limit, was overruled as "ink to the trim", and the frame column put
1.3–2.3 mm of textured neutral bed into the master. About 30 pages would have
shipped that way.

The limit stays — an edge that deep usually *is* ink, and 8610's p149 is a black
column 13.5 mm in. What changed is that crossing it is no longer the end of the
question. **Beyond a trim lies bed; beyond an ink edge lies more page**, and
`outer_band_is_bed()` asks which, with the three parts `backing_outer()` already
uses for a narrow leaf: how much of the band is backing (`OUTER_BED_FRAC` 0.70),
how neutral it is (`OUTER_BED_CHROMA` 18), and whether the strip just INSIDE
the traced line is paper (`OUTER_BED_PAPER_LUM` 150, the same number as
`NARROW_STEP_LUM`). A trim is paper-white ending in neutral black. Anything it
cannot read falls back to the frame column, which stays the default on any doubt.

**The two tests reject different things, and only one of them rejects dark art.**
VALIDATED on 8702's 25-page sample; the first version of this rule guessed that
p141's green ad would be caught by chroma and it is not.

| | chroma | paper inside | |
|---|---|---|---|
| real bed — 067/081/091/121 | 2.0–2.9 | 178–196 | **trace kept** |
| dark art — p141, green ad | 4.5–11.0 | 32–36 | frame |
| saturated — p051, yellow prop | 27–53 | 137–130 | frame |

`OUTER_BED_PAPER_LUM` does the real work: inside a trim is paper, inside an ink
edge is more art. The chroma test earns its place on the *other* case, a
saturated prop or ground, refused before the inside strip is read. Neither alone
is the test.

**And the whole check is only reached on the traced path.** A full-bleed page
returns from `outer_edges()` before the limit loop, so p141 and p051 are silent
because they are never asked, not because they were tested and refused — their
figures above were measured by hand for exactly that reason. A test that is
never called on the hard case has not passed it.

A kept edge is recorded: `kept_bed` in `geometry/NNN.json` beside `replaced`,
and a NOTE naming the depth and why it was kept. **Read that list on every
sweep** — it is the list of pages where a measurement overruled a constant.

### The fold — a line through the clip holes

The clip's punches left dark teardrops on the fold, on the **same line as the
crease** (seen on p100 at thumb scale). Their measured position, size, shape
and darkness are in the table above; the constants follow them, each with a
margin:

| constant | value | measured |
|---|---|---|
| `HOLE_BAND_MM` | 16, or the descriptor's `clip.hole_band_mm` | the holes are 8.3–12.2 mm in from the inner frame edge; the nearest type 19.2. **The band is the whole argument**: at 30 mm it held 96 (p100) / 108 (p101) candidates, and a text column's left edge is as collinear as a clip — the fit locked on the column both times. 16 sits in the gap. A fold beyond the band is a **miss** (no line, and the sweep reports it), not a wrong line — the safe way round. The band keeps the page's **own** type out; the **neighbour's**, which the frame can clip into the band, is the template's job (below). **But its origin is the operator's cut, not the magazine**: 8703's holes sit 17–23 mm in and 16 mm found none of them — see *The absolute prior*, step 4 |
| `HOLE_BG_MM`, `HOLE_DIP`, `HOLE_ABS_MAX` | 3.5, 45, 120 | a hole is 45 below its local mean over a 3.5 mm window **and** absolutely under 120: a hole, not a tint. Holes read 155–184 below their surround; a digit on white paper dips 165, so darkness cannot tell a hole from type, and the band must |
| `HOLE_MIN_MM` | 0.4 | longest extent; the satellite specks around a hole are 0.17–0.38 |
| `HOLE_MAX_MM` | 1.5 | across the crease (measured 0.42–1.06) |
| `HOLE_LONG_MAX_MM` | 4.0 | along it (measured 0.51–2.84; the next thing up is 16 mm) |
| `HOLE_FILL_MIN` | 0.40 | area over bounding box: a teardrop, not a line fragment (measured 0.51–0.71) |
| `HOLE_ASPECT_MAX` | 4.5 | measured ≤ 3.72; a clipped rule is 5.2+ |

A candidate is a dark blob in the inner 16 mm band of the levelled sheet's
grey that passes all of those, with its centre of mass and its longest extent
recorded. A blob that **touches either border of the band** — the frame edge
or the band's inner limit — is not a candidate: it is cut off, so its size and
centre are unknown. Measured on p101, the neighbour's screened boxes run to
the frame edge and their clipped ends line up at x = 15 mm from the frame
edge to a tenth of a millimetre, 15 of them — a fold, if they were allowed to
vote.

**The line.** Every pair of candidates proposes a line `x = a·y + b`; a
proposal steeper than `FOLD_TILT_MAX` (1 deg — the clip is rigid and the sheet
is levelled) is dropped; the candidates within `FOLD_TOL_MM` of it are its
inliers, and a proposal with fewer than `FOLD_MIN_HOLES` (4) is not scored.
`FOLD_TOL_MM` is **across** the crease, where a torn hole's centre of mass
moves: it was 0.5 (the holes are 0.42–1.06 mm across) until the sweep showed
four pages — p064, p083, p117, p137 — whose four detected holes sit 0.8–0.9
mm apart across the line, so that no line held them and the page had no fold
(two of them without a wordmark to place the window by either). At **0.8** all
four fit and no other page's line moves more than 0.4 mm; what keeps a text
column out is not this tolerance but the template.

**Which line: the clip's template, not the count.** The spec scored candidate
columns against a **rigid 3-pair template** — the six holes' relative
y-spacing as a constant of the issue, calibrated once — and the first build
did not: it took the line with the most inliers, on the argument that six
holes on a rigid clip are more collinear than anything else in a 16 mm band,
and left the template for the sweep to demand. The sweep demanded it. On
**25 of 200 pages** the most collinear thing in the band was the
**neighbour's justified column edge**: where the frame reaches more than the
neighbour's inner margin past the fold, its line-end hyphens, commas and
letter fragments are clipped by the frame edge, and the ones that do not
touch it are hole-shaped, 0.4–3.7 mm in, and collinear to 0.1 mm — 15 to 152
of them against six holes (p061: 22 at 0.6 mm, p086: 64 at 1.9, p189: 50 at
2.3). The true holes were in the band on every one of those pages, at
8.5–14.8 mm, and lost the vote. On a page with a wordmark the wrong line is
harmless to the master (the window excludes the strip either way) but the
report is a lie; on an edges-anchored page it moves the window by ~10 mm.

The template was then **measured** on the 75 pages whose six holes were the
line's only inliers: from the first hole, `HOLE_TEMPLATE_MM` = (0, 13.35,
89.62, 102.92, 169.36, 182.95) — the gaps 13.35 / 76.27 / 13.30 / 66.44 /
13.59 mm with sd 0.14–0.19 mm — and once shifted onto a page's six no hole
deviates more than 0.41 mm (p95 0.30). `HOLE_TEMPLATE_TOL_MM` = 0.75. Every
distinct inlier set is **scored**: for every hypothesis "inlier *k* is
template hole *j*", the number of the six positions with an inlier within the
tolerance and the RMS of those offsets; the best hypothesis is the line's
score. Lines rank by **matches, then RMS, then inliers, then residual**; under
`HOLE_TEMPLATE_MIN` = 4 matches a line is not a fold. Four matches also
replace the old half-height span rule: pairs 1+2 span 103 mm and are the clip
(p092, p109, p124 — their other holes off the line or under ink); four random
specks within 0.75 mm of four template positions are not. The winner is
refitted by least squares over its inliers; the JSON records the line, the
inlier count, the template matches and RMS, the mean residual and the tilt;
`fold.holes` records the inliers within `HOLE_FILL_NEAR_MM` = 2 mm along the
line of a template position — the clip's punches and their torn fragments,
the only discs `cut` fills — and the page's `holes` list every candidate,
inlier or not, for the record and the overlay's rings.

**What the template does and does not tell apart.** Measured on 8610, a
neighbour column reaches at most **5** matches, at RMS 0.31–0.45 (the six
pages that get there: p084, 086, 091, 187, 189, 193); the holes score 6 on
those pages, and where only five holes are seen they fit at RMS ≤ 0.30 and
win on RMS. That 0.30-against-0.31 margin is a fact about **8610's
fragments** — line ends are ragged, so a column's y's are irregular and
match the template only by chance — and not a property of the scorer. A
perfectly **regular** column at body-text pitch is a different thing: the
template's gaps (13.35 / 76.27 / 13.30 / 66.44 / 13.59 mm) are near-multiples
of some pitches, and a synthetic column alone at 4.5 mm pitch scores 4
matches at RMS 0.24, at 4.7 mm **6** at RMS 0.41 — 8 of the 26 pitches from
3.5 to 6.0 mm pass `HOLE_TEMPLATE_MIN` (the unit test
`…regular_column_alone_KNOWN_LIMITATION` keeps the case). Where the holes are
also on the page it still loses to them on matches or RMS; alone — the holes
torn, inked over or off the line — it would be reported as the fold. The
refusal would be a regularity test on the inliers' spacing (a clip has six
marks, type has a pitch); not built, because no page of 8610 was that.

**The absolute prior.** The clip is one rigid object and it sat against the
same stop of the scanner for every sheet: over the 196 pages with a hole
fold, the best template shift — hole 1's y in the frame — is 58.05–59.97 mm
on 192 of them (mean 58.91), and the four outside were the pages where the
shift was arbitrary: p005 / p038 / p163 (a screen or a cracked crease dense
enough that any shift matches) and **p084 at 65.9 — the one fake that had
stood**. So a hypothesis counts only if its shift is within
`HOLE_TEMPLATE_Y0_TOL_MM` = 3 mm (three times the spread; a 0.5° levelling
rotation about the sheet's centre moves y at the fold by under 1 mm) of
`HOLE_TEMPLATE_Y0_MM` = 59.0. Replayed over the 200 stored candidate lists
it changed two pages: p084's fake lost its shift and the four true holes,
which fit at 0.8 mm, became the fold at 12.9 mm; p005's shift pinned on its
real holes (10.33 → 10.28 mm). It does **not** kill a regular column — its
fitting shifts recur every pitch, so one always lands inside ±3 mm. It is a
fact about the operator's placement, re-measured per issue like the
template.

**The failure is not always loud.** An issue whose clip sat somewhere else
entirely reports `fold none` on every page and checks 5 and 8 say so. The
common case is quieter and this rule used to miss it: the clip sat *close*,
folds are still found, and the only symptom is the **hole count stuck below
6**. 8611 reported `t=4/6` on every page of its gate sample against 8610's
mostly-6 — not a failure by any check, and a worse fold fit on all 192 pages
if it is not caught before the sweep.

> **The tell is a hole count that never reaches 6 on a clean page. Re-measure
> before the sweep, not after.**

To re-measure, on a sample of **at least 20 pages spread over the issue**:

0. **First find out WHICH of the two is wrong — the offset or the spacing.**
   Print each page's inlier y's *relative to hole 1* beside
   `HOLE_TEMPLATE_MM`. Without this the rest of the procedure widens the
   offset tolerance, reports "count still 4", and names no cause; 8611 had to
   invent this step to get anywhere. MEASURED there, gaps in mm:

   | | 1-2 | 2-3 | 3-4 | 4-5 | 5-6 |
   |---|---|---|---|---|---|
   | 8610 | 13.35 | **76.27** | 13.30 | **66.44** | 13.59 |
   | 8611 | 13.14 | **73.15** | 13.66 | **68.70** | 13.56 |

   Holes 3 and 4 sit 3.3 mm higher, the same to ~0.1 mm on every page — a
   different clip, or the same one re-drilled or re-set, not noise. The offset
   was never what bound: 8611's shifts ran 57.41-58.73 against `Y0` 59.0 ± 3,
   and widening the tolerance to 20 mm changed nothing at all.
   **If the SPACING is what moved, only a new `holes_mm` fixes it.**

   **WHEN THERE ARE NO INLIERS TO PRINT, STEP 0 CANNOT START.** It assumes the
   built-in clip already associates *some* holes per page. MEASURED on 8702:
   under the built-in clip **24 of 25 sample pages reported `fold none`**, so
   there were no inlier y's at all, and the step gives no rough template to
   associate against when the offset itself is unknown. The cause is circular —
   8702's hole 1 sits at **~48 mm** against the prior's `Y0` 59.0 ± 3, outside
   the window, so `template_score` admits no shift, so nothing is an inlier, so
   nothing can be measured.

   Break the circle from the **unassociated** candidates, which are stored
   whether or not a fold was found:

   1. Cluster each page's `holes` by **x** from the inner edge — a 0.8 mm
      window over the band 5–15.5 mm in. The clip's column is the densest
      cluster; everything else is print and dust.
   2. On a handful of the cleanest pages read the **y's of that cluster** and
      use them as the rough template. 8702: pages 011, 012, 027 and 170 gave
      ~47.6 + 0 / 13.2 / 86.3 / 99.7 / 167 / 180.
   3. Then associate per page within **1.5 mm**, with a limit on x-spread so a
      page's column cannot bend. 8702: 8 clean six-hole pages fixed the
      template. ~10 min, 3 commands.

   **AND WIDEN WHAT YOU EXPECT OF `Y0`.** The offset moves by ~11 mm between
   copies of the same magazine — MEASURED: 8610 **59.0**, 8701 **60.8**, 8702
   **48.1**. A ± 3 mm window around another issue's offset is not a tolerance,
   it is a guess that happens to have held twice. The spacing is the stable
   part; the offset is not.

1. **Do not re-measure.** Every page's `holes` list in `geometry/NNN.json` is
   already the FULL candidate set — the fit stores what it found, not only what
   it used. Read the candidates from the sample's stored geometry and associate
   the six per page nearest a rough template. On 8612 this replaced two
   `measure` sweeps of ~17 minutes each.
2. Take the best template shift per page from those candidate lists, drop the
   pages whose shift is arbitrary (a screen or a dense crease matches any
   shift — 8610 had four of 196).
3. Read the **p5–p95 spread and the mean**. That is how 8610 got 58.05–59.97
   and 58.91, hence `HOLE_TEMPLATE_Y0_MM` 59.0. Confirm the new `clip` by
   replaying `fit_fold` over the stored candidates: the *Notes* below state it
   is a pure function of them, so nothing has to be re-cut to check.
4. Put all of it in **the descriptor**, never in the module. `clip` is
   validated by `r000_issue.py` and absent means the built-in 8610 template,
   exactly as an absent `colors` means the built-in anchors:

   ```json
   "clip": { "holes_mm": [0, 13.14, 86.30, 99.95, 168.66, 182.21],
             "y0_mm": 58.15, "tol_mm": 2.0 }
   ```

   `holes_mm` is six ascending numbers in mm with `[0]` exactly 0 — they are
   *relative to hole 1* — `y0_mm` is the mean shift and `tol_mm` three times
   the p5-p95 spread. A partial block is refused: the half you leave out
   would silently keep another issue's. Say the numbers and the sample in
   `LOG.md` too (which is a work log and is **not** committed — `.gitignore`
   line 30).

   **Two further keys, both optional, and they are about the OPERATOR'S CUT,
   not about the clip:** `hole_band_mm` overrides `HOLE_BAND_MM` (default
   **16.0**) and `fold_cert_mm` overrides `FOLD_CERT_MM` (default **[6.0,
   14.0]**). Both are mm in from the **inner frame edge**; absent, the
   module's measured values hold, which is what 8609–8702 all do.

   ```json
   "clip": { "holes_mm": [ … ], "y0_mm": 58.15, "tol_mm": 2.0,
             "hole_band_mm": 26.0, "fold_cert_mm": [15.0, 26.0] }
   ```

   **An issue needs them when the cut moved.** The holes are on the fold,
   which the magazine has; the band's origin is wherever the A3 sheet was
   split, which the operator chose. 8702 was split at `H/2-360`, 8703 at
   `H/2-520` with 2000 px of overlap, and that puts 8703's holes **17–23 mm**
   in — measured p010 even 17.2–18.0, p060 even 20.2–20.8, p011 odd 22.1–22.7
   — every one outside the 16 mm band. The whole issue reported `fold none`
   and no template could be derived at all. This is *THE OUTER LIMIT IS ONE
   FRAME'S SLACK* again, on the inner edge. **The tell is `fold none` on
   EVERY page**, where a wrong clip template gives `fold none` on some.

   **Widening the band gives up what the band is for.** Its stated job is
   keeping this page's own type out of the candidate list: at 30 mm the fit
   locked onto a text column on both of 8610's sample pages. A wider band
   hands that load to the clip template and the `y0` prior, so both must be
   this issue's own measurements and not the built-in. 8610 is the published
   issue where the column edges beat the holes, and it carries no `clip`
   block at all — the built-in template *is* 8610's clip.

   Every master's stamp then records `clip: descriptor|built-in y0 … holes …`,
   so a page says which copy's clip it was fitted against, the same way
   `grade-sha` says which profile graded it.

Then re-run the sample and confirm the hole count reaches 6 on clean pages
before spending the four hours.

### The fold fallback — the neighbour's colour boundary

8609's winning spine signal, kept as the **fallback** for a page whose
candidates do not fit a line: where the neighbour bled in, dark fraction and
saturation step up together at one x, and the clean margin between is a band
of neither. In the inner 50 mm strip, in each of 28 horizontal bands, a column
is *content* if more than 5 % of its pixels are under lum 95 or its mean
colour's saturation (max − min over 255) exceeds 0.17; the first content run
in from the border that starts within 10 mm of the border (this page's own
type starts further in), is at least 0.85 mm wide (a speck is not) and does
not reach the strip's inner end (a full-bleed neighbour merges with the page)
gives one point: its page-facing edge. A line through the points, re-fitted up
to five times with samples more than 1.9 mm (~45 px) off it dropped; at least
6 bands must survive, and the tilt must be within 1.5 deg. The function can
also reject a line more than `NB_PRIOR_MM` (5 mm) from a prior fold x, but
**`measure` passes no prior**: it runs one page at a time with no view of the
issue, so the spec's "within ±5 mm of the issue-median fold offset" is not
applied. It finds a fold only where the neighbour has content — blank margin
gives no boundary, correctly, and the page then has `fold: none`.

A fold from the fallback is NOTED (`FOLD from the neighbour's colour
boundary`, with the band count, the residual and how many hole candidates
failed to fit); no fold at all is NOTED (`FOLD not found`) and **the inner
side is not cut** — the neighbour's half stays in the sheet, and the window,
placed by the wordmark (or, with no wordmark either, on the inner frame
edge), is what takes it out of the master. The source —
`holes` / `colour` / `none` — is in the JSON, the stamp and the fit report.

**A fold that did not come from the holes is not a fold** (`fold_fallback`, in
`cut`, which sees the issue). MEASURED on 8701: the colour boundary put p092's
fold 1.2 mm from the inner frame edge and p178's 0.8 mm — it found the far side
of the neighbour's white margin — and the pages with no fold (p103, p111, p120,
p147, p179) defaulted to the frame edge. On an edges-anchored page the window
IS placed on the fold, so each of those masters slid about 10 mm into the
neighbour (owner: *"p92 cut wrong"*, *"178/179 were cropped wrong. the black
vs. white is the border"*). The clip is rigid, so `cut` re-places such a fold:

- on a **full-bleed** page, where this page's ink starts (`ink_stop_mm`): per
  row, the first run of `FOLD_INK_RUN_MM` = 3 mm that is ≥ 85 % ink, counted
  from the inner frame edge. MEASURED p178 at x 5000 (ink ends 4984 by eye),
  p179 at 237 (248);
- otherwise, or where the ink stop or a colour fold lands more than
  `FOLD_BAND_MM` = 3 mm from the issue's median hole-fold distance: an
  edges-anchored page takes **that median** (8701: 10.26 mm; the error is
  symmetric there); a logo-anchored page, where the line only masks, takes the
  **p5** of the hole folds (8.24 mm) — too far in would paint this page's own
  margin white, invisibly; too far out leaves a sliver the checks can see.
- a colour fold inside the band is kept (p014/046/050 at 10.4–11.2 mm agree
  with the holes).

The re-placed line is vertical, its source is `inkstop` / `median` / `p5`, a
NOTE gives old and new distance, and a later `cut` leaves it alone. None of
these is a certified fold, so every such page is a FOLD GATE LOOK AT.

### The anchor — the 64'er wordmark

The wordmark is the same glyph on every page, not mirrored between parities,
print-registered to the content, in the **outer-bottom** corner: even pages
bottom-left (`<num>  64'er`), odd bottom-right (`64'er  <num>`). The finder is
zero-mean **normalised cross-correlation** of the template over a search
region of the levelled sheet's grey — the rows from 30 mm to 5 mm above the
foot, and the outer 48 % of the width — by FFT, valid mode. The page is
levelled before this runs, so there is no angle sweep.

Two things the finder had to get right, both measured:

- **The sums run in float64 with a variance floor.** The window variance is
  the difference of two ~3 × 10⁹ sums (51 614 px of paper at ~230), which
  single precision holds to ~256: on a synthetic blank page a flat window's
  variance came out 128 or −2180 where the truth is 0, and the numerator's
  rounding noise over that scored 522 at a blank spot. In float64 the same
  window is 10⁻⁷ — still a zero divisor waiting for a flatter page — so the
  variance is floored at `NCC_SIGMA_MIN` = one grey level of texture per
  pixel, not an epsilon.
- **The gate is 0.5.** Measured on 8610's `sheets600`: p010 scores 0.941, p011
  0.933 (the wordmark, 26.5 / 20.9 mm in from the outer edge); p100 and p101
  are ad pages without one and their best window is 0.290 / 0.292; the
  runner-up on the two logo'd pages is 0.247 / 0.234. `LOGO_SCORE_MIN` = 0.5
  sits in the gap between the ceiling of a page without the wordmark (~0.29)
  and the floor of one with. 8609 accepted 0.42 with an angle sweep; here the
  page is level.

The search band's last 1.7 mm is the yellow prop (it starts 6.6–6.8 mm above
the foot; the wordmark's baseline sits at 11.2–11.4 mm on p010/p011), and the
windows that overlap it score ≤ 0.29 — no spurious peak, so the band is not
clipped to the prop line. The anchor recorded is the wordmark's
**outer-bottom corner** — the box's left edge on an even page, its right edge
on an odd one, and its bottom — with the score and the box. Under the gate,
`anchor: null` and a NOTE.

### The debug overlay

One per page, always, `debug600/NNN.png` at 1/5 scale, on the **levelled,
ungraded, unfilled** sheet — the page as the finders saw it, with the
decisions drawn on top: the three edges **green** when traced from paper,
**orange** when they are the full-bleed frame + prop lines (per edge: a
traced page with one edge given up to the frame shows that one orange); the fold
**magenta**; every hole candidate ringed in the same magenta (the ring is drawn
wide enough to survive the reduction — a 0.7 mm hole would otherwise be an
invisible 3 px ring), the punches `cut` fills ringed three times as thick
(on overlays drawn after the fill change; the sweep's were not redrawn); the wordmark's box **blue**; and, top-left, one line of
text — page, parity, edge source, fold source, anchor score or `NONE` —
followed by the page's notes. Lines and rings are drawn at 600 dpi and reduced
with the page; the text is drawn after the reduction, because PIL's default
font is ~11 px.

### The measure log line and stamp

`p010: skew +0.24 -> +0.00 deg | edges T -0.15 B -0.27 O +0.24 | fold holes
n=6 t=6/0.08 x=5026 tilt +0.45 | logo 0.95 | grade cec3ff863b36` (`t=` the
template matches and RMS in mm, on a hole fold), with every NOTE on
its own indented line below. The measure-phase stamp — page, `phase measure`,
skew, fold source, anchor score, notes, over the grade block — goes into
`masters2400/NNN.png`, `cmyk2400/NNN.tif` and the `r005` chunk of
`sheets600/NNN.png`, as the sheet rule's *The stamp* describes;
`NNN.colors.txt` is the profile as the separator ran it (`write_profile`'s
header and the anchor and level lines), with no stamp fields.

### The NOTEs `measure` and `cut` write

Every NOTE is one line, prefixed by its finder, in the log (indented under
the page line), the stamp's `notes` field, the overlay's text and the JSON's
`notes` list. The prefixes, verbatim from the program:

| prefix | when |
|---|---|
| `SKEW re-levelled: residual was ±n.nn, corrected to ±n.nn deg, now ±n.nn` | the first residual was over `SKEW_RESIDUAL_MAX` and a second pass ran |
| `SKEW still ±n.nn deg after a second pass (allowed 0.1) -- published anyway` | the second pass did not bring it under |
| `SKEW diverged: ... correcting by it gave ±n.nn deg and a LARGER residual ±n.nn -- the projection is following artwork, not the sheet.  Both passes refused, levelled to 0. LOOK AT the page` | the second pass moved AWAY from zero; the page is published unrotated and its residual is exempt (8702 p137) |
| `EDGES fullbleed: paper body n.nn -- top/outer at the frame, bottom from the prop` | the paper body fraction was under `FULLBLEED_BODY_FRAC` (or the trace raised) |
| `EDGES top|bot|outer from the frame|prop: the paper trace ran n.n mm in at ±n.nn deg -- ink to the trim` | a traced edge was beyond `EDGE_*_MAX_MM` or tilted over `EDGE_TILT_MAX`; that edge is the frame's (the prop's, for the bottom) |
| `FOLD from the neighbour's colour boundary (n bands, residual n.nn mm) -- n hole candidates did not fit a line` | no hole line; the fallback found the neighbour's boundary |
| `FOLD not found: n hole candidates, no colour boundary -- the inner side is not cut` | neither |
| `LOGO not found -- the window is anchored on the fold (or the inner frame edge when there is no fold) and the bottom trim instead` | the best NCC window scored under `LOGO_SCORE_MIN` |
| `ANCHOR from the page edges (fold + bottom trim): the wordmark was not found` | `cut`'s own, on every page without a wordmark (so it accompanies `LOGO not found`) |

### `geometry/NNN.json`

One object per page, keys and types as `measure_geometry` writes them; every
coordinate is a pixel on the levelled 600 dpi sheet, `x` across, `y` down,
polynomials in `numpy.polyval` order (highest power first):

```
page          int          the page number
parity        "even"|"odd"
sheet_px      [w, h]       ints, the levelled sheet's size
skew          {angle: float deg applied to the scan, residual: float deg re-measured on the sheet}
edges         {top:   [a, b]   floats, y = a·x + b   (traced, or the frame's first row)
               bot:   [a, b]   floats, y = a·x + b   (traced, or the prop's top)
               outer: [a, b]   floats, x = a·y + b   (traced, or the frame's outer column)
               source: "paper"|"fullbleed"
               body:   float   the paper-body fraction the switch was made on
               replaced: [[name, depth_mm, tilt_deg], ...]   traced edges given up for the frame / prop
                         on a "paper" page (name "top"|"bot"|"outer"; floats); [] when none}
fold          {source: "holes"|"colour"|"none"
               poly:   [a, b] floats, x = a·y + b, or null when "none"
               n:      int    inliers of the line (0 when "none"; the band count when "colour")
               residual_mm: float or null   mean |x| residual of the inliers
               template:        int         template matches (0 unless "holes")
               template_rms_mm: float|null  RMS of the matched y offsets (null unless "holes")
               tilt_deg: float or null
               holes:  [[cx, cy, size_mm], ...]  the inliers at the template's positions -- the
                       clip's punches and their fragments, the ONLY discs cut fills; [] unless "holes"}
holes         [[cx, cy, size_mm], ...]   floats; EVERY candidate, inlier or not, for the record and
              the overlay's rings (cut does not read it); size = longest extent
anchor        null, or {source: "logo", x: int, y: int, score: float, bbox: [x0, y0, x1, y1]}
              x, y = the wordmark's OUTER-BOTTOM corner; bbox = the template's box, ints
notes         [str, ...]    the NOTEs above, in the order they were made
```

`geometry/fit.json` is `cut`'s: `{"fit": {"even": [S, B], "odd": [S, B]},
"stats": {parity: {"pages": n, "mean_unknown": f}}, "pages": {"NNN":
{"anchor": "logo"|"edges", "fold": source, "unknown": f}}}`.

### `measure` ALWAYS WRITES THE ARCHIVE, AND THAT IS A GAP, NOT A SETTING

`grade_page` writes `masters2400/NNN.png` and `cmyk2400/NNN.tif` on every page
it grades, with no switch. r000's *When it does not fit* offers "stream it off"
or "do not write it" — and **this program implements neither.** So a sample run
on a volume that cannot hold the full archive still writes ~0.85 GB a page of
it, which is what makes the clip-template sample (20-25 pages, r005 asks for at
least 20 stored candidates) cost ~17-21 GB before anyone has ruled where the
archive lives. MEASURED on 8702, 2026-11-16.

Two things to know while that is true:

- `masters2400/NNN.png` is **not** pure archive here — `grade_page` reads it
  straight back to make `sheets600` by a 4:1 reduce. Only `cmyk2400/NNN.tif`
  (the separation, and the larger of the two: 96 GB of 8701's 159) can simply
  not be written.
- A sample is therefore **recoverable, not free**: name the sampled pages in
  `LOG.md` so the set can be moved to the archive's real home, or deleted, as
  one unit once the destination is ruled.

## `cut` — issue-wide

### AND IT REFUSES, BY NAME, WHEN NO PAGE HAS A HOLE FOLD

`cut` stops with a message naming the condition when **no** page in the
geometry set got its fold from the holes. There is nothing to fall back to:
the window's x is pinned on the fold, and a fold that did not come from the
holes is not a fold — 8701's p92 and p178 are what that costs. The usual cause
is not a bad issue but a missing step: this issue's clip template has not been
derived yet and the built-in one does not match its punches, so every measure
line reads `fold none` or `colour fold`. Derive the template from at least 20
pages' stored candidates, re-run `measure`, then `cut`.

MEASURED on 8702, 2026-11-16: it read `fold none` on two gate pages and a
colour fold with 66 non-fitting candidates on the third, and `cut` died four
lines into `punch_priors` with `IndexError: index -1 is out of bounds` from
`np.percentile` over an empty list — an error about array indices, for a
condition that has a name.

```
geometry/*.json
  -> FIT one (S, B) per parity over the pages that have their own wordmark
  -> per page:
       the anchor: the wordmark through (S, B), or the page's own edges
       the UNKNOWN mask on sheets600: outside the three edges, beyond the
         fold, the punches' discs (fold.holes) -- painted paper white
       the window cut from that; where it overhangs the frame, white
  -> masters600/NNN.png (4961 x 7016, every page) + NNN.stamp.txt
  -> geometry/fit.json
```

### The fit

**One rigid (S, B) per parity** — the anchor's distance from the window's left
and top edge — chosen to minimise the **unknown** fraction inside the
210 × 297 mm window (bed, prop, beyond the fold, off the frame) summed over the
pages of that parity that carry their own wordmark. The unknown mask is
computed at 1/`FIT_SCALE` = 1/4 resolution (one step is 0.17 mm, under the
0.3 mm the edge inset already gives away), the window sums come from one
integral image per page over the mask **padded with unknown** (off the frame
is not this page), and every page's sums are accumulated on a common (S, B)
grid: **S spans the whole master width** and B spans `FIT_B_RANGE_MM`
(250–297 mm, the anchor being in the foot of the page). The search spans the
whole width because 8609's capped range once pinned the odd optimum to the cap
and reported a window mostly off the page. The argmin is the fit; a parity
with **no** logo'd page stops `cut` — there is nothing to fit on.

8609's fit was even S=568 B=6892, odd S=4416 B=6900 (600 dpi px), unknown
p50 1.38 % / 1.92 %. On the six pages measured first — one logo'd page per
parity, a fit in name only — this program landed even S=592 B=6900, odd
S=4452 B=6908. The full sweep, over 83 even and 62 odd logo'd pages, lands
**even S=556 B=6904, odd S=4416 B=6904**: odd S is 8609's to the pixel, even
S is 12 px (0.5 mm) smaller, B 12 / 4 px larger (*What it read*).

### Where the window is pinned, and why — x on the fold, y on the wordmark

**Pin the window where a wrong edge admits foreign matter or destroys content;
let the slack fall where it only fabricates white.** (Owner, 2026-11-03, on
8701: *the fold is the more important signal, because cutting wrong there
either loses information or lets the other sheet show through.*)

The asymmetry is the whole argument:

- **at the gutter**, both directions of error cost CONTENT. Short of the fold
  loses this page's own ink; past it brings in the neighbour's. 8701 p178
  carried 10.4 mm of p179 with readable type; p009/p010/p016 lost 1.3–2.7 mm
  of their own inked gutter under the wordmark fit.
- **at the fore-edge**, a window placed from the fold can only OVERHANG: it is
  a fixed 210 mm and no page is wider. Its error there is white over blank
  paper, stated in the stamp's `unknown`.

The wordmark does not remove the print-to-trim offset; it only chooses where
the error lands, and it splits it across both edges, including the costly one.
The same principle is why a foot the page could not measure takes the issue's
median and never the frame row (*THE FOOT UNDER THE SHEET IS BACKING*): bed
showing through at the foot is foreign matter, white above it is not.

**MEASURED — the wordmark-to-fold distance is bimodal, split at the centre
spread.** Raw distance, no fit involved, pages with a certified fold:

| issue | front half even / odd | back half even / odd | split |
|---|---|---|---|
| 8701 | 187.5 / 187.8 mm | 183.1 / 183.2 mm | 96 \| 97 |
| 8611 | 186.9 / 187.5 | 183.5 / 183.1 | 96 \| 97 |
| 8612 | 187.2 / 187.4 | 183.6 / 183.9 | 100 \| 101 |

The sd within each half is 0.7–1.3 mm; about two pages per issue sit on the
wrong side of the split. 8611/8612 were read from their cut-time sidecars
(`/Users/mist/DNB/861{1,2}/tmp/geometry/`, 192 and 200 pages plus
`fit.json`), and 16 pages were re-measured with this code to 0.00 mm. One
(S, B) per parity lands between the two modes **by construction**, so the
pages the owner saw cut wrong (8701 p030 at −1.23 mm, p176 at +2.30) were
simply the tails. On 8701, of 115 logo pages with a certified fold, **92 were
≥ 0.5 mm off it** under the wordmark. Placed on the fold: **0** lost type or
brought ink within 2 mm of the fore-edge (counted at ≥ 2 % of rows, both side
edges of every page); 39 gained 0.5–4.2 mm of white beyond the scan frame at
the fore-edge (median 2.2).

**Vertically the wordmark stays.** Wordmark to bottom trim is one mode, sd
0.90 / 0.95 mm, 0.4–0.6 mm between the halves: head and foot are trimmed on
the folded stack, common to both pages of a sheet. The data does not show the
wordmark beats the traced foot either; y is left where it was because nothing
shows it wrong.

**A certified fold** (`fold_certified`): from the holes, at least
`FOLD_CERT_TEMPLATE` = 4 clip-template rows matched, and `FOLD_CERT_MM` =
6–14 mm from the inner frame edge (hole folds measured 8.1–13.3; p076's 1.55 mm
is the neighbour's column, not the fold) — or the descriptor's
`clip.fold_cert_mm`, because that distance is measured from the operator's cut
and moves with it, like `HOLE_BAND_MM`. Where the fold is certified, a
logo page's x0 is the fold at mid-height (−4961 on an even page); otherwise
the wordmark's x0 stands **less the median wordmark-to-fold offset of its own
half and parity** (`half_offsets`, over that issue's certified pages; the half is
`page <= N/2`). Without that correction the one (S, B) per parity is ~4 mm off
on every back-half page: MEASURED 8701 p110/p112 (Kleinanzeigen, no fold
found) had gutter margins of 12.2 / 11.6 mm against the back half's 8.7 under
the plain fit; corrected, 8.5 / 7.9. Front-half pages move by under 0.8 mm. An
edges-anchored page is placed on its fold as before (*Pages without a
wordmark*).

#### AND `N/2` IS THE ISSUE'S N, NOT THE SIZE OF THE SET BEING CUT

`half_of` took `len(geoms)` — the number of geometry JSONs `cut` found. On a
full sweep that IS the issue's page count; on a sample or a gate cut it is
not, and a page then takes the other half's offset, which is the ~4 mm above.

MEASURED on 8702, 2026-11-17, by a pixel diff of 25 sample masters against the
full-sweep ones: 040, 044 and 090 came out **dx +50 px (2.12 mm)**, 0 px
residual after the shift — on a 25-page sample `len(geoms)//2` is 12, so all
three fell in the "back" half. It is now `N_PAGES = ISS.pages`, from the
descriptor, in `half_offsets`, `cut_page` and `gutter_verdicts` alike.

**A sample cut is a sample of medians, not a smaller cut.** The window fit, the
half offsets, the punch priors and the gutter baseline are all medians over the
geometry on disk, so every one of them is the sample's on a partial run. `cut`
now says so in a PARTIAL banner naming the four. Look at such masters; never
publish one.

**And note what a pure translation does to the checks.** A master shifted 2 mm
sideways reads the same on the window fit, the fold gate, the gutter margin and
the unknown fraction. Nothing in this rule would have found it — the pixel diff
against masters cut the other way did.

### The fold gate — the gutter edge, tested on the RESULT

Every master's gutter edge (x0, +4961 on an even page) is compared with the
sheet's fold at mid-height. **PASS** only if the fold is certified and the edge
is within `FOLD_GATE_MM` = 0.5 mm of it; otherwise **LOOK AT**, as a NOTE in
the stamp and in `fit.json` → `fold_gate.look_at`. Each page also records
`logo_minus_fold_x0_mm`, the distance the wordmark would have put it, and
`fold_gate` summarises its median, sd and count ≥ 0.5 mm: **the quantity the
chain depended on and never measured.** A per-issue step in it is the first
sign of a print that is off-centre across the fold.

**On a certified page this gate measures its own arithmetic** — `x0` was set
from the fold two lines earlier, so "gutter vs fold" is zero by construction
(8701: every certified page ±0.02 mm). It says only whether anything vouches for
the gutter. **What reads the artefact is the gutter margin** (`gutter_margin_mm`):
on the cut master's own pixels, master edge to this page's first ink, the p5
over rows of a 30 mm strip at 300 dpi, after a 3×3 opening (a 1 px mark at
8701 p014's gutter read 0.17 mm against a 10.4 mm margin until opened away).
It owes nothing to `x0`. Each half's baseline is the median of its certified
pages whose margin is at least `GUTTER_ART_MM` = 3 mm, and the spread its MAD;
a page beyond `GUTTER_MAD_K` = 4 sd is LOOK AT, and a margin under 3 mm is
reported apart as *ink to the gutter* (art or bleed, which the master alone
cannot tell from a cut margin). `fit.json` → `gutter`. MEASURED on 8701: front
10.92 mm (sd 1.00), back 8.89 (sd 0.94); the plain-fit p110/p112 read 12.2 /
11.6 and would have been caught without reading a strip. After the re-cut the
LOOK ATs are eight certified pages, every one design when looked at: the
tear-out cards 003/004/189/190 (perforation margin), the ads 057/132 (wide white
margin), 025 (the SEIKOSHA pattern stops short of the fold), 144 (the banner
runs across the spread).

Why this and not a look at the master: a **colour-difference** test at the
side edges was validated against the nine pages found wrong on 8701 and
failed. It is blind where the ground at the edge is white on both sides — p030,
1.23 mm short of the fold, reads nothing on either edge; so does p092 — and the
threshold that catches the nine flags about 90 good pages (full-bleed pages
overhanging the frame, blank margins of the same 8–14 mm width as a slip, a real
design gap on p025). The fold gate caught all nine.

### Pages without a wordmark — placed on their physical edges

A page the finder returns no anchor for — covers, full-page ads, full-bleed
pictures — is **not** placed through the fit. Its window's top-left comes
directly from the two edges every page has whatever its ink: its **inner edge
on the fold** (the fold line at mid-height; the inner frame edge if there is
no fold at all) and its **foot on the bottom trim** (the traced or prop-derived
bottom line at mid-width) — so `x0 = fold − 4961` on an even page, `x0 =
fold` on an odd one, and `y0 = bottom − 7016` on both. No interpolation from
neighbours, whose placement on the scanner is unrelated to this page's. The
stamp says `anchor edges: window top-left (x, y) from fold + bottom trim`, the
page gets a NOTE, and `fit.json` lists it under `anchor: edges`.

The design spec (`docs/superpowers/specs/2026-09-15-8610-r005-masters-spread-design.md`
§3.3 item 2) said fold x and **top**-trim y; this rule anchors the foot on the
**bottom** trim instead. That is a deliberate change, not a drift from the
spec: the top trace is exactly the edge a full-bleed page does not have (it is
traced from ink running to the trim, which a full-bleed picture has none of),
while the prop at the foot exists under every sheet regardless of what is
printed on it, so the bottom trim is the one edge every page — full-bleed or
not — actually has to anchor on.

### The fills

Everything the master should not show is painted **255 white** on the page's
`sheets600` before the window is cut, and the window is cut from that. The
**unknown mask** is:

- above the top line and below the bottom line, each moved 0.3 mm
  (`CUT_INSET_MM` = `EDGE_INSET_MM`) into the page, as the sheet variant;
- outside the outer line, moved 0.3 mm in;
- beyond the fold line, cut **on** the fold (`FOLD_INSET_MM` = 0: the holes
  are filled separately, so the line needs no margin);
- the disc of every hole in `fold.holes` — the clip's punches: the fold
  line's inliers at the template's positions (± `HOLE_FILL_NEAR_MM` = 2 mm
  along the line, for the fragments of a torn punch) — its own radius (half
  its longest extent) plus `HOLE_FILL_R_MM` = 0.4 mm. **Not** every
  candidate, and **not** every inlier. The first sweep filled every
  candidate, on the argument that a candidate is a hole-shaped dark mark in
  the fold band whether or not it sat on the line; measured, that argument
  fails on a screen: on **p005**, whose coarse-screened picture starts at
  the crease, 518 dots of the picture were painted white — 1137 mm², the
  picture's first ~5 mm along the whole inner edge — and 41 other pages lost
  crease specks and cracks (≤ 38 discs, ≤ 73 mm² a page). Filling every
  *inlier* still took p005's first dot column, which lies on the crease
  (205 inliers, 530 mm²). The punches are what the clip destroyed; a crack,
  a speck or a dot is the page, and stays. On p005 19 discs are filled of
  643 candidates, on an ordinary page 6 of 6–9, on the covers 4–5 of 25–35
  (*What it read*). A fold from the colour boundary, or none, fills no
  disc;
- and, in the master, wherever the window overhangs the frame.

A page with `fold: none` has no inner fill: its master shows whatever of the
neighbour the window reaches. The **unknown fraction** stamped on every page
is the mask's share of the master's 4961 × 7016 px, overhang included.

### The stamp fields and the fit report

Every master carries, in its `r005` chunk and beside it in `NNN.stamp.txt`,
over the grade block the sheet rule describes: `page`, `phase cut`,
`master-px 4961 7016`, `skew` (angle → residual), `fold` (source, inlier
count, template matches on a hole fold, tilt), `holes` (`n filled of m
candidates`), `anchor` (`logo (x, y) score
0.95`, or `edges: window top-left (x, y) from fold + bottom trim`), `window`
(`S B (parity)`, followed by `-- not used: edges anchor` on a page placed on
its physical edges rather than the fit — the fit ran, but this page's window
did not come from it), `unknown` (`n.nn% of the window is fabricated white`) and
`notes` — every NOTE `measure` made plus `cut`'s own. Detecting a stale master
is a string comparison on `grade-sha`, Verification check 4.

`geometry/fit.json` holds the fit — `(S, B)` per parity; per parity the page
count fitted on and the mean unknown fraction at the optimum — and, per page,
the anchor source, the fold source and the unknown fraction. Verification
check 5 reads the whole report from it.

## The fill is fabrication, and it is stated

The white outside the traced edges, beyond the fold, in the punches' discs
and in the frame overhang is **paper that the scan did not contain or that
the clip destroyed**. It is fabricated and it is deliberate, and it is stated here — and
in every stamp, as the unknown fraction — so that nobody later reads a clean
margin, a white corner or a hole-free fold as evidence about the copy. The
bed, the prop, the neighbour's half and the clip holes were all in the frame;
the master shows none of them, by decision, not by measurement.

What is **not** fabricated: the page's own ink up to the fold line (the cut
is on the line, with no inset), including a crack, a speck or a screen dot on
the crease that is not one of the clip's punches; on a page whose fold came from the colour
boundary, the neighbour's blank margin between its content and the crease,
which is real scanned paper and stays for the window to take out — that
page's NOTE says which finder placed the line; and the neighbour's content on
a page with `fold: none`, which stays, because guessing a fold would be a
fabrication too.

## THE FILL'S PROMISE HAS THREE HOLES, AND A FULL-BLEED PAGE IS WHERE THEY SHOW

The section above promises that the bed, the prop, the neighbour's half and
the clip holes are **not** in the master. 8703 showed three ways that promise
breaks, all from one mechanism: `cut_page` paints only what is in `unknown`,
and `unknown` is built from the TRACED EDGES. On a full-bleed page the trace
finds no paper body and falls back to the SCAN FRAME, so nothing beyond the
paper is unknown, and nothing beyond the paper is painted. The code knows it
and writes `BED in the window ... LOOK AT` rather than filling, because a
black full-bleed ad at the trim looks the same to it. That note is correct
and it is not a repair.

What was found inside masters that had passed every check:

- **Scanner backing**, on 153, 175, 189, 191 outer and 003's corner, 0.3 to
  1.4 mm deep. Our scanner, inside the published page.
- **Our own levelling fill.** `f.rotate(a, resample=BICUBIC, fillcolor=(0,0,0))`
  fills the corners the rotation uncovers with BLACK; the grade renders that
  black as **223**; on a full-bleed page it is not in `unknown`, so it
  survives into the master, uncounted, with one BICUBIC-blended row beside it.
  Measured on 102, 103, 181 — **and on 078, which is not full-bleed at all.**
- **Torn punches** the fill never saw, because its window, blob and row limits
  were measured on 8702 and this copy tears wider.

### THREE KINDS OF WHITE, AND THEY ARE THREE DIFFERENT CLAIMS

A later reader must be able to tell why a pixel is white. Keep them apart in
the code, in the gates and in the stamp:

| claim | mechanism | why that kind |
|---|---|---|
| this pixel has NO SCAN under it | **invariant** in `cut_page` | exact: the inverse of r005's own level rotation. No threshold, no judgement, no list |
| this pixel is beyond the PAPER'S EDGE | **declaration**, `reviewed/r005-paper-edge.txt` | "backing or the sheet's own dark edge?" is a judgement |
| this pixel is a torn PUNCH | **declaration**, `reviewed/r005-punch-fill.txt` | which hole, how big, and whether to fill at all are judgements |

**AN INVARIANT, NOT A LIST — and 078 is the proof.** The no-source fix was
nearly written as a declaration naming the full-bleed pages. It would have
been a wrong list: 078 has no-source pixels and is an ordinary page. A
property every page must satisfy catches a page nobody thought to look at; a
list catches the pages someone thought of.

**A PLACEHOLDER NEEDS A MASK.** Black was chosen as the rotation's fill to
make the uncovered corners obvious. It became CONTENT the moment the grade
rendered it as 223 and nothing marked it unknown. The lesson is not "use
white": **any value at all becomes data to the next step**, so a placeholder
travels with a mask or it is not a placeholder. Until the sheet carries that
mask, the invariant catches it at the master.

### FINDING THE PAPER'S EDGE — THREE INSTRUMENTS, AND "WE CANNOT TELL" IS AN OUTCOME

1. **Texture**, on the raw through r005's own transform: per 0.085 mm row,
   BACKING = smooth (sd < 2.2) and dark (mean < 60), else PAPER; the paper's
   edge is the last paper row before >= 0.2 mm of non-paper. Reliable **only
   where the paper side is LIGHT**, where paper against bed is a brightness
   cliff as well as a texture change. Strip width matters: at 0.25 mm it
   called 065's fibrous cut edge backing and would have painted 1.4 mm of
   SHEET white; at 1 mm the kinds separate (paper sd 2.8–6, shadow and
   backing 1.1–1.6).
2. **The straight-edge fit.** The paper's edge is a straight cut, so fit a
   line to the heights where the edge is DIRECTLY VISIBLE against backing.
   It is a PAPER-EDGE fit, not an end-of-ink fit: that on 181 outer it then
   lands exactly where the halftone stops is CORROBORATION — a full-bleed
   ad's ink bleeds to the cut — not the assumption. TIGHT = residual sd
   <= 0.05 mm and max <= 0.15 mm. On 8703 every fit made on light heights was
   tight (sd 0.017–0.047).
3. **A look**, which decides WHERE to measure while the measurement is still
   made on the pixels. 187's torn corner: the look says the tear leaves the
   straight edge at 286.5 mm; the depths are read per row off the brightness
   cliff in the raw.

**ON A DARK EDGE THE TEXTURE INSTRUMENT ERRS BOTH WAYS** — twice toward
painting sheet (065 with the narrow strip; 103 outer at 215 mm, printed black
called backing) and once toward KEEPING bed (181 outer, the black band past
the end of the halftone called paper). **An instrument that errs both ways
cannot be made safe by biasing it.** Where it is blind it is REPLACED, by the
fit or by a look.

**AND WHERE NOTHING CAN ESTABLISH THE BOUNDARY, NOTHING IS PAINTED.** 103
outer is the case: its entire outer edge is printed black, so there is not
one height at which the paper's edge can be seen, and the 53 mm2 the texture
instrument wanted stays. `WE CANNOT TELL` is a result, it is written in the
declaration beside the decisions, and it is reported to the owner as a bound
on his ruling rather than as a silence.

### THE OWNER'S RULE, 2026-12-08

> *"the black pixels are not part of the sheet. we dont have them. using what
> happens to be in the file means blessing unknown pixels. we should
> understand they are unknown, and do what we do with unknown pixels."*

Anything in a master that is not the sheet is **unknown**: white, and counted
in the page's unknown %. It is never kept because the trace happened to call
it page. **Nothing is painted over sheet** — where the paper genuinely
reaches the file's edge, its own dark cut edge stays (181 top: the scan's
first row is already paper, so there is no backing there at all).

### WITHDRAWN MECHANISMS, RECORDED WHERE A RULE READER MEETS THEM

`punch_remnants` — growing a punch's fill through connected DARK pixels — was
withdrawn 2026-11-17 (8702 p104) for painting 27 mm2 of plate ink: *a cap
that admits the failure is not a guard*. Its reason lived in a docstring on a
function nobody calls, which is why control re-invented the same mechanism on
8703 and had to be stopped by measurement: it would have taken 11 mm2 of ink
on 049 and 95 on 153. **A withdrawal is a finding, and a finding must be
findable.** Its replacement must separate bed from ink by something other
than darkness.

The outer pull's **dark-AND-smooth** bed test is right for a STRIP along an
edge and wrong for a HOLE: the bed seen through a tear is 1–5 mm, fibrous and
ringed by paper, so the along-edge window always takes in paper and the test
refuses everything — under half the core on all sixteen holes, nothing at all
on twelve. Punch fills are therefore plain discs of `fill_punches`' own size.

## Outputs

```
<tmp>/masters600/NNN.png        the master r010 OCRs and r145 cuts from   (the contract)
<tmp>/masters600/NNN.stamp.txt  the stamp, readable without decoding the PNG
<tmp>/sheets600/NNN.png         the levelled, graded, UNCUT sheet at 600 dpi (the measure stamp in its chunk)
<tmp>/masters2400/NNN.png       the same at 2400 — a figure that runs to the trim still exists here
<tmp>/cmyk2400/NNN.tif          the separation, deflate-compressed, + NNN.colors.txt as the separator ran
<tmp>/geometry/NNN.json         every measurement `cut` reads: edges, fold, holes, anchor, skew, notes
<tmp>/geometry/fit.json         the window fit, the tallies, the per-page anchor / fold / unknown
<tmp>/debug600/NNN.png          the overlay the user reviews
```

`<tmp>/masters600` is derived by `r000_issue.py`, because it is the contract
the rest of the chain depends on; the other directories are this step's own
workings and are named in this step.

**And `<tmp>/title_source_150.png`**, the cover crop the owner retouches into
`issues/<ID>/title.png`.

**Hand the owner `sheets600` and the title crop the moment this step finishes,
and do not stop** — the runnable block is in `r005_masters_sheet.md` under
*HAND THE OWNER THEIR TWO FILES NOW*, and the reasoning is in r000 under *An
OWNER DELIVERABLE is handed over the MOMENT it exists*. It applies to both
variants: a spread-bound issue writes the same two things.

Every master is **4961 × 7016 px, exactly A4 at 600 dpi, every page**, so
`r010`'s block geometry and `r145`'s figure crops share one coordinate system.
8609's masters are 4960 × 7015 because they were reduced 4:1 from an
odd-sized 2400 window; one pixel is 0.04 mm and `r010`'s geometry is
fractional, so the two issues share a coordinate system to within that.

## A FIGURE'S TILT IS NOT THE PAGE'S SKEW — THE TEXT IS THE PAGE'S REFERENCE

A figure's printed edge is square to the page, so the angle of that edge in a
LEVELLED master looks like a free, independent measurement of residual page
skew — independent of the fold, the holes and the trim that r005 actually used.
It is a good instrument and it is **not** sufficient, because a figure can be
pasted crooked.

**THE PAGE'S REFERENCE IS ITS TEXT.** Measure it by projection-profile variance
over a text-only band, ±0.8° in 0.02° steps, taking the angle of maximum
variance; a justified column's left margin and a long printed rule are good
second instruments, and a claim that a master is mis-levelled needs two of them
agreeing.

| text | figures | verdict |
|---|---|---|
| tilted | tilted the same way | **page skew — OURS.** Re-level the page; the figures follow |
| **level** | **tilted** | **paste-up — the PLATE'S. The page stays; the CROP is straightened** at [r150](r150_place_images.md) (`rot`), however many figures agree |
| level | level | correct |
| tilted | level | re-level the page; expect the figures to come out tilted, and straighten those CROPS at r150 |

### THE PAGE AND THE CROP GET DIFFERENT ANSWERS, BECAUSE THEY ARE DIFFERENT ARTEFACTS

Owner, 2026-11-17 and again 2026-12-04: *"the pdf needs the pages straight, but
the images can still be crooked when the text is 100% straight, and we need to
fix up the crops then."*

* **THE PAGE IS A FACSIMILE.** It keeps the crooked paste-up exactly as it was
  printed. Re-levelling a correctly levelled master to chase a figure would
  resample the whole page to paper over a defect that is not ours — *we publish
  the plate, not this copy*.
* **THE CROP IS A READING OF THE PLATE.** It is turned to the figure's ABSOLUTE
  angle so the result is square on the website. r150's `rot` column is the
  whole audit trail and is never omitted.

Neither contradicts *we publish the plate*: one IS the plate, the other is a
reading of it. **A tilt measurement therefore ends in two decisions, not one** —
what happens to the master, and what happens to each crop cut from it — and a
record that answers only the first has answered half the question.

### THE TRAP: FIGURES CAN AGREE WITH EACH OTHER AND STILL DISAGREE WITH THE PAGE

MEASURED on 8702. A re-level of page 148 was proposed on this evidence:

```
page 148   4 figures   +0.265 +0.238 +0.321 +0.194   mean +0.254, spread 0.127
page 149   4 figures   -0.037 +0.048 +0.053 +0.004   mean +0.017
```

Four independent figures on one page agreeing to within 0.13°, and the facing
page square — which reads overwhelmingly like a page-level residual. **It is
not.** Page 148's TEXT measures **+0.00°**, and 149's +0.00° as well: both
pages are levelled correctly, and 148's four pictures were pasted as a group,
crooked, in 1987. The page was left alone and those four CROPS were turned.

The failed test was *"do several figures on one page agree"*, which treats the
figures as their own reference. **Agreement among figures is not a witness; the
text is.**

Run the figure-edge fit as a cheap *screen* — it costs nothing and it finds the
pages worth looking at — but **never act on it without the text witness**. On
8702 the screen flagged 093 (+0.330), 148 (+0.254), 066 (−0.182) and 076
(+0.156); the text witness cleared 148 outright and showed 093 carrying a
genuine +0.12° of its own, which is a different and much smaller number than
its figure's.

### IS A RESIDUAL BIG ENOUGH TO ACT ON? THE CORPUS SAYS

A page tilt means nothing on its own. MEASURED over 25 published pages across
three issues (8701, 8702, SH11): **median |tilt| 0.025°, p90 0.09°, max
0.129°.** So a master inside ±0.13° is ordinary for this archive and is left;
one at twice that is an outlier and is worth levelling. Quote the population,
not the number, when proposing a re-level.

### THE LEVELLING RESIDUAL MUST BE CHECKED BY A DIFFERENT INSTRUMENT

`level_page()` measures the skew with `measure_skew()`, rotates, and then
re-measures with `residual_of()` — **the same instrument**. Where that
instrument is wrong about a page it is wrong twice, and the residual check
confirms the error instead of catching it. The code already says so for the
weak-peak refusal (*"re-levelling would ask the same blind instrument again"*);
it is true of EVERY page, not only the refused ones.

`SKEW_RESIDUAL_MAX = 0.10°` is well chosen — the published corpus's p90 is
0.09° — and it fires only when the blind instrument reports its own failure,
which is the one case it cannot. MEASURED on 8703: masters 015 and 167 came out
at 0.22° and 0.28° by three independent instruments, and **neither appears in
`r005_flagged.json`**, whose entries are all `anchor/fold/unknown`. The page
most affected, 167, is figure-heavy with little clean body text — exactly the
page `measure_skew()` has least to work with, and exactly the page its own
re-measurement cannot catch.

**So the residual is checked with an instrument of a different KIND:**

* the **justified left margin** of a single body column — one point per text
  line, robust fit, `n` and `rms` reported; blocks under ~25 lines scatter by
  ±0.2° and are not weighed;
* a **long printed rule**, where the page has one;
* and a page carrying neither is reported as **UNVERIFIED**, not as level.

A disagreement over 0.10° between the levelling angle and the second instrument
is a finding. **`published anyway` is not a disposition** — a page over the
threshold is flagged by name, with both numbers, or the threshold is
decoration.

### A PAGE THE INSTRUMENT MISREADS IS CORRECTED BY DECLARATION

`issues/<ID>/reviewed/r005-relevel.txt`, tab-separated, `#` comments:

```
# page   correction   instrument_before          instrument_after   reason
015      +0.222       margin -0.171 (45, 0.87)   margin -0.012 (45, 0.84)   outside the published norm ...
167      -0.275       margin +0.283 (24, 0.80)   margin +0.021 (24, 0.79)   outside the published norm ...
```

* **`correction`** is degrees applied ON TOP of this step's own angle, in
  r150's `rot` convention (+ clockwise), so **one sign rule covers crops and
  pages**. The page is rotated ONCE, by the sum, from the 2400 dpi scan.
* **`instrument_before`** is the different-kind reading that established it,
  with `n` and `rms`. A correction with no second instrument behind it is not
  declarable: this file exists precisely because the step's own instrument
  cannot see its own error.
* **`instrument_after`** is that same instrument re-run after the re-level, so
  **the row records its own verification**. `|after| ≤ SKEW_RESIDUAL_MAX`, or
  it is a finding. **AN EMPTY `instrument_after` IS A FINDING, NOT A PASS** —
  the commonest way a declaration rots is being written and never checked.
* **`reason`** quotes the published population the page is being judged
  against, not the bare number.

**A declaration SUPPRESSES the blind residual pass for that page.** Letting
`residual_of()` — the instrument that produced the wrong angle — then "correct"
the declared angle back is the defect the declaration exists to repair. The
note records the blind residual for information and says it was not acted on.

**The file is read, or it does not exist.** It was written into `level_page()`
before the first row was ever created, deliberately: a declaration key invented
without a reader declares nothing and the thing it was meant to fix is reported
for ever. Malformed rows REFUSE — a non-numeric correction and a row with no
correction both raise, verified in both directions against a planted file.

### THE RESIDUAL IS PER PAGE, AND THE SCAN HOLDS TWO

`level_page()` levels a whole scan with ONE angle, and a scan is a spread: it
holds pages N and `N_PAGES+1-N`. The two halves do not share a true angle —
MEASURED on 8703, master 167 sits at +0.28° and its partner 026 at +0.13°, the
same sign and half the size. **Re-levelling the scan to correct one half pushes
the other out by the difference.** A correction is therefore applied to the
individual page, from the 2400 dpi original so the page is resampled once, and
never to the spread.

## A FOLD TAKEN FROM THE CONJUGATE -- WHAT IT REPAIRS AND WHAT IT CANNOT

Files N and N_PAGES+1-N are crops of ONE raw scan of one sheet side, split by
the operator with exactly 4000 raw px of overlap (MEASURED on 8703: thumbs
096/097 and 025/168 correlate r 0.998/0.997 at exactly that overlap; 249 and
251 px fall to 0.80-0.84). The crease is one line seen twice. `cut()` therefore
gives a page whose own fold is NOT certified the conjugate's certified HOLE
fold, carried across by `conjugate_point()` (un-level, shift, re-level;
`DESKEW_SIGN` settled on pixels, not reasoned), stamped `TAKEN from pNNN --
NOT fitted`, after every issue-wide fit, refused LOUD outside `fold_cert_mm`.

**THE MECHANISM REPAIRS SELECTION FAILURES. IT CANNOT REPAIR DETECTION
FAILURES, WHICH ARRIVE IN CONJUGATE PAIRS.**

- SELECTION (8703 p097): the punches were detected -- six of the seven taken
  holes are 097's own candidates, within 0.01-0.13 mm -- and the line fit
  preferred the neighbour's index column (template 6, d 2.33 mm). The false
  column exists on ONE side only, so the conjugate's fit is clean and the
  taken fold repairs the page.
- DETECTION (8703 p036): the punches are plainly visible and were never
  candidates -- three of six failed `HOLE_FILL_MIN` 0.40 at fill 0.394-0.395,
  the kept three at 0.401-0.437 (`conjfold/holes_replay.py`). The conjugate is
  a crop of the SAME raw pixels: it sees the same punches in the same bounding
  boxes and rejects the same slots. A taken fold returns nothing, and pooling
  the two sides' detections returns the same three, not six -- considered and
  refuted, so nobody spends a day on it.

A detection failure is a fault in `find_holes()` / the count gate, not
something this mechanism can reach.

## MIXED RESOLUTION — A SPREAD ISSUE CAN BE 2400 AND 600 DPI, AND THE REDUCE IS PER PAGE

**Applies to the spread variant only; the sheet variant has had this since SH8602.** 8704's colour sheets were
scanned at 2400 dpi and its b/w sheets at 600 (pp 001-052 and 133-184 at 2400, 053-132 at 600; file N holds N and
185-N, so the two resolutions come as two contiguous blocks). Owner's scanning policy, 2026-11-16: monthlies were
2400 dpi throughout until 8704; the pHYs chunk, not the policy, says what is there.

**THE DEFECT THIS SECTION EXISTS FOR (found by reading, 2026-12-09, before any 8704 page was cut).** `level_page`,
`grade_page` and `no_source_mask` reduced by the fixed `SCAN_REDUCE` (4). On a 600 dpi page that turns 5385 x 7203 px
into 1346 x 1801 -- a quarter-size "master" with nothing to say so. `r005_masters.scan_dpi()` carried the warning in its
docstring ("a mixed-resolution spread issue is not ruled out, and the spread path still reduces by the fixed
SCAN_REDUCE") and this RULE did not, so the knowledge sat where nobody reads it before a build.

**WHAT THE CODE DOES NOW.**
1. `scan_dpi(scan)` per page, `reduce = dpi // MASTER_DPI`: 4 at 2400, 1 at 600. There is no module-level
   `SCAN_REDUCE` in this file any more.
2. **The guard.** `check_sheet_mm`: the levelled 600 dpi sheet's width and height in mm must equal the scan's (px / its
   own dpi) within 0.2 mm, or the page STOPS. `check_master_mm`: the master is A4 within 0.1 mm, or the page STOPS.
   The guard asserts a PHYSICAL size, which is what the fixed reduce got wrong, so it also catches the next mistake of
   that family. What it cannot catch: a pHYs that lies about the scan; `scan_dpi` does that, by demanding a 250-350 mm
   frame at the claimed dpi.
3. **No `masters2400/NNN.png` for a 600 dpi page.** Its full-resolution render IS `sheets600/NNN.png`, rendered in a
   scratch directory and not published at a resolution it does not have (the sheet variant's rule). A
   `masters2400/NNN.png` that already EXISTS for a 600 dpi page stops the page: it is a stale file from another run and
   nothing may take it for a 2400 dpi master. `cmyk2400/NNN.tif` is written either way (the separation, at whatever
   resolution the scan had; the stamp says which).
4. `no_source_mask` takes the reduce: the far sub-pixel of a block is `(reduce-1)/reduce` (0.75 at 4:1, 0 at 1:1 --
   a block of one pixel has no far corner). Wrong here MISLOCATES the unknown region silently, so it is tested at both
   reduces (`tests/test_r005_spread_mixed_dpi.py`).
5. `OVERLAP_PX_600` is computed from millimetres (`4000 raw px at 2400 dpi` = 42.33 mm = 1000 px at 600), so it holds for
   a 600 dpi page by construction. The operator's cut on 8704 is PAD 2000 at 2400 and 500 at 600 -- the same 42.33 mm --
   and that used to be what made 1000 right; now it is arithmetic and not a coincidence of two literals. `PAIR_SUM_MM`
   is unchanged (42.291).

**WHAT STAYS RESOLUTION-FREE.** Everything after the levelled sheet: the finders read the 600 dpi sheet, the stamp
carries `sheet-box` in sheet600 pixels, `r005_a4_window`, r010 onward and the PDF's 150 dpi rasters all read
`masters600`. A 600 dpi page and a 2400 dpi page are the same kind of object from there on.

**WHAT DIFFERS, AND IS NOT AN ERROR.**
- A 600 dpi page is rotated (levelled) at 600, a 2400 dpi page at 2400 and then box-reduced. The 600 page is a little
  softer after the BICUBIC resample and keeps more scan noise (the 4:1 box average suppresses it). Say so in the log.
- Any specimen threshold for the marks census must be stated in MILLIMETRES on the printed page, never in pixels: a pixel
  area is 16x smaller in mm^2 at 600 than at 2400, so a pixel threshold surfaces a different set of physical specks in
  the two blocks.
- The census' "colour scan" panel (r000, THE COLOUR SCAN MEANS THE 2400 dpi MASTER) has no 2400 dpi master for a 600 dpi
  page. The panel is the 600 dpi RAW (the scan as it arrived), captioned with its resolution, at the same APPARENT
  scale as the other panel.
- One colours profile for the issue, as for every monthly -- but MEASURED on both blocks: if their paper white or black
  differ beyond a tolerance stated beforehand, that is a finding for control, not something to average.
- `masters2400` and `cmyk2400` space: count only the 2400 dpi pages in the preflight.

**NOT PROVEN, NEVER RUN LIVE (2026-12-09).** Unit tests on synthetic pages (8 passed). The first real 600 dpi page through
this variant is 8704's; until it has run, the claims above about softness, noise and the sheet test's constant are
expectations. The sheet test's constant (two conjugate gutter distances summing to a fixed number) must be MEASURED per
issue AND per resolution block before it is trusted on either.

## Verification

```bash
cd tools/img/scan2ocr/rules
PY=../../../../.venv/bin/python

# 1. every page produced every artefact
$PY - <<'PY'
import os, r005_masters_spread as R
iss = R.ISS
for d, ext in ((R.OUT_MASTER, ".png"), (R.OUT_MASTER, ".stamp.txt"),
               (R.OUT_SHEET600, ".png"), (R.OUT_SHEET, ".png"),
               (R.OUT_CMYK, ".tif"), (R.OUT_CMYK, ".colors.txt"),
               (R.OUT_GEOM, ".json"), (R.OUT_DEBUG, ".png")):
    have = sorted(f[:3] for f in os.listdir(d) if f.endswith(ext) and f[:3].isdigit())
    want = ["%03d" % p for p in iss.page_range]
    miss = [p for p in want if p not in have]
    print(f"{d.name:12s}{ext:12s} {len(have):3d}/{len(want)}  missing:",
          (miss[:12] + ["..."] if len(miss) > 12 else miss) or "none")
PY

# 2. every master is 4961 x 7016
$PY - <<'PY'
from collections import Counter
from PIL import Image
import os, r005_masters_spread as R
Image.MAX_IMAGE_PIXELS = None
sizes = Counter(Image.open(R.OUT_MASTER / f).size
                for f in sorted(os.listdir(R.OUT_MASTER)) if f.endswith(".png"))
print("expected", (R.MASTER_W_PX, R.MASTER_H_PX), "| found", dict(sizes))
assert list(sizes) == [(R.MASTER_W_PX, R.MASTER_H_PX)]
PY

# 3. residual skew of every master, re-measured
$PY - <<'PY'
import numpy as np, os
from PIL import Image
import r005_masters_spread as R
from r005_masters import measure_skew
Image.MAX_IMAGE_PIXELS = None
worst = []
for f in sorted(os.listdir(R.OUT_MASTER)):
    if f.endswith(".png"):
        a = np.array(Image.open(R.OUT_MASTER / f).reduce(4).convert("L"), float)
        worst.append((abs(measure_skew(a)), f))
worst.sort(reverse=True)
print("worst residuals:", [(f, "%.2f" % r) for r, f in worst[:8]])
PY

# 3b. pages levelled to TILTED ART rather than to the sheet
#     A clipped sheet is rarely more than ~1 deg off, so every hit here is art.
#     On 8612: 183 (-6.60), 140 (+2.02), 117 (-1.72) -- all three ads, all three
#     levelled to the artwork. Only 183 carried a NOTE, and it reported the
#     residual (-0.26), not the applied angle. fold/logo "none" on the same page
#     makes it near certain.
$PY - <<'SKEWCHK'
import json, os
import r005_masters_spread as R
flagged = []
for f in sorted(os.listdir(R.OUT_GEOM)):
    if not f.endswith(".json"):
        continue
    g = json.load(open(R.OUT_GEOM / f))
    a = (g.get("skew") or {}).get("angle")
    if a is not None and abs(a) > 1.0:
        flagged.append((f[:3], round(a, 2),
                        (g.get("fold") or {}).get("source") or "none",
                        (g.get("logo") or {}).get("source") or "none"))
print("LOOK AT |skew.angle| > 1.0 deg:", flagged or "none")
SKEWCHK

# 4. every stamp names the current grade; chunk == sidecar
$PY - <<'PY'
import os, re
from PIL import Image
import r005_masters_spread as R
Image.MAX_IMAGE_PIXELS = None
stale = disagree = 0
for f in sorted(os.listdir(R.OUT_MASTER)):
    if not f.endswith(".png"): continue
    side = (R.OUT_MASTER / f.replace(".png", ".stamp.txt")).read_text()
    chunk = Image.open(R.OUT_MASTER / f).info.get("r005", "")
    stale += re.search(r"^grade-sha\s+(\S+)$", side, re.M).group(1) != R.GRADE_SHA
    disagree += chunk != side
print("stale", stale, "chunk!=sidecar", disagree)
PY

# 5. the fit, the anchor and fold tallies, the pages to look at
$PY - <<'PY'
import json, r005_masters_spread as R
from collections import Counter
r = json.loads((R.OUT_GEOM / "fit.json").read_text())
print("fit", r["fit"], r["stats"])
pages = r["pages"]
print("anchor", Counter(p["anchor"] for p in pages.values()))
print("fold  ", Counter(p["fold"] for p in pages.values()))
import numpy as np
for par in ("even", "odd"):
    u = [p["unknown"] for s, p in pages.items() if (int(s) % 2 == 0) == (par == "even") and p["anchor"] == "logo"]
    print(par, "unknown p50 %.2f%% p95 %.2f%%" % (100 * np.percentile(u, 50), 100 * np.percentile(u, 95)))
print("LOOK AT (no logo):", [s for s, p in pages.items() if p["anchor"] != "logo"])
print("LOOK AT (no fold):", [s for s, p in pages.items() if p["fold"] == "none"])
print("LOOK AT (unknown > 4%):", [s for s, p in pages.items() if p["unknown"] > 0.04])
PY

# 5b. the fold gate: every LOOK AT is a gutter edge nothing vouches for
$PY - <<'PY'
import json, r005_masters_spread as R
r = json.loads((R.OUT_GEOM / "fit.json").read_text())
fg = r["fold_gate"]
print("FOLD GATE LOOK AT:", fg["look_at"])
print("wordmark vs fold x0:", fg["logo_minus_fold_x0_mm"])
print("gutter margin:", r["gutter"]["baseline_mm"], "LOOK AT", r["gutter"]["look_at"])
for s, p in r["pages"].items():
    if p["fold_gate"] != "PASS":
        print(" ", s, p["anchor"], p["fold"])
PY
# Every LOOK AT is looked at as the gutter strip of the master at 600 dpi.
# A step between the halves in logo_minus_fold_x0_mm (median ~0 front,
# ~+4 mm back on 8701/8611/8612) is the print, not a fault of this issue.

# 5c. EVERY LOOK AT AND EVERY NOTE IS DISPOSED OF IN WRITING, BEFORE 006.
# A flag nobody reads is not a flag.  8702 shipped a finished 98 MB PDF with
# the facing page's yellow paper down the edge of two pages, and r005 HAD
# flagged both: 11 of 184 pages carried a "BED in the window ... LOOK AT" note
# and not one was ever read.  Printing a list is not a gate.
$PY - <<'PY2'
import json, collections, pathlib, r005_masters_spread as R
r = json.loads((R.OUT_GEOM / "fit.json").read_text())
flagged = {}
for s, p in r["pages"].items():
    n = [x for x in (p.get("notes") or []) if "LOOK AT" in x or "NOTE" in x]
    if p["anchor"] != "logo" or p["fold"] == "none" or p["unknown"] > 0.04 or n:
        flagged[s] = n or ["anchor/fold/unknown"]
# AND THE CUT'S OWN STAMPS, OR THE GATE IS BLIND TO THE NOTE IT EXISTS FOR.
# measure_geometry's notes reach fit.json; cut()'s DO NOT -- FACING PAGE,
# GUTTER pulled, BED are appended inside cut() and land only in
# masters600/NNN.stamp.txt.  MEASURED on 8704, 2026-12-17: the owner found the
# facing page's yellow down the edge of 042 and 043; cut() had written
# "FACING PAGE in the window ... LOOK AT" into exactly those two stamps and
# NOTHING ELSE in 184 pages; this gate, reading fit.json alone, flagged 52
# pages and neither of them, and would have exited 0 with both unread.  The
# second time the same defect shipped (8702 p078/p079 was the first).
for st in sorted(R.OUT_MASTER.glob("*.stamp.txt")):
    n = [ln.strip() for ln in st.read_text(encoding="utf-8").splitlines()
         if "LOOK AT" in ln]
    if n:
        flagged.setdefault(st.name[:3], []).extend(n)

disp = pathlib.Path(R.ISS.issue_dir) / "reviewed" / "r005-look-at.txt"
seen = {}
if disp.exists():
    for ln in disp.read_text().splitlines():
        ln = ln.strip()
        if ln and not ln.startswith("#"):
            parts = ln.split(None, 1)
            txt = parts[1].strip() if len(parts) > 1 else ""
            # "OPEN" IS NOT A DISPOSAL.  The first form counted any text after
            # the number, so a row reading "020 OPEN -- measured, not looked at"
            # passed the gate: 30 of 8704's 69 rows were OPEN when it exited 0.
            if txt and not txt.upper().startswith("OPEN"):
                seen[parts[0]] = txt

missing = sorted(s for s in flagged if not seen.get(s))
print("FLAGGED", len(flagged), " DISPOSED", len(seen), " UNDISPOSED", len(missing))
print("  ", missing or "none")
stale = sorted(k for k in seen if k not in flagged)
print("STALE rows (disposed, no longer flagged):", stale or "none")
raise SystemExit(1 if missing else 0)
PY2
# Write one line per flagged page in issues/<ID>/reviewed/r005-look-at.txt:
#     NNN   <what it turned out to be, in a few words>
# The vocabulary is OPEN, deliberately.  8702's BED note offered exactly two
# answers -- "bed, or ink to the trim" -- and the truth was a third, the facing
# leaf, which is why a reader who did look would still have had nowhere to put
# it.  If none of the words fit, that IS the finding: say so and tell control.
# MEASURED on 8702 once the note was swept: of 11, two were the facing page
# (078, 079), eight were ink printed to the trim, one was the page's own spread
# art running to the fold (106), and NONE was scanner bed.

# 6. no bed, no prop in a 6 mm band inside the traced edges (on sheets600)
$PY - <<'PY'
import json, numpy as np, os
from PIL import Image
import r005_masters_spread as R
from r005_masters import prop_mask, MM
Image.MAX_IMAGE_PIXELS = None
b = int(6 * MM)
bad = []
for f in sorted(os.listdir(R.OUT_GEOM)):
    if not f[:3].isdigit(): continue
    g = json.loads((R.OUT_GEOM / f).read_text())
    rgb = np.array(Image.open(R.OUT_SHEET600 / f.replace(".json", ".png")).convert("RGB"))
    u = R.unknown_mask(g)
    inside = ~u
    lum = rgb.mean(2)
    band = (inside & ~np.roll(inside, b, 0)) | (inside & ~np.roll(inside, -b, 0))   # 6 mm inside top/bot
    dark = (lum[band] < 70).mean() if band.any() else 0
    prop = prop_mask(rgb)[band].mean() if band.any() else 0
    if dark > 0.02 or prop > 0.002: bad.append((f[:3], "%.3f" % dark, "%.4f" % prop))
print("bands with bed/prop:", bad or "none")
PY

# 7. contact sheet of the overlays, for the eye
T=$($PY -c 'import r000_issue; from r000_issue import ISSUE
print(r000_issue.load(ISSUE).tmp)')
magick montage $(ls $T/debug600/*.png | head -200) -tile 10x -geometry 200x282+2+2 $T/debug_contact.png

# 8. where the fold is: x from the inner frame edge, inliers, template matches -- the outliers
$PY - <<'PY'
import json, numpy as np, r005_masters_spread as R
from r005_masters import MM
rows = []
for p in sorted(R.OUT_GEOM.glob("[0-9][0-9][0-9].json")):
    g = json.loads(p.read_text()); w, h = g["sheet_px"]; f = g["fold"]
    if not f["poly"]: continue
    x = np.polyval(f["poly"], h / 2)
    rows.append((g["page"], f["source"], (w - 1 - x) / MM if g["parity"] == "even" else x / MM, f["n"], f["template"]))
d = [r[2] for r in rows if r[1] == "holes"]
print("hole folds: x mm p5 %.1f p50 %.1f p95 %.1f | n==6: %d | template 6/5/4: %d/%d/%d" % (
    np.percentile(d, 5), np.percentile(d, 50), np.percentile(d, 95), sum(r[3] == 6 for r in rows),
    *[sum(r[4] == m for r in rows) for m in (6, 5, 4)]))
print("LOOK AT (x < 5 mm -- the neighbour's column?):", [(r[0], "%.1f" % r[2], r[3], r[4]) for r in rows if r[2] < 5])
print("LOOK AT (n > 12 -- cracks or a screen?):", [(r[0], r[3]) for r in rows if r[3] > 12])
PY
```

Check 8 is the one that found the sweep's false-lock class (*Which line*,
above): a hole fold under 5 mm from the frame edge is the neighbour's column
until looked at, and a line with more than 12 inliers is a crease cracking
through ink or a coarse screen, and its x is then only as good as the crease.
Check 3's projection measure has no type to read on a full-bleed cover; a
cover in its list is measured on its one line of type before it is believed.

Check 6 reads a full-bleed page's own ink as "bed" or "prop" where it runs to
the trim — the same limitation the sheet rule records for its check 4 — so a
cover in that list is looked at, not counted as a failure. Its dark test is
the sheet variant's `BED_LUM` 70, which 8610's grey bed strip (lum 130–185)
passes: the check sees the prop and the black rotation wedge at the frame,
and a bed strip left inside the top line would show as a raised unknown
percentile in check 5 and on the contact sheet, not here. Check 5's three
`LOOK AT` lists are the pages to open in `debug600/` and `masters600/`; the
8609 reference for the unknown percentiles is even 1.38 / 2.30 %, odd
1.92 / 2.99 %.

## What it read, on the full sweep

2026-09-15, all 200 pages of 8610, `r005_masters_spread.sh` (6 lanes, 12:46 →
17:03, 4.3 h wall-clock against the wrapper's 2.5 h estimate), then the
Verification block; then three changes on its evidence — the template, the
edge gates, the prior — 88 distinct pages re-measured (86 for the fold, 057
and 149 for the edges, 005 and 084 again for the prior) and every page cut
again; then the block again. Grade
`cec3ff863b36`. No `FAILED`, no `SKEW` NOTE on any page (the residual after
levelling is ≤ 0.02° on all 200).

### The checks, final state

```
1  masters600 .png/.stamp.txt, sheets600, masters2400, cmyk2400 .tif/.colors.txt, geometry, debug600: 200/200 each
2  every master 4961 x 7016
3  worst residuals: 200.png 0.60 -- then 0.02 (163, 147, 091, 002, 133, 004, 003)
4  stale 0, chunk != sidecar 0
5  fit even S=556 B=6904 (83 pages, mean unknown 1.51 %), odd S=4416 B=6904 (62 pages, 1.79 %)
   anchor logo 145 / edges 55; fold holes 196 / colour 3 / none 1
   unknown (logo pages) even p50 1.74 % p95 2.46 %, odd p50 1.86 % p95 2.71 %
   LOOK AT: no logo -- the 55 below; no fold -- 111; unknown > 4 % -- none
6  bands with bed/prop: 001 002 003 004 005 023 027 057 067 092 104 119 147 149 151 163 177 187 196 198 199 200
   (every one an ad or cover whose own ink reads as "bed"; the prop column is <= 0.015 everywhere but p001 0.099,
   p005 0.095, p002 0.047 -- prop-coloured ink: the cover's orange banner, a yellow ad ground; p196 joined the
   list when its yellow screen dots on the crease stopped being painted)
7  debug_contact.png
8  hole folds: x mm p5 7.4 p50 9.8 p95 13.4 | n == 6: 112 | template 6/5/4: 131/50/15
   LOOK AT x < 5 mm: (82, 0.9, colour), (119, 1.7, colour)
   LOOK AT n > 12: 001 002 005 014 021 024 038 041 082 160 163 177 180 187 196 199 200
```

The fit: 8609's was even S=568 B=6892, odd S=4416 B=6900; 8610's odd S is
8609's to the pixel, even S 12 px (0.5 mm) smaller, B 12 / 4 px larger — the
same layout, as the anchor argument predicted. The unknown percentiles are
8609's (1.38 / 2.30, 1.92 / 2.99) within half a point; they rose from the
first pass's 1.58 / 1.57 because 25 pages now have their real fold and the
neighbour's strip inside the window is marked, not shown, and eased by 0.03
when the fill stopped taking crease specks (review round 2). Check 3's p200 is
the back cover, art to the trim: the projection measure has no type there;
its one line of type (the health warning) reads 0.18–0.20°, and the same
measure on the levelled sheet said −0.02°, so the cover is ~0.2° off, the
scan's own skew measured on art. Accepted; the one page in the issue whose
level is not proven by its type.

### What the first pass read, and what was changed on it

The first pass fitted even S=552 B=6904, odd S=4420 B=6904; anchor logo 145 /
edges 55; fold holes 195 / colour 1 / none 4; unknown > 4 % on 027 092 149
177. The NOTE classes: `LOGO not found` 55 pages (all looked at below: every
one an ad, a cover or a form page, none with the wordmark — no false
negative, and no false positive on the three pages with a large "64'er" in
their body, p154, p159 and p191, because the search band is the foot); `EDGES
fullbleed` 9 (001 003 004 151 163 187 194 198 200); `FOLD not found` 4 (083
111 117 137); `FOLD from the neighbour's colour boundary` 1 (064, at −0.1 mm
— the frame edge); `SKEW` none.

Two classes appeared, both fixed on measurement, both in *`measure`* above
(the prior came in a review round after them, on p084's evidence):

1. **The neighbour's column as the fold** (*Which line*): 25 pages, found by
   tabulating fold x over the 200 JSONs (now check 8). The template was
   measured on 75 pages and added; `FOLD_TOL_MM` went 0.5 → 0.8 on the four
   `none` pages' evidence; `FOLD_MIN_SPAN` went. 86 pages' fold entries
   changed; all 86 re-measured.
2. **The paper trace on ink to the trim** (*The three outer edges*): 027 092
   149 177 (the four > 4 % pages) and 057; the frame gates were measured
   and added; the five re-measured.

The 112 pages no change touched were not re-measured; their
`geometry/NNN.json` was given the two new keys (`fold.template`,
`fold.template_rms_mm` from `fit_fold` over the stored candidates, asserted
to return the stored line to 1e-9; `edges.replaced = []`, asserted against
the gates) so that the schema above holds on every file. Then `masters600/`
was wiped and `cut` run over all 200.

### The pages looked at (overlay and master, 12 %; the inner 40 mm at 1/5; strips at 600 dpi where it mattered)

Right / wrong is about the master. **Wrong at the end: p111** (placement;
p005's fill was fixed in review round 2). 62 pages:

| page | what it is, what happened | verdict |
|---|---|---|
| p001 | front cover, odd, full-bleed (body 0.03): frame + prop edges; the crease cracks through the art, 25 candidates on it, template 4 at 14.3 mm; edges anchor | right |
| p002 | Computerspiel-Riesen ad, even, no wordmark; first pass locked 18 crease specks at 10.5 mm, now the six holes (template 6) at 10.0 | right |
| p003 / p004 | the inside-cover sheet, a black card of order forms, full-bleed (0.00): frame + prop; 6 holes at 12.7 / 10.3 | right |
| p005 | ad, odd, **no wordmark**, a coarse-screened picture whose left edge **is** the crease: 643 dot candidates (all at 8–16 mm — the picture; the neighbour's side is blank), 205 inliers on the line; looked at in 600 dpi strips at the three pair rows, the six holes sit on the picture's edge at 10.0–10.6 mm and the line runs through them (template 6, and with the prior its shift is on them): the fold is a measurement, 10.3 mm. The window is placed on it: the master's left edge is the picture's edge, its right edge 2.67 mm white (the outer trim is off the 217.8 mm frame). **The fill was wrong**: with every candidate painted white, 518 dots of the picture on the page side went white — 1137 mm², the picture's first ~5 mm along the whole inner edge scalloped away (55 % of the master's inner 8 mm white; unknown 3.69 %). With every *inlier* filled, still its first dot column (on the crease: 205 inliers, 530 mm², the inner 2 mm 43 % white). With the punches only — 19 discs of 643 — the picture is intact to the crease: the inner 2 mm strip is 15 % white (the six punch clusters and the dots' own gaps), 2–4 mm 1.2 %, 4–8 mm 0.5 %; unknown 2.16 % | wrong, then right (review round 2) |
| p196 | its sheet-mate, even, logo 0.95; the same picture in its frame at 0–11 mm from the inner edge, 1156 candidates, 204 inliers, the six holes among them at 9.8–10.6; 20 discs filled | right |
| p009 | article, odd, logo 0.95; a satellite speck had joined the six (n=7, x 9.1); now the six, 10.5 | right |
| p010, p093, p110, p150 | controls, ordinary logo pages: 6 / 5 / 6 / 6 holes at 8.1 / 9.8 / 8.8 / 13.0 | right |
| p013 | maxell ad, odd, no wordmark; edges anchor, 6 holes at 10.2; the ad's address line sits on its trim | right |
| p014 | article, even; 22 crease specks at 7.1 → the six at 7.7 | right |
| p020 | article, even; the pair-1 holes torn in two (four specks at y 57.7–76.7) had made the six; now the five that fit the template, 6.4 mm | right |
| p021 | article, odd; 19 fragments of a picture edge at 7.1 → 4 holes at 12.2 (the other two are under the neighbour's picture) | right |
| p023 | "Profis helfen Einsteigern", an advertorial with an address foot, no wordmark; edges anchor, 6 holes at 9.7 | right |
| p024 | article, even; 34 → 37 crease specks with the holes among them, 9.0 | right |
| p027 | Murder on the Mississippi ad, purple ground to the trim, no wordmark: **top traced 27.2 mm down, bottom 15.7 mm up at −4.05°** — the window sat 8.7 mm high and the top 27 mm went white; also the fold on 22 screen specks at 9.5 instead of the holes at 7.1. Now: top from the frame, bottom from the prop, the six holes (template 6), unknown 3.18 % — the outer trim off the frame | wrong, then right |
| p041 | article, odd; the neighbour's column (27 fragments at 4.0) → 21 crease specks + the six holes at 7.8, template 6 rms 0.03 | right |
| p042 | article, even; 12 at 8.3 → 6 at 9.6 | right |
| p057 | Atari ST ad (Kasparow), no wordmark; the outer trace ran into the photo at −1.49° and the bottom at +1.15° → both from the frame / prop; 6 holes at 9.6 | right |
| p061 | listing page, odd, logo 0.97; **22 line-end fragments of the neighbour's column at 0.6 mm** (σ 0.08) beat the five visible holes at 8.5–10.4; now 5 at 9.8, template 5 | right (report was wrong) |
| p064 | Listing des Monats, even, logo 0.92; first `colour` at −0.1 mm (the frame edge, a false boundary); four holes 0.9 mm apart across the crease → at 0.8: holes n=4 template 4 at 8.2 | right |
| p067 | C64-Bibel ad, odd, no wordmark, **edges-anchored on a fold at 1.5 mm** (43 fragments) — the master was shifted 9 mm; now the six holes at 10.8 | wrong, then right |
| p082 | article, even, logo 0.89; the column (5 fragments at 0.6) beat three scattered true holes; now no hole line and the colour fallback at 0.9 mm — the neighbour's column edge again, not the fold; the master is placed by the wordmark and the window takes the strip out | right (fold x wrong, harmless) |
| p083 / p117 | article / classifieds, odd, logo 0.96 / 0.97; `fold none` at 0.5 (four holes, 0.8–0.9 across) → holes n=4 template 4 at 8.8 / 10.1 | right |
| p084 | article, even, logo 0.93; the neighbour's column, 58 inliers at 1.5 mm, template 5 rms 0.36 with its shift at 65.9 mm — the one fake the template let stand; the absolute prior (review round) refused that shift and the four true holes, collinear at 0.8 mm, are the fold at 12.9 mm, template 4 | right |
| p086 | article, even, logo 0.93; 152 fragments, the column at 1.9 → the six at 13.5 | right |
| p091 | article, odd; 36 at 0.7 → the six at 9.5 | right |
| p092 | Interface-Inclusive ad, even, no wordmark: **a red band across the top, the top traced 15.2 mm down** and the band went white; the four true holes (pairs 1+2, span 103 mm) had been refused by the span rule. Now top from the frame, holes n=4 template 4 at 7.8 | wrong, then right |
| p104, p121, p147, p175 | Data Becker / Printfor / Sybex / Epson ads, no wordmark, edges anchor; 5 / 5 / 9 / 5 holes at 8.6 / 9.9 / 11.7 / 11.6 | right |
| p109 | Bücher zu Amiga/C128 ad, odd, no wordmark, **edges-anchored on 14 fragments at 1.0 mm**; now the four holes at 10.4 | wrong, then right |
| p111 | ALI ad, odd, no wordmark, **`fold none`**: three true holes at 10.2–10.8 (the fourth is 5 mm off), six fragments at 0.7–0.9, the neighbour blank so no colour boundary; the window sits on the inner frame edge, 10.5 mm short — 10 mm of the neighbour's blank margin on the left, the ad's outer margin cut on the right | **wrong** — the known consequence of no fold and no wordmark; nothing measured it |
| p116, p118, p120, p124, p152, p154, p158 | even pages, the column at 1.4–3.1 → the holes at 14.5 / 14.3 / 14.1 / 13.9 / 12.8 / 12.9 / 11.6 (p154 edges-anchored: was 11 mm off) | right |
| p119 | classifieds, odd, logo 0.95; 33 fragments at 1.4 → no hole line, colour fallback at 1.7 mm (the column edge; harmless) | right (fold x wrong, harmless) |
| p129 | Final Cartridge ad, odd, no wordmark, edges on 12 fragments at 2.4 → the six at 11.1 | wrong, then right |
| p137 | Bildschirmtext ad, odd, no wordmark, `fold none` → the window on the frame edge, 11 mm short; at 0.8: holes n=4 template 4 at 11.2 | wrong, then right |
| p149 | printer ad, odd, no wordmark: **a black column on the outer side, the outer edge traced 13.5 mm in** and 13 mm of the ad went white (unknown 8.0 %); now the frame, unknown 0.8 % | wrong, then right |
| p159, p181, p187 | Sammelboxen ad / PLAN ad / Bard's Tale ad, odd, no wordmark, edges on the column at 0.6 / 3.2 / 2.2 → the holes at 10.2 / 13.5 / 12.8 (p187 full-bleed, 14 inliers with the holes among the art's cracks) | wrong, then right |
| p160 | Sonderhefte ad, even, no wordmark; 22 crease cracks through the blue ground, the holes among them, 12.0 | right |
| p163, p194, p198, p200 | full-bleed (0.04 / 0.08 / 0.01 / 0.005): a star-field ad, Thai Boxing, order cards on a tinted ground, the back cover; frame + prop; 69 / 6 / 6 / 35 on the crease at 10.0 / 10.2 / 12.4 / 11.0 | right |
| p174 | article, even; 18 at 6.4 → the six at 8.8 | right |
| p177 | PC-Magazin ad, odd, no wordmark: **bottom traced 16.4 mm up at −5.97°**, a wedge of the foot went white and the window sat high; top 4.9 mm at +2.93° too. Now both from the frame / prop; 31 crease specks with 4 holes, 11.5 | wrong, then right |
| p183, p185, p189, p193, p195 | odd article pages, logo; the column at 3.0 / 3.8 / 2.3 / 2.2 / 2.4 → the six at 13.2 / 13.4 / 12.4 / 12.5 / 12.5 | right |
| p191 | Programm-Service page with a 30 mm "64'er" in its body; the finder searches the foot only, edges anchor, 6 holes at 12.7 | right |
| p197 | order-form page, odd, no wordmark, 5 holes at 14.7 | right |
| p199 | S+S Soft ad, odd, no wordmark; 15 screen specks at 14.7 → no hole line (the holes are at 15.4, at the band's limit, three of them inside); colour fallback at 15.0, on the boundary of p002's art, which runs to its trim | right |

**The colour fallback, measured on this sweep:** it finds the *page-facing
edge of the neighbour's content*, which is the fold only when the neighbour
is printed to its trim (p199, its neighbour p002). With a neighbour that has
a margin it reports the neighbour's column edge, ~10 mm from the fold (p082
0.9, p119 1.7, and p064's −0.1 on the first pass). The spec's ±5 mm prior on
the issue's median fold would reject those, and `measure` has no median; the
hole fold's p5–p95 on this issue is 7.4–13.4 mm. Not changed: both pages
have the wordmark and the fallback never decided a master here.

**The 8609 reference** for the unknown percentiles stands. One master is
wrong at the end and the report names it: p111, the one page this variant
cannot place (no fold, no wordmark, a blank neighbour). p005 — placed right,
bitten by the first fill along its inner 5 mm — is whole since the fill
takes the punches only (review round 2): the fit did not move (even
556/6904, odd 4416/6904 before and after), 1871 of 4920 candidate discs
were filled under the inlier rule and 1173 under the punch rule.

## Notes

- Constants live at the top of each section of `r005_masters_spread.py`,
  heavily commented, and everything describing paper is in **millimetres**.
  No CLI knobs, no env knobs. The shared constants and functions are in
  `r005_masters.py`; a change there is a change to both variants, and the
  sheet variant's byte-identity gate (`r005_masters_sheet.md`) is what proves
  it did not move.
- **Read `FINDINGS.md` before changing anything here.**
- The six pages the constants were measured on: 010 and 011 (an ordinary
  spread, both wordmarks, the logo scores and the fit), 100 and 101 (the
  centre spread, an ad without a wordmark, the holes and their band), 001 and
  200 (the covers, full bleed, the frame + prop edges and the edges anchor).
  Any change to a hole, fold or logo constant is re-measured on all six before
  a sweep. The template, `FOLD_TOL_MM` and the edge gates were measured on
  the full sweep's 200 geometry files (*What it read*), and a change to any
  of them is first replayed over those — `fit_fold` is a pure function of the
  stored candidates, and the gates of the stored lines — before a page is
  re-measured.
- A change to `MASTER_W_PX`/`MASTER_H_PX` changes every master's pixel size and
  every page-fraction downstream of it. Wipe `masters600/` and `cut` again —
  this is not a change that can be made for one page.

## THE FOOT UNDER THE SHEET IS BACKING, NOT NECESSARILY THE YELLOW PROP

A full-bleed page has no paper for the mask to trace, so its bottom comes from
the top of whatever lies under the sheet. That was read with a **yellow** test
(`prop_mask`: G−B > 50 and mean > 120), and 8701 is scanned on a **near-black
bed with no prop at all** — foot median RGB `34 34 36`, G−B −1, against
8610–8612's `248 215 112`, G−B 103.

The yellow test sees nothing there, so every full-bleed page silently took the
frame's last row: **the window ~7 mm low with the bed left inside the master**,
on the covers, on ads with ink to the trim, and on every edge-anchored page
without a wordmark.

**Test for BACKING — `(lum < BED_LUM) | prop_mask(rgb)`.** The sheet variant
has always done this, and r005_a4_window.py says why: *"a saturated prop
(yellow on one side of the bed, red on the other — BOTH, which is why
saturation and not a yellow test)"*. This variant had simply never met a bed
the prop did not cover.

MEASURED on the 150 dpi thumbs, columns found / depth of the run touching the
foot:

| | `prop_mask` | `backing_mask` |
|---|---|---|
| 8612 p050 (yellow prop) | 182 cols, 6.94 mm | 184 cols, 7.11 mm |
| 8701 p050 (black bed) | **0 cols** | 186 cols, 7.45 mm |
| 8701 p010 | **0 cols** | 187 cols, 6.10 mm |
| 8701 p001 (cover) | **0 cols** | 184 cols, 6.77 mm |

No change where the prop exists; the black bed goes from invisible to read.

**AND BLACK INK TO THE BOTTOM TRIM LOOKS EXACTLY LIKE A BLACK BED.** That is
the new risk the yellow test did not have, so the fitted line is gated: the
bottom trim sits 6.4–9.4 mm above the frame's foot on 8610's 195 sound pages
and 6.1–7.8 mm on 8701, and a line further up than `BACKING_BOT_MAX_MM` (12 mm)
is read as ink, reported, and dropped in favour of the frame row.

## A HAND CHANGE IN A MASTER IS THE ONE THING `cut` CANNOT DERIVE

8703's 095 and 099 carry two small hairs the owner erased himself, by eye, in
Affinity Photo 2 (`issues/8703/reviewed/r005-owner-erase.txt`, his ruling of
2026-12-09). No predicate we have separates a hair from a thin printed rule
without eating ink — that wall is what withdrew `punch_remnants` — so his eye
was the right instrument, and it is also the only thing in that build no check
of ours chose.

**Take the pixels, not the file.** His saved PNG is a source of pixels and
nothing else; the master that ships is the pre-edit file as the container with
only the declared rectangle replaced. Four reasons, in the order they would have
bitten:

- the stamp lives in a PNG text chunk, and Affinity's PNG export drops it. A
  master with no stamp has no provenance, and `r005b`'s guard reads a page that
  has none as a page with nothing to protect.
- a stamp copied back **unchanged** would then claim `cut` made pixels a hand has
  been through. A wrong stamp is worse than a missing one.
- PIL loads a 16-bit PNG as 8-bit, so "same mode" is not proof of "no
  conversion": read depth and colour type from the IHDR bytes, and if they moved,
  NOT COMPARED is the result — never convert in order to compare, or the
  comparison measures the conversion.
- and "nothing changed outside the box" becomes true by construction, while the
  comparison against his file — the check that still has teeth — is run and
  recorded *before* anything is written.

**The stamp gains a field, not a line at the end.** The stamp is header, `key
value` fields, a blank line, then the grade block; appended it would land inside
the grade. It goes after `notes`, keyed `owner-erase`, and it must contain no
`;` and none of `sheet-box`, `page-class`, `master-px`, `OVERRIDE`, `ink/bed` —
the tokens the readers parse by, one of them by `split()[1]`. Write it into the
chunk **and** the sidecar, which most readers actually use, and assert the two
equal before and after. Older copies upstream (`sheets600`, the cmyk2400
profile) do not get it and must not: they still contain the hair, so their
stamps are still true of their own pixels.

**Then give the prose a mechanism.** `r006_issue_pdf.md` prescribed repairing a
master by re-running `cut`, "which is deterministic" — true of every other page,
false of these two, and the `master-px` check passes on them because the size
never moved. `cut` therefore refuses a page whose live stamp carries
`owner-erase`, with `RECUT_ERASED=1` to proceed: the shape of `r005b`'s
`OVERRIDE` guard, *the stamp is the record, so the stamp is the guard*, and a
variable of its own, because one switch that waves both through is a gate
disarming another gate.

**And the class the census gave it was wrong.** Both rows were `HAND`, and both
readers wrote "pen or pencil stroke" — a guess made on a tile at 0.13 mm/px. The
owner looked at the page and said *hair*, which is dirt. His ruling covered the
other four `HAND` rows too, so that class was confirmed on **zero of its six
rows**. Nothing about what was done changed; the record did. A class named after
a cause is a claim about the cause, and a reader naming a cause from a tile is
guessing at one.
