# 150 — Place image figures into article HTML

**Applies to:** all — every issue has figures to place. The Vorschau-teaser section is one rubric's placement convention, inert when the issue has no Vorschau.

**Goal:** turn every loose `<page>-<n><suffix>.png` (and `title.png` if
unhandled elsewhere) in the issue directory into a `<figure>` or
`<img class="inline">` inside the article it belongs to. Captions are
verbatim from the print scan; alt text is a short German visual
description.

## FIRST: capture the printed captions, while the OCR still exists

A caption belonging to a figure nobody has cut yet is in no HTML file. It lives
only in the OCR intermediates, and those go when `<tmp>` is swept — MEASURED
across the corpus, exactly ONE issue still has them, the one being built. 8611
had **74** printed `Bild`/`Tabelle`/`Listing` captions in that position. Lose
them and they must be read off the masters again, one page at a time.

So before anything else here, and before any sweep:

```bash
$PY tools/img/scan2ocr/rules/r150_figure_captions.py issues/<YYMM> --write
```

It writes `issues/<YYMM>/figure_captions.txt` (`page<TAB>status<TAB>caption`)
next to the articles, where it survives the sweep, and r150's later re-run has
the text without touching a master. `status` is `IN_HTML`, `ABSENT` (no figure
yet) or `TRUNCATED`. **`IN_HTML` means "present as a `<figcaption>` in THIS
PAGE'S OWN ARTICLE"** — the match is against figcaptions only, scoped by
`64er.pages`, because matching the whole article text made a caption "present"
when the prose merely mentioned the figure, and matching issue-wide let a bare
`Bild 5.` on p106 find a `Bild 5. …` in any of four other SH8605 articles.

**AND IT IS A LEAD, NOT THE WORKLIST.** The extractor takes its candidates from
the block index, so **a caption the layout analysis folded into a figure or box
region never reaches it at all**. MEASURED on SH8605's hand-over survey (every
editorial page at 20 %, 600 dpi where needed): **39 printed captions are missing
from `figure_captions.txt` altogether** — 6 ×6, 20 ×2, 30 ×2, 40, 69, 77 ×8,
90, 101 ×4, 111, 149 ×10, 164 ×3. They have a shape in common: the caption is
printed INSIDE the frame or on the tinted ground, e.g. 40 p57 *"Bild 3. Ein
Programm-Ablaufplan"* inside a grey flowchart frame, 164 p175 *"Bild 3. Ein
normales Diskettendirectory"* inside the framed screenshot, 30 p37 *"Bild 15"*
inside a shared print-sample frame, and 149's sprite captions set two to a
frame.

**So the worklist comes from LOOKING AT EVERY EDITORIAL PAGE**, with this file
as a cross-check — not the other way round. A build that trusted the file would
have handed the owner a worklist missing about a quarter of the figures.

**AND NO PAGE GOES ON THE WORKLIST WHILE ITS GRADE IS STILL IN QUESTION.** The
owner cuts his crops out of `sheets600/NNN.png`, so a worklist row is an
instruction to cut *those* pixels. If the page is re-graded afterwards, the
crop he already cut came off the old grade and nothing will ever say so — the
PNG looks fine, it is simply made of different paper from the page around it.
MEASURED on SH09: p031 was graded with no paper-yellowing correction at all
(r005 check 7g, HARVEST 40), and worklist row 25 told the owner to cut figure
`30-0b` from `sheets600/031.png`. Cut before the re-grade, that figure carries
a +14.6 DN R−B edge cast the rest of the issue does not. Cut after, it matches.

So before the worklist is handed over, and again before any row is re-issued:
no page on it may have an open re-grade, an unruled `NOT APPLIED` stamp, or a
pending `reviewed/` override. If one does, either settle it first or mark the
row `HOLD — <why>` and tell the owner in the same breath, so he cuts the other
rows and leaves that one. **The cheapest moment to catch this is before he
picks up the knife; the most expensive is after the figure is placed, because
by then it is one PNG among forty and nothing distinguishes it.**

In the other direction the file carries spurious ROWS, which cost a line and
nothing more: a prose mention `(Bild 5)` or a DATA line `BILD 7` opens like a
caption and becomes a candidate. Read the row, not the count.

### AN UNCUT FIGURE HAS EXACTLY TWO ARTEFACTS, AND NEITHER IS IN THE HTML

A figure the owner has not cut yet produces **the worklist row and the
placement plan, and nothing else**: `<tmp>/crop_worklist.txt` and
`<tmp>/r150/placement_plan.txt`. It never produces a placeholder in the HTML --
not an empty `<figure>`, not a comment, not an `<img>` pointing at a file that
does not exist. A placeholder is indistinguishable from a placed figure to
every step after this one, and the one thing it is guaranteed to do is ship.

MEASURED on SH10: r000 says "every unplaced figure is a TODO" and this rule
placed only delivered PNGs, so the step had no stated shape for the gap between
them and stopped to ask. The stop was right and the rule was what cost it; the
answer is one sentence long and it is now above.

### AND THE SERIES RULE IS r160'S, APPLIED AT WORKLIST TIME

r160 says a numbered series is **all typeset or all cropped**. That is a
decision about the worklist, not about the typesetting, so it is made HERE:
**one cropped member puts the whole series on the list.** A series is the print
labelling, not the prose's -- `Teil N` on the page and `Plan N` in the text are
one series, anchored at the first text that names the whole set (84-x1..x4 on
SH10).

MEASURED on SH10: the worklist excluded the typeset members of four series (10,
71, 101, 126). The conflict was invisible until r160 had typeset them, and by
then the owner was already cutting -- a supplement of 8 rows, plus 2 for the
TEDMON dumps, handed over mid-knife. The check costs one pass over the worklist
before it is handed over: for every row, is any other member of its series
missing from the list?

### THE page -> Bild MAP IS DERIVABLE. DO NOT HAND-KEEP IT.

The block index already answers it, per page, in one line:

```bash
grep -ohE '\bBild [0-9]+[a-z]?\.' <OUT_DIR>/blocks/pNNN.txt
```

Run it per page and the map falls out. It misses exactly the captions set
INSIDE a frame — the ones listed above, which the worklist documents as folded
away — so the gaps are known, small and already written down.

**MEASURED on SH8606, which is why this is here.** The pre-150 survey wrote
`73-1..3` on p74 as *Bild 5/6/7* and `73-4..6` on p76 as *Bild 1/2/3*, because
it assumed delivery order equals page order. It does not: the magazine prints
**Bild 5-7 on p74, BEFORE Bild 1-3 on p76**. The delivered PNGs, the printed
pages 074/076/077 and the shipped `<figcaption>`s all agree that file number =
Bild number, so **the HTML was never wrong — only the worklist was**, and the
one-line grep above would have caught it the day it was written.

**AND A WORKLIST CORRECTION REWRITES THE ROW. It never appends a footnote.**
Step 150 DID notice this one (`73-5 earth = Bild 5`) and added a correction
line below the table while leaving the wrong rows standing. Four days later
control built the owner's croplist from that table and walked straight into the
same swap. A note under a table is not a correction; it is a second claim, and
the reader who needs it is the one who did not scroll. Fix the row.

## TWO ARTICLES CAN SHARE A START PAGE — the second one's lead image is `-00`

Figure files are `<article-start-page>-<n>.png`, so two articles beginning on
the same page collide on the prefix. The corpus already answers this: the
SECOND article's lead image takes **`-00`**, and `-0` stays with the first.

MEASURED: 15 `-00.png` files across the corpus. Page 8 carries a trade-show
report beside the editorial in 8503, 8508 and 8603, and in every one the report
owns `8-00.png` while the editorial keeps `8-0.png`. The same pairing gives
`52-00` in 8512, 8601, 8602, 8603, 8605, 8608 and 8611.

Precedent renders it as a lead image, not a captioned figure:
`<img src="8-00.png" alt="">`, no `<figcaption>`. r150's alt-text check already
tolerates the name (`-0[0-9a]*`).

So do not renumber a figure into the neighbouring article's sequence, and do
not read a `9-0.png` as belonging to a page-9 article when no article starts on
page 9 — it is the second page-8 article's lead image and belongs at `8-00`.

### `-00` covers the LEAD IMAGE only; four shapes have no name

Each of these came up on SH8603 and had to be settled by hand:

| shape | name | why |
|---|---|---|
| a second article's **table** | `<page>-00t<n>` | `-t<n>` is the table series, and `-00` marks the second article; compose them in that order |
| an **unnumbered** printed "Tabelle." | `<page>-t0` | `t0` for the table the print does not number, so a later numbered one still starts at `t1`. r160's prose may call it "Tabelle 1"; the FILE follows the print |
| a whole **screen-output** crop | `<page>-s<n>` | not a Bild, not a Tabelle, not a listing — a photograph of the screen standing in for text nobody can set |
| a figure printed on the page **BEFORE** its article starts | `<its own article's start page>-<n>` | SH8603's p76 carries Bild 1 and Bild 2 for the article that starts on 77a. The figure belongs to the ARTICLE, so the prefix is the article's start page, not the page the ink is on |

That last one is the only one that changes an existing convention, and it has
to: a figure named for the page it was printed on would land in the
Checksummer's sequence and be placed in the wrong article.

**Four more from SH8604**, same rule: the name follows the print, and it is
lowercase because Verification 1 matches `[0-9]+-[0-9a-z_]+\.png` and the
corpus has **0** PNG names with a capital in them.

> **ERRATUM, 2026-10-07.** This table first gave the unnumbered-picture case as
> `<page>-p<n>`, taken from SH8604's errata *proposal* and codified without
> checking the corpus. **The corpus has 0 `-p<n>` names and 36 `-x` ones**, and
> `-x` already meant exactly this. The rows below are the measured convention.
> A naming rule is settled by counting the corpus, not by adopting the
> suggestion that surfaced it.
>
> **And then counted twice.** The first count found 27 and reported the two
> forms below it; it missed the 9 `-x<n>` names entirely, because the regexes
> looked for `-x` and `-<n>x` and the third form puts the digit AFTER the x.
> Found by SH8605 when a rule built on the short count told it to invent a
> pairing that its page did not have. **A count that drives a rule is only as
> good as the pattern you counted with** — enumerate what is actually there
> (`ls | grep -E '\-[0-9a-z]*x[0-9a-z]*\.'`) before concluding a form does
> not exist.

| shape | name | why |
|---|---|---|
| an **uncaptioned boxed table** | `<page>-ta`, `-tb`, … | it is a table, so it joins the `t` series, but it has no printed number to take — letters keep it out of the numbered run |
| an **unnumbered figure, standalone** | `<page>-x` | **`-x` means it lacks a printed number** (owner, 2026-10-07), and it is not a lead or author image, which take `-0` / `-00`. 6 in the corpus |
| an **unnumbered figure belonging with Bild n** | `<page>-<n>x` | the same, where the figure sits with a numbered one. 21 in the corpus, and **all 21 have a plain `<page>-<n>` sibling** — that pairing is what the form means |
| **SEVERAL unnumbered standalone figures** in one article | `<page>-x<n>`, numbered in page order | 9 in the corpus — `8511/9-x1 … 9-x6` in *9 Aktuell*, `8510/126-x1 … 126-x3` in *Dem Klang auf der Spur (Teil 9)* — and every one is placed in its article's HTML. Use this, not `-<n>x`, when the figures sit with NO numbered Bild: `-<n>x` would invent a pairing the page does not have |
| a numbered Bild the owner has **already typeset** | no file — listed `typeset` in the worklist | owner-crop-wins in reverse: where the typeset version is the delivered one, there is no PNG, and the worklist says so rather than leaving a gap that reads as a lost image |

**And `-t0` is the rule, not `-t1`.** SH8603's worklist HEADER says an
unnumbered "Tabelle." takes `-t1`; the table above says `-t0`, and the table
is right — `t0` leaves `t1` free for the first table the print does actually
number. A worklist header copied from a previous issue carries the wrong name
with it; write the header from this rule, not from the last issue's file.

### A SECOND PRINTED UNIT OF ONE ARTICLE RESTARTS AT BILD 1 — `<start>-00<n>`

The magazine prints some articles in two units: a review, then its
*Anwendung des Monats* or listing half later in the issue under an `<h2>`
repeating the headline, with **its own Bild numbering starting again at 1**.
One article, one `64er.pages`, two series — and the second one collides with
the first file for file.

It takes the `-00` marker, in front of the printed number:
`52-001`, `52-002`, `52-003a`, `52-003b` for the second unit's Bild 1, 2, 3a
and 3b (8702, *Nie wieder Probleme mit Kurvendiskussionen*, p52 + p64-71).

Three reasons, in order:

- **`-00` already means "the second thing at this prefix"** — the second
  article sharing a start page, SH8605's second cartoon — and the table above
  composes it with a series exactly this way for `-00t<n>`.
- **The prefix must stay the article's start page.** Placement resolves a
  figure by finding the article whose `64er.pages` STARTS with the major
  number, so naming the second unit's figures for the page they are printed
  on (`64-1`) leaves them unplaceable: no article starts on 64.
- **The printed number stays visible.** Continuing the first series instead
  (Bild 1 of the second unit as `52-8`) would make the file disagree with the
  caption the page prints, and the caption is what a reader checks against.

**It does not collide with the zero chain.** `-0`, `-00`, `-000` are all
zeros; a name with a non-zero digit after the zeros is a numbered figure of
the second unit. If a second unit ever reaches Bild 10, write `52-0010` and
record it here — at which point the chain and the number do start to look
alike, and the next rule will have to separate them.

### A FORM PRINTED ACROSS TWO PAGES — offer `-xa`/`-xb`, accept one tall image

An order form, a questionnaire or a coupon that runs over two pages is offered
in the worklist as `<page>-xa` and `<page>-xb`, one region per page, because
that is what the crop tool can cut. **The owner may return a single tall
image** instead — 8701's did — and that is the better artefact where the form
reads as one. It then takes the plain `<page>-x` name and the worklist row is
annotated, because owner-crop-wins: a delivered crop replaces the plan, and
the plan is not re-imposed on it.

### A crop that covers SEVERAL Bild numbers is ONE figure

A single cut frame holding more than one numbered Bild is named for all of
them — `10-6abc.png`, and SH8601's `26-5_9.png` — and it becomes **one
`<figure>`, at the FIRST member's printed position, with each printed caption
on its own line** (`<br>`-separated inside the one `<figcaption>`). Not one
figure per number: there is one image.

**AND IT STAYS ONE FILE EVEN WHEN THE FRAME HAS A RULE DOWN THE MIDDLE.** Owner
on SH8608's `10-1_2.png`, 2026-10-17: *"the two in one will need to stay
combined"* — Bild 1 and Bild 2 of the Basic-Kurs, set in one frame split by a
vertical rule, with the two captions side by side beneath it. This reversed an
earlier ruling the same day for two separate files; the later word governs, and
the earlier one is not evidence of a convention.

**Mind what `_` means elsewhere in the corpus before reading a digit off it.**
There are 3 underscore names in 4001 PNGs. `26-5_9` is this form — and its own
digits do not describe its contents, since it carries Bild 9 and Bild 6. The
other two, `36-4_1` and `36-4_2`, are **the same Bild 4 in SH8501's two
Auflagen** — the whole figure twice, not a part of it — placed as
`old_edition` / `new_edition` inside a single `<figure>`, the same mechanism
that sets *Warum ein Sonderheft?* against *Warum eine zweite Auflage?* in that
issue's editorial. So the separator alone does not tell you which case you have
— read the captions.

> **ERRATUM, 2026-11-06.** This paragraph said those two were *"two halves of
> one numbered figure"*, which made `_` look like the corpus form for a picture
> that arrives in two cuts. It is not. Both files are the complete directory
> listing of Bild 4, at 4497x2684 and 2211x1345 px, one per print run. **Nothing
> in the corpus split a picture until SH09 had to** — the section below is that
> case, and it was written by checking this precedent rather than citing it.

### ONE PICTURE ACROSS THE PAGE TURN IS TWO CUTS, `-a` AND `-b`

A cut comes out of one `sheets600` page, so **a picture that crosses the page
turn cannot be one crop.** Its halves are on two sheets, each with its own trim
and its own skew, and the binding has eaten whatever ran through the gutter;
joining them would be our reconstruction of the picture rather than the plate.
Two cuts, in reading order — `<page>-<n>a` and `<page>-<n>b`, both named for the
page the FIRST half is on — and each is placed as its own `<figure>`, adjacent,
the way `56-0a/b/c` are.

MEASURED on SH09, 2026-11-06: `30-0a` (p30) and `30-0b` (p31) are the halves of
one cut-out colour photograph — a diskette and a red arrow pointing into the
slot of a 1541 whose opened body carries on across the turn. Both bleed to
their trim. It is the lead picture of *In die Geheimnisse der Floppy
eingetaucht*.

**AND THIS DOES NOT REVERSE THE TABLE CASE.** *A table printed across two pages
is ONE crop* still holds, and the difference is checkable rather than a matter
of kind: **ask whether the two halves can be butted without inventing a pixel.**
A table's rows continue and the paper destroyed no part of them, so yes — one
crop. A photograph across the gutter, no — two.

**`-a`/`-b` ALREADY MEANT THIS, AND IT MEANS SOMETHING ELSE TOO.** SH8608's
`56-0a/b/c` are three separate computers in one lead slot; SH09's `6-1a`/`6-1b`
are two photographs under one printed caption. The letter does not mean *half
of*: it means **one of several cuts belonging to one printed unit, in reading
order**, and both shapes are that. So the worklist's last column says WHICH —
SH09's reads *"one picture in two cuts because it is on two sheets"* — because
the letters cannot carry it and the next build reads the row, not this rule.

### A TABLE IS TYPESET. A CROP IS FOR A PICTURE. DO NOT ASK.

*Owner crop wins* is a rule about **precedence where both exist**. It is NOT a
rule about which to make. Read as a preference it inverts the owner's standing
position, and on 8703 it did:

> **8703, 2026-12-04.** Control put two market tables to the owner as
> "crop or searchable HTML", with CROP marked as the recommendation, because
> *owner crop wins* says a delivered PNG replaces a typeset table. He answered
> *"of course html. i have no idea why you asked. its a table!"* and, on the
> second, *"same. why would you do it otherwise?"*

The distinction was already in the issue, in both directions, before the
question was asked: **8703/94 carries a 689-row Gesamtinhaltsverzeichnis
typeset**, and the printed computer output at 77 and 171 — screen dumps,
directory listings, printer hardcopies — **is cut as pictures**. Size and page
count do not enter into it: a ~250-row table over three pages is still a table.

So:

* **A table is TYPESET**, whatever its size or how many pages it spans.
* **A crop is for a PICTURE** — photographs, drawings, diagrams, and printed
  computer output (screen dumps, hardcopies, directory printouts), which are
  pictures OF text and not text.
* **A delivered PNG replaces a typeset version WHERE BOTH EXIST.** That is all
  *owner crop wins* says. It never argues for making the image instead.

**Do not put this to the owner.** Two of 8703's three owner questions were this
one, and both had an answer derivable from the corpus. A table on the crop
worklist is a worklist error, not a question — take it off and typeset it.

### PROSE PRINTED INSIDE A CUT FRAME GOES WITH THE CROP

*Owner crop wins* named tables and listings. It covers **any text the crop's
frame contains**: where the owner's PNG includes a line of prose — SH8604's
p33 box line — the HTML does not also carry that line as a paragraph. One
or the other, never both, and the delivered crop is the one.

### A CROP THAT CONTAINS ITS OWN PRINTED CAPTION GOES BACK FOR A RE-CUT

SH8604's `10-2` and `81-1` include the printed "Bild N. …" line inside the
frame, so the page shows the caption twice — once as pixels, once as the
`<figcaption>`. Do not drop the `<figcaption>` to compensate: it is the
accessible and searchable copy. Report it to the owner as a re-cut (SH8603's
`31-3` is the precedent), and leave the figure in place meanwhile.

**THE REMEDY ASSUMES A RE-CUT EXISTS, AND SOMETIMES IT DOES NOT.** This section
and *PROSE PRINTED INSIDE A CUT FRAME GOES WITH THE CROP* were written for the
same shape from opposite sides and met a case neither covers: a caption SET
INSIDE the figure's own frame, as part of its composition. MEASURED on 8702's
`22-4` — "**Bild 4.** Aufbau- und Zugriffsschema einer Index-sequentiellen
Datei" is printed in bold in the lower-left of the yellow panel, inside the
frame rule, with the diagram laid out around it. There is no cut that removes
it and leaves the figure.

**The test is whether the caption can be removed without cutting into the
figure's frame or its artwork:**

- **It can** — it sits below the bottom rule, or beside the frame, and a loose
  cut swept it in. Re-cut at the rule, caption out, `<figcaption>` as usual.
  8702's `83-1` is this case and was cut correctly.
- **It cannot** — it is inside the frame, part of the composition. Builds up
  to SH11 kept it in the pixels and wrote the `<figcaption>` as well, on the
  reasoning that the figcaption is the accessible and searchable copy and
  dropping it trades a real loss for a cosmetic one.

**OWNER, 2026-11-29, REVERSED THE SECOND BRANCH: THE CAPTION COMES OUT OF THE
CROP IN EVERY CASE.** On SH11's `37-1` and `37-3` the "Bild N. …" block is set
in the top right of a grey panel, with the Y axis running to the panel's top
edge, so no cut reaches it — *"37-1.png and 3 needs caption overpainted"*. On
`37-2`, the same series, the caption sits in a clear band below the ellipse —
*"37-2 needs caption cropped"*. And *"and more. fix rest consistently"*: the
ruling is the whole set's, not those three crops'.

So the test above still sorts the cases, but both branches now end with the
caption gone, and the geometry only picks the instrument:

| the caption sits … | remedy |
|---|---|
| in a band at an edge, no artwork beside it | **cut it off** at the rule or the panel edge |
| inside the frame, artwork beside or above it | **overpaint it** with its own ground, the crop's boundary unchanged |

**Prefer the cut — it invents nothing.** Overpaint only where a cut would eat
the frame or the artwork. When overpainting, sample the ground from the panel
next to the caption instead of filling with a nominal white or grey: these are
halftone tints, and a flat fill shows as a patch at any reproduction size.
Leave the crop's boundary where it was; an overpaint is not a re-cut, and the
figure's extent must not move.

**AND A SHIFTED COPY OF THE GROUND IS NOT ENOUGH — QUILT IT.** MEASURED on
SH11's `37-1`, 2026-11-29: the first attempt copied clean ground displaced by
whole multiples of the screen period (14 px, found by autocorrelation), which
is the textbook way to keep a halftone in phase. It left visible seams and
moiré bands at 100 %. The screen here is about **7 px at 600 dpi**, close to
the scan's own aliasing limit, so no single shift holds its phase across a
box.

What works is **image quilting**: fill the rectangle in 40 px tiles, and for
each tile choose, among random clean source patches, the one whose 6 px
overlap ring best matches what is already placed. **Restrict "clean" to the
box's own tone** — a 15 px local mean within 10 of the ground around the box —
or the white inside a drawn circle qualifies as source and shows as a pale
blotch.

Verify the same way every time: **the painted crop must differ from the master
only inside the rectangles the log says were painted.** A diff against the
master is the whole test, and it is cheap.

The `<figcaption>` is written either way. That was never in question — and
this ruling is the reason it is now the ONLY copy of the caption on the page,
which is what the old branch was trying to avoid losing.

**SCOPE: the crops a build is cutting.** A published issue is not re-cut for
this ruling; it reached us while SH11's first cut was under review, and
nothing says to go back over the shipped sets. 8702's `22-4`, the measured
case that wrote the old branch, is the one to revisit first if the owner ever
extends it.

So *prose inside a cut frame goes with the crop* governs the PIXELS, and it
does not license dropping the figcaption — that sentence is about prose the
HTML would otherwise carry as a `<p>`. **A printed caption is never that
prose**, however it is set, and after this ruling it is never in the crop.

**AND THE OPPOSITE EDGE MATTERS TOO: A LEAD CROP THAT STOPS JUST ABOVE A BAND
OF DISPLAY TYPE.** A crop cut tight to the artwork's frame excludes whatever
is set beneath it, and what is set beneath an opening illustration is often
part of the headline. Reversed type on a black or tinted band is the case to
watch, because OCR returns no block for it either — so the words are in
neither the image nor the text, and nothing downstream can miss something that
is not there.

MEASURED on SH8608's p94, 2026-10-17: `94-0` ends at the drawing's frame, and
immediately below it the page prints **"Text-Manager"** in white on a grey
band, above the headline *"Briefe schreiben leichtgemacht"*. The article
shipped without the prefix; the owner found it by reading the page.

**So when a lead crop's lower edge sits on a band or a tint, read what is in
that band and check it is in the `<h1>`** — see r080, *THE HEADLINE CAN BE SET
INSIDE THE LEAD PHOTO*, which also gives the separator to join it with.

## NEVER LEAVE AN ORPHAN AT THE END — place it where it fits best

**Owner, 2026-10-06:** *"could not be placed so it's at the end. it's clearly
part of a series … place it somewhere between 2 and 4. same rule should apply
to images. dont have orphans at the very end, place them where they fit
best."*

An element whose print position cannot be determined — a table the OCR never
anchored, a figure whose callout is missing, a listing the text never names —
does **not** go to the bottom of the article. The bottom is not a neutral
place to put something: it reads as the article's conclusion, it lands after
the byline's closing run, and a reader meets it with no context at all.

**Place it where it fits best, and a numbered series tells you exactly where.**
SH8604's *Künstliche Intelligenz* shipped its tables as **1, 2, 4, 5, 6 … 3**,
with Tabelle 3 stranded after Listing 4 at the very end. It belongs between
Tabelle 2 and Tabelle 4. Where there is no series, use the first text that
mentions it; where nothing mentions it, use the printed page's own order.

This applies to **images, tables and listings alike** — r130 and r160 place
the other two and the rule is the same.

### The check: a series whose LAST member is not its highest

Plain ascending order is NOT the test and must not be made one. Magazine
layout floats figures out of numeric sequence as a matter of course:
MEASURED over the corpus, **34 articles** carry an out-of-order series, nearly
all of them correct — 8404's *Commodore Drucker* runs 1-5, 11-14, 6-10
because that is how the pages fall.

The orphan signature is narrower: **the last member of the series in document
order is not the highest-numbered, and nothing but markup follows it.** That
finds 10 articles corpus-wide.

```bash
$PY - issues/<ID> <<'PYEOF'
import glob, io, os, re, sys
sys.path.insert(0, 'tools/img/scan2ocr/rules')
import r000_reviewed as R
items = []
for f in sorted(glob.glob(os.path.join(sys.argv[1], '*.html'))):
    s = io.open(f, encoding='utf-8').read()
    i = s.find('<article')
    b = s[i:s.rfind('</article>')] if i >= 0 else s
    for kind in ('Bild', 'Tabelle', 'Listing'):
        ms = [(m.start(), int(m.group(1))) for m in
              re.finditer(r'<figcaption[^>]*>(?:<[^>]+>)*\s*%s\s*(\d+)' % kind, b)]
        if len(ms) < 3:
            continue
        nums = [n for _, n in ms]
        pos, last = ms[-1]
        tail = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', b[pos:])).strip()
        if last == max(nums) or len(tail) >= 400:
            continue
        # THE WHOLE TRAILING RUN, not just the last member.  Reporting only the
        # last one made this a THREE-ROUND check on SH8604's article 10, whose
        # listings ran 1-15, 17-22, 25, 26, 16, 23, 24: it named 24, and 23 and
        # 16 only became "last" after each fix.  The run is the maximal suffix
        # every member of which is below the highest number seen before it.
        k = len(nums)
        while k > 1 and nums[k - 1] < max(nums[:k - 1]):
            k -= 1
        run = nums[k:]
        items.append('%s: %s %s at the end; the series reaches %d before them'
                     % (os.path.basename(f), kind,
                        ', '.join(str(n) for n in run), max(nums[:k])))
new = R.delta(sys.argv[1], 'orphan-at-end', items)
R.report('series ending on a non-highest member', new, len(items),
         sys.argv[1], 'orphan-at-end')
PYEOF
```

A hit is a LOOK: the print may genuinely end on a lower-numbered figure. Read
the page, place it, and record the ones that are right.

## A 1-BIT CROP THAT IS MOSTLY BLACK IS A THRESHOLDING FAILURE

SH8604 shipped 29 figures whose printed halftone screen had been thresholded
into near-solid noise — *58-4* was **89.8 % black**, three legible boxes on a
black field where the page has a full diagram with `VG$=`, `BE$=`, a NIMM
cascade and `GEFUNDEN!→`. The owner re-cut all 29; the new set's maximum is
12.0 %.

**Nothing in the chain noticed.** r150's set check counts files against
references, r310 checks markup, and no gate asks whether a figure is legible
— so 9 crops above 50 % black and 11 above 40 % passed everything.

```bash
# black fraction of every placed 1-bit crop.  Photos are exempt: a dark lead
# photo is legitimately dark.  MEASURED on SH8604 after the re-cut: the only
# crops above 15 % are the lead photos and 10-5 (21.6 %, CHR$ grids, genuine).
$PY - issues/<ID> <<'PYEOF'
import glob, os, sys
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
for f in sorted(glob.glob(os.path.join(sys.argv[1], '*.png'))):
    im = Image.open(f)
    # MODE 1 AND P ONLY.  A greyscale (L) crop is a PHOTO and was never
    # thresholded, so it is legitimately dark: including L flagged exactly
    # SH8604's six lead photos at 71.6-96.5 % and not one line figure, which
    # is the check inverted.  "Photos are exempt" has to be in the code, not
    # only in the prose.
    if im.mode not in ('1', 'P'):
        continue
    a = np.asarray(im.convert('L')) < 128
    frac = 100.0 * a.mean()
    if frac > 40:
        print('  %-16s %5.1f%% black -- look at it at display size' %
              (os.path.basename(f), frac))
PYEOF
```

**It can only flag, never reject** — a solid-black design element and a
crushed halftone measure the same. State the threshold whenever you quote a
figure: grey converted, cut at 128.

**Bilevel and palette crops only.** A greyscale crop is a photograph and was
never thresholded, so darkness there means nothing: with mode `L` included the
check flagged SH8604's six lead photos at **71.6–96.5 %** and not a single
line figure — precisely inverted. MEASURED after that fix: 40 bilevel/palette
crops, **none above 40 %**, the highest being `10-5` at 21.6 % (the CHR$
grids).

### A figure's page must be inside its article's `64er.pages`, and at 150 it often is not

r150's mapping assumes it is. On SH8603, 080 had left the ranges short for
article 31 (p38), 47 (p48), 58 (p59) and most of the game-listing pages,
because a listing-only page carries no headline for 080 to see.

**r320's page-coverage half is the check that catches this, and it runs at the
END — after 130, 150 and 160 have all depended on the ranges.** Run that half
immediately after 080 instead. It needs nothing but the HTML and the page
count, so there is no reason it has to wait, and fixing a range at 080 costs a
meta edit where fixing it at 320 costs re-placing figures.

**And when you add an article on a page another article already claims, do NOT
reduce that article's `64er.pages`.** Sharing a page is normal; the other
article probably prints there too. Look at the page first. 8611 gained a new
article on p185 and the obvious tidy-up — take 185 off article 184, which
claimed 184-185 — would have orphaned 184's Bild 4, its Bild 5 and its closing
paragraph, all of which are printed on p185 above the new article's box. It
would also have cut that page out of 184's per-article PDF slice.

**A `Bild` caption does NOT always want an image.** The print labels tables and
diagrams "Bild" as freely as photographs, and this corpus typesets them:
**154 figures** in it carry a `Bild` caption on an HTML `<table>` — register
bit-layouts (`Bild 1. Der Aufbau des MCR … $D505`), type overviews, market
comparisons. So a figure with a `Bild` caption and no `<img>` is not evidence of
a missing cut; it may be a table that belongs to r160. Decide from the page, and
keep the printed "Bild N" wording either way.

**The file is RAW OCR, not a transcription.** It preserves what tesseract read,
soft hyphens and all — 8611's has 12 `¬` inside words (`Buch¬stabens`) and
glyph errors like `GC 64` for `C 64`. It exists so the caption's TEXT is not
lost with `<tmp>`; it does not exempt anyone from checking each caption against
its page at placement. Pasting a line from it into a `<figcaption>` unread ships
an OCR error into the article.

**`TRUNCATED` is the second thing it finds.** A caption can be present and
short: 8611 dropped the second sentence of several listing captions ("Beachten
Sie bitte die Eingabehinweise auf Seite 99"), which three readers found
independently and by luck. That is a systematic drop at caption transcription,
not a reading miss, and no coverage check sees it — the caption is there.

Read each `TRUNCATED` hit against the page, in BOTH directions: the OCR is
sometimes the short one. Of 8611's two residual hits, p19's `Tabelle 3` is
complete in the HTML and truncated in the OCR, and p148's `Listing 1` is one
printed caption the OCR split into two blocks. Expect a couple of these.

## Mapping images to articles

Image filenames follow `<startpage>-<figurenum><suffix>.png`, e.g.
`145-9a.png`. The **major number** (before the first `-`) is the
**start page of the article** the image belongs to.

1. Extract major number from filename: `145-9a.png` → `145`.
2. Find the article whose `<meta name="64er.pages" content="…">`
   starts with that page, e.g. `content="145-153"`.
3. Disambiguate collisions: when two articles share a start page,
   Read the relevant pages from `<tmp>/masters600/NNN.png` to see which
   article the figure actually sits on. The image may be on a later
   page of the article, not the start page.
4. Fix wrong filenames with `git mv` when visual verification shows
   an image belongs to a different article. Renumber the minor part
   to fit the target article's existing sequence.

## Placement rules

1. **Title/intro images** — filenames matching `-0*.png`: place
   right after the intro paragraph(s) (`<p class="intro">`), before
   the first body paragraph. These are title photos **without
   captions** — **remove the `<figcaption>` line entirely** when
   pasting.
2. **Numbered Bild images** (`-1.png`, `-2.png`, …) always have
   captions and go inline near their first text reference.
3. **Find the first text reference** to each Bild/Tabelle in the
   article body (e.g. "Bild 1", "Bilder 5 und 6", "Tabelle 4",
   "das Bild 2").
4. **Insert the `<figure>` block AFTER the `</p>`** of the paragraph
   that first mentions it. **Never split a paragraph.** If the
   first reference sits mid-paragraph, the figure still goes after
   the *full* enclosing `</p>`.
   **Except when that paragraph is the item's LAST: then the figure goes after
   the byline**, not between the text and the byline. r190's rule that an
   author is never split from what they wrote outranks this one, and in a
   rubric of short items the first mentioning paragraph is routinely also the
   last — 8611's Aktuelles hit it 9 times in one article, and r310 flagged all
   nine as HARD.
5. **Read the caption from the scan.** Open the corresponding page
   PNG, find the caption printed under the image, type it verbatim
   into `<figcaption>`. If no caption is visible, omit
   `<figcaption>` entirely.
6. **Multiple files for one Bild** (e.g. `133-4a.png`, `133-4b.png`):
   put them in **ONE** `<figure>` with multiple `<img>` tags and one
   `<figcaption>` for the whole group.
7. **Plural references** ("Bilder 8 und 9"): place both figures
   after that paragraph, each as a **separate** `<figure>`.
8. **Don't duplicate** a `<figure>` already in the HTML.
9. **Unreferenced images**: locate the image on the scan FIRST,
   then work backwards to the HTML section. Don't pick a
   plausible-looking HTML section and guess. Read the image to see
   what it depicts; Read each page in the article's `64er.pages`
   range; find the image on the scan by visual content match;
   note which column + section heading it sits next to; only then
   insert into the matching HTML section.
10. **Inline portraits** (author bio photo) get
    `<img class="inline" src="…" alt="…">` without `<figure>`
    wrapper.

## TEXT IS THE PRINT'S. POSITION IS OURS.

Owner, 2026-10-07: *"if two image references are swapped, you can still
position them correctly. dont change any text, but the positioning is yours."*

This is the fidelity boundary for this step, and it cuts cleanly:

- **Every character is the print's.** Captions verbatim, prose verbatim, a
  printed typo kept as a printed typo (r325). Nothing in this section licenses
  touching a word.
- **Where an image sits on OUR page is ours.** The HTML reflows — one column
  instead of three, a different measure, a different page break — so the
  print's physical arrangement is not something we reproduce in the first
  place. Choosing which image goes with which caption is the same kind of
  decision as choosing where in the prose a figure lands, and this rule is
  already full of such choices (first mention, *never leave an orphan at the
  end*, a series placed between its neighbours).

**So when the print pairs a caption with the wrong image, place the image the
caption describes.** The reader gets a correct pairing and an unaltered text.

MEASURED on SH8605's 69, p72: *"Bild 2. Die Bedeutung der ADSR-Hüllkurve"* is
printed under the Hüllkurven-Beispiele TABLE, and *"Bild 3. Einige ADSR-Werte
und die dazugehörigen Hüllkurven"* beside the ADSR BOX — while the article
says *"Beispiel d in Bild 2"* and *"Bild 3 zeigt einige Hüllkurvenbeispiele"*.
The images go with the captions that describe them. No text changes, and no
Futureteufelchen is needed, because nothing the reader sees is wrong.

**THE FILE NAME DOES NOT MOVE WITH THE IMAGE.** The crop keeps the name the
owner delivered it under — that name records which figure on the page it was
cut from, which is a fact and stays true. So after a repositioning the file
name and the caption it now sits under will deliberately DISAGREE: SH8605's
`69-2.png` is the table, delivered as Bild 2 because the page prints it there,
and it is placed under Bild 3's caption because that is what Bild 3 describes.
That mismatch is correct and must not be "fixed" by a later pass. Record the
reason in `LOG.md`; do not put it in an HTML comment, which is reader-facing
German and never a process note.

### A LIST OF DECISIONS IS NOT A LIST OF OUTCOMES — REBUILD IT FROM THE ARTEFACT

The LOG records what was decided at a moment. The HTML records what happened.
**Where the two can diverge, the artefact governs, and the list is rebuilt from
it rather than carried forward.**

MEASURED on 8701. Step 150's LOG named six undelivered rows — *70-1, 12-x3,
49-x, 50-3, 144-00, 156-0*. Rebuilt from the HTML at the end of the build:

- **four of the six were wrong.** 12-x3, 49-x, 50-3 and 144-00 WERE delivered,
  under the owner's own names — `10-5`, `49-0`, `55-3`, `28-4` — and all four
  are placed.
- **two were missing.** 69-0 (the Fehlerteufelchen devil) and 178-0 (the
  Amerika skyline) are genuinely declined and were not on it.
- Two of six were right.

Nothing went wrong when that list was written: it was true of the delivery as
first matched. It went stale the moment a file turned out to be the same figure
under another name, and **nothing announces that.** A renamed delivery looks
exactly like a missing one plus an extra one.

So the true declined list is: every worklist row with no `<img src>` pointing
at it in the final HTML. One query over the artefact, at the end, and it cannot
be stale by construction. The same holds for any list of what we chose NOT to
do — r330's dispositions (which also go stale in MEANING, see its own section),
r220's orphan rows, the marks census's vanishers.

**Write the decision down when you make it, and rebuild the list when you
report it.** The first is the record; the second is the fact.

### A RECURRING ARTICLE'S FIGURE IS NOT A DECISION — CHECK THE CORPUS FIRST

**Before treating an undelivered row as declined, look for the same figure in
the other printings.** A piece that recurs — Checksummer, MSE, the Memory Map,
a Kurs, a Fehlerteufelchen — has been published many times. If every other
printing carries the figure, its absence here is an **OMISSION from the
delivery**, not a choice, and it is cut from the master and placed like the
others. One grep over `issues/*/*.html` answers it, and it outranks any
reasoning about what the figure or its caption is for.

MEASURED on 8701 p72. `70-1` (Checksummer Bild 1) was not delivered, was
recorded as declined, and the section below was written about what to do with
its orphaned caption. **Eight other printings carry that caption in a
`<figcaption>` with the image above it** — 8508/53, 8610/76, SH8503/6,
SH8505/6, SH8506/16, SH8507/6, SH8603/76, SH8608/129 — and 8701 was the only
one in the corpus with the figcaption and no image. The owner saw it on the
page and said so: *"we have the very same in 10+ other magazines, why ask me?
do it consistently!"*

The deliveries are large and the owner is deliberate, but **deliberate is not
the same as exhaustive**: a row can simply be missed, and an undelivered row
reads identically either way. The corpus is what tells them apart.

### A DECLINED FIGURE TAKES ITS LABEL, NOT THE ARTICLE'S PROSE

An undelivered worklist row is an answer and the figure does not ship — but
**what goes with it is the LABEL, not everything printed under the picture.**
Where a caption carries something the reader needs independently of the image —
instructions, data, a formula, a part number — it is article text that happens
to be set as a caption, and it stays.

MEASURED on 8701 p72. `70-1`, the framed PETSCII listing of the Checksummer,
was not delivered and was correctly declined. Its printed caption is **105
words of instructions**: *"Bild 1. In Zeile 10 müssen Sie nach den
Anführungsstrichen die ⟨SHIFT+CLR/HOME⟩-Taste drücken…"* — how to type the
listing in. Declining the crop took that with it, so the article kept its
*"Als Beispiel können Sie sich Bild 1 betrachten"* and lost the part that tells
the reader what to do.

> **ERRATUM, same day.** This section first cited 8610's printing of the same
> Bild as the precedent — *"8610 publishes the same caption AS TEXT"*. **It
> does not.** 8610/76 carries `<img src="76-1.png">` with that caption attached
> to it in the ordinary way; r330's D-001 was classed CROP precisely because
> 8610 has the figure and 8701 does not. The claim was read out of a
> disposition label and never checked against the file. The RULE below stands
> on its own reasoning — a procedure is not a label — but 8610 is not evidence
> for it, and a precedent nobody opened is not a precedent.

**AND THE SURVIVING TEXT IS PROSE, NOT A CAPTION.** Placed as
`<figure><figcaption>…</figcaption></figure>` with nothing inside, it renders
as a caption under an empty space, and the owner read it as *"Bild 1 is missing
the image"* — which is exactly what it looks like. The corpus's 68 image-less
`<figure>`s are not this shape: each holds a list, a table or a paragraph that
the caption describes. **A caption needs something to caption.** When a figure
is declined and its caption carries matter the reader needs, that matter goes
into the text flow as a paragraph, keeping its *"Bild 1."* opening so the
article's own reference still lands.

The test is not the caption's length or where it sits. It is: **if the picture
had never existed, would a reader still need these words?** A label — *"Bild 3.
VCR-Buchse (am Fernsehgerät)"* — answers no and goes with the figure. A
procedure answers yes and stays, at its print position, in the shape the corpus
uses for the same content elsewhere.

The dangling *"siehe Bild 1"* is not a reason to drop the caption too. It is the
ordinary consequence of a declined figure — 39 published articles name a Bild
and carry no image — and losing the instructions as well does not mend it.

**What this does NOT license.** It is about position only. A caption that is
wrong in its WORDS is still r300/r325's business and is recorded, not
rewritten. If you find yourself editing a character to make a pairing work,
you have left this rule.

## What is NOT a figure

**A cartoon is a filler, not part of the article.** Signed or not, a cartoon set
in leftover space belongs to the LAYOUT: never crop one, never place one, never
put one on the worklist. (Owner, 2026-10-04, on SH8602's `58-29`, a signed
cartoon at the end of the Sprites article that the survey had proposed as a
DRAWING. Nothing in this rule said so, and "every figure the pages call for"
invites it.)

**AND A CARTOON ON THE ARTICLE'S OWN SUBJECT IS STILL A CARTOON.** The
paragraph above says "set in leftover space", which reads as a test of
PLACEMENT and lets a topical one through. Owner, 2026-10-07, on SH8605's p8 bit
and byte cartoons and the p22 crocodile box: *"i didn't do any of the cartoons,
as always. usually they are not connected to articles. this time they are, but
they are still not helpful, and not referenced or labeled, so let's omit
them."*

So the test is not where it sits or what it depicts. **A cartoon is omitted
unless the body text REFERENCES it or the print LABELS it** — and if either is
true it is not a cartoon, it is a Bild with a number or a figure the prose
calls for. Being about the subject is not enough.

**APPLY IT TO EVERY UNCAPTIONED DRAWING BEFORE IT GETS A WORKLIST ROW.** The
test fires on the drawing, not on where it sits, so it has to be asked while
the row is being written — SH8605's p8 cartoons reached the worklist with
proposed names because each sits INSIDE its article on the article's own
subject, and a placement test never fired. **Lettering inside the art is not a
label**: a caption is set as a caption, in caption type, outside the drawing.

### EXCEPT IN THE LEAD SLOT: A DRAWING UNDER THE HEADLINE IS A FIGURE

Owner, 2026-10-17, on all four of SH8608's: **a drawing in the LEAD position is
cropped, even when the prose never references it and the print never labels
it.** That is the one place where position decides, against the paragraph above
— and it is a narrow place, so check all of it before claiming it:

- the drawing sits **directly under the article's headline**, before the body
  — and *before the body* is GEOMETRY, not reading order: **nothing of the
  article's text stands above it in its own column.** MEASURED on SH09,
  2026-11-06: `106-0` (a man with an axe over a table of papers) and `139-0`
  (a figure bursting through a door marked 1541) are framed, signed "bo"
  drawings at the top of column 2, inside the band under a full-width
  headline, with the bold intro beside them in column 1. In reading order they
  come after the intro; in their own column nothing comes before them, and
  they are **in the lead slot**. That is exactly what separates them from
  SH8608's p105 and p144 below, which carry body text above them in their own
  column. **This paragraph used to end "and they are lead drawings." The owner
  omitted both — see the next section.** The geometry was right; the
  conclusion drawn from it was not;
- it is the article's **`<page>-0`**, i.e. nothing else occupies the lead slot;
- it is **framed or set as an opening illustration**, not dropped into leftover
  space further down.

**AND `-0` IN THE NAME IS NOT EVIDENCE OF ANY OF THAT.** The suffix is a claim
about where the PRINT puts the picture, and a claim can be wrong — see *THE
SUFFIX FOLLOWS THE PRINT*. **Check the position on the page, not the
filename**, and note the trap: this exception is the one place where `-0`
carries a decision, so a mis-named `-0` is exactly the thing it cannot catch.
A cartoon named `-0` walks through a test that keys on `-0`.

MEASURED on SH8606, 2026-10-17: `108-0.png` was placed a year ago as the lead
image of *IRQ-Basic – eine Erweiterung für Sprite-Fans* and the owner removed
it — *"cropping SH8606/108-0 was a mistake."* It is a cartoon with no printed
caption that the prose never mentions, and **it sits at line 223 of 532**,
between two paragraphs on interrupt handling. The `-0` said lead slot; the page
said leftover space. The position settles it and the name never could.

### AND THE LEAD SLOT PROPOSES — IT DOES NOT DISPOSE

**The position test puts a drawing on the worklist. It does not settle what the
drawing IS.** MEASURED on SH09, 2026-11-14: `106-0` and `139-0` passed every
clause of the lead-slot exception above — framed, signed, directly under a
full-width headline, nothing above them in their own column, each its article's
`-0` — and the owner cut neither. His word: *"the others are comics i decide to
omit."* Both articles ship with no lead picture, and that is not a gap.

So the exception's two halves pull in opposite directions and both are the
owner's: **2026-10-17, a drawing in the lead slot is cropped even when nothing
references or labels it** (SH8608, all four); **2026-11-14, a comic in the lead
slot is omitted anyway** (SH09, both). They are not in conflict — the first is
about *position*, the second about *what the thing is*, and the cartoon test
was never repealed. The lead slot stops a cartoon being dropped for sitting at
the top of a page; it does not turn a cartoon into a figure.

**So a drawing that reaches the worklist through the lead slot ALONE — no
reference in the body, no printed label — is listed and marked as such**, e.g.
`lead slot only; omit if cartoon`, so the owner rules on it with the rest of
the crops instead of discovering it placed. Where he omits one, the closing
report says *omitted by the owner*, never *missing*, and no TODO and no
stand-in goes in its place.

**AND AFTER SH11 THE DEFAULT FLIPS: PLACE IT, AND SHOW HIM.** Owner,
2026-11-29, on SH11's two — *"the -0 stay"*, said of `133-0` (a signed drawing
under the *Partnervermittlung* headline) and `72-0` (the signed colour cartoon
of cavemen with a computer above *Dem Klang auf der Spur*). `72-0` is a
cartoon by any reading of the cartoon test, and it stays.

The tally decides the default. Asked on SH8608, four kept; asked on SH11, two
kept; refused on SH09, two comics. **Six to two, and the two are the same
shape** — multi-panel comic STRIPS, which is what SH09's were and what p17's
and p55's ROCKUS are. A single-panel drawing in the lead slot is part of the
article's opening whatever it depicts, and asking about it each time has cost
the owner six answers to get six yeses.

So: **a single-panel drawing in the lead slot is placed, and listed under FOR
YOUR EYE** with what it is, so he can pull it without being asked. **A
multi-panel strip in the lead slot still goes under NEEDS YOUR DECISION** —
that is the case he has actually refused. Everything in the cartoon test above
stands for every other position; this changes only who moves first in the lead
slot.

**And the worklist header has to stop contradicting this.** SH09's read
*"Cartoons and ads are left out"* while listing two cartoons, because the
lead-slot clause had already promoted them — so the header made a promise the
rows broke, and the owner delivered 44 of 47 with no way to tell which absences
were his decision and which were oversights. Three had to go back to him. The
header now reads: *"Cartoons and ads are left out, except a drawing in the lead
slot, which is listed for you to rule on."*


MEASURED on SH8608: `10-0` (teacher at a blackboard, with the article's own
headline lettered on the board), `67-0` (a key tagged MONITOR unlocking a door
marked RAM ROM), `92-0` (a computer trailing smoke) and `94-0` (a robot with a
lettered speech bubble). All four are signed "bo", none is referenced by its
text, and the last two were filed as cartoon candidates. All four are crops.

**This does NOT reopen the cartoons already omitted**, and the distinction is
checkable rather than a matter of taste. SH8605's p8 bit and byte cartoons were
named `6-00` and `6-000` precisely BECAUSE the lead slot was taken — `6-0.png`
is a colour photograph of a C 64 mainboard. They sat inside the article, below
the opening, which is the "leftover space" case and is still omitted. So is
SH8602's `58-29`, a signed cartoon at the END of the Sprites article.

**"On the opening PAGE" is not the lead slot either.** MEASURED on SH8608:
p105's Einstein-at-a-monitor and p144's "Turbo" car are both signed "bo", both
on their article's first page, and both sit in the text flow BELOW the bold
intro with body text above them — the headline is followed immediately by the
intro, not by the drawing. Neither is referenced. Both stay off the worklist.
If the opening page alone counted, every filler that happens to land on a first
page would become a figure, which is the omission the owner settled in 2026-10.

The reason the lead slot is different: an opening illustration is part of how
the magazine presents the article, the way the headline and the kicker are. A
filler further down is the layout using up a hole. Both are drawn by the same
hand and neither is labelled, which is why nothing short of position separates
them.

**BUT THIS RULE GOVERNS THE WORKLIST, NOT THE DELIVERY. A CROP THAT ARRIVES IS
PLACED.** Owner, 2026-10-07: *"if they are delivered, they are not dropped. i
am deliberate about what goes into crops."* The owner does not cut cartoons, so
a worklist row for one normally comes back undelivered — and that silence is
the answer, not an omission to chase. But if a crop IS in the delivery, the
decision has already been made and it is not ours to revisit: place it.

**But it governs THIS build's delivery. Crops already in the directory from an
earlier hand are re-judged at 150.** A long-running issue can carry files
placed months or years before, by a pass that worked to different rules, and
step 150 naturally looks only at what just arrived.

MEASURED on SH8606, 2026-10-17: the delivery was 17 files and step 150 placed
them without re-judging the 62 already in the directory. `108-0.png` had been
there since 2025-10-23 and was a cartoon in leftover space; the owner removed
it after the issue was closed and published. The check is cheap — for every
pre-existing `-0`/`-00` file, its placed line number against the article's
length. An old `-0` sitting mid-article is the leftover-space case and goes to
the owner as a candidate for removal, **with its position as the evidence**.

This is the same principle as *owner crop wins* elsewhere in the chain. Judging
a delivered PNG against this section and holding it back inverts who decides.
MEASURED on SH8605: `6-00` and `6-000`, the p8 bit and byte cartoons, were
delivered; they were set aside as cartoons and had to be put back. **The test
in this section tells you what not to ASK for. It never tells you to refuse
what you were given.**

(The NAME of a delivered crop is a different matter and may well be wrong —
see *THE SUFFIX FOLLOWS THE PRINT* below. Rename it and place it; do not drop
it.)

### THE SUFFIX FOLLOWS THE PRINT, EVEN WHEN THE DELIVERED NAME DOES NOT

> **ERRATUM, 2026-10-17.** The parenthesis above used to read *"see renaming is
> authorised above"*. **There was no such section, above or below** — the only
> renaming guidance in this file was step 4 of the procedure, which renames a
> wrong PAGE PREFIX and says nothing about a suffix. A cross-reference to a
> section that was never written is a rule that cannot be followed: the builder
> looks, finds nothing, and either asks or guesses. Found on SH8608's delivery,
> where eight files needed exactly this rename. The section below is what the
> parenthesis was always pointing at.

**The owner decides WHICH crops exist. The print decides what each one is
CALLED.** Those are different authorities and they settle different halves of
the filename:

- **the prefix and the file's existence** are the owner's. A delivered crop is
  placed; an undelivered worklist row is an answer, not an omission.
- **the suffix** — `-0`, `-0a`, `-<n>`, `-x`, `-x<n>`, `-<n>x`, `-t<n>` — is a
  claim ABOUT THE PRINT: it says the page labels this figure "Bild 3", or
  labels it with no number at all. A cropping tool numbers its output files in
  the order they were cut; it has not read the page. So the suffix that arrives
  is frequently a count, not a claim, and the two collide hardest on an
  **unnumbered** figure, which a tool will happily call `-1`.

**AND THE PRINT INCLUDES THE BODY TEXT.** An uncaptioned figure that the PROSE
numbers — *"Ausdrucke wie in den Bildern 1 und 2 möglich"*, *"Bild 2 zeigt"* —
takes that number as its suffix, is placed **at the first prose reference
rather than in the lead slot**, and carries **no `<figcaption>`**, because the
print sets none. `-0` is for a lead picture the text never numbers; naming a
prose-numbered one `-0` leaves the reader's "Bilder 1 und 2" pointing at
nothing.

MEASURED on SH8606, 2026-10-17: `176-1` (prose numbers it Bild 1, the print
captions only Bild 2) and `155-0` (prose numbers it Bild 2, the print captions
only Bild 1) **are the same case and the worklist named them differently** —
one `-1`, one `-0` with the lead slot. The owner delivered `176-1`, which
settled it that way round.

So: **rename to what the print says, then place.** Do not ask about it, do not
hold the file back, and do not place it under a name the page contradicts — a
`-1` on a figure the print labels only "Bild." tells every later step that a
"Bild 1" exists on that page.

MEASURED on SH8608, 2026-10-17: of 44 delivered crops, **eight** carried `-1`
or `-2` on a figure the print leaves unnumbered — `6-1`, `94-1`, `102-1`,
`102-2`, `106-1`, `108-1`, `112-1`, `117-1`, renamed to `6-x`, `94-x`,
`102-x1`, `102-x2`, `106-x`, `108-x`, `112-x`, `117-x`. Every one was an
unnumbered printed "Bild." or a caption with no Bild label at all, and the
worklist row for each already said so.

**RECORD THE MAPPING IN `issues/<ID>/reviewed/`**, not in `LOG.md`, which is
git-ignored and does not survive. The delivered name is a fact about what the
owner handed over and the next build must be able to read it back, which is
the same reason the mark verdicts live in `reviewed/marks.txt`.

**This is NOT the same as *THE FILE NAME DOES NOT MOVE WITH THE IMAGE*.** That
rule governs a correctly-named crop placed under a different caption, where the
mismatch is deliberate and records where the crop came from. Here the suffix
was never true of anything. Renaming it destroys no information; keeping it
asserts something the page denies.

## A listing full of unreadable glyphs is cut WHOLE, not glyph by glyph

When a listing carries reverse or graphic PETSCII that cannot be named from the
scan, do **not** propose one crop per glyph, and never ship `[ILLEGIBLE]`.
**Crop the whole listing as one image**, and owner-crop-wins then replaces the
transcription.

> **ERRATUM, 2026-10-17.** This section said *listing* and was read as *anything
> full of unreadable glyphs*. **Two things that are not listings were put on
> SH8608's worklist as whole-frame crops, and neither was ever going to come.**
> Both had an answer already in the corpus. A worklist row that asks the owner
> for a crop the project does not cut costs a round trip and makes the delivery
> look incomplete when it is not. The two sections below are that erratum.

MEASURED on SH8602: the worklist proposed 39 individual glyph crops; the owner
cut five whole listings instead (article 20's Listings 6-9 and article 39's
Listing 1), covering 32 of them, with the remaining seven in boxed one-liners
cut as their boxes. Five images rather than 32, and the listing reads as
printed. Propose that shape FIRST.

**And a table printed across two pages is ONE crop.** The worklist asked for
`20-t2a` + `20-t2b` because the chart runs from one column onto the next page;
the owner cut it whole and it places once. The unit is the TABLE, not the page.


## APPLY r160'S SERIES RULE WHEN YOU WRITE THE WORKLIST, NOT WHEN 160 RUNS

r160 says **a numbered series is all typeset or all cropped** — decided for the
series, not per caption. That rule lives in r160, so it fires at 160, which is
AFTER the worklist has gone to the owner and he has started cutting.

MEASURED on SH10, 2026-11-15: the 54-row worklist went over at 17:43, and at
160 four Bild series turned out split between cropped and typeset members —
10 (1–2 cropped, 3 typeset), 71 (1–4 and 10–24 cropped, 5–9 typeset), 101 (1–2
cropped, 3–4 typeset), 126 (1 cropped, 2 typeset). Honouring r160 then needed a
**supplement of 11 rows** delivered to an owner already at work, and the
typeset versions stand in the HTML until the crops arrive.

**So at 150, for every figure you put on the list, look at its SERIES.** If one
member is cropped, every member goes on the list in the same delivery. The cost
of asking at 150 is one grep of the caption numbers; the cost of asking at 160
is a second pass for the owner.

**AND A REVERSE-VIDEO COLUMN IS CONTENT, SO IT IS A CROP.** Two of SH10's
supplement rows were not series members at all: the TEDMON dumps at 28-5 and
28-24 print a reverse-field column that the typeset version drops, and on p56
that column holds the REM banner's asterisks and `PROGRAMM
VERSUCHSKANINCHEN` — real characters, printed in reverse field, which a
`<pre>` renders as nothing or as black bars. SH8608's Bild 2 precedent for
typesetting a monitor dump was set before anyone checked what the column held.
**Read the column before you decide the dump is typesettable.**

## BEFORE A LISTING OR A TABLE GOES ON THE CROP WORKLIST, ASK WHETHER THE CHAIN CAN PRODUCE IT

**The owner cuts what only a camera can get. Everything the chain can build,
the chain builds.** A worklist row that asks for a crop of something we can
produce costs a round trip, and it makes a complete delivery look incomplete:
the file never arrives, because it was never the owner's to cut.

Run these three questions against every listing and every table before writing
its row. Each has a one-line check and each has now been got wrong:

| ask | check | MEASURED |
|---|---|---|
| **Is the program on the disk?** | `ls issues/<ID>/prg/` for the name the figure's caption or the neighbouring `binary_download` gives | SH8606's `114-l2`, *Listing 2* of Grafik 2000, went on the worklist as *"whole listing as one image (screen printout with reverse-video PETSCII)"*. `titel.prg` is on the disk. The printed listing differs from it — lines 91-93 and the texts GRAFIK 2000 / SCHRIFT-DEMO against the disk's PRODUCED 1984 / BY / FRANK BRENDEL — and **the article's own HTML comment already said so**, which is r120 check 4's *expected r300 patch* outcome, not a reason to photograph it |
| **Can the glyphs be rendered?** | is it a key/character table with a reverse-PETSCII column? | SH8608's `10-t1` — see the section above; the C 64 character ROM draws them |
| **Has a prior printing already set it?** | `grep -rl "<a distinctive caption phrase>" issues/*/*.html` | SH8608's `129-1` — six printings, every one an `<img>`, and the corpus shares 47 PNGs across issues, so a reprint's existing crop is reusable where the two printings are the same picture |

**WHEN YOU REUSE A REPRINT'S CROP, REUSE THE PICTURE AND NOTHING ELSE.** The
caption is always THIS printing's, read off this issue's own page, and the two
printings may well differ in it.

**AND REUSE NEEDS THE SAME PLATE, NOT THE SAME DRAWING.** The standard is
SH8608/129 against SH8603/76 below — *identical to the pixel*. A reproduction
at another scale, or relettered, or in colour where this one is not, is a
different plate, and shipping it would publish the other issue's printing as
this one's. MEASURED on SH09, 2026-11-06: rows `140-1` … `140-6` are the same
six figures as 8510's `34-1` … `34-6` — four of them the same drawings at
another size, `34-2` and `34-4` the colour versions of ours. **All six rows
stay**, and each names the prior file so the owner can see it is cutting that
art a second time. The corpus is full of these — SH09's worklist alone cites
8411/117, 8501/148, 8505/145, 8506/116 and 8612/21 — and the citation is the
work; the reuse is not. MEASURED on SH8608/129 against SH8603/76,
2026-10-17: the picture is identical to the pixel, and the captions are not —
ours prints *"Taste und <B> erzeugt werden."* where SH8603 prints *"Taste und B
erzeugt werden."*, and ours ends *"(Bild 1) so aus"* with no full stop where
SH8603 has *"so aus."* Both were read on both scans and both are PRINT
differences, left as printed. **Record the provenance** beside the crop in
`issues/<ID>/reviewed/` — which file it was copied from, and what you checked
it against — so a later build does not read a borrowed crop as one cut for this
issue.

**Reverse or graphic PETSCII inside a listing is not by itself a reason to
crop.** It is a rendering question with three established answers — the
`{CLR}` / `{4DOWN,2SPACE}` brace names the magazine itself prints, the
`<u>`/overline convention (8610/80), and a rendered glyph (`40-t1_*`). Reach
for the camera only when the printed thing is a photograph of a screen or a
printout that no source reproduces.

MEASURED, 2026-10-17: **three of the rows the owner did not deliver across two
issues were this same mistake**, and in each case the answer was already in the
repository — on the disk, in the character ROM, or in a prior issue. None of
the three was a judgement call; each was one command.

## A TABLE's reverse-character column is RENDERED FROM THE CHARACTER ROM

A key table whose ZEICHEN column shows the reverse PETSCII character for each
control key is **not** a crop at all, whole or glyph by glyph. **Typeset the
table, and render each reverse character from the C 64 character ROM.** Owner,
2026-10-17: *"previously, you used the C64 charset and created the pixel
characters."*

The corpus precedent is SH8605's Tabelle 1 in *40 Basic-Kurs von Anfang an*:
the table is an ordinary HTML `<table>` with its FUNKTION / TASTE(N) / ZEICHEN
/ ASCII columns, and each row's ZEICHEN cell holds one **32×32 bilevel PNG**
named `<page>-t<n>_<ascii>.png`, alt `reverses Zeichen für CHR$(<ascii>)`.
36 of them, `issues/SH8605/40-t1_5.png … 40-t1_159.png`, and SH8605's build
commit `2c7e1db8` records them as *"40 Tabelle 1 with its reverse characters
rendered from the C 64 character ROM"*.

**Why this is not the glyph-by-glyph crop the section above bans.** That ban is
about cutting 39 fragments out of a SCANNED listing, where each crop is a
different piece of one continuous printed image and the result is a mosaic. A
character rendered from the ROM is not a crop of anything: it is the glyph the
machine draws, generated once per ASCII code, identical in every issue, and it
restores a table the reader can actually read instead of a picture of one.

MEASURED on SH8608: the worklist asked the owner for `10-t1`, the whole p14
table, as one image — *"the ZEICHEN column is reverse PETSCII and cannot be
typeset"*. It can. It is the same table, in the same Basic-Kurs course, one
Sonderheft after the one that already rendered it.

## A RECURRING ARTICLE'S FIGURES FOLLOW ITS OTHER PRINTINGS

The magazine reprints a handful of boilerplate articles almost unchanged —
*Wie unsere Basic-Programme einzugeben sind*, the Checksummer, the disk notes.
**Before putting a figure from one of them on the worklist, look at how the
other printings set it.** They are the same article and they settle the
question without asking anyone.

**This is r330's reprint comparison used at worklist time rather than at the
end.** If the article is a reprint, its figure decisions are already made; the
only question is whether THIS printing differs, and that is a diff, not a
judgement. A worklist row for a recurring article that cites no other printing
has not been checked.

**AND NEITHER HAS A RULING ABOUT ONE.** MEASURED on SH8608's `129-1`,
2026-10-17: this section first said *"the other copies set it as a listing, so
this one is a listing too"* — written from the owner's *"consistent with all
other copies of this article, the one 'image' is a listing"* without counting
the copies. **There are six prior printings of the Checksummer and every one of
them sets Bild 1 as an `<img>` crop:**

| printing | file |
|---|---|
| `8508/53 Checksummer 64 – Neu` | `53-1.png` |
| `SH8503/6`, `SH8505/6`, `SH8507/6 Checksummer 64 … Neu` | `6-1.png` |
| `SH8506/16 Checksummer 64 — Neu` | `16-1.png` |
| `SH8603/76 Checksummer 20 V3` | `76-1.png` |

One command settles it, and it is the command this very section asks for:

```bash
grep -rl "So könnte ein Teil eines Listings" issues/*/*.html
```

Found by the builder, which had been told to type the listing, counted the
corpus instead of complying, and held the article out of its commit. **The
owner's sentence is about the ARTICLE — the one picture in it is a picture of a
listing — not an instruction to typeset it.** A one-sentence ruling relayed
without the count behind it is a guess wearing the owner's voice, and it is the
supervisor's job to do that count before passing the ruling on, not the
builder's to undo it afterwards.
### WHERE THE OTHER PRINTING'S PAGE IMAGE LIVES — AND WHY THE `pdftoppm` BAN DOES NOT REACH IT

A published issue has no `<tmp>`: it was wiped when its build finished. Its page
images are **`/Volumes/S/png/<ID>/NNN.png`**, the scans themselves — 53 issues
including SH09 — which r330
names as *the authority for their side*.

**THEIR RESOLUTION VARIES BY ISSUE, AND SOMETIMES INSIDE ONE — MEASURE, DO NOT
ASSUME.** MEASURED 2026-11-14: the monthlies are 2400 dpi throughout (8603 p055
20496x28751, 8510 p034 20761x28751), while SH8608's inner pages are 600 dpi
(p105 5054x7188) under a 2400 dpi cover (p001 20408x28751). This paragraph said
"inner pages about 5050x7190, covers at 2400 dpi" until SH09's builder measured
a monthly and found otherwise — **I had generalised one issue's shape to 53**,
which is the same error as carrying a count forward without re-measuring it.

Look there, and at the delivered crops
in `issues/<ID>/*.png`, which are durable and in the repo: 89 of them for
SH8608.

**The ban on `pdftoppm` is scoped to the issue being BUILT**, where that PDF
does not exist yet and `masters600` is the better image (r000, *THE PAGE IMAGE
IS `masters600`*). It was never about another issue's published PDF — r330
prescribes exactly that render for 8404, the one issue with no scans at all.

MEASURED on SH09, 2026-11-06: a sub-agent sent to compare SH09's layout against
SH8608 rendered SH8608's pages with `pdftoppm` and reported itself for breaking
its brief. It had nowhere else to go. **This section sends you to another
printing and named no file for it**, and the brief said *"Never `pdftoppm`; the
page image is masters600"* — which for SH8608 names a directory that no longer
exists. A ban with no stated scope is read as global, and then the one case it
was never about has no route at all. Nothing of SH09 was rendered that way, and
the finding the agent brought back stands.

## Two resolution buckets, and which one a figure is in

`tools/convert-scans.sh` states the project's convention for every image file
this chain writes:

| bucket | delivered at | how |
|---|---|---|
| colour / greyscale art (`c/`, `gray/`) | **150 dpi** | `-resize 25%` of the 600 dpi crop |
| bilevel line art (`bw/`, `dots/`) | **600 dpi** | no resize |

A crop cut off `masters600` is at 600 dpi by construction, so the colour bucket
always needs the 25 % step and the line-art bucket never does. 8610's editor
portrait came off the master at 1370×1145 / 3.9 MB and was resized to 343×286 /
209 KB, which is 8609's `8-0.png` (339×279 / 208 KB) — the prior issue's file is
the check that the bucket is right. Its Fehlerteufelchen devil is line art and
stays at 600 dpi: `80-0.png` 1070×1062, as 8609's `61-0.png` 1017×1072.

Shipping a colour figure at 600 dpi is not a visible defect on the page — it is
a 3.9 MB download where 209 KB was intended, and nothing in the chain measures
it. Compare against the analogous figure in the previous issue before
committing the file.

### EVERY DELIVERED CROP IS RAW 600 DPI RGB, AND CLASSIFYING IT IS YOUR JOB

**The owner's standing instruction, 2026-10-24: _"in the future, i'll never
give you processed/bucketed crops, only raw 600 dpi rgb crops!"_** So there is
nothing to detect and no second case to check for. A crop delivery is always
8-bit sRGB straight off the scan, it always arrives unbucketed, and the build
always sorts it into `png/{bw,gray,dots,c}/` and runs
`tools/convert-scans.sh` before placing the output.

### A DELIVERED CROP MAY CARRY AN ALPHA CHANNEL, AND `-alpha off` IS NOT ALWAYS RIGHT

**The owner's instruction, 2026-11-06: a placed image carries no alpha —
"remove the channel with `-alpha off` (keeps RGB), never composite".** That
instruction had lived only in control's own notes until 2026-11-15, so SH10's
builder met an alpha crop with nothing in these files to go on and had to reason
it out. It is here now.

**And `-alpha off` does the wrong thing when the cut-out sits over black.**
MEASURED on SH10's 10-1 and 28-0: both arrived RGBA with a cut-out alpha whose
underlying RGB is BLACK, so `-alpha off` keeps that RGB and ships **black
bars** where the transparency was. The two cases:

| the RGB under the alpha | operation |
|---|---|
| **is the image** (the usual case) | `-alpha off` — drop the channel, keep the pixels |
| **is black, under a cut-out** | **flatten onto white** (`-background white -alpha remove`) |

**Either way, verify against `sheets600`** at the crop's own box: the sheet is
what the page actually looks like there, and it settles which of the two the
file is. SH10 verified before choosing, which is what made it a decision rather
than a guess.

This does **not** loosen *owner crop wins*. What the owner decided is the
FRAMING and the CHOICE — which figure ships as a picture, where it is cut, what
it includes. Never re-cut, re-frame, extend or substitute a delivered crop, and
never set a table typeset that arrived as a crop. The bucket is a separate
question, and it is now always open.

**Why the conversion is not optional.** SH8607's 38 crops were **151 MB** as
delivered and **1.8 MB** converted — 85x over the set, 180x on `66-1`
(20.9 MB → 116 KB), 50x on `124-0` (12.2 MB → 246 KB). Placing a delivery
as-is commits scan masters to the published repository, which is precisely what
`.gitignore`'s `issues/*/*` exists to prevent.

**Classify by what the figure IS, which is not what the page is printed in.** A
worklist note that a page carries colour is not a bucket assignment: say what
the page is, never which bucket the crop must be in. MEASURED on SH8608,
2026-10-17, and ruled by the owner — three crops on strongly coloured grounds
(`10-1_2`, memory maps on blue, 77 % of the box above chroma 25; `10-3`, a
green/orange/blue slab, 93 %; `10-4`, an orange header band, 19 %) went to
`bw/` and lost the colour, and the owner ruled it **on purpose**. Grey-ground
drawings in the same delivery (`10-6`, `44-1`, `47-4`, `47-5`, `47-8`) read
better as clean line art than as screened grey. So:

| the figure is | bucket | why |
|---|---|---|
| line art, listing, table, text screenshot — black on white | `bw/` | 600 dpi bilevel, no resize |
| line art or a screen on a **printed grey ground** | `dots/` | `-lat 41x41` reads the ground as ground; a plain threshold turns it into surviving dot noise |
| a real halftone — a photograph, continuous tone | `gray/` | 150 dpi 8-bit, 25 %; a threshold would destroy it |
| colour that carries MEANING, not just a ground | `c/` | 150 dpi colour; rare — SH8607 used it for nothing |

**AND A TINT THAT MARKS SOMETHING IS DATA, NOT GROUND — IT GOES TO `gray/`.**
The row above sends line art on a grey ground to `dots/` precisely BECAUSE the
ground is nothing: `-lat` reads it as ground and removes it, leaving clean
line art, which is what the owner has preferred since SH8608. **That reasoning
inverts the moment the tint means something.** MEASURED on SH11's `72-14`,
2026-11-29: the grey is not behind the drawing, it FILLS the area under each
LFO curve — it is the figure's way of showing the integral, and `dots` erases
exactly the thing the figure was drawn to show. Owner: *"yes gray"*. SH11's
`133-0` is the same test on a drawing rather than a diagram: the grey marker
wash is the artist's own tone, so `bw` makes noise of it and `dots` deletes
it.

So before sending a grey-ground figure to `dots/`, ask **what is the grey
doing?** Behind the lines → ground → `dots/`. Filling a region, shading a
curve, distinguishing one area from another, laid down by the artist as tone →
data → `gray/`. The question is about the figure's meaning, which is why no
threshold answers it and why this one is worth the owner's eye.

A coloured or tinted ground going to `bw/` loses the ground, and that IS
visible on the page, unlike the harmless direction above. It is still often
right. **Settle the uncertain ones by rendering both ways and looking, not by
argument** — SH8607's four doubtful files (`110-3`, `164-1`, `6-3`, `6-4`) all
turned out to be `bw/`: what read as a ground was the face's own weight.

**Then show the classification to the owner for a yes before placing
anything**, and record it in `issues/<ID>/reviewed/crop-classification.txt`
with the *reason* for each bucket, not just the file list. The next build's
question is never "which bucket was `66-1` in", it is "why".

**Keep the RGB sources, and NEVER COMMIT THEM.** Owner, 2026-10-24: *"i meant
DO NOT COMMIT THE RAW PNGs, but do commit everything else including converted
pngs. make it a rule to never commit the raw pngs."* The sources stay under
`issues/<ID>/png/<bucket>/` and the converted files go to the issue root. Do
not delete `png/` (*"KEEP the png dir"*).

`.gitignore` does most of this for you: `issues/*/*` hides `png/` entirely,
while `!issues/*/*.png` re-includes the root. **But the gitignore cannot tell a
raw crop from a converted one** — it only knows where the file sits. A raw file
copied or moved to the issue root instead of converted is 150 MB of scan master
that git will take without complaint, and `issues/*/*.png` makes it look
intentional.

**So check before the commit, not after.** The converted file and its source
share a name, so two cheap tests catch it:

```bash
ID=SH8607
# 1. a root PNG byte-identical to its png/<bucket>/ source was never converted.
#    find, not a glob: a renamed crop (118-1 -> 118-x1) has no source of its
#    own name, and under zsh an unmatched glob ABORTS THE WHOLE LOOP.
for f in issues/$ID/*.png; do b=$(basename "$f")
  s=$(find "issues/$ID/png" -maxdepth 2 -name "$b" 2>/dev/null | head -1)
  [ -n "$s" ] && cmp -s "$f" "$s" && echo "RAW AT ROOT (identical to source): $b"
done
# 2. and the shape of a raw crop: 8-bit sRGB at the source's own pixel size.
#    title.png is legitimately 8-bit sRGB (1240x1754, the 150 dpi cover), so
#    exclude it or it is flagged on every issue.
magick identify -format '%f %[depth] %[colorspace] %wx%h\n' issues/$ID/*.png |
  awk '$1!="title.png" && $2==8 && $3=="sRGB"'
```

Test 1 is the reliable one. Test 2 lists candidates, not culprits — a genuine
`c/` figure is also 8-bit sRGB, so compare each hit against its source's
dimensions: equal means raw, a quarter means converted.

A commit that has already taken one is not fixed by deleting the file in a
later commit — the blob stays in history, which is what `.gitignore`'s own
comment records about the `_work.zip` that broke pushing. Catch it before.

### A PRINT DEFECT CAN FLIP POLARITY UNDER BILEVEL

A pale flaw on a tinted ground — a glare band across a photographed printout, a
fold, a light scuff — is brighter than its surround in the master and darker
than its surround after thresholding. It changes from a white streak nobody
notices into a **solid black bar**, which looks exactly like damage the
conversion caused.

MEASURED on SH8608's `131-1`, 2026-10-17: a black band across the directory
listing covers part of the `dos 5.1` row and the row below it. It was reported
as a conversion defect that "eats two rows". **It does not.** The master has a
pale glare band in the same place that already wipes out the same characters —
the magazine photographed a printout with a highlight across it, so the loss is
in the plate and ships either way. Only the colour of the loss changed.

**So before reporting a dark band, bar or blob in a bilevel crop, open the same
box in the master and say what is there.** If the characters are already gone,
it is the plate (r000, *WHAT WE PUBLISH IS THE ORIGINAL PRINTING PLATE*) and
there is nothing to fix. A claim that the conversion destroyed content must
name the content the master still has.

## THE BUILD CUTS THE FIRST VERSION OF EVERY CROP. THE OWNER REVIEWS IT

**Owner, 2026-11-17, after seeing nine agent-cut crops:** *"crops are great,
they will need another pass by me, but will make everything WAY easier. make it
a formal rule, and create all crops with the proper naming, plus the 1cm
versions."*

This inverts OWNER INPUT 2 and it is the biggest change this step has had. The
worklist used to be a list of coordinates the owner opened `sheets600` to cut by
hand, one row at a time, for an issue with ninety-odd figures. **Now the build
cuts all of them and he passes over the result.** Everything downstream is
unchanged: the crops are still raw 600 dpi RGB, still unbucketed, still
classified and run through `convert-scans.sh` by the build before placement.

What the owner's pass is for has not changed either — *owner-crop-wins*: a crop
he re-cuts or delivers replaces ours, and ours was never more than a proposal.
What changed is that his pass starts from ninety-three cut pictures instead of
ninety-three rows of `WxH+X+Y`.

### IT GATES THE HTML, NOT THE BUILD

Owner, 2026-11-17, after the first full round: *"from now on, you do the crop.
make sure this is a rule from now on, and you present the crops to me as you
did, as another point where you are blocked on my go."*

So cutting the crops is the build's work and **presenting them is a hand-over
that gates the FINAL HTML**, exactly like `title.png` gates the PDF. Owner, on
an earlier draft of this section that said the build stops: *"stops there -
doesnt STOP, but the final html is blocked on it"*.

**Nothing is placed, classified or converted until he has said go — and the
build carries straight on with everything that does not depend on a crop.**
r000, *the chain does not stop*: the PDF needs the pages and `title.png` and
never a crop, so it is built, checked and handed over while the crops wait.
8702 shipped its PDF this way with the crop review still open. What he gives
back is a go, a re-cut, or a ruling — and a ruling usually changes the RULE,
not just that crop, which is how a day of them produced the predicates above.

**The hand-over is:**

- the three files per crop in `<tmp>/crops_v1/`, **each version in its own
  subdirectory** — `crop/`, `1cm/` and `1cm_box/` — and nothing else in the
  folder but `README.txt`, `dims.txt` and `LOOK_AT.txt`: **no contact sheets,
  no downscales**;
  - **THE THREE VERSIONS ARE NOT MIXED IN ONE DIRECTORY** (owner, 2026-12-16:
    *"create 3 subdirs for the 3 versions of each crop, dont have them in one
    dir"*). He reviews by flipping through one version at a time, and a flat
    folder interleaves them: 8704's 91 crops made 273 files in one directory,
    where every second and third image is the same picture again. The split is
    how he reads them, so it is part of the hand-over, not a tidiness
    preference;
  - **`dims.txt`** is named here and was defined nowhere, so SH11's builder had
    to invent it. It is one line per crop: the **filename**, the cut in
    **pixels**, and the same **in millimetres at 600 dpi** (`px / 600 * 25.4`,
    one decimal). That is what the owner needs to judge a crop he is looking at
    on a screen at some arbitrary zoom — how big the thing is on the page — and
    it is the one fact the PNGs themselves do not carry. The positions belong
    in `crops_part*.txt` OUTSIDE the folder, not here.
- **`LOOK_AT.txt`**, a short list of FILENAMES, grouped and shortest group
  first: `NEEDS YOUR DECISION` (each line a question in one sentence), then
  `CHANGED BY YOUR RULINGS`, then anything a sweep turned up. Name the tight
  file, not the `_1cm_box`. **A crop that merely moved a few px by a measured
  policy does not go on the list** — 49 of those is noise; the list is for
  what he must judge or confirm;
- `open` the directory, say what you are going on with, and go on with it.

**Every open reading gets a line even if it was already raised in a message.**
A question that exists only in a relayed message is a question he will lose.

**Do not hand over with work still running behind it.** The sweeps, the
re-cuts and the verification finish first; a list he reads while files are
still being rewritten is worse than a later one.

### What the build produces

For **every row of the worklist**, three files, one in each of
`<tmp>/crops_v1/crop/`, `<tmp>/crops_v1/1cm/` and `<tmp>/crops_v1/1cm_box/`
(the suffixes stay in the filenames, so a file is still identifiable when it
is copied out of its directory):

| file | what it is |
|---|---|
| `<name>.png` | the proposal: the region, cut to the artwork's own boundary |
| `<name>_1cm.png` | the same region grown **1 cm on all four sides**, for judging the boundary without opening the master |
| `<name>_1cm_box.png` | the `_1cm` image with a **1 px black/white DASHED rectangle 1 px OUTSIDE** the proposal's boundary, so the cut is visible against its surroundings |

**AND THE CUTTER ITSELF, WITH ITS PER-CROP LOG, LIVES IN `<tmp>/crops_work/`
BESIDE THE GEOMETRY FILE — NEVER IN A SCRATCHPAD.** A delivered set is not
finished when it is delivered; the owner reviews it and asks for a re-cut.
MEASURED on SH11, 2026-11-29: v1's `cut.py` ran in a sub-agent's scratchpad,
which was wiped before the owner's corrections arrived, so only the log in a
transcript survived and v2 had to be rebuilt as a derivation of the v1 PNGs —
sub-rectangles and overpaint. That works only while every change SHRINKS or
PAINTS; it could not have grown a crop by one pixel. **A re-cut must be able
to re-run the cutter**, and [[scratchpad-wiped-between-sessions]] is the same
lesson one directory over.

**AND DO NOT OFFER THE OWNER A CHOICE THE RULE HAS ALREADY MADE.** Owner,
2026-11-29, after being asked whether SH11's p163 Bild 1–3 should be cut as
pictures: *"163 1 2 3 become OCRed tables"*, then *"and i dont know why you
asked this"*.

He was right, and the chain had already answered. **A table the magazine set
as a table is typeset by r160, and a tint behind its rows is not a reason to
cut it.** A printed table becomes a picture in exactly two cases: the owner
delivers a crop of it (*owner crop wins*), or it is not typesetting at all but
a photograph or a screen hardcopy of one. Neither applied; the build's own
note said so — *"ruled tables with tinted rows, not a photographed
printout"* — and then offered the alternative anyway.

**That is the failure mode to name: a correct analysis followed by an
unnecessary question.** Offering a choice costs the owner the same attention
as a real one and teaches him that the rules do not decide, which is the
opposite of what this file is for. A `NEEDS YOUR DECISION` entry is for what
the rules CANNOT settle — taste, a fact only he knows, a conflict between two
of his own rulings. Where the rule settles it, say what the rule says and
place it; where you think the rule settles it WRONGLY, say that instead, and
argue it. *"If you want X instead, all three go"* is neither.

The same goes for me relaying one. **A question that arrives from the build
and is answerable from the rules is mine to answer, not his** —
[[ask-user-via-control]], and this one reached him through me.

**WHAT AN ACCEPTED DELIVERY LOOKS LIKE.** Owner, 2026-11-29, on SH11's second
cut: *"crops accepted :)"* — the first crop set accepted without a further
re-cut, and worth copying rather than re-deriving. It carried: the three files
per crop; **one invariant covering the whole set** (every crop byte-identical
to `masters600` and `sheets600` at its origin, except inside the paint
rectangles its log lists; every `_1cm` the master; every `_1cm_box` different
from the master only on the drawn rectangles); the population of every sweep
with the method that found it AND its stated exclusions; every measured figure
labelled measured, with the sample it came from and its quartiles, so the
owner can disagree with a number without re-measuring; every clamp recorded
per side with what stopped it; and a LOOK_AT that separates what he must
decide from what is merely shown to him. **Quartiles beside a median, and
exclusions beside a population, are what make a note checkable instead of
merely detailed.**

**AND A VERIFICATION MUST NAME WHAT IT DOES NOT COVER.** That invariant reads
as if it covers the set. It covers 99 of 104: **a rotated crop is not
byte-comparable to the master**, so the strongest check in this step is silent
on exactly the crops that went through an extra transformation. MEASURED on
SH11, 2026-11-29, found at placement rather than by any check: `72-28`,
straightened +0.21°, still carried its box's right rule running diagonally
through its outer 5 columns at 10–33 % dark — v1 frame residue, surviving two
cuts and a full re-verification because the test that would have caught it
does not run on rotated files.

So a rotated crop gets a substitute check, not an exemption: **run the edge
tests on it directly** — the bare-paper pair, the continuation test, and a
rule-residue test on each outer band — and say in the note that this is what
stands in for byte-identity. The other four straightened crops passed it;
`125-6`'s even 3–10 % outer reading is its panel's halftone, which is what a
clean rotated edge looks like.

The general form is worth more than the case: **"verified" with no stated
scope is a claim about everything, and the files it quietly excludes are the
ones that were handled differently — which is to say the ones most likely to
be wrong.**

The third file is where the review actually happens: it shows the proposed edge
in its context without painting over a single pixel of the picture being
judged. Owner, 2026-11-17: *"we need 3 for each crop. in addition: 1cm version
with a 1px yellow line 1 px outside of the crop position."*

**The line goes outside, never on the crop.** In the `_1cm` frame the proposal
occupies `(L, T)` to `(L+w, T+h)`, so the rectangle is the columns `L-1` and
`L+w` and the rows `T-1` and `T+h`. Covering the proposal's own edge pixel
would hide the thing being judged.

**AND AN OVERPAINT IS NOT DONE TO THE REVIEW FILES. IT IS MARKED ON THEM, IN
THE SAME DASHED LINE.** Owner, 2026-11-29: *"the debug images must not have
the caption overpainted, but marked with the same dotted line"*. The two
review files come from the UNTOUCHED master, and each rectangle the cutter
painted is drawn on `_1cm_box` as a second dashed rectangle, 1 px outside the
painted region, in the same 1 px black/white pattern on the same 20 px grid as
the boundary rectangle. Only `<name>.png`, the proposal itself, carries the
paint.

The reason is the one already given for the boundary line: the review file
exists to show what is being judged **without painting over a single pixel of
it**. An overpaint is the one operation that destroys its own evidence — a
painted review image shows a clean panel whatever was there, so the owner
cannot see what came out, whether the caption was the only thing removed, or
whether the fill holds at 100 %. The two questions he must be able to answer
from the file are *was that a caption* and *is the patch invisible*, and both
need the before and the after in front of each other.

So `_1cm_box` carries, in one image: the proposal's boundary, and every
painted rectangle, with the original pixels still inside them.
**And a marker colour must work on EVERY ground the corpus has**, not on the
one in front of you. Measure the band just outside the drawn line across the
whole set before choosing one; if a single colour can be defeated by any common
ground, use a pattern instead of arguing about the colour.

**Where a side is clamped to 0 there is no outside pixel — leave that side
open** and say so. Do not close the rectangle by drawing inside. An open edge
is also the truth: the crop runs to the sheet edge there. MEASURED on 8702:
`28-0a` and `28-0b`, two halves of one picture printed to the trim.

**THE LINE IS BLACK/WHITE DASHED, DASH LENGTH 20 px, PHASED ON A 20 px CELL
GRID** — `black if ((x // 20) + (y // 20)) % 2 == 0 else white`, x and y in the
`_1cm` frame. Owner, 2026-11-17: first *"1px black/white striped with stripe
len 1"*, then **"from now on: black/white dashed with 20px dash length"**. 20 px
at 600 dpi is 0.85 mm, so it reads as a dash at 100 %.

**Phase it on the grid, not on a walk around the perimeter.** The grid keeps
all four sides in phase with each other, and — the part that matters — it stays
verifiable PER PIXEL. A perimeter walk depends on where you started and cannot
be checked without re-walking it. A dash cut short where a corner falls
mid-cell is correct; leave it.

It began as a plain yellow line, on his instruction, and that was measurably
wrong: **90 of 8702's 92 crops sit on a surround that is over 50 % near-white,
87 of them on pure white**, because what lies just outside a figure is the page
margin — and `#FFFF00` differs from `#FFFFFF` in the blue channel alone. A
stripe needs no lucky ground: the black half carries it on paper, the white
half carries it on a dark photograph. **The parity phase is not decoration** —
it alternates along horizontal and vertical runs alike, so the four corners
join without a doubled or dropped pixel, which a per-side counter would not
manage.

**Verify the third file against the second**: it must differ ONLY on the
rectangle's own pixels, every rectangle pixel must equal the parity rule
exactly, and the crop's own area must be byte-identical. The striped line makes
this check stronger than the solid one was — the old form could only ask "is it
yellow", this one asks "is it the RIGHT pixel", so a line drawn one pixel in or
one pixel out of phase is caught.

### MEASURE THE ROTATION ON THE MASTER, WITH A MARGIN — NEVER ON THE CUT CROP

**Measure the figure's angle on `<tmp>/masters600/NNN.png`, in the cut's
rectangle GROWN BY ABOUT 60 px on every side.** The margin is the whole point:
it holds the paper outside the figure, and the paper→ink boundary is the
reference. A box painted out of the crop is still on the master, so it is still
a reference there.

**Never measure a crop that has already been cut.** A crop cut flush has no
paper outside the figure, so the boundary is not in it; the fit finds nothing
and returns **level**, and that reads like proof there was nothing to rotate.
It is a false negative that looks like a pass, which is the worst kind. MEASURED
on 8703: measuring the delivered crops put **62 of 103 into NO REFERENCE** for
want of paper that existed one pixel outside the cut, and every `rot` in the
worklist stood at `+0.00`.

What to fit, in order of what the figure offers:

1. **TEXT LINES INSIDE THE FIGURE**, where it has them — a screen dump, a
   printout, a labelled diagram. Row-profile over the interior. **They decide**,
   because a printed frame need not be square and the lines are what a reader
   sees as level. MEASURED on 8703: `77-2`'s frame reads −0.42° at the top and
   its text lines +0.01° — the frame is bent, the figure is level, and rotating
   it would have tilted a level picture.
2. **THE PRINTED EDGE**, top and left, robust fit to the paper→ink boundary,
   with `n` and `rms` kept. An `rms` over ~2 px means the edge was not found:
   write **NO REFERENCE**, never `+0.00`.
3. **NOTHING** — a cut-out photograph, a frameless drawing, a circuit. **NO
   REFERENCE**, and it is not a crop measured at zero.

Where top and left disagree and the figure has no lines, say which edge was
taken and why, in the row. Do not average two edges: they disagree because the
frame is not square, and the mean of a bent frame is not an angle.

**On a page that is itself being re-levelled, the figure's angle is its measured
edge MINUS the page residual** — that is what is left after the re-level. On
every other page the measured edge IS the figure's absolute angle.

`rot` is `-(figure angle)`: r150 defines `rot` as + clockwise, and the rotation
has to undo the tilt. VERIFIED against a published precedent rather than
reasoned — 8702's p148 figures measure +0.18/+0.17/+0.16 and their recorded
`rot` is −0.21/−0.16/−0.21.

### THE ORDER IS MEASURE, ROTATE, THEN CUT INWARD — AND THE INWARD CUT IS NOT OPTIONAL

1. **MEASURE** on the master, in the cut's rectangle grown ~60 px, as above.
2. **ROTATE** by `-(figure angle)`, bicubic, paper colour as fill.
3. **CUT INWARD**, to the figure's own boundary — the inside of its printed
   frame, or where its ink ends if it has none.

**Step 3 is where the surrounding white goes, and rotating makes it
mandatory.** A rotation turns the content inside a fixed rectangle, so the
corners that were figure become FILL: MEASURED on 8703, all 24 rotated crops
went from 0 px of pure paper on their edges to 1-3 px. Trimming back to the
original rectangle keeps that fill. The cut must come after the turn.

**And the inward cut is owed whether or not the crop was rotated.** MEASURED on
8703, found only because the rotation work measured the edges for the first
time: `143-2b` carried **295 px — twelve millimetres — of blank page to the
left of its printed frame**, and `146-2` 176/188 px left and right, both in the
ORIGINAL cuts. Nothing had ever looked, because nothing measures a crop's edges
unless something else forces it to.

**FLAG, NEVER AUTO-TRIM**, and run BOTH predicates — see *THE TWO TRIM
PREDICATES FAIL IN OPPOSITE DIRECTIONS* below. On 8703 a line-fraction test
flagged **24 of 24** rotated crops and the pure-paper DEPTH test reduced it to
**two**: the first was measuring 1-3 px of rotation fill as though it were a
margin. One predicate alone is a number, not a finding.

### A ONE-OFF THE OWNER NAMES AS A ONE-OFF DOES NOT BECOME A RULE

8702's p171 border was handled by hand and the owner said **"don't learn from
it"**. Record such a thing in the issue's log and stop there: do not generalise
it, do not add a predicate for it, and do not let the harvest turn it into a
rule the next issue has to satisfy. The harvest's job is to find the general
case behind a correction — but when the owner has ruled that there is no
general case, inventing one is a defect, not diligence.

### NO CROP MAY BEGIN OR END WITH A LINE OF BARE PAPER

Before the folder is opened, flag every crop whose outermost rows or columns
are **bare paper counted as a RUN inward** — a line counts as paper when fewer
than **1 %** of its pixels fall below **250** on the per-channel minimum. It is
a few lines of numpy and it is the cheapest true statement about a cut edge
there is: a figure's own boundary is where its ink starts, so paper at the edge
means the cut missed the picture.

> **NOT "entirely pure paper (255/255/255)".** That is what this said until
> 8702 and it is blind in two ways, both measured: a single line is not a run,
> so a cut two lines out passes on its second line; and ONE speck of scanner
> dust at 254 makes a line "not pure", which is exactly what hid 10-x1's
> all-255 second row and let three pure-white columns ship on 10-x2. The
> fraction and the run are the fix, and the channel must be pinned — on 10-x3
> an unpinned channel read the run as 2 where the per-channel minimum reads 1.

```python
# `a` is the crop as RGB; the PER-CHANNEL MINIMUM is the ink measure.
ink = np.array(img.convert('RGB')).min(axis=2)

def paper_run(lines, frac=0.005, thr=200):  # lines of `ink`, from the edge INWARD
    k = 0
    for l in lines:
        if (l < thr).mean() < frac: k += 1
        else: break
    return k                                 # flag any side with k > 0
```

> **THE THRESHOLD WAS 1 % UNDER 250 AND IT WAS BLIND ON TWO ISSUES.** Measured
> on 8702, where it works; measured again on SH11 and SH09, where this scan's
> paper is speckled and **2.3 % to 17.7 % of a blank line falls under 250**.
> Not one of 500 blank margin lines on five SH11 pages passes a 1 % test, and
> SH09's run 2.3–3.3 %. The predicate therefore **never calls a line paper on
> these issues, so the flag can never fire** — the silent kind of green.
>
> Planted the failing case with REAL blank margin paper from the same scan,
> prepended to three delivered crops:
>
> | lines of real paper planted | 1 % under 250 | 0.5 % under 200 |
> |---|---|---|
> | 5 | **0** | 5 |
> | 20 | **0** | 20 |
> | 50 | **0** | 50 |
>
> Speckle lives between 200 and 250; ink does not. Dropping the threshold to
> 200 separates them on every issue measured, and the fraction goes to 0.5 %
> because the speckle it must now ignore is sparser. SH11's builders reached
> the same pair independently while trimming, which is how this was found.
>
> **It costs false flags, and that is the right direction.** A pale cyan or
> yellow ground can sit above 200 on the per-channel minimum and will now be
> called paper — SH11's `9-1` is one, 29 rows of the white screen above a
> screen dump's first text line. A flag costs a look; a flag that cannot fire
> costs the figure. The whole doctrine below depends on this predicate being
> able to speak.

**AND 0.5 % UNDER 200 STILL MISSED 95 PX OF PAPER.** The corrected pair ran
over SH11's first cut and reported one flagged crop. MEASURED on the re-cut,
2026-11-29: `9-12` carried **95 px** of bare paper outside its box on the
right and `72-19` **69 px** above its screen, with 6 and 10 px more on
`43-9`/`43-10`. Both missed edges are speckled hard enough that even 0.5 %
under 200 reads them as content. **`< 0.2 % under 128` fires on them and on
nothing else measured** — pushed below the speckle entirely, where only real
ink lives.

Run BOTH predicates and flag on either. The looser one catches a pale tint
mistaken for paper; the tighter one catches paper this scan's speckle hides.

**AND THE FLAG MUST SEPARATE TWO KINDS OF WHITE AT AN EDGE.** The white inside
a frame that has just been cut off is not loose paper — `9-9`'s 41 left
columns are the inside of its removed box and belong to the figure. Loose
paper outside the artwork is. They read identically on any predicate, because
they are the same white. **What tells them apart is what lies just outside the
crop:** look 40 px out in the `_1cm` image for the rule the cut was taken
inside of. Rule there → the white is the frame's inside, keep it. No rule →
it is margin, and the cut missed.

**SAY WHICH CHANNEL. An unpinned predicate gives two answers.** Written as
`(l < thr)` with no statement of what `l` is, this reads equally as luminance
or as the per-channel minimum, and control and the builder duly measured
8702's `10-x3` right edge as 2 and as 1. MEASURED over all 92 with both: they
disagree on **exactly one crop, at the boundary** — that column has 13 pixels
below the threshold where 1 % of 1426 rows is 14.26.

Use the **per-channel minimum**: a pixel is ink if ANY channel is dark. It is
the right measure for a magazine full of pale tints, where a cyan or yellow
ground can sit above a luminance threshold while being plainly not paper — and
it errs toward calling a line CONTENT, which is the safe direction here, since
a wrong trim costs a figure and a wrong keep costs a look.

**THE OBVIOUS VERSION OF THIS CHECK HAS THE `-trim` BUG IN IT.** The first
version written here was `(pixels == 255).all()` on the OUTERMOST LINE ONLY.
It fails the same two ways:

- **"all 255" is an any-pixel predicate**, so scan noise defeats it — a paper
  line reads 254, not 255.
- **One line is not a run.** A single dark pixel in line 0 hides whatever is
  behind it. MEASURED on 8702's `10-x1`: its top row has min 246, **its second
  row is literally all-255**, and the check reported nothing. That is dust
  holding an edge, in the very check written to catch dust holding an edge.

So: a FRACTION of the line, and count the RUN inward. MEASURED over 8702's 92
crops with the corrected predicate: five carry a leading paper run and **all
five are among the nine that were cut by the broken instrument** — `22-2` B28,
`22-1` R3 B4, `10-x1` T3 B1, `10-x3` L1 R2, `14-0` T1. The 83 cut with the
fraction instrument and reviewed by eye: zero.

**FLAG, NEVER AUTO-TRIM.** A figure that legitimately ends in white with no
frame would be damaged by an automatic trim, and nothing in the measurement can
tell the two apart. Flagging costs a look; trimming costs a figure.

**8702 supplied the case that proves it.** `22-2`'s bottom shows a paper run of
**28 lines** — and those lines are the panel's own bottom frame rule, printed
too pale to cross the threshold. An auto-trim would have eaten the frame it
was meant to find. One measurement, two opposite meanings, and only a look
separates them.

**AND IT IS ONE OF A PAIR, BECAUSE THE TWO TRIM PREDICATES FAIL IN OPPOSITE
DIRECTIONS.** This was written as if it were sufficient. It is not:

| predicate | how it fails | what catches it |
|---|---|---|
| **any pixel** within fuzz of white holds the line (ImageMagick `-trim`) | **under-trims** — one dust speck anywhere in a column holds the whole edge | the pure-paper flag above |
| **a fraction** of the line is darker than a threshold | **over-trims** — a faint edge, a pale ground or a thin frame rule falls under the fraction and is eaten | a band test on the OUTSIDE of each edge |

MEASURED on 8702: the 83 crops of the main pass used the fraction predicate
(>3 % of the line darker than 235) and its eye review grew **56** boxes, which
is the over-trim showing up. The nine used `-trim` at 6 % fuzz and `10-x2` kept
three columns of bare paper, which is the under-trim showing up. **Run both
flags. Neither predicate is safe alone.**

### THE OWNER'S TIE-BREAKER: WHEN IN DOUBT, CUT INTO THE IMAGE

Every predicate above answers *is this line paper?* and each of them has a
band where the answer is a judgement. **The owner has ruled which way that
judgement goes, four times across two issues, and his sentence outranks any
reading of the pixels:**

> 2026-12-04, 8703: *"did we crop right? the rule is to crop enough that the
> surrounding white is gone"*
> 2026-12-06, 8703: *"line is outside the ink, crossing white surrounding
> pixels"* -> NO PAPER KEPT INSIDE THE CUT
> 2026-12-06, 8703: *"see, i want this fringe cut off"*
> 2026-12-15, 8704: *"crops: like last time, they should err on the side of
> cutting into the image so that the white bg is completely gone. this was
> done wrong again this time"*

**So the direction of the doubt is settled: a line that cannot be classified
is CUT, not kept.** Image lost to an inward cut is a cost he has accepted in
writing; paper kept inside the cut is a defect he has rejected four times. Note
that this REVERSES, for the cut itself, the "errs toward calling a line
CONTENT" direction stated for the per-channel minimum above: the predicate may
err toward content, the CUTTER may not.

**An explanation of the white is not a licence to keep it.** 8704's first cut
kept nine edges of bare paper and wrote a true sentence beside each one -- *the
photo's own pale ground fading toward white*, *the photo's pale cream ground
rectangle*, *the white between the hardcopy's border and the caption*. Each was
correct as a description and none of them is a reason. **Only the cutter's
record (`frame_cut`, `pad`) keeps white at an edge** -- the figure's own margin
inside a frame that was removed, which is the one exception he himself carved
out, 2026-12-06: *"those inside a rectangle just crop the inside of the
rectangle ... that would give the image some room"*. White by design is kept;
white with a story is cut.

**AND A CROP OF TYPE DOES NOT GO THROUGH THE INK-SHARE PASSES AT ALL.** The
paper, fringe and blend passes decide an edge from the share of ink in a line
against the edge's own ground. A dense block of type IS a ground by that
measure, so the pass reads the white between the lines as paper and trims
"paper" out of the words. MEASURED on 8704's `175-xa`/`175-xb`, the two halves
of a reader questionnaire: the same pass cut into type at the top of one and
the bottom of the other, 14 px and up to 32 px. **Both were caught by looking
-- once by the ink-boundary check, once by eye -- and neither by a gate**,
because every gate here measures paper, and type at an edge is not paper.

So: classify the crop before trimming it. A crop whose content is TYPE -- a
questionnaire, a table, a listing, a printed form -- takes the ink-boundary
check and nothing else. The photograph passes are for photographs.

**AND THE TIE-BREAKER HAS A BOUND: A PHOTOGRAPH'S OWN GROUND IS CONTENT.** The
owner drew it the same day he gave the tie-breaker, on two crops of one issue:

> *"25-2 cut at the top"* and *"25-4 cut too heavily, there is beight bg that
> needs to stay"*

What must go is **the page's paper** around a figure. What must stay is **the
photographer's ground** -- 25-4's beige studio sweep, 25-2's pale grey behind
the machine. That ground is inside the picture: it is the framing the
photograph was made with, and cutting it is cutting the photograph, not
trimming the page. MEASURED on 8704: cutting to the outermost ink mark took
140 px off 25-2 and with it the top of the case, vent slots and back edge now
running off the edge of the crop.

**The instrument that separates them is the HALFTONE SCREEN, not the ink.** A
photograph's ground is screened everywhere, including where it is nearly
white; the page's paper is not screened at all. So an unframed photograph's
boundary is WHERE THE SCREEN ENDS, which is precisely what a brightness or
ink-mark test cannot see on a pale ground. **Measure it on the 2400 dpi
master, never on the 600 dpi crop** -- r005 states the reason: at 600 dpi the
cell is 4.5 px, every dot blurs to a grey, and screen and tint become one
measurement.

**The general form, because it is why this happened:** these passes were
written for FIGURES ON PAPER -- line art, printouts, framed boxes -- where
everything pale is the page. An unframed photograph breaks that assumption.
Any pass that trims by brightness or by ink must first ask which of the two it
is looking at.

**A CROP IS A RIGID TURN OF THE PLATE. SQUARING A FIGURE IS THE OWNER'S WORD,
ONCE, PER FIGURE.** A rotation moves pixels without changing what the printed
thing is; a four-corner (projective) resample changes its shape. The first is
ours to decide from a measurement, the second never is. MEASURED on 8704's
`50-0a`, a lead photograph pasted into the page at ~25 deg: fitted on the
straight regimes alone, its top reads 25.04 deg against its left 26.04, bottom
25.90 and right 25.99 -- a corner of 89.0 deg, the top the odd edge, the print
trimmed and pasted out of square. **No rigid angle removes both costs**: level
the top and the sides lean 0.89 deg, level the other three and the top leans
0.87, and in each case the inward cut that keeps paper out takes 3.7-4.2 % of
the photograph. The owner was shown all three, labelled in one image with px
lost, worst slant and whether geometry was altered, and chose the squared one
(2026-12-15: *"C"*).

So the standing shape of this decision, for the next figure like it:

- **the default is the plate** -- a rigid turn, cut inside, the printed
  out-of-square left as printed;
- **a projective rectification needs his word on that figure**, against a
  labelled comparison, never a pass's default and never a tie-breaker's
  consequence;
- **it is declared in `reviewed/` with its numbers** -- the four fitted edges
  with their evidence length and rms, the corner angles before and after, the
  maximum stretch in px, and his sentence -- and the refused candidates are
  kept beside it, so the decision reads without the conversation that produced
  it.

**Fit an edge only on its straight regime** -- a ragged paper edge is not a
line, the straight part of it is -- and count and state the samples you
excluded. **But the re-measure that does it is an instrument too, and this one
was wrong first.** On `50-0a` the straight-regime re-fit came back with the
corner SQUARE (89.97 deg) and the shape a parallelogram, which would have
reversed the finding and removed the reason for asking the owner at all. The
cause was a sign: the edge's slope was added to the line angle the wrong way
round on the edges whose offset axis runs against the line direction, so the
two edges that disagreed appeared to agree. It was found while rebuilding, not
by any gate. **An angle's sign is where this corpus's measuring bugs live** --
8703 had two in one night, in control's own fix and in `r145`'s rotate -- and
**a re-measurement that overturns a finding must be checked against a plant or
an independent path BEFORE it is used**, exactly as a cut-twice gate checks a
cut. The numbers above are the corrected ones; the issue's `reviewed/` file
carries the erratum.

**AND THE PROSE IS NOT THE INSTRUMENT. This section's own failure.** Every
predicate above was written here after 8703, and the passes that implement them
-- the paper-run rule, the fringe's colour distance, the ramp-shaped blend
line, the white-area no-colour list, the ink-boundary stop that keeps a cut out
of type, the white-by-design table read from the cutter's record, the
printed-matter-outside test -- were left in a build directory
(`~/DNB/8703/tmp/tight/`) belonging to a session that has since ended. 8704
cut with its own cutter, re-derived the thresholds, and **reproduced the fault
the rule describes in full**, down to the same classes of edge. A predicate
that lives only as prose is re-implemented by every build, and a
re-implementation is a new instrument with new blind spots. **The passes
belong in the repo beside this rule, with their records, and a build ports
them rather than deriving them.**

### AND THE MIRROR CHECK: INK THAT CONTINUES PAST THE EDGE

Every flag in this step so far asks whether the cut stopped too FAR OUT. None
of them can see a cut that went too DEEP, and that is the error that loses
something. **Ask the opposite question at the same time: does the ink on the
outermost line continue in the line just outside it?** If it does, the cut
crossed the artwork rather than cleared it.

MEASURED on SH11, 2026-11-29, when the padding sweep ran this test over the
unframed crops for the first time: **`72-6b` had lost its entire y-axis label
`Amplitude`** — 54 px of it, outside the cut. `72-6a` had lost 23 px of the
left edge of the NOISE/VCO/keyboard boxes, `72-5a` part of `U_A/U_E`, `67-13`
the end of a dimension line, and a handful more 1–5 px of a stroke's fringe.
Every one of those crops passed the bare-paper flag, every cut was
byte-identical to the master, and v1 would have shipped them.

The test costs nothing and it is the mirror image of the one above:

> paper on the edge line → the cut MISSED the picture.
> ink continuing past the edge line → the cut WENT THROUGH it.

Grow back to the artwork's own edge and **repeat until stable**: one growth can
expose more ink one line further out. Run it before padding, so the padding is
measured from the figure and not from the place the cut happened to land.

### AN UNFRAMED FIGURE IS PADDED — FLUSH TO THE INK IS NOT A BOUNDARY

Owner, 2026-11-29: *"for images like 72-5a.png with no outline, we need to add
SOME padding"*.

**A framed figure already has its margin and an unframed one has none.** The
box cut leaves the white that was printed inside the rule, so a framed crop
arrives with air between its edge and its artwork. A figure with no printed
box is cut to where its ink starts, so its artwork touches the file's edge on
all four sides — and the two then sit on the same page looking like two
different kinds of object, the unframed one cramped and bleeding into the
text around it.

**The padding is the plate's own paper, grown outward from the cut — never a
white fill.** Three reasons, and the first is the one that decides it: a grown
crop is still a SUB-RECTANGLE OF THE MASTER, so every verification in this
step survives unchanged, byte-identical comparison included. A composited
margin would be the first invented pixel in the chain. It would also have to
guess a tone: this paper is not white, it is a speckled 240-ish ground that
differs page to page, and a flat fill shows against its own scan.

**How much: the issue's own figure margin, measured, not a number from this
file.** Take the median distance from the frame rule to the nearest artwork
across the issue's FRAMED crops — that is the margin the magazine's own
layout used for a figure of this kind — and give every unframed crop the same,
uniformly on all four sides. The framed and unframed figures then carry the
same air on the page, which is the whole point. Record the figure in the
delivery note as measured, with the population it came from.

**Stop one clear line short of foreign ink.** Growing outward runs toward body
text, a neighbouring figure or a column rule. Where the full padding would
reach any of it, take what is available and clamp, exactly as `_1cm` clamps at
the page edge — and say so per side in the note, so a short side is a recorded
clamp and not a mistake.

**WHAT IS NOT PADDED: A FIGURE WHOSE OWN EDGE IS ALREADY A BOUNDARY.** The
cramped look comes from line art that simply STOPS at the file edge. A figure
that ends in a continuous edge of its own does not have it, and padding one
would only float it. So: no padding for a framed figure (its margin is the
white inside the rule), for a photograph (its edge is the photograph's edge),
for a filled or reverse-video screen (the ground runs to the boundary), or for
a drawing that carries its own printed border. MEASURED on SH11: 16 crops
padded on four sides, three more on single sides the first cut had taken to
the artwork instead of to the frame; the photographs `67-1..9/11/12/14`, the
filled screens `43-0`, `43-6`, `57-1`, `72-16..23` and `72-0`'s own drawn
border excluded on this test.

**AND THE OUTSIDE-RULE WINDOW MUST REACH 150 PX, OR A FRAMED SIDE READS
UNFRAMED.** The window that looks outside the crop for the rule it was cut
inside of was 40 px, which is right for a cut taken AT the rule. It is wrong
for a cut taken at the artwork: SH11's `72-9` has its frame rule **83 px**
above its title and `72-5d` **43 px** to the left of its prose, so both read
as unframed sides and would have been padded instead of grown to the rule.
150 px covers every case measured. A side that finds a rule in that window is
a frame side cut short, not an unframed one.

**AND THE BARE-PAPER FLAG CHANGES MEANING FOR THESE CROPS, OR IT FIGHTS THIS
RULE.** *NO CROP MAY BEGIN OR END WITH A LINE OF BARE PAPER* exists to catch a
cut that MISSED the picture, and an unframed crop is now paper on every edge
by construction. So for a crop the worklist marks unframed, the flag no longer
asks whether there is paper. **It asks whether the paper matches the intended
padding** — flag any side short of the target, or more than one line over it,
on either predicate. For framed crops nothing changes.

### `-trim` FOLLOWED BY `-shave` IS BROKEN BY CONSTRUCTION — AND IT ATE PLATE

The command that cut 8702's first nine:

```
magick NNN.png -crop WxH+X+Y +repage   -bordercolor white -border 1 -fuzz 6% -trim +repage -shave 1x1 +repage
```

The 1 px border is added so a picture lying flush to the crop edge is not eaten
by the trim. **But `-trim` removes that border itself** — it is background by
construction — so by the time `-shave 1x1` runs there is nothing left of it,
and the shave takes **one line of real image off every side**. MEASURED on
`10-x2`: the shaved lines held 80 ink pixels on the right, 34 at the bottom, 2
at the top. That is plate, thrown away, and no check saw it because a crop one
pixel too TIGHT looks like a crop.

On the left the same command did the opposite: a dust speck 4 px outside the
photograph (two pixels, min 216) held the trim, the shave then removed the
speck's own column, and three columns of pure paper were left standing with
nothing visible to explain them. **One command, both failure directions, on one
edge each.**

**The general defect is not the fuzz value. It is that a cleanup step removed
something it had not checked was still there.** `-shave 1x1` is a blind
positional operation that assumed the state its own earlier step had destroyed.
Where you add a guard and then remove it, remove it by measuring what you
added, or arrange that it cannot be consumed — never by position alone.

So: **do not pair `-trim` with `-shave`.** Trim on a fraction-of-line
predicate, with no shave after it, and let the two flags above police the
result.

MEASURED on 8702, which is also why this is here: of 92 crops exactly **one**
tripped it — `10-x2`, three pure-white columns on the left, so its edge sat
0.13 mm outside a near-black photograph, where a white sliver is as visible as
a defect gets. The owner found it in the `_1cm_box` file, which is precisely
what that file is for. The other 91 measured zero on all four sides, so the
trim was provably a no-op on every one of them — **including the panel crops,
whose frame rule is ink at the outermost line.**

**And the one that tripped it was the one that had skipped the measurement.**
The 83 crops cut in the main pass went through an edge-ink check and an eye
review that recut 56 of them; the first nine were cut before that instrument
existed and were then frozen, on control's instruction, because the owner had
approved them. Eight were tight by luck. **An approval is not a measurement**,
and freezing a set puts it outside every check invented afterwards — so when a
later pass builds an instrument, run it over the frozen set too and report the
result, even when nothing is expected to change.

- `<name>` is the **final r150 name** — `8-0`, `10-x1`, `22-3`, `67-2a` — so an
  accepted crop moves into `issues/<ID>/` unchanged. Never a lettered start
  page: Verification 1 matches `[0-9]+-[0-9a-z_]+\.png`, so page 8a's lead
  image is `8-0.png`.
- **1 cm at 600 dpi is 236 px** (600 / 2.54 = 236.22), so each `_1cm` file is
  exactly **+472 px in each axis** over its tight twin.
- `_1cm` and not `-1cm`: a `-` suffix reads as the figure-numbering grammar.

### Cut from `masters600`, not from `sheets600`

The worklist's rows are in the `sheets600` frame because that is the file the
OWNER opens (see the section below, which still stands for his re-cuts). **Our
own cuts come from `masters600`**, where every other step looks, translated by
each page's `sheet-box`. Find the translation by exact pixel match, not by
arithmetic alone, and say in the README that you did.

### The boundary is the artwork's, never the pen stroke's

A box on a worklist — his or ours — says WHICH artwork. The master says WHERE.
Cut to the photograph's own edge, the diagram's ruled frame, the illustration's
extent; a white sliver along one side means the box was followed instead of the
picture.

**A framed or tinted panel is part of the figure.** MEASURED on 8702's `22-1`,
`22-2`, `22-3`: the magazine sets Bild 1-3 as panels with a thin frame rule,
and 22-1's yellow tint is unarguably the figure's own. Cutting the other two to
the bare drawing would have left three siblings of one article inconsistent
with each other. Keep the panel, keep the frame, and keep the white inside the
panel — on 22-2 that white is the point the diagram is making.

**A caption printed OUTSIDE the frame is never in the crop.** It becomes
`<figcaption>` text and is re-read from the print at placement.

> **AND THIS SENTENCE CONTRADICTED THE ONE ABOVE FOR TWO ISSUES.** Written flat
> as *"captions are never in the crop"*, it reads as a blanket rule and the
> section *PROSE PRINTED INSIDE A CUT FRAME GOES WITH THE CROP* says the
> opposite for the case it names: a caption set INSIDE the frame is part of the
> composition, **the crop keeps it, and the `<figcaption>` is still written**.
> SH11's builder hit both and asked the owner which governs — a question this
> file should have answered, not raised. The specific rule governs: outside the
> frame, cut it; inside, keep it and write the figcaption anyway. SH11 has 20
> of them (172-1..5, 37-1..3, 57-2_3, 72-3, 72-7..15, 72-t7, 72-25a/b) and
> they stay in.

### Clamp at the sheet, and say so

A `_1cm` box can run off the sheet. Clamp it to the master's own bounds, **pad
with nothing**, and name every crop that could not get its full centimetre,
with how much it got on which side. MEASURED on 8702: the masters are 4961 x
7016 — exactly A4 at 600 dpi — and `22-1_1cm` at 4841 px wide clears the left
edge by 17 px, 0.7 mm. The full-width figures have no room for a second
centimetre. **A wide crop that is quietly not wide is worse than no wide crop**,
because it is read as context that is not there.

### Verification — the pair, not the dimensions

A dimensions line cannot tell you the growth was centred, or that nothing was
resampled on the way. Compare the pixels:

```python
# every pair, before the folder is opened
t = Image.open(f'{d}/{n}.png').convert('RGB')
w = Image.open(f'{d}/{n}_1cm.png').convert('RGB')
assert (w.width - t.width, w.height - t.height) == (472, 472)   # unless clamped
assert w.crop((236, 236, 236 + t.width, 236 + t.height)).tobytes() == t.tobytes()
```

The centre of the wide crop must be **byte-identical** to the tight one. That
proves the two files are provably the same region of the same master, which is
the only thing that makes the comparison worth his time.

### Hand it over

- A `README.txt` in the folder: what the three kinds of file are, which master
  set they came from, that they are raw and unclassified, the clamping and
  open-edge notes, and the readings you want his eye on. Text, and short.
- **NO CONTACT SHEETS AND NO DOWNSCALES.** Owner, 2026-11-17, while a set of
  paired sheets was being built for him: *"dont show me downscales or contact
  sheets, just 3 files per crop that i asked for"*. The folder he opens holds
  the three files per crop and the two text files, nothing else. A reduced
  overview is the build's convenience, not his: he is judging a boundary at
  the pixel, and an overview cannot show him one. It also quietly broke the
  instrument — a 1 px line at 600 dpi is 0.042 mm and does not survive any
  downscale, so a sheet would have had to thicken the very line whose position
  is the thing under review.
- `open` the directory.
- They stay in `crops_v1/`. Nothing enters `issues/<ID>/` until he has passed
  over it, and nothing is classified, converted or placed before then.

### Flag a reading, do not ask a question

Where a boundary is genuinely ambiguous, cut your best reading and name it in
the README. A flagged guess he can correct in the picture beats a question that
stops ninety-three crops while it waits for an answer.

**And apply the survival gate before you flag a MARK.** MEASURED on 8702's
`11-x`: faint purple dashes crossed the cyan corner of a Sonderheft cover at
600 dpi, correctly left untouched and raised. But the crop is a colour figure,
`convert-scans.sh` resizes bucket `c` to 25 %, and at the delivered 150 dpi the
corner is clean — nothing survives that reads as a dash. No census row, no
crop to the owner, nothing repainted. *Surface every mark with a crop* still
stands; what the gate adds is that the arithmetic answers first, and his
attention is spent only on what a reader could see.

## THE WORKLIST'S GEOMETRY IS IN THE `sheets600` FRAME — SAY SO IN ITS HEADER

**You look at `masters600`, the owner cuts from `sheets600`, AND THEY ARE NOT
THE SAME COORDINATE SYSTEM.** Every rule that tells you to look at a page names
`masters600`; r000 hands the owner `sheets600` at the end of 005; until
2026-11-06 nothing said that a box measured on the one lands somewhere else on
the other.

The relation is exact. Step 005 crops the traced page out of the sheet and
anchors it at the canvas's top-left, so

    sheet_x = master_x + sheet-box.x0
    sheet_y = master_y + sheet-box.y0

with `sheet-box` read from `<tmp>/masters600/NNN.stamp.txt`. It is a pure
integer translation — no rotation, no scale, because both images are levelled by
the same measurement. VERIFIED on SH09 pp 030, 119 and 139 by correlating a
400x400 master patch into the sheet: **r = 1.00000 at exactly that offset**,
residual 0 px in both axes.

MEASURED on SH09, 2026-11-06: **162 of 168 pages carry a non-zero offset**, up
to **86 px in x** (p099) and **14 px in y** (p042) — 3.6 mm at 600 dpi, which is
the width of a figure's edge. The canvases differ as well (`masters600`
5457x7181 against `sheets600` 5040x7203-7205, and about 5290 wide on the four
cover pages), but that difference is fabricated margin and moves nothing; only
`sheet-box` does.

So, two lines of the worklist's job:

- **measure its boxes on `sheets600`**, the file the owner actually opens, and
- **say in the header which frame they are in**, the way SH09's does.

A row is a rough `WxH+X+Y` that the owner refines by eye, so the frame has never
been fatal — but it is a systematic shift of up to 86 px on 96 % of pages, and
that is exactly the error that survives by looking like a rough number. SH8608's
worklist quoted the master frame and said nothing; its tmp is gone, so how far
that reached cannot be recovered.

## A BLACK BOX ROUND A FIGURE GOES — BUT FIRST, IS IT A BOX?

Owner, 2026-11-17: *"22-* black box goes. 46-4 stays because its really in a
table shape, i.e. line inside that touch the border. all others black box
goes"*, and *"when losing the box, crop JUST INSIDE the box, dont find the
minimal bounding box of the content"*.

**CUT AT THE DEEPEST THE RULE REACHES ALONG THE SIDE, NOT THE TYPICAL.** A
printed panel is rarely square to the crop, so its rule crosses the boundary
diagonally: a cut taken at one measuring point leaves the rule standing wherever
it runs deeper. Owner, 2026-11-17, on a crop that had already been cut: *"31-2
still has black in the outer edges. when we avoid a box, we need to do it all
the way"*. Measure the band in overlapping chunks across the **whole** side and
take the maximum, discarding chunks more than ~5 px past the side's median
(that is content touching the rule, not the rule). On 8702 this cost 1–4 px
more per side and removed every remnant.

Three defects found in 8702's own cutter are worth naming, because each is easy
to write again:

- **the chunk loop skipped each side's last partial chunk** — which is exactly
  the far corner, and exactly where a tilted rule's residue sits;
- **the band was found with a `<128` threshold**, which misses the rule's
  antialiased fringe at 128–200 and leaves a grey line;
- **it cut at the typical depth rather than the deepest.**

**The cut is a fixed distance from the rule, never a search for content.** Find
the band's peak within 45 lines, then cut at the first line past it whose dark
fraction has fallen 75 % of the way back to the ground INSIDE the box — the
ground measured as the median of the lines 8–28 px past the peak. The inside
white and tint are kept by construction. **Do not apply the edge policy to a
crop you have just cut to its rule**; shrinking to content afterwards is the
thing this forbids.

### FINDING THE RULE: A RELATIVE STEP, NOT "IS THE INSIDE LIGHT?"

The detector's first form demanded that the 10 lines just inside the band be
under 0.25 dark — *"lighter inside"*. **That clause assumes a figure is paler
than its own frame, and a dark one is not.**

MEASURED on 8702's `156-1`, which the owner found by eye after the whole set
had been passed: a textbook rule, coverage **1.00**, 7–8 px thick, 1–2 px in,
on all four sides — rejected, because the hardcopy's dense halftone runs flush
to the rule and reads 0.39–0.45 just inside it. Its LEFT side is worse: the
content is solid dark, the saturated band never ends, and the thickness test
threw it out at 59 px. `83-1` had failed the same way and was hand-cut around
the problem instead of fixing it. **A hand-cut is how a blind spot survives.**

So:

1. **A rule is a band at ≥0.95 coverage, ≤15 px thick, starting within 12 px,
   whose mean coverage exceeds the mean of the 10 lines just inside it by
   ≥0.30.** A relative step, not an absolute level. A dark figure steps 1.00 →
   0.45 and passes; content that merely darkens inward has no step and is
   still rejected.
2. **A side whose saturated band runs past 15 px is `indeterminate`, not
   "no rule".** Say so. The rule may be there and inseparable from the content.
3. **FRAMED IS DECIDED PER FIGURE, NOT PER SIDE.** Two or more sides reading
   `rule` with continuity ≥0.8 make the figure framed, and the indeterminate
   sides are then cut at the inner offset the resolved sides agree on. Same
   lesson as the skew: **the figure is the unit of judgement.**

MEASURED over all 92 with the corrected test, which is the only reason to
trust it: it catches `156-1` (B/R/T rule at continuity 1.00, L indeterminate)
and **changes nothing else**. `39-0` now reads `rule` on four sides and is
still rejected by the continuity test at 0.09–0.17, so the tests compose.
Every dark photograph in the issue — `10-x3`, `30-1`, `27-x1`, `50-0`,
`135-0`, `160-x1/x2`, `162-x2` — produces only indeterminate sides and no
`rule`, so none is falsely framed. **A repair that finds exactly the case that
prompted it and nothing else is the one to ship.**

### TWO TESTS BEFORE YOU CUT, BOTH THE OWNER'S

**1. Is it a continuous line?** *"39-0 isnt a durchgehende linie. not a full
box."* Measure the **longest unbroken dark run along the side, as a share of
the side** — not the dark fraction, which a dashed line passes easily.

**2. Do hard lines inside touch it?** *"46-4 stays because its really in a
table shape"*; *"156-3 … its like a table, because there are clear hard lines
inside that touch the border."* Count lines running ≥80 px inward from just
inside the rule. **Two per side is the baseline — those are the frame's own
corners.** More than two means internal structure meets the border, and cutting
the border would leave those lines hanging in air.

MEASURED on 8702:

| crop | coverage | longest unbroken run | spokes | verdict |
|---|---|---|---|---|
| `39-0` ABENTEUER grid | 0.95–0.96 | **0.09–0.17** | 12–21 | not a box — dashed, and the grid's own edge |
| `156-3` Giga-CAD screen | 0.95–1.00 | 1.00 | **3–5** | a box, but a table: the window's hard lines meet it |
| `46-4` pin table | 0.98–1.00 | 0.24–1.00 | **6** | a table |
| the 18 that were cut | 0.85+ | ~1.00 | 2 | a frame: cut it |

**Coverage alone would have cut the crossword.** `39-0`'s outer line is 96 %
dark and 0.09 continuous — the cell boundaries with gaps where white cells meet
the edge. That is the single sharpest discriminator found here.

**Be honest about the second test's strength.** Continuity separates cleanly
(0.09 against 1.00). Spokes separate `46-4` clearly at 6, but `156-3` only at
3–5 against a baseline of 2 — that one still needs the eye. **Flag, never
auto-cut**, as everywhere else in this step.

**AND NEVER AUTO-KEEP EITHER. A SPOKE COUNT OF 3–5 IS NOT A VERDICT IN EITHER
DIRECTION.** MEASURED on SH11, 2026-11-29: the owner looked at `9-10` and said
*"9-10.png should not include border"*. The v1 cutter's log reads `9-10 …
FRAMED but kept (table-shaped; spokes 3)` — an automatic decision at exactly
the count this rule says needs the eye, taken in the one direction the
sentence above did not name. Re-measured, `9-10` has a rule on all four sides
at continuity 0.99–1.00 and **2 spokes**: a plain frame. "Flag, never
auto-cut" reads as a warning about over-cutting; the indeterminate band is
indeterminate, and the keep is a decision too.

So: in the 3–5 band the cutter leaves the crop as cut, writes `FLAG`, and the
delivery note lists it under PLEASE LOOK **with the counts**.

**AND THE PAPER COMES OFF BEFORE THE FRAME IS TESTED, NOT AFTER.** The two
tests run inward from the crop's edge, so loose paper outside the rule puts
the rule out of their reach and both come back wrong. MEASURED on SH11's
`9-12`, 2026-11-29: with 102 columns of bare paper still outside its right
rule — columns 0–101 hold no pixel under 200, column 102 is the rule's
antialiased fringe — the spoke count read 5 from v1's log and could not be
reproduced; trimmed to the rule, the corrected test reads **T4 B2 L5 R3** against a baseline of 2 — the
pie's solid slices at the top and left, the rule under the label row, a grid
line of the bar chart at the right. Real content meeting the border on two
sides: `46-4`'s case, and the frame stays. **Order the sweep paper → frame →
caption**, each step handing the next a clean edge to measure from.

`9-12` is also the counter-example to the tiebreaker. Every other `9-x` lost
its box, and matching the series is the argument r150 accepts at a count of 3
(`3-x1`, `72-2`). **It does not reach a count the test can resolve.** Where the
test speaks, consistency is the alternative offered to the owner, not the
reason for the cut.

**AND EVERY LINE OF THE DELIVERY NOTE ABOUT A FRAME IS GENERATED FROM THE
CUTTER'S LOG, NEVER WRITTEN BY HAND.** The second layer of the same miss: v1's
README said *"9-10 and 9-12 carry no printed box"* — the opposite of what its
own log had recorded, written from memory while summarising 104 crops. A
hand-written note that contradicts the log is worse than no note, because the
owner reads the note and the log is in a transcript nobody opens. Anything the
cutter decided is printed from what the cutter wrote down.

**AND A NUMBER THE CUTTER CHOSE IS NOT A NUMBER IT MEASURED.** The same
delivery reported *"95 px of bare paper"* on `9-12`'s right edge, then 101,
then 102. Only the last was measured; 95 was the trim STEP chosen for a
frame-cut version, which the frame cut then finished, and 101 was a trim that
left one column of paper standing outside the rule's fringe. A parameter is
not an observation, and a note that prints them in the same voice cannot be
checked by the person reading it. **Label each figure with what produced
it** — measured, or chosen — and carry exactly one figure per edge.

## `crops.txt` — WHAT WAS CUT, AND FROM WHERE

Every issue writes `issues/<ID>/crops.txt` at placement, one row per figure.
Owner, 2026-11-17, approving the format: *"cool format. crops.txt: commit it
too at the end"* — so it is **tracked, and it goes into the issue's squash
commit** with the articles.

```
# 8702 — crops.txt: every figure in this issue, as cut. Written at step 150.
#
#   file    the PNG in issues/8702/
#   type    resolution bucket (tools/convert-scans.sh):
#             bw   600 dpi bilevel        dots  600 dpi bilevel, screen removed
#             gray 150 dpi grayscale      c     150 dpi colour
#   origin  page and position of the cut in the 600 dpi master: NNN +X+Y
#   size    the cut, in 600 dpi pixels (c and gray ship at a quarter of this)
#   rot     rotation applied to THIS CUT, degrees, + clockwise; the page was not re-levelled
#   paint   rectangles painted white inside the cut, WxH+X+Y in the cut's frame; - none
#
file         type  origin          size       rot    paint
8-0.png      c     008 +740+787    1347x1118  +0.00  -
10-x1.png    c     010 +1782+1363  1531x1776  +0.00  -
22-4.png     bw    025 +277+4236   3232x2398  +0.00  948x282+104+2039
148-5.png    c     148 +400+4883   2119x1513  -0.38  -
151-1.png    bw    151 +2559+3399  2030x2138  +0.00  -
```

Columns are space-aligned to the widest cell, with a two-space gap. The three
decisions inside it, each of which is a rule and not a layout preference:

- **`origin` is the page AND the position in the master**, so any crop can be
  re-cut exactly, audited against the plate, or re-derived after a re-level.
  A crop whose origin is not recorded cannot be checked against anything.
- **`rot` is the rotation applied to THIS CROP**, degrees, + clockwise — and
  it is the whole audit trail for straightening, so it is never omitted. It is
  `-(figure angle)`, and it is the figure's ABSOLUTE angle that is undone, so
  the result is square on the website.
  **A FIGURE TILTED ON THE PLATE IS STRAIGHTENED HERE** (owner, 2026-11-17, on
  8702's four page-148 pictures; restated 2026-12-04), and this column is the
  only place that says so. **A crooked figure is never fixed by re-levelling
  the page** — the page is a facsimile and keeps the paste-up as printed. A
  page that is itself mis-levelled is a different finding and a different
  repair, in r005: *A FIGURE'S TILT IS NOT THE PAGE'S SKEW — THE TEXT IS THE
  PAGE'S REFERENCE*. Which of the two it is, is a measurement, and both can be
  true of one crop: then the page is levelled AND the crop is turned by what
  remains.
  **`NO REFERENCE` is a legal value and `+0.00` is not a synonym for it.** A
  figure with no measurable edge was not measured at zero; writing `+0.00` there
  is the false negative this rule exists to prevent.
- **`paint` lists every rectangle painted white inside the cut**, `WxH+X+Y` in
  the cut's own frame, space-separated, `-` when there is none. It is the only
  record that a figure's pixels were altered, so it is not optional. A caption
  removed by CROPPING leaves no entry — the size and origin already say it.
- **`size` is the cut, not what ships.** `c` and `gray` go out at a quarter.
  Two sizes in one table invites reading the wrong one, so the delivered size
  is derivable from `type` and stated in the header rather than given a column.

**Write it at 150, not at cut time** — `type` is not known until the crop is
classified, and a column that is blank on the first pass is a column nobody
trusts. It lives beside the articles rather than in `<tmp>` for the same reason
`figure_captions.txt` does: `<tmp>` is swept and this is the only durable
record of where each figure came from.

## Alt text — describe only what is visible

- **No identity claims** unless caption explicitly names the
  person.
- **No age / role / job inference.** `Person`, `Mann`, `Frau`, or
  describe what they're doing.
- **No interpretation.** "Person mit Programmlisting in der Hand
  neben einem Drucker" beats "Autor präsentiert sein Werk".

## Briefing for the sub-agent

The sub-agent must:

1. **Do not render the issue PDF.** It does not exist yet -- it is built at
   the END, by step 006 (`r000`, *THE PAGE IMAGE IS `masters600`*). The page
   image is `<tmp>/masters600/NNN.png`, already 600 dpi, deskewed, cut and
   graded by step 005, and it is the same file r010 OCR'd and r145 cut these
   figures from. Read it directly; there is nothing to render up front.
2. Generate `issues/<YYMM>/images.txt` worklist from the loose PNGs:
   ```bash
   find . -maxdepth 1 -name "*.png" -not -name "title.png" \
     -exec basename {} \; | sort -V | \
     awk '{printf "<figure>\n    <img src=\"%s\" alt=\"\">\n    <figcaption>XXXXXXXXX</figcaption>\n</figure>\n", $0}' \
     > images.txt
   ```
   `sort -V` is required (handles `49-9, 49-9a, 49-10`).
3. For every entry: read the relevant scan page from `/tmp`, find the
   article whose `64er.pages` covers the image's major-page number,
   place the `<figure>` after the `</p>` of the paragraph that first
   references it (or — for `-0*` title images — right after the intro,
   `<figcaption>` removed). Captions verbatim from print.
4. Use `git mv` to rename images whose filename's major page doesn't
   match the article they actually belong to (e.g. an image printed
   on page 56 but tied to the article starting at page 49 →
   `git mv 56-1.png 49-3.png`).
5. Beautify every touched HTML file at the end:
   ```bash
   npx --yes js-beautify --type html --indent-size 4 \
     --wrap-line-length 0 --replace issues/<YYMM>/*.html
   ```
6. Delete `images.txt` when it's empty.
7. **Do not commit.** Return a per-article placement table:
   `File | Figures placed | Inline images | Notes` rows. Flag any
   `git mv` performed, any `<figcaption>` omitted (no caption on
   scan), any placement that was a judgment call, any caption hard
   to read at 150 dpi (request a 600 dpi crop if uncertain).

Tell the sub-agent explicitly:
- Image reads belong in further sub-sub-agents (anti-memory + vision
  budget). Main image scanning must not happen in the orchestrator.
- `<figcaption>` is omitted entirely when the print has no caption
  under the image — do not invent.
- `alt` describes only what's visible. No identity / role / age
  guesses.
- Inline portraits (author bio photo) get
  `<img class="inline" src="…" alt="…">` without `<figure>`.

## Verification

```bash
# The repo venv, not bare python3 (CLAUDE.md): the step modules import
# numpy, scipy and PIL, which the system python here does not have, so as
# `python3` this check failed at the import rather than checking anything.
PY=${PYTHON:-.venv/bin/python}
dir=issues/<YYMM>

# 1. every loose PNG (excluding title.png) is referenced by exactly
#    one <img src=…> across the article HTMLs
# `find`, NOT `ls "$dir"/*.png`.  The glob is expanded by the SHELL, and zsh
# -- which is what runs here -- aborts the line with "no matches found" when
# the issue has no PNG yet, so the check died instead of reporting 0 (8702).
# find prints nothing and exits 0 on an empty directory, in every shell.
loose=$(find "$dir" -maxdepth 1 -name '*.png' ! -name 'title.png' | wc -l | tr -d ' ')
# The class needs `_`: a single photo carrying two printed captions is cut as
# one file named for both (SH8601's 26-5_9.png, Bild 9 and Bild 6 of the same
# plug).  Without it the check reported 105 files against 104 references and
# looked like a lost image.
# COMPARE THE SETS, NOT THE COUNTS.  Two counts being equal says nothing: a
# dangling reference plus an unreferenced file cancel out, and so does one
# file referenced twice.  Both pass a count test and both were shown on plants.
comm -3 \
  <(find "$dir" -maxdepth 1 -name '*.png' ! -name 'title.png' \
      -exec basename {} \; | sort -u) \
  <(grep -hoE 'src="[0-9]+-[0-9a-z_]+\.png"' "$dir"/*.html \
      | sed 's/^src="//; s/"$//' | sort -u) \
  | sed 's/^\t/  referenced but no file: /; s/^\([^ ]\)/  file never referenced: \1/'
# and separately: no file referenced twice
grep -hoE 'src="[0-9]+-[0-9a-z_]+\.png"' "$dir"/*.html | sort | uniq -d \
  | sed 's/^/  referenced more than once: /'

# 2. no XXXXXXXXX placeholder left in any figcaption
grep -nE 'XXXXXXXXX' "$dir"/*.html && echo "  FAIL: placeholder caption survived"

# 3. images.txt is gone
[ ! -f "$dir/images.txt" ] && echo "  images.txt removed ✓" || \
  echo "  FAIL: $dir/images.txt still present"

# 4. each <img> has a non-empty alt (with the documented exception:
#    title images may have alt="" by design — they have no caption
#    and the title is the heading itself)
#
#    ESCAPE `<` AND `>` IN ALT TEXT.  An unescaped one passes this check --
#    it only looks for emptiness -- while breaking every downstream
#    `<img [^>]*>` regex, which stops at the wrong `>`.  MEASURED: the corpus
#    has 2, both `alt="Michael Scharfenberger, Chefredakteur<"` (8604/8 and
#    8606/8), so the second clause below exists to find them.
"$PY" -c "$(cat <<'PY'
import os, re, sys
d = sys.argv[1]
for f in sorted(os.listdir(d)):
    if not f.endswith('.html'): continue
    s = open(os.path.join(d, f)).read()
    for m in re.finditer(r'<img [^>]*src="([^"]+)"[^>]*alt="([^"]*)"', s):
        src, alt = m.groups()
        if not alt:
            # tolerated: -0 / -00 title images
            base = os.path.splitext(os.path.basename(src))[0]
            mm = re.match(r'\d+-0[0-9a]*$', base)
            if not mm:
                print(f"  empty alt: {f}  {src}")
        if '<' in alt or '>' in alt:
            print(f"  UNESCAPED </> in alt: {f}  {src}  {alt!r}")
PY
)" "$dir"

# 5. <figure> nesting clean: every <figure> has a matching </figure>
"$PY" -c "$(cat <<'PY'
import os, re, sys
d = sys.argv[1]
for f in sorted(os.listdir(d)):
    if not f.endswith('.html'): continue
    s = open(os.path.join(d, f)).read()
    o = len(re.findall(r'<figure>', s)); c = len(re.findall(r'</figure>', s))
    if o != c: print(f"  mismatched figure tags in {f}: open={o} close={c}")
PY
)" "$dir"
```

All five checks should pass. The orchestrator should also spot-read
3-5 placed figures to confirm captions look like real print text
(not a placeholder, not paraphrased, not synthesised from body
references).

## Evidence-in-report requirement

A previous sub-agent on a different rule claimed verification it never
ran (the `internsiv` OCR regression). To make that failure mode
impossible here, every image placement and every `git mv` the
sub-agent applies must be backed by **runnable verifier evidence
pasted verbatim into the report**:

- For each `<figure>` placed, paste the body line containing the
  first text reference (`Bild N` / `Bilder N und M`) the placement
  was anchored to, e.g.
  ```
  133 Computer-Simulation.html → "…wie in Bild 4 dargestellt…"
  ```
  so the orchestrator can confirm the figure landed after that
  paragraph's `</p>`.
- For each `<figcaption>`, paste the sub-sub-agent's verbatim caption
  read from the scan (the exact words the vision agent returned), so
  the orchestrator can confirm no caption was paraphrased or invented.
- For each `git mv`, paste a one-line statement of which page the
  image was visually located on (`Read <tmp>/masters600/NNN.png`)
  and which article's column it sat in.
- For each unplaced image, paste the one-line reason logged to
  `LOG.md`.

**No verifier output, no claimed placement.** A figure or rename
reported without the body-anchor line / verbatim caption / page
location evidence is treated as un-applied; the orchestrator will
re-dispatch. "Trust me, I read the scan" is never acceptable.

## Notes / lessons

- The 92-image 8607 placement run renamed exactly two files
  (`56-1/2.png` → `49-3/4.png`); rename-then-place is much cheaper
  than the alternative (placing then realising mid-article you've
  picked the wrong article).
- Body-text "Bild N" references that match no file usually mean the
  print rendered the figure as a typeset text table (e.g. memory
  layouts under "Neues zum Thema Sortieren"), or refer back to a
  previous issue (correction notes). Don't fabricate an image — log
  and skip.
- Multiple files for one Bild (`-3a`, `-3b`, `-3c`) go in **one**
  `<figure>` with a single `<figcaption>`.
- Plural "Bilder 8 und 9" → two separate `<figure>` blocks after the
  same paragraph.
- Always delegate scan reads to sub-sub-agents — the main thread
  should never load page PNGs directly.

## Layout arrows in captions are typesetting pointers, not text

A caption that ends in `▶` / `►` / `◀` / `▲` / `▼` is pointing the reader at
artwork placed somewhere awkward on the page (`Bild 3. Der fünffach vergrößerte
Buchstabe »A« ►`). In the HTML the caption sits with its figure, so the arrow is
meaningless — strip it.

## Vorschau teasers: the image goes at the END of its section

The Vorschau is a run of `<h2>` teasers, some of which carry a picture. The
picture belongs **after that teaser's text**, immediately before the next `<h2>`
— not directly under the heading.

Measured across all 30 Vorschau pages in the corpus: 25 issues place every
figure after the text, 4 place them all under the heading (8409, 8412, 8502,
8607), and none mixes the two. So the convention is settled and the outliers
are old defects, not a variant style.

The failure mode to watch for is subtler than "wrong end": the OCR tends to emit
the figure just BEFORE its heading, which makes it read as the tail of the
*previous* teaser. 8609 had the acoustic-coupler photo trailing "C 64 — die
Musikmaschine" when it belongs to "DFÜ für Sie", and the Beverly Hills (Axel F)
still trailing Vizawrite when it belongs to "Hardcopies in Farbe und ganz
klein". Match each picture to its teaser by subject, then place it at the foot
of that section.
