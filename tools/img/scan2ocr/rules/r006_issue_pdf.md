# 006 — The issue PDF

**Applies to:** all — every issue gets a PDF, whatever its kind or binding.

**Goal:** one searchable, archive-grade PDF of the whole issue, page N of the
PDF being printed page N, sitting in `issues/<ID>/` under the name the
descriptor's `pdf` key gives it.

**This rule does not carry the recipe.** It lives, measured and reasoned, in
[`tools/img/issue_pdf/README.md`](../../issue_pdf/README.md), beside the
scripts that implement it. Read that; this file says only *when* the step runs
in this chain, *what* it is handed, and *what* is checked afterwards.

---

## Why here — after 005, before the HTML

Its only input is the 600 dpi masters: deskewed, cut to the traced page,
filled and graded. That is step 005's output and nothing later touches it, so
the PDF can be built the moment 005 is done.

It must be built **before** the editorial chain, because several later rules
already treat the PDF's **text layer as a source to consult** — and that layer
is worth having: it is an *independent* OCR of the same pages, run by
`issue_pdf` at **402 dpi**, where this chain's step 010 reads **300 dpi**. The
`issue_pdf` README records the measurement behind that number: at 300 or 150
dpi **tesseract truncates words at the image edges**. Where the corpus shows a
column-edge truncation, the PDF's text layer very often has the word.

**It must be rebuilt whenever the grading changes.** The PDF is pixels, and
re-grading a page — a corrected profile, a second paper class, a re-cut edge —
makes every PDF page built from it stale. That is why this step sits after
005 rather than at the very start of the chain.

## The title page is made BY HAND, always

**Its source is handed over at 005, not here.** `<tmp>/title_source_150.png`
is written and `open`ed at the end of step 005, because the owner retouches it
by hand and every hour it sits unmentioned is an hour of theirs the build is
holding. 006 runs late (see r000) and by then the file should be done. If you
reach 006 and `issues/<ID>/title.png` does not exist, the question is not
"make the crop now" but "was the crop ever handed over" — see r000, *An OWNER
DELIVERABLE is handed over the MOMENT it exists*.

**Step 005 does not produce the published cover.** After the cover page has
been cut and graded like any other page, the issue owner takes it and makes a
cleaned-up `title.png` **at 150 dpi** — retouching whatever the scan of a
glossy cover leaves behind. That file:

- goes into `issues/<ID>/title.png`, where the site generator reads it, **and**
- **is page 1's image in the PDF.** It is not re-derived from the master; the
  cleaned file IS the 150 dpi master for that page.

Every other page of the PDF is exactly what step 005 produced, reduced by the
`issue_pdf` recipe. The cover is the one page a human touches.

### A RETOUCHED `title.png` WITH ALPHA: REMOVE THE ALPHA CHANNEL

**Owner, 2026-11-06:** *"if i give you a retouched title with alpha, remove the
alpha channel"*. The published `issues/<ID>/title.png` is **RGB, with no alpha
channel**. This reverses a ruling made the same day to place such a file
byte-unchanged; the owner's rule governs.

**Remove the channel; do not composite onto a background.**

```bash
magick "<the owner's file>" -alpha off issues/<ID>/title.png
```

`-alpha off` drops the channel and **keeps every RGB value as the retoucher
left it**. `-alpha remove` is the other thing and is wrong here: it composites
onto `-background` first, which lightens the soft edge into a halo the owner
did not paint. On SH09's edge pixels the two differ by the whole of the
difference between the cover's teal (43/153/188) and a white composite
(123/191/213). **Changing no pixel's colour is the point.**

**WHY, AND IT IS NOT ONLY TIDINESS.** An alpha channel left in place is
flattened independently by each consumer, onto a different background:

| artefact | code | background |
|---|---|---|
| the PDF | `make_issue_pdf_mixed.sh` | **white** |
| the site's `title.jpg` | `generate.py:1712 convert_and_copy_image` | **`wheat`**, via `-alpha remove -alpha off` |

So one cover rendered two ways. Removing the channel at placement makes both
consumers read identical pixels, and the flatten in each is then a no-op.

**CHECK WHAT IS UNDER THE ALPHA BEFORE DROPPING IT.** Dropping the channel
reveals whatever RGB the retouch left beneath the non-opaque pixels. Soft edges
over the cover's own colour are the normal case and drop cleanly — measure the
RGB mean under the non-opaque pixels and expect cover content (SH09: 43/153/188,
its own teal). **A genuine hole is different**: alpha at or near 0 over an
*area* may have no meaningful colour under it, and dropping it would publish
whatever was there. Stop and ask on a hole; soft edges are not one.

Record in `LOG.md` how many pixels were non-opaque, the minimum alpha, and the
RGB mean beneath them. **The owner's own file is never modified** — the removal
produces the repo copy.

**NOT RETROACTIVE.** 10 of the 50 covers published before this rule are RGBA
(8701: 23,083 px non-opaque, min alpha 151; SH8601: 11,741, min 170; SH8504:
32,587, min 34; SH8508: 47,809, min 5). They stay as they are. `title.jpg` is
regenerated from `title.png`, so re-making one would change a published page to
no purpose.

The cover gate is unaffected: `make_issue_pdf_mixed.sh` refuses at **2 grey
levels** of MAE, a flatten-plus-quantisation costs ~0.01, and a machine-derived
cover differs by ~24. With no alpha to flatten the comparison is exact.

So this step BLOCKS on that hand-off: if `issues/<ID>/title.png` is missing,
or older than the cover master it should have been made from, the PDF is not
ready to build. Ask for it; do not substitute the raw master, because then the
published PDF and the published cover image disagree about what the cover
looks like.

**AND THE COVER MUST BE HANDED TO THE BUILD EXPLICITLY.** `make_issue_pdf.sh`
defaults `TITLE_PNG` to `$IN/title.png` — the **scans** directory — and the
cover lives in the **repo**, `issues/<ID>/title.png`. Those are never the same
place. Always pass it:

```sh
TITLE_PNG=<repo>/issues/<ID>/title.png tools/img/issue_pdf/make_issue_pdf.sh ...
```

MEASURED on SH8601, and this is why both scripts now refuse to build without
one: the default pointed at a file that does not exist, so `[[ -f "$TITLE_PNG" ]]`
was simply false and page 1 fell through to the machine reduction of the cover
master. **A 152-page PDF shipped with the wrong cover and every check passed.**
The loud guard beside that branch (`EXACT SIZE OR STOP`) only fires when the
file IS found, so a missing cover was the one case that said nothing.

Two further traps found with it, both now closed in the scripts:

- the 150 dpi cache is keyed on **existence** (`[[ -s "$CACHE/NNN_150.png" ]] &&
  continue`), so a cover retouched after the last build never reached the PDF.
  Page 1's cache entry is now invalidated by a newer `title.png`.
- **the mixed build does not make the 150 dpi pages at all** — it consumes the
  plain script's cache. It now compares page 1's cached pixels against
  `title.png` (MAE ≤ 1) and refuses to assemble otherwise.

  **AND THAT COMPARISON CANNOT SEE A FLATTEN.** MEASURED on SH09: the difference
  between a page 1 rastered from an RGBA cover (flattened onto white) and the
  same cover with `-alpha off` is **0.064 grey levels** — against a gate of 1,
  and against ~24 for a machine-derived cover. The gate was sized to catch the
  wrong *image*, not two treatments of the right one. **A cover replaced after
  the raster was made is invisible to every cover check**, so verify page 1 by
  PROVENANCE — which file the raster was made from and when — never by MAE.

  **THE MIXED BUILD NEVER REFRESHES `001_150.png`.** Invalidation on a newer
  `title.png` lives in the *plain* script, which owns that cache; the mixed
  build only consumes it. So replacing the cover and re-running the mixed build
  alone leaves the stale raster in place **silently**, and this file said it
  "should self-correct" until 2026-11-06, which is wrong. Re-make the 150 dpi
  page 1 explicitly whenever `title.png` changes, before the mixed build runs,
  and check `001_150.png` is newer than `title.png`.

- the **per-quality guetzli cache is also keyed on existence**
  (`[[ -s "$qd/$n.jpg" ]] || guetzli …`), so a cover change reached the 150 dpi
  raster and stopped there. On 8612's cover rebuild the "new" PDF had page 1
  **byte-identical** to the old one and the same total size to the byte
  (96,313,586), and every metadata and page check passed. Invalidate
  `guetzli-q*/$n.jpg` whenever `${n}_150.png` is newer, as the plain script
  already does for its own cache. Verification: after a cover change, page 1's
  embedded image must DIFFER from the previous build's and match `title.png`.

- **AND THE CACHE LIST IN STEP 3 OMITS `out-allbw.pdf`.** MEASURED on SH10,
  2026-11-15: after p023's a4600 repair, `out-allbw.pdf` was stale for that
  page at q90, q94, q96 AND q97 while every cache the list names had been
  refreshed. A per-page repair invalidates **every** artefact derived from that
  page, and the list is the only place a reader learns which those are — so an
  artefact missing from it is an artefact nobody refreshes. Add it, and when a
  new output appears, add it the same day.

## A MASTER'S BYTES CHANGE WITHOUT ITS PIXELS — STALENESS IS AN `AE` TEST

Every master carries an embedded **stamp** recording how it was made. Re-run
005 for any reason and that text changes on pages the run did not otherwise
touch, so the file's **bytes and its sha differ while its picture is identical**.
MEASURED on 8702's gutter re-run: of 184 masters, 173 were byte-identical and
**9 differed only in stamp text, at `AE 0`** — no pixel moved.

So a staleness or regression check keyed on bytes, size or sha **over-flags**,
and nine false positives are enough to make a reviewer wave the whole list
through — which is the real cost. Compare the pictures:

```sh
compare -metric AE a.png b.png null: 2>&1   # 0 = identical picture
```

**The direction of the error matters.** Bytes over-flag, which is noisy but
safe. The opposite shortcut — trusting a byte comparison to prove a page DID
change — is unsafe, because two runs with the same stamp produce identical bytes
from different inputs. `AE` answers the question actually being asked.

## PIXEL SIZE DOES NOT PROVE A COVER WAS RETOUCHED

`title.png` must be exactly **25 % of `<A4>/001.png`** — but a plain 150 dpi
reduction of that page is exactly that size too, so the size check cannot tell
a retouched cover from an untouched one.

**`<A4>` is the PDF's input directory, and WHICH ONE depends on the binding**
— `a4600` for a `sheet` issue, `masters600` for a `spread` one; see the table
under *the pages must be the ones the owner reviewed*. Both are 4961×7016,
exact A4 at 600 dpi, so **1240×1754 does hold for every issue so far** — but
it holds as a *consequence*, not as a constant, and the gate in
`make_issue_pdf.sh` computes it rather than quoting it:
`round(w×25/100) × round(h×25/100)` of `src_of(first)`, **exit 1** on any
mismatch (*"title.png is WxH, page NNN at 25% is W1xH1 — refusing to rescale
it"*).

**Compute it, and feed the owner the same file the PDF will use:**

```bash
# <A4> is a4600 for binding=sheet, masters600 for binding=spread
A4="$TMPDIR_ISSUE/a4600"            # or masters600, per the binding
magick "$A4/001.png" -format '%[fx:round(w*0.25)]x%[fx:round(h*0.25)]\n' info:
```

**Do NOT take the cover off `masters600` on a sheet issue.** On a sheet
binding `masters600` is the traced-trim canvas, not the A4 cut — SH8604's is
5457×7181 against `a4600`'s 4961×7016 — so a cover reduced from it is both
the wrong size (1364×1795) and framed differently from the other 167 pages,
which the PDF takes from `a4600`. I made exactly that mistake on SH8604 and
had the builder regenerate a correct crop into a wrong one before catching it.
The rule is: **whatever directory the PDF reads, the cover comes from the same
one.** On 8612 the file handed to the build was
pixel-identical to an early export; the retouching had never reached a file,
and the PDF was built and then rebuilt.

MAE does not discriminate either: the unretouched export read **2.93** and the
owner's retouched cover **5.54** — a coin toss for any threshold. What does
discriminate is **counting pixels that moved**:

```python
ref = a4_001.resize((W1, H1), Image.LANCZOS)             # 25% Lanczos, computed
d   = np.abs(np.asarray(title, int) - np.asarray(ref, int)).max(2)
moved = int((d > 30).sum())
```

MEASURED on 8612: **27,049** for the unretouched export against **81,409** for
the owner's cover — 3×, because a real retouch is a page-wide tonal adjustment
plus localised work. A count near the unretouched level means **stop and ask**.

**A re-cropped cover scores enormously, and that is fine.** The owner may cut
the cover by hand to the printed trim rather than to the traced A4 window; every
edge then lands in a new place and the count runs into the millions (SH8603:
1,057,256 for a 22 px shift). That is not a problem to solve — a reframe IS the
owner's work, so the question this check asks is already answered yes. Only a
count near the UNRETOUCHED level means stop and ask.

## A MASTER CAN BE SILENTLY OVERWRITTEN BY THE COVER EXPORT

`masters600/001.png` was found on 8612 as a **1240×1754 Affinity Photo export**
(quarantine xattr "Affinity Photo 2") saved over the 4961×7016 master while
`title.png` was being made from it. The `.stamp.txt` still claimed 4961×7016,
and r006's freshness check ("title.png older than the cover master") **passes**
in exactly this case. Three masters carried the xattr — 001, 037, 073, the
pages the owner cut crops from — but only 001's content was lost.

**So before building: every `masters600/NNN.png` must match its stamp's
master-px.** Repair by re-running r005 `cut`, which is deterministic: 001 came
back 4961×7016 and the other 199 masters were byte-identical by shasum.

**Except where a master carries a hand change that `cut` cannot derive.** The
sentence above is true of every page `cut` made and FALSE of a page an owner has
edited: 8703's 095 and 099 carry two hairs the owner erased himself
(`issues/8703/reviewed/r005-owner-erase.txt`), the master-px check passes on
them because the size never moved, and the prescribed repair would have put the
hairs back with every check green. So r005 `cut` REFUSES a page whose live stamp
carries `owner-erase`, and says so, with `RECUT_ERASED=1` to proceed anyway --
the same shape as r005b's `OVERRIDE` guard (*the stamp is the record, so the
stamp is the guard*), and a variable of its own, because one switch that waves
both through is a gate disarming another gate. **The repair for such a page is
re-applying its declaration, not re-cutting it.**

**And tell the owner: export `title.png` to a NEW path, never over the master.**

## THE COLOUR TEST MISSES THIN COLOURED LINES ON A DARK GROUND

The classifier blurs and **erodes** before thresholding chroma. The erode is
what removes scanner fringing from the edge of black type, and it also removes
thin coloured lines. So a page whose only colour is a wireframe screenshot —
fine green lines on near-black — is classified colour-free and shipped as
JBIG2, where it becomes **a near-empty black box**.

MEASURED on 8611 p030: the build's own test scores it 0.00004, while an
UN-ERODED chroma fraction puts it at 0.0134, twenty-five times the next bilevel
page. Its three screenshots, which the caption exists to describe, survive the
bilevel conversion as frame borders and nothing else.

So before compiling, measure the bilevel pages. The statistic that works is
**chroma AREA after a gentle opening**, in mm² of the printed page:

```python
im = Image.open(master).convert('RGB')
w, h = im.size                                          # the master's own size
im = im.resize((w // 4, h // 4), Image.LANCZOS)         # 600 -> 150 dpi
a   = np.asarray(im).astype(np.int16)
m   = (a.max(2) - a.min(2) >= 18) & (a.mean(2) > 25)   # real chroma, not near-black
# EXCLUDE BROWNED PAPER, which is warm, light and weakly chromatic.  SH8603's
# interior is browned at the head and fore-edge (~221/211/204, R>G>B, against a
# neutral mid-page), and without this the measurement found one full-width blob
# over 50 mm2 on 183 of 184 PAGES -- literally applied it would have shipped
# the whole issue as JPEG and blown the 100 MB ceiling.
m  &= ~((a.mean(2) > 170) & (a[:,:,0] >= a[:,:,1]) & (a[:,:,1] >= a[:,:,2])
        & ((a.max(2) - a.min(2)) < 45))
m   = ndimage.binary_opening(m, np.ones((3, 3)))       # 3x3 ONLY
m  &= paper                                             # EXCLUDE the scanner bed
# ...and drop any blob touching a 4 mm edge band, which is where browning and
# bed bleed live.  Either guard alone was enough on SH8603; both were agreed.
edge = int(round(4 * 150 / 25.4))
lbl0, n0 = ndimage.label(m)
if n0:
    border = set(np.unique(np.concatenate([
        lbl0[:edge, :].ravel(), lbl0[-edge:, :].ravel(),
        lbl0[:, :edge].ravel(), lbl0[:, -edge:].ravel()]))) - {0}
    for i in border:
        m[lbl0 == i] = False
lbl, n = ndimage.label(m)
areas  = ndimage.sum(m, lbl, range(1, n + 1)) if n else []
largest_mm2 = (max(areas) if n else 0) / (150 / 25.4) ** 2
```

`paper` is the traced paper mask for the page. Without it a dark scanner bed
with a colour cast passes `mean > 25` and is measured as ink.

**This file used to say "(r005 already has one)". It does not, for `a4600`.**
The only paper mask in the chain is `page_mask()` in `r005_a4_window.py`, which
removes dark and saturated BED and is not stored per page. So either derive the
mask here from the same function, or rely on the 4 mm edge-band guard above,
which is what SH8603 did. Do not write a recipe around a file that does not
exist.

The opening is the whole measurement: scanner CCD fringing on the edge of black
type is one or two pixels wide and vanishes, while printed ink survives. **3×3
and no more** — a 5×5 destroys colour that is criss-crossed by line art, which
is the exact case the shipped classifier already gets wrong.

**Threshold the LARGEST CONNECTED COMPONENT, at exactly 50.0 mm². Not the
sum.** Summing every opened pixel measures the wrong thing twice over, and both
defects shipped on 8612 before the owner's review caught them:

- Fringing on BODY type vanishes under a 3×3 opening, but fringing on DISPLAY
  type is thicker than the kernel. p186's headline left **28 fragments**
  (greys with a blue cast, R≈G, B +15-18) summing to 68.5 mm² — over the
  threshold — while the largest was 27.9. The owner: *"186 clearly b/w. if you
  measure something different, you're not measuring right."*
- No area measure can tell printed ink from the scanner bed. p004's chroma is
  the navy backdrop beside the narrower reply card, 1504 mm² in one blob. Only
  the paper mask removes it.
- **A THIRD cause, and the one that nearly shipped an issue as JPEG: BROWNED
  PAPER.** SH8603's interior browning measured as one full-width blob over the
  threshold on **183 of 184 pages**. It is not fringing and not bed, so neither
  of the two guards above touches it; the warm-light-weak-chroma exclusion and
  the 4 mm edge band are both in the recipe now. The classifier's own false
  promotion of p178 has the same cause, which makes it a second cause besides
  SH8602's K anchor — see r005, *EXCEPT K*.

**BUT THE LARGEST BLOB ALONE MISSES LINE-ART COLOUR, which its own outlines cut
into crumbs.** A small coloured cartoon drawn in black outline — a running-head
mascot, a row of little computers — is colour the reader sees and a dozen blobs
none of which reaches 50 mm². MEASURED on SH8605: the blob measure gave 31
colour pages and missed **p007 (8.5 mm²)** and **p031 (38.3 mm²)**, both of
which would have shipped as JBIG2 without their colour. So:

> **Colour = largest blob ≥ 50 mm² OR strong-chroma AREA ≥ ~10 mm²**, the area
> being chroma ≥ 60 after the same 3×3 opening with the same edge band excluded.

The second test is deliberately a different shape from the first: a HIGH chroma
bar over a SUMMED area, where the first is a low bar over one connected
component. Strong chroma is what fringing and browning do not have, so summing
is safe there, and summing is what finds colour that is cut up. MEASURED on
SH8605: it read **12.3** and **88 mm²** on p007 and p031, and **0 on every
other interior page** except p194's browned fore-edge (34.8 mm²) — so it is
not a second set of false promotions. **Look by eye at every page the two tests
disagree on, before forcing it bilevel.** The contact sheet is how SH8605's two
were found.

**AND THE TWO BED GUARDS ARE NOT INTERCHANGEABLE, which this rule says they
are** (*"Either guard alone was enough on SH8603; both were agreed"*). The
figures above were measured WITH the paper mask. Re-measured here on the same
masters with the **4 mm edge band alone**:

| page | largest blob, paper mask | largest blob, edge band only | strong chroma, edge band only |
|---|---|---|---|
| 007 | 8.5 mm² (missed) | **56.0 mm² (caught)** | 12.6 mm² |
| 031 | 38.3 mm² (missed) | 33.0 mm² (missed) | 90.7 mm² |
| 194 | — | 235.6 mm² | 8.0 mm² |
| 040, 060, 100, 150 | — | 0.9–1.6 mm² | **0.0 mm²** |

So p007 is missed by one guard and caught by the other, and p194's browning
reads 235.6 mm² under the edge band where the paper mask removes it. **Say
which guard a figure came from, every time**, and **calibrate the ~10 mm² bar
against the issue's own most-browned page rather than carrying it as a
constant** — p194 reads 34.8 mm² with the mask and 8.0 without, which straddles
it. The strong-chroma test's zeros on the mono controls hold either way, which
is why it is the robust half of the OR.

MEASURED on 8612 — total / largest / blob count:

| page | total | largest | blobs | |
|---|---|---|---|---|
| 180 | 2174.0 | 2153.6 | 7 | ink |
| 152 | 2869.2 | 248.0 | 1788 | ink |
| 022 | 136.2 | 136.2 | 1 | ink |
| 024 | 127.7 | 124.1 | 13 | ink |
| 125 | 94.8 | 89.6 | 13 | ink |
| 172 | 78.2 | 78.2 | 1 | ink |
| 114 | 75.8 | 58.7 | 5 | ink |
| 004 | 3853.9 | 1504.5 | 1472 | **scanner bed** |
| 186 | 68.5 | **27.9** | 28 | **fringe** |
| 042 | 56.6 | **15.4** | 39 | **fringe** |

Largest-blob separates the two classes with room to spare: real ink ≥ 58.7,
fringe ≤ 27.9. On the sum, 186 and 042 both pass.

MEASURED on 8611's 107 bilevel pages: 024 **2600 mm²** (a pale blue tint panel),
030 **164 mm²** (green wireframes on a dark ground), and then 161, 098, 004, 053
at **0.0–2.9 mm²**, which is fringing. 161 looks tinted on screen and measures
zero, because a grey panel has no chroma.

**`FORCE_CONTONE` is the output of this measurement, not a choice.** Report the
table; do not argue pages out of it one at a time. "There is no judgement here"
is true only once the measure is right — and an exact 50.0 is part of that: a
tilde gives no answer at 48 or 52 while claiming there is nothing to decide.

## CROSS-CHECK THE COLOUR SET AGAINST THE SCAN RESOLUTION

**Owner, 2026-10-08: "2400/600 is an indicator, but it may be wrong. rule:
double check the ones where it disagrees."**

The owner scans COLOUR pages at 2400 dpi and everything else at 600. That is a
human judgement made at the glass, recorded in the file size, and completely
independent of anything this step measures — so it is the cheapest second
opinion available, and it costs one `ls`.

```bash
$PY - <<'PY'
from PIL import Image; from pathlib import Path
Image.MAX_IMAGE_PIXELS = None
hi = {int(p.stem) for p in Path("<SRC_DIR>").glob("*.png")
      if Image.open(p).size[0] > 6000}          # 2400 dpi scans
colour = { … the approved contone list … }
print("2400 dpi but NOT colour:", sorted(hi - colour), " <- LOOK AT THESE")
print("colour but 600 dpi     :", sorted(colour - hi))
PY
```

**The two directions are not equally informative, and the measurement says so.**
A 2400 dpi scan means the owner decided that page was colour, so a 2400 dpi
page missing from the set is a classifier MISS and must be looked at. The
converse is weak — plenty of colour pages are scanned at 600. MEASURED on
SH8605: **1** page in the first direction and **10** in the second, and the one
was real while all ten were fine.

**AND THE 2400 DPI WITNESS CAN BE A HAND, NOT THE PRESS.** The owner scans what
looks colour to the eye, and a page carrying a felt-tip or highlighter MARKING
looks colour to the eye. Owner, priming SH8608: *"careful, some pages have
manual color markings, these pages dont count as color!"* So the first
direction's question is not "is there colour on this page" but **"is the colour
on this page the PLATE's"** — see r000, *WHAT WE PUBLISH IS THE ORIGINAL
PRINTING PLATE, NOT THIS COPY*. The two are easy to tell apart at 3x:

| | the plate | a hand |
|---|---|---|
| structure | a halftone SCREEN — regular dots at a fixed pitch and angle | a continuous stroke, no screen |
| registration | sits inside the type's own boundaries | runs across type, into the gutter, past a rule |
| edges | sharp, repeating | soft, uneven, with a start and an end |
| where | where a figure or a tint belongs | wherever a reader wanted to point |

**A page whose only colour is a marking is BILEVEL**: `FORCE_BILEVEL` it, and
record in the log that the dpi was a marking, so the next reader of the
cross-check does not re-promote it.

**AND DO NOT LOOK FOR MARKINGS VIA THE DPI — THEY ARE NOT A 2400 DPI
PHENOMENON.** MEASURED on SH8608, by a saturated-pixel census over all 166
pages: its one hand marking (green highlighter over three lines of p003) is on a
**600 dpi** page, and every one of its six 2400 dpi interior pages is real plate
colour. The same census found plate colour on five more **600 dpi** pages (009,
020, 026, 031, 162). The cross-check's first direction is still worth running —
a 2400 dpi page the classifier calls colour-free is still a page to look at —
but **the sweep for colour, and the sweep for a previous hand, both go over
EVERY page regardless of dpi.**

### AND A COLOUR CENSUS CANNOT FIND A DARK MARKING AT ALL

**Chroma collapses as a colour darkens.** A green highlighter on light paper is
a huge chroma signal; the same pen in dark brown, or a ballpoint in black ink,
keeps almost none — it lands on top of print ink, which is where every chroma
gate has to put its threshold. MEASURED on SH8608's three marks, at 600 dpi
against the print ink on their own pages:

| page | mark | grey median | chroma median |
|---|---|---|---|
| p037 | brown pen tick, left margin | 67 | 35 |
| p121 | brown blot, beside a listing line | 53 | 32 |
| p104 | round black ink dot, left margin | **6** | **9** |
| — | *print ink on those pages* | *36-41* | *9-10* |

p037 and p121 are chromatic enough to separate. **p104 is not: chroma 9 is
exactly print ink's.** What distinguishes it is that it is far DENSER than the
type (grey 6 against 36) — a liquid deposit that pooled — and that it is a
clean isolated ellipse of about 1.8 x 2.3 mm sitting in an otherwise blank
margin, serving no printing purpose. Colour says nothing about it either way.

**So the hand-mark sweep is a LOOK at every page, not a threshold.** The
working discriminator is **shape and position**:

- an isolated blob or stroke, **outside the text block** or clear of any
  printed element;
- denser or lighter than the type around it;
- serving no purpose the page's layout would explain.

Colour is a CONFIRMATION where it is present, never the test. All three of
SH8608's marks were found by eye during the 320 crop survey — which looks at
every editorial page anyway — after the chroma census had been run and had
found only p003's green highlighter. All three then survived into the shipped
PDF as solid black, indistinguishable from print.

**This was the over-generalised claim, in the instrument itself.** The census
was built against SH8606 p003: a GREEN mark on a LIGHT ground, where chroma is
enormous. It worked, so it shipped, and nobody asked which members of the set
it had counted — r000, *A CLAIM ABOUT A SET MUST STATE WHICH MEMBERS IT
COUNTED*. The same error appeared twice more in measuring these very pages: a
`chroma > 40` probe of p003 was catching halftone colour fringing rather than
pen, and a `chroma > 80` census read p162's bed as plate colour while missing
p019's pale blue printed tint at chroma 40 entirely. Use `chroma > 80` to find
SATURATED marks and nothing else; use this step's classifier, on the A4 page
with the edge band guarded, to decide COLOUR; and use your eyes for a hand.

**And then flag the mark itself to the owner — it must not reach the PDF.** Owner,
2026-10-08: *"if you encounter notes or markings that survive into the PDF, flag
this for me — i need to patch the input master file."* `FORCE_BILEVEL` only
stops the page being rastered as colour; the stroke is still there, in grey. Do
NOT retouch it here, and leave the pixels alone whatever the answer turns out
to be.

**Flagging is not the same as removing: see r000, the three outcomes.** The
owner may rule the mark **dirt**, **a previous hand** — both of which they
repaint in the master — or **the plate**, in which case it STAYS, because a
printing fault is what the magazine printed. On SH8608, p37 and p121 were dirt
and p104 was ruled a plate problem and kept.

**AND A FOURTH OUTCOME IS THE COMMON ONE: NOT A MARK AT ALL.** Owner,
2026-12-01, on SH11's four best candidates — *"none are user marks. leave."*
The census had looked at every one of 184 pages and triaged 929 tiles, and
the four it most wanted his eye on were a pencil-grey tick, a stroke through a
caption's P, a ragged band that turned out to sit on the sheet's torn edge,
and two lines on the order card that the log had called handwritten and are
printed in the form's own cyan. **Nothing was retouched, and that is the
census passing, not failing.**

So say it in the report: *N pages looked at, M candidates, 0 user marks*.
**A census's product is the guarantee, not the findings** — "no hand reached
the PDF" is only worth something if somebody actually looked, and the one
thing the report must never do is go quiet because it found nothing (r000's
*silence does not distinguish nothing-found from not-looked-for*).

**And the look is still the only instrument that could find one.** On this
issue the 929-tile triage returned **HAND 0** while the page-by-page look at
1600 px returned 43 findings, four of them worth his eye. A threshold with a
print filter cannot see a hand mark in print-coloured ink; that is the whole
reason this step says LOOK. The hit rate being zero does not make the look
skippable, it makes it cheap insurance that was paid.

**Hand over a crop, not a description.** Given page, mark and position for all
three, the owner checked all three pages and found none of them; they are
1.0 x 1.7 mm to 2.2 x 2.8 mm. What settled it was a montage — colour scan
beside the same spot in the delivered PDF, same scale, size in mm.

That one page is **p032**, and it is why this check exists. The largest-blob
measure cannot see it: its colour survives the 3x3 opening as 55 crumbs whose
biggest is **35.2 mm²** against the 50 mm² threshold. Neither guard misfired —
the near-black exclusion drops **0 mm²** of it. **And p031, which DID ship as
colour, measures 33.0 mm²** — under threshold too, and only in the set because
somebody forced it by hand. So the measure genuinely cannot separate these
pages from a mono one, and nothing inside this step was ever going to.

Run the cross-check before the compile, look at every page in the first
direction, and add the real ones to `FORCE_CONTONE`.

**And the mirror switch, `FORCE_BILEVEL`.** A page can be wrongly promoted to
colour as well as wrongly kept bilevel: SH8602's p3 is black and white, but its
banner bars are darker than the grade's K anchor, so they separated red-brown
and the classifier measured chroma 0.019 (see r005, *EXCEPT K*). `FORCE_BILEVEL="003"`
keeps such a page at 600 dpi JBIG2.

**A check worth running before every build: a page of the INTERIOR stock
classified contone is suspect.** The interior is where colour is rare; a
wrapper or an ad page classified contone is ordinary. Look at any interior page
the classifier promotes, before the hours of guetzli, not after.

**BOTH LISTS ARE SPACE-SEPARATED PAGE NUMBERS, AND A RANGE SILENTLY DOES
NOTHING.** The test is a substring match on a padded string —
`[[ " ${FORCE_BILEVEL:-} " == *" $n "* ]]` — so `FORCE_BILEVEL="003-162"`
matches no page at all, forces nothing, and the build proceeds looking
entirely successful. On SH8604 that would have shipped all 160 interior pages
as 150 dpi JPEG, which is the exact failure the setting exists to prevent. I
recommended the range form and the builder caught it. Write every page number
out: `FORCE_BILEVEL="003 004 005 … 162"`.

Verify it took, rather than trusting the log line: the summary prints
`bilevel N pages @600dpi JBIG2, contone M pages @150dpi`, and N must be the
number you forced plus whatever the classifier found on its own.

Keep a page at 150 dpi with `FORCE_CONTONE="030"` (space-separated page
numbers) on `make_issue_pdf_mixed.sh`. Do not retune the classifier's threshold
to catch one page: the erode earns its place on every other page.

## THE MONOCHROME HALF: halftones, the threshold, and what cannot be fixed

Everything above is about detecting COLOUR. A bilevel page has its own
decision, and r006 never carried it. Settled with the owner at SH8603's PDF
review, 2026-10-04 and 2026-10-05.

### A halftone photograph cannot survive any single-cutoff scheme

Once the screen dots touch, they merge, and everything past that point goes
solid black. A fixed threshold, Otsu and a local adaptive threshold all only
move the wall; none of them removes it. **`FORCE_CONTONE` for that page is the
only faithful remedy** — it trades 600 dpi type for honest tone.

**Never re-screen.** Ordered dither and Floyd–Steinberg do reproduce the tone
(both matched the source's 60 % black where Otsu gave 54 %), but they fabricate
a dot pattern the magazine never printed, which then beats against the
original screen. Owner: *"no re-screen!!"* Excluded on fidelity, not on
quality.

The owner chose **not** to force any page on SH8603: 026, 027, 042 and 112
ship with their photographs crushed, consistent with SH8602 and with the rest
of the archive. So a crushed halftone is a known, accepted cost — report it,
do not silently fix it.

### AND IT CANNOT SEE A PALE COLOUR HALFTONE EITHER — THE OWNER'S EYE FOUND IT

The classifier (`make_issue_pdf_mixed.sh:204`) decides colour by resizing
a4600 to **8.333 % (50 dpi)**, blurring `0x1.5`, thresholding chroma at
**12 % (≈31/255)** and then **eroding** with `Octagon:1`. That pipeline asks
"does this page carry colour INK", and **a pale four-colour photograph defeats
it by averaging**.

MEASURED on SH10 p020, 2026-11-15, after the owner said flatly "p20 was ruled
black and white, but is color":

- the page carries a **colour photograph** — Bild 1 of Formel C, a cartridge, a
  Centronics plug and an IC socket on ribbon cables, pale blue-grey ground,
  beige ribbons, a red pin — **356 mm² of chroma ≥ 50 in one component**,
  bbox x262–2404 y5130–6454 at 600 dpi, about 91 × 56 mm;
- each halftone DOT is strongly chromatic, so a per-pixel read at 600 dpi sees
  it at once (0.61 % of a4600 at chroma ≥ 50);
- averaged to 50 dpi the ground becomes a tint of chroma **20–30**, under the
  31 cut; the few patches that clear it are removed by the erode. **Result:
  0.00079, against a 0.002 threshold.**

The build's own preflight (`chroma > 80` at reduced scale) read **0.000 %** and
was blind for the same reason. **Two independent measures agreed with each
other and with nothing on the page**, which is what a shared blind spot looks
like from the inside.

**AND CONTROL'S COUNTER-MEASUREMENT WAS PARTLY BED.** The 0.84 % it reported
was taken on `sheets600`, which still carries the scanner's yellow border
(mean RGB 250/238/50, a 20–30 px strip on all four edges) — about 0.15 % of
the figure, absent from `a4600` and outside the window. **Measure a page class
on the image that SHIPS**, which is a4600, not on the sheet.

**Lowering the cut is not the obvious fix**: paper tint and CCD fringing sit
just under it, so a lower threshold trades this blindness for false colour
pages. The corrected measure is chosen from the DISTRIBUTION across the issue
at several cuts, not by moving one number.

### THE COLOUR GATE CANNOT SEE A NEUTRAL SCREEN, AND JBIG2 DELETES IT

A page goes bilevel on its COLOUR fraction. **A grey halftone screen is
neutral by definition**, so it scores zero colour, passes the gate, and then
disappears: MEASURED on SH10 p020, 2026-11-15 — `a4600` carries an even
mid-grey dot screen behind the whole Floppyfunktionen/DOS-Befehle box, and the
trial PDF's JBIG2 image of the same 1200×1000 region at 35 % is a **WHITE
ground with faint specks**, type intact. The box's ground, which r160 treats
as meaning and which is why the owner scanned that page at 2400 dpi, does not
reach the reader. Pair kept at `<tmp>/trial/p020/look_pair.png`.

**And the owner's own scanning decision is the better authority on tone than
our colour fraction.** With p020 in `FORCE_CONTONE`, SH10's contone set is
exactly the 25 pages he scanned at 2400 dpi — no exceptions. He made that
choice page by page with the paper in his hands.

**THE SWEEP, and what it cost to get right.** Control's first bound — 100 mm²
of connected mid-grey on `a4600` box-averaged 8×8, band 140–215 — FIRED ON THE
RUNNING-HEAD RULE, a 1 mm strip across the page averaging to grey, at 135–186
mm². Adding "≥ 3 mm in both dimensions" left 40 pages, and **region standard
deviation does not separate a screen from dense text** (screens 8–16, text
13–20), so the 40 regions went on one contact sheet and were READ:

| class | pages | sizes | disposition |
|---|---|---|---|
| **A: screened boxes and tables, the grey carries meaning** | 13 — 018, 020, 021, 025, 026, 094, 099, 108, 109, 127, 136, 140, 147 | 1820–17377 mm² | **FORCE_CONTONE** |
| B: grey header bars and small tints | 17 | 100–1300 mm² | stay bilevel |
| C: halftone photos and drawings | 7 | — | stay bilevel |
| D: false positives (a schematic, two listings) | 3 | — | — |

**B stays bilevel because the trade runs the wrong way:** forcing a page to
contone moves the WHOLE page to 150 dpi guetzli, so a listing page with a grey
header row would lose the sharpness of the thing readers type from to keep a
decorative tint. **C stays because `allbw` has accepted halftone loss on
bilevel pages since it was written** and eleven issues have shipped on that
basis; changing it mid-issue would make one issue inconsistent with the corpus
on a decision the owner has not taken.

**THE REAL FIX IS PER-REGION AND THE CHAIN DOES NOT HAVE IT.** Bilevel type
over a contone ground (MRC-style) would keep both; whole-page classification
cannot. Until then the rule is: **only a screened ground that carries MEANING
buys a whole page's move to contone.**

### ONE FIXED 35 % THRESHOLD FOR EVERY BILEVEL PAGE — Otsu is not a shipping setting

**Otsu adapts to CONTENT, not to paper**, which is the opposite of what it
looks like it is doing. Step 005 has already normalised paper to p95 = 255 on
every page, so there is no paper variation left for a threshold to adapt to;
what varies is how much dark ink the page carries. MEASURED on SH8603: Otsu
picks 49 % on the dark cover, 57–60 % across ordinary type, 65 % on p025 and
79 % on the blue card — highest exactly where the page is lightest.

What that costs, measured:

| | Otsu | fixed 35–50 % |
|---|---|---|
| clean paper turned black on the browned card pages 181/183/184 | 1.3 / 3.0 / 4.5 % | **0.0 %** |
| p026 text ink (measured by region) | 30.8 % | **30.8 %, identical from 35 % to 60 %** |
| p026 light ink | 0 % | 0 % |
| p026's halftone photo, solid black | 75 % | **48.5 %** |

**Nine pages lost 62–82 % of their photograph under Otsu** (026, 027, 028,
042, 045, 046, 112, 155, 171; 147 marginal), and **no gate saw it, because the
PAGE average barely moves** — mid-greys go black while light greys go white.
Otsu run on the photo pixels alone lands at 42–50 % (median 44) across ten
pages; 35 % deliberately under-inks so the dots stay separate.

**A check for this must measure INSIDE the halftone region.** A whole-page
black fraction cannot see it.

The knob is `BILEVEL_THRESHOLD` in
`tools/img/issue_pdf/make_issue_pdf_mixed.sh`, and **unset now means 35 %**.
**Each setting has its own JBIG2 cache directory** — `jbig2-t35` against
`jbig2` — because the cache was keyed by page alone, so changing the threshold
without a new dir silently re-embeds the previous images. The build banner
prints both the value and the cache it used; read it.

**35 % IS THE DEFAULT.** Owner, 2026-10-09, on SH8606: *"didnt we decide
against otsu? we should have one value for all, otherwise small dark areas
become black."* `BILEVEL_THRESHOLD` now defaults to `35%` in
`make_issue_pdf_mixed.sh`; `BILEVEL_THRESHOLD=OTSU` restores the per-page Otsu
for a comparison and is not a shipping setting.

**This supersedes the ruling of 2026-10-05**, which was *"Does the fixed 35 %
threshold become the default — no. case by case decision."* Keep the old
ruling in view, because what overturned it is not a change of mind but a
MEASUREMENT the first ruling did not have — and the reason it did not have it
is itself the lesson.

**WHY CASE-BY-CASE COULD NOT WORK, MEASURED ON SH8606.** Otsu ran on all 176
bilevel pages. **24 of them have at least 1 % of their area where a mid-grey
GROUND floods solid black, 10 of them at 3 % or more:**

**TWO DIFFERENT QUANTITIES GET CONFUSED HERE, AND ONLY ONE OF THEM IS THE
DAMAGE.** The first version of this section led with the whole-page black
fraction, which was the wrong column to lead with:

| page | Otsu | flooded area | **black INSIDE it: Otsu → 35 %** | whole page: Otsu → 35 % |
|---|---|---|---|---|
| p033 | 175 (68 %) | 27.3 % | **93.1 % → 24.2 %** | 55.6 % → 18.0 % |
| p030 | 174 (68 %) | 1.7 % | **92.9 % → 14.0 %** | 52.7 % → 13.5 % |
| p029 | 167 (65 %) | 1.9 % | **91.3 % → 47.3 %** | 42.1 % → 20.0 % |
| p036 | 175 (68 %) | 3.2 % | **92.2 % → 17.9 %** | 36.0 % → 13.6 % |
| p080 | 156 (61 %) | 4.9 % | **94.7 % → 44.6 %** | 16.5 % → 12.3 % |

- **The middle column is the box.** Inside a flooded region Otsu leaves
  **91–95 % black on every one of these pages** — the ground and the type on it
  go solid together, which is what "hardly readable" means. At 35 % the same
  regions come back to 14–48 %.
- **The right-hand column is something else**, and mostly NOT the box: it
  counts every pixel that changes state between the two cutoffs, which on a
  magazine page is dominated by halftone and screen mid-greys. p030 makes the
  point — only 1.7 % of it floods, yet its page figure moves 39 points.

**Lead with the flooded region, never with the page.** The page figure both
overstates the box (p030) and hides it completely (p080, 4.2 points), and the
two numbers were presented side by side in the first draft of this section as
though the second measured the first.

The owner found 029, 033 and 080 by eye and missed 030 and 036, which are hit
as hard. That is the whole case against a per-issue judgement call: **it needs
the right page to come up under the right eye.**

**AND p080 IS WHY NO GATE CAN STAND IN FOR THAT EYE.** Its box is 4.9 % of the
page and **94.7 % black inside** — ruined — while the whole-page fraction sits
at an ordinary-looking 16.5 %, indistinguishable from p100's untouched 14.1 %.
This is the same blind spot the halftone section above records ("a whole-page
black fraction cannot see it"), in a second form: there the mid-greys of a
photograph, here the ground of a tint box.

**So a check for this measures the GROUND, tile by tile.** What found all 24
pages: take the 90th percentile of each 64 px tile — the paper or tint behind
the type — and flag any tile whose ground is neither paper (≥ 235) nor solid
ink (≤ 50) and sits below the cutoff about to be applied. A whole-page
statistic of any kind cannot see it, and neither can a large crop: at
1500 × 1000 the 90th percentile of p033 never drops below 188, because a crop
that big always contains enough lighter material to lift it past the cutoff.

**p029 shows the third failure mode: PARTIAL flooding.** Its ground is not one
level but a range, 127–232, against a 167 cutoff — so the darker half of the
tint goes black and the lighter half stays white, and the box comes out
blotched rather than uniformly dark.

**WHY 35 % AND NOT HIGHER.** A cutoff floods any ground darker than itself, so
the value has to sit below the darkest ground worth keeping. SH8606's p040
measures **92/255** against 35 %'s 89 — three levels of margin — and 40 %
(102) would flood it. 35 % is the highest value that leaves every measured
tint white, and it under-inks deliberately so halftone dots stay separate.
**Ordinary pages barely move**: 13–17 % black under Otsu, 11–14 % at 35 %, so
this is not a trade of tint boxes against body type.

**The archive is a separate question and is NOT answered here.** The 2026-10-05
ruling that SH8602's and the monthlies' PDFs are not rebuilt was given when
35 % was case-by-case; making it the default reopens it, and it is the owner's
call. The five issues this chain has shipped under Otsu are SH8601, 8609,
8610, 8611 and 8612. The ~100–104 MB `ccitt`+`jpeg` files are inherited scans
and were never thresholded here at all.

### 35 % IS AN ASYMMETRY ARGUMENT, NOT AN OPTIMUM — the real fix is per-region

Be clear about what the fixed cutoff buys, because the tone-optimal value is
**not** 35 %. MEASURED on both 1986 Sonderhefte, sweeping the cutoff and
scoring how close each bilevel page's ink coverage lands to its contone
reference: **40 % wins on tone** — SH8606 by 1.65 points, SH8608 by 2.41.

35 % ships anyway, and the reason is that the two errors are not
interchangeable:

- a **flooded flat tint panel** is unrecoverable — ground and type go solid
  black together and nothing in the file distinguishes them afterwards;
- an **under-inked halftone** is still legible — the dots thin, the picture
  stays a picture.

And the tiles 40 % costs are overwhelmingly the first kind. Of the tiles that
newly flood at 40 % but not at 35 %, split by tile standard deviation
(`<= 45` a flat panel, `> 45` a photo's shadow):

| | tiles newly flooding at 40 % | FLAT TINT | HALFTONE |
|---|---|---|---|
| SH8606 | 717 | **524 (73.1 %)** | 193 (26.9 %) |
| SH8608 | 1355 | **1116 (82.4 %)** | 239 (17.6 %) |

So 40 % buys tone and pays in panels, three to four times over. **Keep 35 %.**

**The actual fix is a per-region threshold** — one cutoff for the flat-tint
panels and another for the halftones, chosen per region rather than per page,
since Otsu run on halftone pixels ALONE lands at 42-50 % while a flat panel
needs the cutoff below its ground. That is deferred, not rejected: a single
global number cannot serve both populations, and no amount of tuning it will
change that. Recorded here so the next person does not re-derive the sweep and
"discover" 40 %.

### THE REGRESSION GUARD: NO LIGHT PANEL MAY FALL BELOW THE CUTOFF

At a fixed 35 % this failure mode is **structurally impossible**, and that is
worth stating plainly: anything whose ground is below 89/255 is genuinely
darker than a third of white, so rendering it black is defensible. The SH8606
incident happened because **Otsu chose up to 175** per page, which is above the
ground of an ordinary light tint.

So the check is not "does anything flood" — at 35 % the honest answer is yes,
and all of it legitimately. The check is **"is the cutoff still below every
page's light panels"**:

> Over the **bilevel pages only**, tile the page at 64 px and take each tile's
> **90th percentile** as its ground — the paper or tint BEHIND the type. A tile
> whose ground is in **[120, 235)** and whose standard deviation is **<= 45** is
> a light flat panel. **No such tile's ground may be below the cutoff.**

At 35 % that set is empty by construction (120 > 89) and the check is silent.
Under Otsu it fires: **32 of SH8606's 181 pages** had at least 1 % of their
area flooding, p033 at 27.3 %, p180 at 7.8 %, p002 at 6.8 %.

**Two scoping rules, both learned the hard way, both mine:**

- **Only the pages the setting applies to.** A contone page is never
  thresholded and cannot flood. Get the list from the built PDF —
  `pdfimages -list "$PDF" | awk 'NR>2{print $1, $9}'` — not by guessing:
  SH8606's contone set is 1, 2, 179, 180 and SH8608's is seventeen pages. A
  first version of this census counted the contone wrapper pages and turned 24
  of 176 into 32 of 181.
- **Flat panel is not halftone.** Without the std split, the census reports a
  photograph's shadow as a lost panel, and r006 has already said no single
  cutoff saves a halftone.

Drafting this check WITHOUT those two rules produced **1529 "findings" on
SH8606 at the shipping threshold** — a gate that always reports, which is the
exact defect this chain spent a harvest removing. It was the third time in one
build that a census of mine failed to say which members of the set it counted
(r000, *A CLAIM ABOUT A SET MUST STATE WHICH MEMBERS IT COUNTED*).

### Three smaller things from the same review

- **The PDF tag is zero-padded**: `Sonderheft 03/86`, not `3/86`.
- `make_issue_pdf.sh` sets `LANG="deu"`, which clobbers the locale and
  produces harmless warnings. It wants `tesseract -l deu`, not `LANG`.
- **Step 2 needs no guetzli** on a Sonderheft of this shape: `ENCODER=fast`,
  as SH8602 used.

## THE PAGE-INPUT REVIEW IS STANDINGLY WAIVED — THE OWNER JUDGES THE PDF

**Owner, 2026-10-07, asked for the third issue running and answered once for
all of them:** *"waive. i will ALWAYS judge the PDF, not the review files.
worst case we have to re-do the PDF too. codify"*

So **do not stop for a page-input review.** Build the PDF and hand that over.
The waiver is permanent and it is not per-issue — SH8604's *"make me the pdf,
i'll judge on that one"* was read as covering that issue only, and asking
again cost SH8605 a stop at this gate. It does not need asking again.

The owner has accepted the cost explicitly: if the inputs were wrong, the PDF
is rebuilt. That is their trade to make, and it is cheaper than a gate that
stops every build to show somebody files they do not want to look at.

**What the rest of this section is still for.** The reasoning below is not
void — it says what the review set WOULD have to show, and that is still the
specification for the artefact you hand over. Generate the review set if it
costs nothing, mention where it is, and keep going; the one thing you must not
do is wait.

**ONE THING DOES GO TO THE OWNER WITH THE PDF: a note or marking that survived
into it.** The waiver is about the owner not wanting to inspect our
intermediates — it is not a licence to hand over a page with a previous
reader's felt-tip on it and let them find it. Owner, 2026-10-08: *"if you
encounter notes or markings that survive into the PDF, flag this for me — i
need to patch the input master file."* So before handing the PDF over, look at
every page the colour cross-check put in the first direction (a marking is why
some of them are at 2400 dpi) and every page whose stamp or log mentions a
mark, and list what you found: page, what the mark is, where on the page.
**Flag it; do not retouch it.** The repair, if there is one, is a new scan and
the owner's to make — see r000, *WHAT WE PUBLISH IS THE ORIGINAL PRINTING
PLATE, NOT THIS COPY*, which also carries the three possible verdicts: dirt, a
previous hand, or the plate itself. Only the first two get repainted.

**The list goes in the handover message with a CROP of each mark**, not as
prose — and the owner's verdict then goes into
`issues/<ID>/reviewed/marks.txt`, which is committed. Not LOG.md: nothing
un-ignores it, so no issue here has a tracked one and it does not survive a
clone (r000, *AND RECORD THE VERDICT WHERE THE NEXT BUILD WILL READ IT*). Montage it: the colour scan beside the same spot
in the delivered PDF, at the same magnification, with each mark's size in mm.
A list of page numbers and descriptions was tried on SH8608 and the owner could
not find a single one of the three on the page.

### The reasoning, kept — why a review set has to show both paths

Not the masters, not a sample, not a uniform rendering of them — the embedded
images themselves.

**They are not all the same resolution, and the review must show each page as
it will ship.** The mixed build sends each page down one of two paths:

| page | what is embedded | what to show |
|---|---|---|
| carries colour | 150 dpi guetzli raster | the 150 dpi file |
| black ink only | 600 dpi lossless JBIG2 bilevel | the 600 dpi bilevel |

MEASURED on SH8601: 48 of 152 pages are colour-free (098-146 minus 117, one
contiguous block — the listing and reference back half), so nearly a third of
the issue ships at 600 dpi bilevel. Reviewing those at 150 dpi greyscale shows
the owner something the reader will never see, and hides exactly the defects
bilevel conversion introduces — a thin rule dropped, halftone gone to noise,
type thinned at the threshold.

The costs that argued for the gate are real and are now the owner's to carry,
having been told plainly:

- the compile is expensive (hours, with a quality binary search over the whole
  issue) and every defect found afterwards costs the whole build again;
- a grading or cutting mistake is obvious at 150 dpi and invisible in a log;
- the cover is hand-made and ships as page 1's image rather than a
  re-derivation.

**How to present the set, if you make one:** the prepared 150 dpi pages, in
page order, as files the owner can open — plus a contact sheet for the sweep.
Say where they are on disk. **Then CARRY ON and compile.** Do not wait.

(This paragraph used to end "Then WAIT. A build started without that review is
to be stopped, not finished; SH8601's first two builds were." That is
superseded by the standing waiver above. The SH8601 history is why the gate
existed; the owner has since judged the trade differently, and it is theirs to
judge.)

## The PDF's metadata is a house standard — and it is NOT set by the scripts

The 38 published issue PDFs in `issues/*/` agree on four things, across three
different producing toolchains and eighteen years of files. That agreement is
the standard; it was never written down, so this is where it lives now.

### The four fields the corpus fixes

| field | value | evidence |
|---|---|---|
| `/Title` (DocInfo) **and** `dc:title` (XMP) | monthly `64'er MM/YY`; Sonderheft **to SH8608** `64'er Sonderheft NN/YY`; **from SH09** `64'er Sonderheft N` | 30/30 monthlies, 8/8 Sonderhefte, and SH09 |
| `/Author` (DocInfo) | `Markt & Technik` | 38/38 |
| `/Subject`, `/Keywords` | **absent — never written** | 0/38 carry either |
| `/CreationDate` = `/ModDate` | the build's own timestamp | 37/38 (`8609` is the only file without them) |

**The title names the Sonderheft's number within its year, zero-padded, over a
two-digit year — and nothing else.** `64'er Sonderheft 01/85` … `08/85`, one
per Sonderheft of 1985, in the same shape as the monthly's `64'er 08/85`. It
does **not** carry the theme, the long year, or the repo's `SH` prefix. That is
also how the archive's own index names them: `Gesamtinhaltsverzeichnis
Sonderhefte.csv` cites a Sonderheft article as `1/86`. So `SH8601` is
`64'er Sonderheft 01/86`.

**AND FROM SONDERHEFT 9 THE YEAR GOES AWAY, BECAUSE THE COVER DROPS IT.**
Owner, 2026-11-14, on the delivered SH09 PDF: *"the title in the metadata is
wrong, it's should be Sonderheft 9, not 9/86."* From number 9 the cover stops
naming a year and simply counts on, which is also why the issue ID is `SH09`
and not `SH8609` (see `pubdate.txt`'s rule). So the tag is `Sonderheft 9` …
`Sonderheft 25`, with **no zero padding and no year**, and the `NN/YY` shape
above is correct only for `SH8501`–`SH8608`. The two shapes do not overlap:
there was never a *Sonderheft 9* of 1986 in the old numbering, because 1986's
ninth is this one.

**AND THE CORRECTION REACHED THIS PROSE AND NONE OF THE COMMANDS — FOR TWO
DAYS.** SH10, 2026-11-16: the build stamped `Sonderheft 10/86` and had to be
re-stamped after delivery. The paragraph above had said otherwise since the
14th, and so had the table at the top of this rule. But **all three copyable
places still carried `NN/YY`**: the Verification's expected `Title`, the
`make_issue_pdf_mixed.sh` invocation, and step 5's `T=` line. Nobody builds
from a paragraph. They build from the block they can paste.

So when an owner correction lands on a value this rule also shows in a command:
**grep the rule for the OLD value and fix every hit, then grep for the new one
and confirm it appears in each command, not only in the explanation.** A rule
that contradicts itself is worse than one that is simply wrong, because the
reader who checks finds agreement at whichever site they happen to open.

The same sweep found the second defect in the same recipe: `exiftool -Author=`
writes DocInfo `/Author` **and** XMP `pdf:Author`, a key the pdf: namespace does
not define and that no other issue in the archive carries — `dc:creator` is the
right home and the mixed build already sets it. Step 5 now clears it with
`-XMP-pdf:Author=` in the same call. SH10 was re-stamped to match the other
eighteen Sonderhefte; the fix cost 47 bytes and no re-encode, with all 336
image and content streams sha-identical.

The reason the shape matters: `64'er ` + issue tag is the only string a reader,
a library catalogue or a file manager ever sees for the document, and it is the
one place a monthly and a Sonderheft of the same month are told apart. `64'er
01/86` and `64'er Sonderheft 01/86` are two different 1986 issues; `64'er SH
1/86` sorts and reads as neither.

**Subject and Keywords are deliberately empty.** Not one file in the corpus
sets them — not the 2008 ABBYY 9 file, not the 2025 ABBYY runs, not our own
builds. Do not start now: a keyword list nobody maintains ages into a lie, and
the article-level metadata that would populate it already lives in the HTML.

### The fields the corpus leaves to the tool — do not standardise them

`/Creator`, `/Producer`, `dc:format`, `pdfaid:*`, `xmpMM:DocumentID` and
`/Lang` are whatever the producing tool wrote, and they disagree across the
corpus precisely because the tools do:

| producer | `/Creator` | `/Producer` | `pdfaid` |
|---|---|---|---|
| ABBYY FineReader PDF (most of the corpus) | `ABBYY FineReader PDF` | — | part 3 / conformance A |
| `8404` (2008) | — | `ABBYY FineReader 9.0 Professional Edition` | part 1 / A |
| `SH8507` (pdftk re-assembly) | `pdftk-java 3.3.3` | `itext-paulo-155 …` | — |
| `8608` (our gs build) | `tesseract 5 + guetzli + Ghostscript` | `GPL Ghostscript 10.07.1` | part 3 / **B** |
| `8609`, `SH8601` (our mixed build) | `tesseract 5 + guetzli + jbig2enc + pikepdf` | same | — |

`/Creator` names the toolchain **honestly** — that is the rule the scripts
already follow (`CREATOR="tesseract 5 + guetzli + Ghostscript"  # honest`), and
it is why the mixed build's string differs from the plain build's. Leave it
alone. Likewise `pdfaid`: its absence on a mixed build is correct and already
argued for above — the file is not PDF/A and must not claim to be.

`/Lang` is an ABBYY artefact and is not even self-consistent there (`de-DE` on
`SH8502`/`SH8508`, `en-US` on `SH8501`/`SH8503`–`SH8506` — for German
magazines). Our builds set none. Nothing to copy.

### What the build scripts actually set

**The Sonderheft-vs-monthly distinction is not in the scripts at all.** Both
build scripts hold

```sh
TITLE="64'er $TAG"        # $TAG is argv[3], typed by the operator
AUTHOR="Markt & Technik"
```

and neither reads `issue.json`, so nothing knows an `SH…` issue is a
Sonderheft. **The tag you type IS the standard being applied or broken.** For a
Sonderheft it must be `"Sonderheft 01/86"`, not `"SH 1/86"`.

| field | `make_issue_pdf.sh` (gs, PDF/A) | `make_issue_pdf_mixed.sh` → `assemble_pdf.py` (pikepdf) |
|---|---|---|
| DocInfo `/Title` | pdfmark `/DOCINFO`, then **re-set with `exiftool`** — gs's PDF/A pass silently drops it | `out.docinfo[/Title]` |
| DocInfo `/Author` | pdfmark `/DOCINFO` | `out.docinfo[/Author]` |
| DocInfo `/Creator` | pdfmark `/DOCINFO` | `out.docinfo[/Creator]` |
| DocInfo `/CreationDate`, `/ModDate` | pdfmark `/DOCINFO`, `$NOW` | **NOT SET** |
| XMP `dc:title` | `exiftool -XMP-dc:Title` | `meta["dc:title"]` |
| XMP `dc:creator` | gs, from `/Author` | `meta["dc:creator"] = [author]` |
| XMP `pdf:Producer`, `xmp:CreatorTool` | gs | set explicitly |
| XMP `xmp:CreateDate`/`ModifyDate`/`MetadataDate` | gs | **NOT SET** |
| XMP `dc:format`, `pdfaid`, `xmpMM:*` | gs's PDF/A machinery | **NOT SET** |
| `/Subject`, `/Keywords` | never | never |

So: **`Title` and `Author` are automatic and correct only if the tag is
correct; the dates are automatic on the plain build and simply missing on the
mixed build.** Nothing else is set by hand today, and nothing validates any of
it — which is how `SH8601` shipped as `64'er SH 1/86`.

**The mixed build's missing dates are a real gap, not a choice.** Every other
published file in the archive says when it was made; `8609` and `SH8601` are
the two that do not, and both came out of `assemble_pdf.py`. Until the script
writes them, set them by hand with the file's own mtime.

### Verification

```sh
pdfinfo "$PDF" | grep -E '^(Title|Author|Subject|Keywords|CreationDate|ModDate):'
```

- `Title` is `64'er Sonderheft N` (Sonderheft **from SH09**), `64'er Sonderheft
  NN/YY` (Sonderheft **to SH8608**) or `64'er MM/YY` (monthly), and
  `pdfinfo -meta` shows the same string in `dc:title`
- `Author` is `Markt & Technik`
- no `Subject`, no `Keywords`
- `CreationDate` and `ModDate` present and equal

### Fixing a shipped file without re-encoding it

`exiftool` writes a PDF as an **incremental update** — it appends a new trailer
and leaves every existing object, including all 152 page images, byte-for-byte
alone. It is the same tool `make_issue_pdf.sh` already uses for the title, so
this is not a foreign edit. Measured on `SH8601`'s delivery: 98,568,266 →
98,572,396 bytes, +4,130 bytes, and `Author`/`Creator`/`Producer`/
`xmp:CreatorTool` all survived untouched.

```sh
T="64'er Sonderheft 01/86"
D="2026:08:23 07:29:50+02:00"        # the file's own mtime
exiftool -overwrite_original \
  -Title="$T" -XMP-dc:Title="$T" \
  -PDF:CreateDate="$D" -PDF:ModifyDate="$D" \
  -XMP-xmp:CreateDate="$D" -XMP-xmp:ModifyDate="$D" "$PDF"
```

Never re-run the build for a metadata fix: the guetzli quality search is hours,
and a rebuild changes the pixels for nothing.

### A POST-BUILD FIX IS SILENTLY UNDONE BY THE NEXT REBUILD — SAY SO WHERE THE REBUILD LOOKS

Anything applied to the finished PDF — a metadata write, a page reorder, a
swapped image — lives **outside** the build, so the next run of
`make_issue_pdf*.sh` reverts it without a word. **Record every post-build fix in
`issues/<ID>/reviewed/`, saying what was applied, why, and the condition under
which it must or must not be applied again.**

MEASURED on SH09, 2026-11-14. The owner: *"the four blue order/payment sheets
come after the last page, after the cover. seems like the png/ order was wrong.
i'll fix it later. but do fix it in the pdf."* So the fix went into the PDF and
not into the inputs, deliberately — the owner holds a crop worklist citing the
current sheet numbers, and renumbering `png/` now would invalidate it.

The reorder was done with **pikepdf page reordering alone**: 168 pages out,
per-page raw image streams byte-identical and merely re-ordered, `qpdf --check`
clean, nothing in `masters600`, `sheets600`, the OCR, the marks census or the
worklist touched. Pages 163-166 (the blue Bestell-/Zahlkarte leaves, 878x1240)
moved behind 167-168 (the covers, 1240x1754). `reviewed/pdf-postfix.txt`
records it, and states the two conditions that matter: **a rebuild before the
owner fixes `png/` must re-apply the reorder after step 006, and once `png/` is
fixed it must NOT be applied again.** A pending marks repair on p130/p132 makes
that a live possibility, not a hypothetical.

## RE-CUTTING A PAGE MEANS RE-OCR'ING IT — the OCR layer carries the geometry

**The PDF's page box comes from `.ocrcache/NNN.pdf`, not from the PNG.** So a
page that is re-cut to a different size and rebuilt WITHOUT re-running its OCR
keeps its OLD box, and the build reports success.

MEASURED on SH8601: after step 005b unified the four Zahlkarte pages to one
size, two consecutive rebuilds emitted a PDF whose insert pages were still
407.5 / 408.5 / 409.3 / 409.6 pt wide — the byte count did not change at all,
which is the only visible sign that nothing happened.

Three caches sit behind a page, and **all of them are keyed on existence**, so
a re-cut invalidates none of them by itself:

| cache | what it holds | when it must be dropped |
|---|---|---|
| `.ocrcache/NNN.pdf` | the OCR text layer **and the page box** | the page was re-cut, at all |
| `.ocrcache/NNN_150.png` | the 150 dpi raster | the page's pixels changed |
| `.ocrcache/<enc>-q<N>/NNN.jpg`, `NNN_g.pdf`, `merged.pdf`, `out.pdf` | the encoded page and the assembly | either of the above changed |
| `.ocrcache/pageclass.tsv` | each page's colour/halftone verdict | **the page was re-graded** — the verdicts are from the old pixels |
| `.ocrcache/jbig2/NNN.jb2` | the bilevel encoding | the page was re-cut or re-graded |

Re-OCR exactly the affected pages with the recipe's own parameters — they are
one line in `make_issue_pdf.sh`: `-resize 67%`, `-l deu --psm 3 --oem 3 --dpi
402`.

**And check for hardlinks first.** A comparison tree built by copying the cache
may share inodes with the delivery's (`stat -f%l` reports the link count):
writing into one then silently rewrites the other. Unlink before regenerating —
`rm` the entry and make a new file, never edit in place.

### AND REMEMBERING TO DROP THEM IS NOT A CHECK — COMPARE THE CACHE WITH THE PAGE

MEASURED on SH10, 2026-11-16. The owner opened the finished PDF and said "p2
still cropped as before". He was right. Page 2 shipped as it stood BEFORE
`regrade_002.py` restored the top of the black ground and the word "Profi-":
the delivered page's embedded JPEG was byte-identical to
`.ocrcache/guetzli-q97/002.jpg`, encoded at 19:27 for an `a4600/002.png` that
was re-cut at 03:49 the next morning. Pages 1 and 23 had had their entries
refreshed by hand after their own repairs; page 2's were missed.

Every step above had been followed. The table was read, the repair was recorded
in `reviewed/a4600-overrides.txt`, the stamp carried OVERRIDE, the rule's own
Verification passed, and r325's site build passed. None of them compares the
cache with the page. **A list of what to drop is an instruction to a person. It
is not a check, and it fails exactly where a person's attention fails — on the
third repair, not the first.**

The check is one line per page, and it must use the build's own reduction:

```bash
# make_issue_pdf.sh:155 is the ONLY correct reduction.  AE 0, or the cache is stale.
T=$(mktemp -d)
for p in "$A4"/[0-9][0-9][0-9].png; do
  n=$(basename "$p" .png)
  magick "$p" -resize 25% +repage -strip "$T/$n.png"
  ae=$(magick compare -metric AE "$T/$n.png" "$CACHE/${n}_150.png" null: 2>&1)
  [[ "${ae%% *}" == 0 ]] || echo "$n STALE $ae"
done
```

Page 1 is the one legitimate exception: it ships from the owner's `title.png`,
so its cache is deliberately NOT a reduction of `a4600/001.png`. Compare it
against `title.png`, as the mixed script's own MAE check at line 181 does.
Run this **before** the assembly, where it costs a minute, and again after.

**Three tests that look like this one and answer a different question. All
three were run here before the right one:**

- **mtime.** r005b had re-cut all 168 pages at 03:49-03:53, so 160 were newer
  than their cache entry while being byte-identical reductions. The one real
  finding sat in that list, indistinguishable from 159 false ones.
- **a PIL reduction.** `Image.resize((w // 4, h // 4), LANCZOS)` is not
  `magick -resize 25%`. Compared against it, all 168 pages differed, by
  ~300,000 px each, over the whole page.
- **`case "$ae" in 0)`.** `magick compare -metric AE` prints `0 (0)`, not `0`,
  so the arm never matched and every page was reported as DIFFERING — with the
  true AE sitting in the output, unread, three characters away. Hence
  `${ae%% *}` above.

The tell in all three is the SHAPE of the result, before any of its content:
**"everything failed" and "almost everything failed" are the same tell.** A
check that fails for every member of its population has not found 168 defects;
it has measured itself. Read the count first, and only then the rows.

### DROPPING THE CACHES IS HALF THE INSTRUCTION — the script now refuses on the other half

MEASURED on SH8607, 2026-10-30. Five cover pages were re-cut, their cache
entries were correctly purged from every directory, and the build was started
without re-OCR'ing them. `make_issue_pdf_mixed.sh` **never runs tesseract** —
its own header says so — so it re-encoded all 176 bilevel pages, then died
inside `assemble_pdf.py` on a missing `001.pdf`, eleven minutes in, with the
diagnosis in a Python traceback.

`NNN.pdf` and `NNN_150.png` are **inputs**, not caches the build refills. The
mixed script now checks all of them up front and refuses with the three
commands that rebuild them. The caches above still have to be dropped; this
only makes the missing half loud.

### THE BUILD LOG IS APPEND-ONLY, AND THAT DEFEATS A WHOLE-FILE GREP

`make_issue_pdf_mixed.sh` does `exec >> "$LOG"`, so every run's output lands in
one file behind its own `=== HH:MM:SS mixed build … ===` banner. A wrapper that
greps the WHOLE log for `Traceback` reports the previous run's wreckage against
this run's good build — which is what happened the second time on SH8607, and
it declared a correct 42.4 MB PDF a failure. **Scope the grep to the last
banner:**

```bash
awk 'BEGIN{p=0} /^=== .*mixed build/{p=NR} {a[NR]=$0} END{for(i=p;i<=NR;i++) print a[i]}' "$LOG"
```

### AND DO NOT PIPE THE BUILD WRAPPER TO `tail`

`bash build.sh 2>&1 | tail -40` reports **`tail`'s** status, so a wrapper that
carefully `exit 1`s on a bad artefact still comes back 0 — and a harness that
watches exit codes calls the build a success. Both SH8607 rebuild attempts
looked like "exit 0" for exactly this reason, and the build script itself was
innocent: `set -e` aborted it correctly at `sz=$(build_at "$mid")` both times.
**A claim that a build "exited 0 while failing" is almost always the pipe.**
Use `tee`, or read `${PIPESTATUS[0]}`, or do not pipe at all.

**THE ONLY GATE THAT MEANS ANYTHING IS THE ARTEFACT.** The PDF's mtime must
change, and its content must be what was asked for — checked by pixels, not by
trusting a cache key. On SH8607: p161 came out 21.84 % black against 21.06 %
for a fresh 28 % threshold of the source and 30.51 % for 35 %, which is how you
know the delivered page is the new one and not a stale `jbig2-t35` entry.

## Inputs

- `<tmp>/masters600/NNN.png` — every page of the issue, 600 dpi
- `issues/<ID>/title.png` — **required**, and hand-made: page 1's image, see above
- `issues/<ID>/issue.json` — `pages` for the page count, `pdf` for the output name

## Run

```sh
tools/img/issue_pdf/make_issue_pdf.sh <masters600 dir> <out.pdf> "<issue tag>"
```

**`make_issue_pdf_mixed.sh` with `MODE=allbw` IS THE DEFAULT BUILD**, decided
on 8609 (2026-08-15) and re-confirmed on 8610. It ships every colour-free page
as 600 dpi lossless JBIG2 -- halftone or not -- and the rest as 150 dpi
guetzli. `MODE=nohalftone` converts only the colour-free pages with no
halftone; reach for it when an issue's photographs matter more than its type.

The plain `make_issue_pdf.sh` is **not** the way an issue ships. It has one job
here: it builds the OCR cache and the 150 dpi rasters the mixed build consumes
(procedure step 2 below). **Step 2's exit status says only what step 2 is for:
the OCR cache is whole** -- 192 `NNN.pdf` and 192 `NNN_150.png`, none empty,
page 1 from `title.png`. Check THAT, not the script's exit: on 8703 its own
all-JPEG search died in gs (`/invalidfileaccess` on the ICC, `-dSAFER`) and
exited 1 after the cache was complete, and re-running step 2 on that would have
cost hours of OCR that had already succeeded (HARVEST, 8703, 2026-12-09).
Shipping from it does not fit a full issue and the arithmetic says so twice:

| | pure guetzli at its q84 floor | mixed, `allbw` |
|---|---|---|
| 8609, 176 pages | **103.31 MB -- did not fit** | 96.15 MB at q95 |
| 8610, 200 pages | **103.64 MB -- did not fit** | see this issue's LOG |

The 100 MB ceiling is a hard limit and is not negotiable, and guetzli below
q84 smears the halftone, so on a long issue there is nothing left to give: the
bytes have to come from the bilevel pages instead. 8610 measured **118 of its
200 pages colour-free**, 57.3 MB of the 99.1 MB JPEG payload -- which is the
prize the mixed build collects.

### DECIDING THE FINAL QUALITY WHEN ONE PAGE IS STILL MISSING

The trial build runs on a stand-in cover, so its total is not the shipping
total: page 1 is replaced when `title.png` arrives. **Do not assemble twice to
find out whether the real cover still fits.** One page changed, so measure that
page.

MEASURED on 8702's trial: the whole PDF is 99.54 MB against a 100 MB ceiling —
0.46 MB of margin — and **page 1 alone is 1150K** (`pdfimages -list`, object
751, 1240x1754 rgb at 150 dpi). The cover is one of the largest objects in the
file, two and a half times the margin, so whether q95 fits is decided entirely
by how the real cover compresses.

```bash
# what the stand-in cost, per page, in the trial
pdfimages -list "<tmp>/trial/<name>.pdf" | awk 'NR>2 {print $1, $(NF-1)}' | head
```

So: encode the real cover alone to the same raster at the chosen q, compare its
bytes with the stand-in's, and add the difference to the trial total. If it
still fits, assemble once at `QMIN=QMAX=<q>`; if it does not, drop a step and
assemble once at that. One page encode is minutes; an assembly is not, and the
quality search behind it is hours.

### THE CEILING'S UNIT, AND WHY THE OLD CORPUS LOOKS LIKE IT BREAKS IT

**Read "100 MB" as 100,000,000 bytes — decimal — and keep building to it.**
That is what the recent chain does and what the table above is measured in:
8609 shipped at exactly its 96.15 MB and 8610 at 97.53 MB.

But MEASURED over the published corpus 2026-11-17, **eight PDFs are between
103.93 and 104.68 MB** — 8501, 8510, 8511, 8601, 8603, 8605, 8606, 8607 — and
every one of them lands just under **100 MiB** (99.12 to 99.83 MiB). They are
from the older process, and they are published and served today. So the written
ceiling is ~4.9 MB stricter than what this archive has actually shipped, and
the rule records neither where the number came from nor which unit it is in.

**This changes nothing in practice and has not been put to the owner**, because
it has not yet decided anything: on 8702 the next quality step up, q96, is
106.51 MB = 101.58 MiB, over the line on EITHER reading, so q95 is the answer
whichever unit is meant. Raise it only when a build is genuinely caught between
the two — and then as a question about the number's origin, not as a licence to
exceed it.

### COPY THE FINISHED PDF OUT OF `<tmp>` THE MOMENT IT IS BUILT

`<tmp>` is durable for INPUTS. It is not a safe home for a deliverable waiting
for review. On SH8604 **both** built PDFs disappeared from `<tmp>` within 27
minutes of being built — logs intact, cause never found — and rebuilding them
pixel-identically was possible only because the caches and one earlier render
happened to still exist.

So, as the last action of the build:

```bash
cp "<tmp>/$(basename "$PDF")" "issues/$ISSUE/"
shasum -a 256 "issues/$ISSUE/$(basename "$PDF")" >> "issues/$ISSUE/LOG.md"
```

Uncommitted is fine — the point is a second copy outside `<tmp>` and a hash
the next reader can check a replacement against.

**AND THE `issues/<ID>/` COPY IS NOT DURABLE EITHER. KEEP THE `<tmp>` ONE
UNTIL THE ISSUE SHIPS — it is the restore source.** Three occurrences now, and
the cause is still not established:

| issue | where it vanished | state |
|---|---|---|
| SH8604 | `<tmp>`, both PDFs, within 27 min of being built | logs intact |
| SH8606 | `issues/SH8606/`, untracked, inside a ~65 min window | rebuilt |
| SH8608 | `issues/SH8608/`, **committed** — `git status` showed `D` | restored from `<tmp>` |

Ruled OUT by measurement, so do not re-propose them: iCloud Drive eviction
(`~/Documents` is not the iCloud Documents folder — different inode, no `git`
directory in the iCloud one, and the repo holds no `.icloud` placeholders);
disk pressure (89 % full, 1.6 TiB free); Time Machine, which does not delete
sources. **Record the phenomenon, not a theory.**

**To restore a committed one:** hash the `<tmp>` build copy against the HEAD
blob and restore by COPY.

```bash
git show "HEAD:issues/$ISSUE/$(basename "$PDF")" | shasum -a 256
shasum -a 256 "<tmp>/$(basename "$PDF")"          # the two must match
cp "<tmp>/$(basename "$PDF")" "issues/$ISSUE/"
```

Not `git checkout` or `git restore`: those would hand you a file you have not
compared to anything, and if the `<tmp>` copy and HEAD disagree you need to
know that BEFORE one of them overwrites the other.

**NEVER FILTER THE PDF OUT OF A STATUS CHECK.** SH8606's disappearance could
only be narrowed to a 65-minute window because the builder's routine
`git status` calls were piped through `grep -v pdf` to keep the output short. A
filter that hides the artefact hides the moment it goes missing.

### The whole procedure, in order

Written out because SH8601 was rebuilt SIX times before it was right, and every
wrong build looked like a success. `<tmp>` is the issue's tmp dir, `<repo>` this
repository, and `<A4>` the delivered A4 pages — **which directory that is
depends on the binding**:

| `binding` | `<A4>` | why |
|---|---|---|
| `sheet` | `<tmp>/a4600` | step 005 wrote a traced-trim canvas; **005b** cut the A4 |
| `spread` | `<tmp>/masters600` | step 005 wrote the exact A4 window itself, 4961 x 7016; **005b does not run** |

**1. The pages must be the ones the owner reviewed** — see the review rule
above. The A4 cut comes from step 005b on a sheet issue and from step 005
itself on a spread one, and re-cutting anything means going through step 3
below for those pages.

**2. Build the OCR cache and the 150 dpi rasters — WITH THE COVER.** The
default `TITLE_PNG` points into the scans dir, where the cover does not live;
pass it explicitly or the build now refuses:

```sh
TITLE_PNG=<repo>/issues/<ID>/title.png JOBS=28 \
  tools/img/issue_pdf/make_issue_pdf.sh <A4> <tmp>/scratch.pdf "<tag>"
```

This populates `<A4>/.ocrcache/`, which is what the mixed build consumes. Its
own output PDF is a by-product here.

**3. If any page was re-cut after that, refresh ITS THREE CACHES** — the OCR
layer carries the page box, so skipping it silently keeps the old geometry (see
the section above). For each affected page `NNN`:

```sh
magick <A4>/NNN.png -resize 25% +repage -strip <A4>/.ocrcache/NNN_150.png
rm -f <A4>/.ocrcache/NNN.pdf                 # unlink: it may be a hardlink
magick <A4>/NNN.png -resize 67% +repage -strip <A4>/.ocrcache/NNN_o.png
tesseract <A4>/.ocrcache/NNN_o.png <A4>/.ocrcache/NNN \
          -l deu --psm 3 --oem 3 --dpi 402 pdf
rm -f <A4>/.ocrcache/NNN_o.png \
      <A4>/.ocrcache/guetzli-q<N>/NNN.jpg <A4>/.ocrcache/guetzli-q<N>/NNN_g.pdf \
      <A4>/.ocrcache/guetzli-q<N>/merged.pdf <A4>/.ocrcache/guetzli-q<N>/out.pdf
```

**4. Assemble.** `QMIN=QMAX=<q>` pins the quality to one encode instead of the
multi-hour binary search — use it for a rebuild whose q is already known, and
let the search run for a first build or after a grading change:

```sh
TITLE_PNG=<repo>/issues/<ID>/title.png QMIN=95 QMAX=95 \
  FORCE_CONTONE="007 031" FORCE_BILEVEL="003 004 …" JOBS=28 \
  tools/img/issue_pdf/make_issue_pdf_mixed.sh <A4> <tmp>/<name>.pdf "Sonderheft N"
# "Sonderheft N" from SH09 on; "Sonderheft NN/YY" only for SH8501-SH8608; "MM/YY" monthly
```

**EVERY PAGE DECIDED COLOUR AGAINST THE CLASSIFIER GOES IN `FORCE_CONTONE`,
EXPLICITLY.** Leaving it off the bilevel list is NOT enough: the mixed build
runs its own classifier over every page the force lists do not name, and that
classifier has the same blind spot as the blob measure above. SH8605 forced the
167 bilevel pages, left `FORCE_CONTONE` empty on the assumption that everything
else would stay colour, and shipped p007 as JBIG2 — **168 / 32 against the
approved 167 / 33.** Two independent guards had failed in the same direction.

**And then check the COUNT, as a named step rather than a habit.** The only
thing that caught it was the summary line `bilevel N pages @600dpi JBIG2,
contone M pages @150dpi` read against the approved counts — no measurement
inside the build could have, because both guards agreed. So: read N and M
against the list you approved, and `pdfimages -list` the pages you overrode.

**`JOBS` NEEDS NOTHING FROM YOU, AND AN EXPLICIT ONE IS CLAMPED DOWN.** Both
scripts source `tools/img/issue_pdf/load_clamp.sh`, which exports one thread
per job (`OMP_THREAD_LIMIT`, `OMP_NUM_THREADS`, `MAGICK_THREAD_LIMIT` = 1) and
sizes `JOBS` at **half the free cores** — r000's *parallelise to half of what
is free*. A `JOBS=` you pass is lowered to that ceiling and never raised, and
the script says so on stderr when it bites. **Do not pass one** unless you are
deliberately going smaller.

The examples above still show `JOBS=28`; that number is now clamped on this
box and is left in only because it is what the earlier builds recorded.

Why the script guards itself instead of trusting the caller: on **SH8607** this
step ran `make_issue_pdf.sh` with `JOBS=22` and no thread limits, tesseract and
`magick` each multithreaded, the 1-minute load reached **386**, and the memory
watchdog emergency-killed another user's 231 GB model server — repeatedly, and
it stayed down. SH8605 had already run 32 tesseract jobs where the lane rule
gave 28 (the same over-subscription that killed step 030 in that build when two
heavy steps overlapped); it survived only because it ran alone. Both were
written up as "pass the right `JOBS`". That advice sat in the script's own
comment and did not prevent the third one, which is why it is no longer the
guard.

Watch for `[cover] page 001 carries .../title.png (N grey levels)` in the log.
Its absence means the build died — check the log, not the exit status of a
pipeline.

**5. Stamp the metadata.** The scripts write no dates and take the title from
argv, so the house standard is applied afterwards (exiftool writes an
incremental update — no re-encode, ~4 KB):

```sh
D=$(date -r <tmp>/<name>.pdf "+%Y:%m:%d %H:%M:%S%z" | sed 's/\(..\)$/:\1/')
T="64'er Sonderheft N"              # from SH09 on -- no year, no zero padding.
                                    # "64'er Sonderheft NN/YY" only for SH8501-SH8608,
                                    # WITH the zero padding they already carry --
                                    # "64'er Sonderheft 01/85" through "08/86" are
                                    # correct and stay (owner, 2026-11-16: "no leading
                                    # zero only for 9+").  Do not "fix" them.
                                    # "64'er MM/YY" for a monthly.
exiftool -overwrite_original -Title="$T" -XMP-dc:Title="$T" \
  -Author="Markt & Technik" -XMP-pdf:Author= \
  -PDF:CreateDate="$D" -PDF:ModifyDate="$D" \
  -XMP-xmp:CreateDate="$D" -XMP-xmp:ModifyDate="$D" <tmp>/<name>.pdf
```

**6. Run the Verification below**, then copy it into the repo under the name
`issue.json`'s `pdf` key gives — that name and no other, because `generate.py`
looks it up there:

```sh
# The repo venv, not bare python3 (CLAUDE.md): the step modules import
# numpy, scipy and PIL, which the system python here does not have, so as
# `python3` this check failed at the import rather than checking anything.
PY=${PYTHON:-.venv/bin/python}
cp <tmp>/<name>.pdf <repo>/issues/<ID>/$("$PY" -c \
   "import json;print(json.load(open('<repo>/issues/<ID>/issue.json'))['pdf'])")
```

**Never `git add -A` an issue directory to commit it.** That is how SH8601's
first, worst build entered history: a 99.8 MB PDF with the wrong cover and the
wrong insert geometry, swept in by a wildcard add. Add the path explicitly, and
look at `git status` first.

## AND NO PICTURE SHIPS WITH A HOLE PUNCHED IN IT

Step 005 may delete part of a page: the bed drop removes dark or prop-coloured
components that reach off the edge of the scan, and every deleted pixel is
written as **pure 255**. When it takes bed, that is the point. When it takes
print, the page ships with a white hole and **nothing in this step notices** —
the mixed build encoded SH09 p030 with 1716.5 mm² of its lead photograph
deleted, and the marks census read the same file and censused it.

So before the PDF is built, for every page that will go in as **contone**:
measure the largest 4-connected run of **exactly 255** that lies **inside** the
traced page and is not touching its edge. MEASURED on SH09 the three damaged
pages carried 15.5, 186.2 and 1716.5 mm² of it.

**BUT "A PHOTOGRAPH HAS NO SUCH REGION" IS FALSE, AND THIS CHECK SAID SO UNTIL
SH10.** A printed highlight clipped at 255 is exactly such a region. MEASURED
on SH10 p023: **211–304 mm²** of interior pure white, which is the white
**spine of the "Microsoft Multiplan" box in the ad photograph** — the spine's
type intact, the photograph whole, nothing deleted. By size alone that page is
indistinguishable from SH09 p167's 186.2 mm² of deleted print.

**THE DISCRIMINATOR IS `sheets600`, NOT THE SIZE.** `sheets600` is the same
render *before* the keep mask is applied, so:

- a **hole** is a region where `masters600` and `sheets600` DIFFER — the mask
  removed what the sheet still holds;
- a **highlight** is a region where they are IDENTICAL — the white was printed.

```sh
# VERIFIED both ways on SH10 p023, 2026-11-15:
#   as delivered      -> blob 304.49 mm², 100.0000 % identical  => highlight, pass
#   with a 14x30 mm hole planted inside the photo
#                     -> blob 633.04 mm²,  82.1108 % identical  => HOLE, stop
```

**AND THE TWO RENDERS ARE NOT PIXEL-ALIGNED, SO THE COMPARISON NEEDS THE
OFFSET AND A CONTROL.** `masters600` is 5457×7181 and `sheets600` is 5040×7205;
the master is the sheet on a larger canvas with fabricated white margins. The
translation is the stamp's own `sheet-box` line — `sheet = master + (x0, y0)`,
measured on p023 as (7, 1) with mean |diff| **0.0000** over an 800×800 window.

Comparing the same slice of each WITHOUT that offset reads **17.35 % identical**
on a correct page and says HOLE: a 7-pixel shift makes type and halftone differ
almost everywhere. Control made that mistake on 2026-11-15 and sent an urgent
repair order for a page that was perfectly intact; the builder disproved it in
eleven minutes with the comparison done properly.

**So the check reads a CONTROL WINDOW FIRST** — 800×800 of plain page, which
must come back ≥ 99.9 % identical. If it does not, the mapping is wrong and
nothing else in the output means anything. An 83 % difference across a region
is not a page with a hole in it; it is a page compared with the wrong page.

A hit that survives the control is a stop: look at the page against
`sheets600`, which still holds what was deleted.

**This check exists because the failure is silent in every artefact.** The
stamp did not record it, `t.dropped` counts components and is never written
out, Verification 4 asks only whether bed SURVIVED, and the page looks
perfectly ordinary unless you know what was there. The owner found it by eye on
a delivered page, which is the most expensive place to find anything.

## NO CONTONE PAGE SHIPS WHOSE MASTER SAYS THE FIELD WAS NOT APPLIED

Step 005 is allowed to give up on a page: one whose traced box falls outside
`FIELD_PAGE_MM` is graded with an identity field and its master stamp says
`field  identity -- NOT APPLIED -- <why>`. That is honest, and r005 check 7g
now refuses to pass while any such page is unruled. **This step checks it
again at the last place it can still be caught**, because the two steps are
days apart and a page can be repaired in between by a `reviewed/` override
that fixes the window and not the paper — which is exactly what happened to
SH09 p031, whose delivered fore edge ran +14.6 DN R−B at 99 % of paper pixels
tinted while every window check was green.

Before the PDF is built, for every page that will go in as **contone**:

```sh
grep -l 'NOT APPLIED' "$TMPDIR_ISSUE"/masters600/*.stamp.txt
```

Any hit is a stop. Either the page is re-graded on a hand-measured box, or the
owner's ruling for it is already in `issues/<ID>/reviewed/field-not-applied.txt`
— the same file r005 check 7g reads, so the two gates cannot disagree. A
bilevel page cannot carry this fault: its paper is exactly 255 by construction.


## Verification

1. **Page count** — the PDF has exactly `issue.json`'s `pages` pages, and page
   N carries printed page N. `generate.py` slices each article's PDF out of
   this file using its `64er.pages` range, so an off-by-one here silently
   gives every article the wrong pages.
2. **The text layer is real** — extract text from a handful of pages spread
   across the issue and confirm each is non-empty and is that page's text, not
   the previous one's.

   **REAL AND PAGE-CORRECT IS THE WHOLE TEST. It is NOT expected to be clean,
   and its errors are NOT a defect to fix.** This layer is raw tesseract over
   the page image — nothing edits it, and it never sees the corrected
   transcription the editorial chain produces. On SH8601's p016 it reads
   `er C128 im professionellen` and `Spitznamenhaterauchschon` where the
   published article correctly reads `Der C 128 im professionellen` and
   `Einen Spitznamen hat er auch schon` — a lost drop cap and lost word spaces
   that were repaired in the HTML and, by design, not in the PDF.

   r000's cross-cutting rule *the PDF's text layer is a CANDIDATE SOURCE, not
   authority* is the reason: it exists to generate candidates for damaged
   words, and **is never quoted as what the print says.** So do not read a
   mangled sentence in it as a finding, do not "fix" it, and do not propose
   deriving it from the finished HTML as if the mismatch were a bug — the two
   artefacts are produced differently on purpose. The HTML is the transcription;
   the PDF is the paper, with a search aid attached.

   **2a. PAGE 1 IS THE HAND-MADE COVER — COMPARE PIXELS, NOT SHAPE.** Extract
   page 1's image and diff it against `issues/<ID>/title.png`:

   ```sh
   pdfimages -f 1 -l 1 -png "$PDF" /tmp/cover && \
     magick compare -metric MAE /tmp/cover-000.png issues/<ID>/title.png null:
   ```

   A few grey levels is JPEG error and passes; anything more is a different
   image. **"1240x1754 /DCTDecode" is NOT this check** — the machine-derived
   page has exactly that size and codec, which is precisely how SH8601's wrong
   cover passed review. Measured there: the shipped page 1 differed from the
   hand-made cover by MAE 4676 while matching the derived cache file to 2.49.
3. **Size, AND THE BUILD THAT MADE IT — these are one check, because the
   wrong build's size PASSES.** Under the 100 MB ceiling, and the delivered
   file must carry the mixed build's own fingerprint:

   ```sh
   PDF=issues/<ID>/<name>.pdf
   pdfinfo "$PDF" | grep -E '^(Producer|Pages)'
   pdfimages -list "$PDF" | awk 'NR>2{print $9}' | sort | uniq -c
   ```

   | | the deliverable | step 2's by-product |
   |---|---|---|
   | `Producer` | `tesseract 5 + guetzli + jbig2enc + pikepdf` | `GPL Ghostscript <v>` |
   | encodings | **`jbig2` AND `jpeg`** | `jpeg` only, every page |
   | PDF/A | absent (see below) | `PDF/A-3B` |

   **A jbig2 count of zero is the whole check.** The mixed build cannot
   produce a file without JBIG2 pages on any real issue, and the plain build
   cannot produce one with them.

   **MEASURED, and this is why the check exists rather than the warning
   below.** SH8608 built step 2's `scratch.pdf` — 166 pages, 98.3 MB,
   `GPL Ghostscript 10.05.1`, 166 JPEG and zero JBIG2 — and it passes
   **every other item in this Verification**: 166 pages against
   `issue.json`'s 166, a real text layer, 98.3 MB under the 100 MB ceiling,
   every page of the issue exact A4 with the Zahlkarte correctly at its own
   size, built from the page box, fresher than every master. Six checks, six
   passes, on a file the procedure above calls a by-product. The mixed build
   of the same pages that SH8606 shipped came in at **48.0 MB** — half.

   **And the ceiling is why "it fits" proves nothing.** 98.3 MB is 1.7 MB of
   margin at q84, the guetzli floor, with nothing left to give: the plain
   build does not fit an issue, it *squeaks under one* and stops being able to
   the moment a page is re-cut. Compare the arithmetic in "Run" above — 8609
   and 8610 both came out at 103 MB and did not fit at all.

   **The log does NOT distinguish the two builds**, which is the other half of
   how this happens: both scripts print the same `[search] q=NN -> N bytes`
   quality-search lines, so a plain build's log reads exactly like a mixed
   one's that happened to find no bilevel pages. The discriminators are
   `[jbig2] NNN <bytes>` lines (one per JBIG2 page, absent from a plain build)
   and the `DONE` line's `PDF/A-3B`. **Check the file, not the log.**

   **`8608` IS IN THE REPO AT 98 MB FROM THE PLAIN BUILD, AND IT IS NOT A
   PRECEDENT.** `issues/8608/` ships `GPL Ghostscript 10.07.1`, 168 JPEG, zero
   JBIG2 — because the mixed build was decided ON 8609 (2026-08-15) and 8608 is
   the monthly immediately before it. Everything this chain has built since is
   `tesseract 5 + guetzli + jbig2enc + pikepdf`: SH8601, 8609, 8610, 8611,
   8612. The ~100-104 MB `ccitt`+`jpeg` files for 8501-8607 and 8408-8412 are
   inherited scans and were never built here at all. So the corpus contains
   exactly one plain-built issue, it is the last one before the decision, and
   "another issue shipped this way" is a fact about August 1986's monthly and
   nothing else.

   **The shipped PDF is NOT PDF/A, and that is expected.** The mixed build
   ships the issue's colour-free pages as 600 dpi lossless JBIG2, and `gs`
   passes through only JPEG, so PDF/A conformance and JBIG2 cannot both hold.
   Image quality wins: MEASURED on SH8601, 48 of 152 pages carry no colour,
   and shipping those as JBIG2 costs 264 KB a page against ~620 KB for guetzli
   at a QUARTER the resolution — which buys nine quality steps on the other
   104 pages, q95 against q86. Do not "fix" this by switching to the plain
   build; a plain PDF/A build exists and is the worse artefact. **Losing PDF/A
   is therefore a POSITIVE signal here** — a delivered file that validates as
   PDF/A is the by-product, not a better build.
4. **THE DELIVERED PDF IS EXACT A4 — 210 x 297 mm, every page OF THE ISSUE.**

   **A bound-in insert that is physically smaller keeps its own size**, as an
   image and as a PDF page. SH8601's Zahlkarte (149-152) measures ~144 x 205
   mm: padding it onto A4 would fabricate 53% of the page and tell the reader
   the card is A4-sized, which it is not.

   **THIS CLAUSE IS THE SHEET VARIANT'S.** It applies where the insert is
   scanned as its OWN leaf with its own dimensions. Under the SPREAD variant
   (r005 `spread`, the monthlies) a bound-in card arrives inside a whole
   sheet side, the master is cut to the A4 window, and the bed beyond the
   card is filled white and COUNTED as unknown in the stamp ("not the sheet =
   unknown"): the page box stays A4. MEASURED on the published corpus
   (control, 2026-12-09, MediaBox): SH8601 (sheet) 148 pages at 595.3x842.0
   and its insert 149-152 at 409.6x581.5; SH11 (sheet) 180 at 595.3x842.0 and
   181-184 at 428.2x588.5; 8701 (spread) all 192 at 595.3x842.0; 8702
   (spread) all 184 at 595.3x842.0. 8703's card 003/004 ships A4 the same
   way. Giving one monthly its own insert box would make it the only one in
   the archive, and published PDFs are not re-made.

   **AND EVERY PAGE OF THAT INSERT IS THE SAME SIZE AS THE OTHERS** — check it
   in the delivered PDF, not only in the masters. SH8601's first delivery shipped
   its four Zahlkarte pages at 407.5, 408.5, 409.3 and 409.6 pt wide by 579.4,
   580.1, 581.6 and 576.9 tall: one card, four sizes, because each side was
   traced independently. Step 005b now unifies a contiguous insert run to the
   max of its own pages; a PDF whose insert pages differ from one another means
   that pass did not run. The issue's own leaves are A4; an
   insert is what it is, and its measured size is recorded in the stamp.

   ```
   600 dpi   4961 x 7016 px
   150 dpi   1240 x 1754 px      <- the size every issue's title.png already is
   ```


   That is the archive's geometry and it does not vary by issue or by sheet.
   Step 005 measures what each sheet physically is — this issue's interior
   sheets run 209.2-212.1 x 296.0-298.6 mm, the cover leaf is 223 mm wide
   with its fold flap, the Zahlkarte is 144 x 205 mm — and that measurement
   stays in the master, which is the record of the paper. **Delivery is
   uniform:** crop to the page box, then fit exact A4 — pad a sheet that
   measures short, trim the cover leaf's flap at the trimmed-page edge,
   centre an insert smaller than A4.

   Everything downstream assumes it: `issue_pdf`'s own self-check asserts
   "page still A4", `generate.py` slices article PDFs by page range, and the
   hand-made cover is 1240 x 1754 exactly because that is A4 at 150 dpi.

5. **Build from the PAGE BOX, not the canvas.** Step 005
   writes each master on a uniform canvas with the traced page anchored
   top-left and the rest fabricated paper white. That padding must NOT reach
   the PDF: crop every page to its own `page-px` box, which its stamp records.

   Two things go wrong otherwise, both MEASURED on SH8601's first build:
   every one of the 152 pages carried a fabricated white band down the right
   and along the foot; and page 1 came out 1364×1795 at 25% where the
   hand-made `title.png` is 1240×1754, so the script refused the cover
   rather than distort it and the issue shipped with the raw master as its
   cover. Cropped to the page box, page 1 reduces to 1240×1747 — the
   convention every issue's cover already uses.
6. **Freshness** — no page of the PDF predates the master it was built from.
   The masters carry their grade in a `pNNN.stamp.txt` and a PNG `tEXt`
   chunk; if a master has been re-graded since the PDF was built, the PDF is
   stale and must be rebuilt.

## Recorded in LOG.md

Which script was used, the guetzli quality the size search landed on, the
final size, and — if any page was excluded or substituted — which and why.

## THE PDF WAITS ONLY FOR `title.png` — so run the rest before it arrives

r000 says the PDF does not wait for the figures, and the cover is the only
thing it may wait on. But step 2 refuses to run without `TITLE_PNG`, and
nothing here said the hours of OCR, guetzli and classification may happen
first. They may, and they should.

**Before the owner's cover exists:** run steps 2-4 and the Verification with
`TITLE_PNG=<tmp>/title_source_150.png` into `<tmp>/trial/` — **never into
`issues/`** — and record the quality the search lands on.

**When `title.png` arrives**, all that remains is step 3 for page 001 plus one
`QMIN=QMAX=q` assembly. On SH8607 that turned a multi-hour build into about
five minutes.

**And the mixed script's own exiftool stamp is not final.** It writes
`-CreateDate="$NOW"` with no zone, so `pdfinfo` reads it two hours out; step 5
here restamps it with the offset. The script's comment calls its stamp final —
it is not.

## THE PDF IS BUILT FROM COMMITTED STREAMS, NOT COMMITTED ITSELF — the pilot

**Owner, 2026-11-21 and again 2026-12-02: the assembled PDF does not go into
the repo.** What goes in is the per-page streams exactly as this step emits
them, plus the OCR text layer; `generate.py` assembles the PDF and caches it.
SH11 is the pilot. The reason is in memory `pdfs-built-not-committed`: 138 PDF
blobs for 54 paths at ~90-100 MB each are essentially all of a 16 GB `.git`,
and the rule *published PDFs are not re-made* exists only to hold that price
down — at the cost that every correction made in the HTML never reaches the
PDF's OCR layer.

### What a rebuild actually needs, measured off this step's own scripts

`assemble_pdf.py` takes a manifest whose every row is
`<ocr_page.pdf> <kind> <image> <width> <height>`, and **swaps only the image**:
the text layer is never touched. So the complete input set for a byte-faithful
rebuild is, per page:

| | where this step leaves it | what it is |
|---|---|---|
| the text layer | `<tmp>/.ocrcache/NNN.pdf` | the one-page tesseract PDF |
| a bilevel stream | `<tmp>/.ocrcache/jbig2-t35/NNN.jb2` + `NNN.dim` | lossless JBIG2, 600 dpi, and its `w h` |
| a contone stream | `<tmp>/.ocrcache/guetzli-qQ/NNN.jpg` | 150 dpi guetzli at the chosen Q |

plus the page ORDER, and `TITLE`, `AUTHOR`, `CREATOR`, `ICC`, the chosen `Q`,
and the metadata timestamps.

### The layout, and it is `generate.py`'s contract — not a build's invention

```
issues/<ID>/pdf/
  build.json        the descriptor (below)
  ocr/NNN.pdf       the one-page OCR PDF, IMAGE STRIPPED
  img/NNN.jb2       bilevel pages
  img/NNN.jpg       contone pages
```

`build.json` carries the pages in order with each one's `kind`, stream name and
`w`/`h`; then `title`, `author`, `creator`, `icc`, `quality`, `mode`,
`bilevel_threshold`, and the tool versions (tesseract, jbig2enc, guetzli,
pikepdf, exiftool). The dims go in the descriptor rather than in 158 `.dim`
files.

**AND THE OUTPUT INTENT'S PROFILE IS COMMITTED, not resolved from a brew path.**
Both scripts used to take `ICC` from
`/opt/homebrew/Cellar/ghostscript/*/share/ghostscript/iccprofiles/srgb.icc`, a
version glob — while the repo already commits `tools/img/USWebCoatedSWOP.icc`
and `AdobeRGB1998.icc`, which are the profiles the SEPARATION uses. The
OutputIntent profile is **embedded in the PDF**, so a brew upgrade that moves or
changes it changes the output with nothing saying so, and a rebuild years from
now has no way to get the same bytes. It now lives beside the other two as
`tools/img/sRGB_ghostscript.icc` (sha256 `eddaf344…f7d5`, ghostscript 10.05.1,
2576 bytes), with the Cellar glob kept only as a fallback. `build.json` records
the profile's sha256, not a path.

The measured sizes, SH11: the usable stripped OCR set is **2.30 MB** across 184
pages against **50.78 MB** of streams — and the UNSTRIPPED tesseract PDFs are
**2.53 GB**, so the embedded 402 dpi raster is 99.9 % of them. Stripping is not
an optimisation, it is the difference between a committable set and an
impossible one. It was verified lossless by comparing `pdftotext -bbox` word
boxes on all 184 pages.

### THE STRIP IS A PLACEHOLDER, NOT A REMOVAL — and it is saved RAW

Three forms were measured on SH11 and only one works:

| form | size | outcome |
|---|---|---|
| delete the draw op and `/XObject` | 2.12 MB | **the assembler refuses it**: *"001.pdf has 0 images"* |
| placeholder `/Im1`, re-saved compressed | — | 13,310 bytes differ in 924 runs — equal VALUES, re-encoded streams and reordered dictionary keys |
| **placeholder `/Im1` (1×1 grey), saved RAW** | **2.30 MB** | **byte-identical** once the assembler is deterministic |

Raw means `compress_streams=False`, `stream_decode_level=none`, object streams
preserved — **and `deterministic_id=True` on the strip's own save as well**.
Each stripped page otherwise carries its own random trailer `/ID`, 64 bytes a
file. It never reaches the assembled PDF, so nothing downstream would notice —
but it changes the COMMITTED bytes, and therefore the cache key, on every strip.
Two strip runs are byte-identical on 184/184 pages with the flag. Determinism
has to hold at every step that writes a file the key covers, not only at the
one that writes the PDF. Re-saving compressed rewrites `/Length 220 /Filter /FlateDecode` as
`/Filter /FlateDecode /Length 220` — same values, different bytes — under
pikepdf 9.7 and 10.13 alike, so it is not a version artefact.

**The 180 KB the full removal would have saved is not worth what it costs.**
`assemble_pdf.py` swaps ONE named image and touches nothing else, and that is
exactly why *the text layer is never touched* is true of it. A page with no
image is not swappable, so the full-removal form needs the assembler to
SYNTHESISE page content — widening its job from "replace one object" to
"compose a page", on the one file whose integrity the whole OCR layer depends
on.

### AND THE ASSEMBLER MUST BE DETERMINISTIC, or none of this is true

`out.save()` without `deterministic_id=True` lets qpdf write a **random `/ID`**
into the XRef stream. MEASURED on SH11, 2026-12-02: re-running `assemble_pdf.py`
unchanged on its own as-built manifest produced the same 52,794,406 bytes with
**60 of them different**, all in the trailer `/ID`. So before this flag, **no
rebuild from any inputs could reproduce any published PDF** — the cache-key
promise above was false as written, and it was a gate on an untested claim that
found it, not a review of the code.

With the flag, unstripped and raw-stripped inputs both produce the same sha256
and a third run reproduces it. Two consequences:

- **The reference is the DETERMINISTIC build, not the file built before the
  fix.** An issue adopting the pilot is rebuilt once with the fix, and that
  rebuild is what the committed inputs reproduce. The difference is 60 bytes of
  `/ID`: nothing a reader or a reviewer sees, so it does not re-open a review.
- The step-5 `exiftool` stamp is still `date -r` on the output's own mtime, so
  **the build records the timestamp it stamped** in `build.json` and the rebuild
  re-stamps that value. Determinism of the assembly and determinism of the
  metadata are two separate fixes; this is the second.
- **AND THE STAMP IS TWO PASSES, WHICH MUST BE REPLAYED IN ORDER.** `exiftool`
  bumps the second element of `/ID` once per pass, so the stamped file is
  reproduced only by the script's own pass (no zone) followed by step 5's — one
  pass alone lands one byte short of the file on disk. `build.json` therefore
  records **both passes' exact argument lists**, not just the timestamp. Found
  on SH11 while reproducing the reference from `pdf/` alone; a descriptor
  carrying only the timestamp would have reproduced the assembly and failed on
  the metadata, which is the harder failure to read.

**STRIP THE IMAGE FROM THE OCR PDF BEFORE COMMITTING IT.** `tesseract … pdf`
embeds the 402 dpi raster it read, and assembly throws that raster away — so
committing it would commit the page image twice, once in a form nothing uses.
Stripping is lossless for the text layer and needs no re-OCR, which matters
because re-OCR'ing is exactly what *RE-CUTTING A PAGE MEANS RE-OCR'ING IT*
warns costs a page's geometry. **Measure the stripped set before adopting this
layout**: if it is not far smaller than the streams it sits beside, say so
rather than committing it, and bring the number back.

### The tools, and they live in the repo

SH11's pilot proved all of the above with two scripts kept in its `<tmp>`,
and the sweep took both: the next issue to adopt the layout (8703) found
neither and had to rebuild the strip from this text (HARVEST, 8703,
2026-12-09). They now live beside the assembler, each with its checks inside
and a plant that fails it:

```sh
# strip: placeholder form, saved raw, deterministic; checks shape, the
# pdftotext -bbox word boxes against the source, and a byte-identical re-strip
tools/img/issue_pdf/strip_ocr_pdf.py <tmp>/masters600/.ocrcache issues/<ID>/pdf/ocr 001 002 ...
#   STRIP_PLANT=shape|text|det  must EXIT 1
# rebuild from issues/<ID>/pdf/ ALONE: ICC sha, assembly sha, both stamp passes
# in order, stamped sha -- against build.json's reference
tools/img/issue_pdf/rebuild_from_repo.py issues/<ID> <scratch>/out.pdf
#   REBUILD_PLANT=stream|stamp  must EXIT 1
```

MEASURED 2026-12-09: `rebuild_from_repo.py issues/SH11` reproduces the
published file from its 369 committed files (assembled `293f861d…a8ed`,
stamped `ef8b49de…cd35`), and `issues/8703` likewise (`90cdf483…b252`,
`8d92ff54…b94b`); both plants red on SH11. 8703's stripped set: 2,444,251
bytes for 192 pages, against 95,620,982 bytes of streams.

### The cache key, and why the timestamp is part of it

`generate.py` keys its existing cache at `generate.py:1712` on
`sha1(<input>) + <output basename>`. The new key is a sha1 over `build.json`
and every file it names, in the descriptor's order. A page changing changes one
stream, which changes the key, which rebuilds — which is the behaviour this
step already demands of its own caches (*CACHED ON FRESHNESS, NOT ON
EXISTENCE*, measured on SH09 p111, where a plain rebuild re-shipped a pen note
the repair had removed).

**But this script's metadata stamp is `date -r "$OUT"` — the output file's own
mtime — so a rebuild cannot reproduce it.** The descriptor therefore records
the timestamp that was stamped, and the rebuild stamps THAT, not `now`.
Otherwise every rebuild differs in its metadata from the issue that was
reviewed, and the owner's *"yes ok"* to rebuilt PDFs changing bytes was about
encoder drift, not about the file silently re-dating itself on every site
build.

### What this does NOT license

A retrofit of the 53 published issues, or a rewrite of git history. Each is its
own decision needing its own argument (memory
`published-pdfs-are-not-remade`, still true today). The pilot is the current
issue and nothing else.

## THE COVER CACHE IS KEYED ON TIME, AND TIME DOES NOT SAY WHAT AN IMAGE HOLDS

`make_issue_pdf.sh:138` invalidates page 1 with `"$TITLE_PNG" -nt
"$CACHE/${n}_150.png"` — a MODIFICATION-TIME comparison. It was put there for a
real failure (a cover retouched after the last build never reaching the PDF,
because the cache was keyed on existence alone), and it fixes that one. It does
not fix the mirror case: **a cache that is NEWER can still hold the WRONG
image**, and then the test says nothing at all.

Two things make that reachable rather than theoretical:

- **`:50` defaults `TITLE_PNG` to `$IN/title.png`, the SCANS directory**, while
  the issue's real cover lives in the repo at `issues/<ID>/title.png`. The
  branch below it guards the cover being ABSENT (and exits, correctly — *A
  MISSING COVER IS AN ERROR, NOT A DEFAULT*, measured on SH8601). Nothing
  guards the variable pointing at a DIFFERENT file than the cover the issue
  just accepted.
- Any later run of step 2 rewrites `NNN_150.png` for every page. Page 1 is only
  spared by the `-nt` test, so the cover's survival depends on an ordering
  between two files that different steps touch for different reasons.

**SH11, 2026-12-02, as the builder reported it:** `title.png` was placed at
11:16 and a step-2 run at 11:33 left `001_150.png` holding the derived page
rather than the owner's cover. The cache was newer and wrong, the `-nt` test
could not fire, and the ONLY thing that caught it was the mixed build's pixel
comparison at `make_issue_pdf_mixed.sh:181`, which refused at 22.93 grey
levels. A hand refresh fixed it. Without that second net the PDF would have
shipped the old cover with the owner's retouch silently absent — and every
verification would have passed, because the page would be the right size, the
right codec and the right dpi.

**So compare CONTENT, not time.** Store the sha256 of `TITLE_PNG` beside
`001_150.png` and rebuild page 1 when it differs; or simply always regenerate
page 1 from `TITLE_PNG`, which is one 1240×1754 page and costs nothing beside a
184-page build. Keep the pixel refusal either way: it is the only check here
that looks at what is actually in the file, and it is the one that worked.

**And the general form, because this is the second time:** `RE-CUTTING A PAGE
MEANS RE-OCR'ING IT` and `CACHED ON FRESHNESS, NOT ON EXISTENCE` both came from
caches that were confidently stale. Freshness was the fix for existence; it is
not the end of the series. A cache whose key cannot distinguish two different
contents of the same path will eventually be asked to.
