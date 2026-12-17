# Corpus queue — cross-issue findings, parked for assignment

Findings about **already-published issues** that a build turned up while working
on a different one. They are not the live build's work (r000: *the issue you are
working on is the scope*), and they are not control's either — control parks and
assigns; a sibling does them.

**This file exists because the queue kept living in a conversation.** A
multi-session queue must live in the repo, not in a scratchpad and not in a
summary: the scratchpad is wiped between sessions and a summary loses the
measurement. Every item here therefore carries **the check that re-establishes
it**, so the assignee never has to trust a remembered number — including when
the number here turns out to be stale.

Published HTML is edited freely; published PDFs and masters are not re-made
(owner). So everything here is an HTML, metadata or tools change.

---

## 1. `issues/8412/139` — IECOUT is `$FFA8`, the file says `$FFA5`

The Kernal table on p139 lists `IECOUT` and `IECIN` with the SAME address.

    grep -n 'IECOUT' -A1 "issues/8412/139 In die Geheimnisse der Floppy eingetaucht (Teil 3).html"
    # line 47-48: IECOUT  $FFA5      <- wrong
    # line 53-54: IECIN   $FFA5      <- right

**Confirmed three ways**: two routines cannot share one vector; `$FFA8` is CIOUT
and `$FFA5` ACPTR; and SH09 p39, which reprints this series, prints `IECOUT
$FFA8` / `IECIN $FFA5`. Found by SH09's 300 agent reading 8412 p139 at full
resolution. **Re-read 8412 p139 before editing** — the builder that reported it
did not re-read it itself, and the one-character fix is only safe if the page,
not the inference, says so.

## 2. `issues/8411/117` — the disk's listing NUMBER is not the print's

Reported by the same agent: line 218's `Listing 6` caption carries the sort
program, while p120 prints the long write-protect program as Listing 6, whose
text is in no HTML. **The disk file names are the suspect, not the caption.**
MEASURED here: `issues/8411/prg/floppyk.listing5.txt` and
`issues/SH09/prg/floppyk.listing6.txt` are the IDENTICAL program (the short
write-protect, lines 100-260), and `8411/prg/floppyk.listing6.txt` is a
directory sorter. So the disk's `listingN` numbering and the print's listing
numbering diverge across these two issues, and r130 placed by the filename.

    diff <(grep -oE '^ *[0-9]+ .*' "issues/8411/prg/floppyk.listing5.txt") \
         <(grep -oE '^ *[0-9]+ .*' "issues/SH09/prg/floppyk.listing6.txt")

**Open 8411 pp 117-120 and read the printed listing numbers** before touching
anything; then fix the captions AND check the other floppyk listings in both
issues. A rule note for r130 (a filename's number is not evidence) belongs with
the fix.

## 3. The MSE header carries OUR filename, not the printed program name

`generate.py:723` passes `data_filename` into `tools/mse.py`, which uppercases
it and strips `.PRG`, so a **print-derived** file whose name we invented leaks
its suffix into a reader-facing header: SH09's `dos v3 mse.prg` renders
`PROGRAMM : DOS V3 MSE` where the print says `dos v3`, and
`ker v4 (ex-smon).prg` renders `KER V4 (EX-SMON)`.

    grep -rhoE 'data-filename="[^"]*"[^>]*data-mse' issues/*/*.html | sort -u | grep -E '\(|mse'

The faithful fix is an explicit MSE-header name (e.g. `data-mse-name`) with the
filename as the default; renaming the files is not available, because the
print-derived program and the disk binary are different programs that would
want the same name. **A tools change touching every issue's rendered listings,
so it goes to the owner with the next push, not into a build.** Check first
whether any of `basic-ex_mse`, `break mse`, `change mse`, `pg-mse` are DISK
names (faithful) rather than ours — the survey above does not distinguish them.

## 4. `issues/8604/12` — index title says Interpol, the article says Interpool

    grep -n 'Interpol' "issues/8604/12 DFÜ-News.html"
    # line 13: <meta name="64er.index_title" content="DFÜ-News: Interpol">
    # line 21: <h2>Interpool</h2>, and the body says Interpool throughout

The print decides. (8612/174's "Visit Interpol" is a game menu and correct —
do not sweep on the word alone.)

## 5. Fehlerteufelchen asides with no issue trailer

    for f in issues/*/*.html; do grep -q 'class="fehlerteufelchen"' "$f" &&
      ! grep -q "<!--\s*64'er" "$f" && echo "$f"; done

**3 files today**; an earlier count of 4 was of ASIDES, and a file can hold two.
Count asides, not files, when working it.

## 6. Thirteen published files carrying `&#x27;`

    grep -rl '&#x27;' issues/*/*.html | wc -l      # 13

An entity where the character belongs. Mechanical, but read one before
sweeping — the apostrophe in `64'er` is typographic and the files differ.

## 7. r320 noise sweep over SH8605-SH8608's Fable-labelled HTML

The four Sonderhefte whose HTML was labelled by Fable. Intermediates are at
`~/DNB/<ID>/tmp`. Parked since 8701 closed (2026-11-03); never assigned.

## 8. ~98 published articles showing contents wording over the year index

Measured earlier in a control session, NOT re-measured here. **Re-measure
before acting**; the number is the kind that drifts as issues are added.

## 9. Two index titles in 8705

Same provenance as 8. Re-measure.

## 10. The census recall test with planted ground truth

Not a published-issue item — a rules measurement, parked deliberately. r000
records the design: synthetic strokes of known length and luminance drawn across
a word, through a margin and in white space on copies of a couple of bilevel
pages, census run unchanged, report which surface. It is the only instrument
that escapes the circularity of testing recall against a census the same
populations built. Do it after SH09 closes.

## 11. `issues/8609/156` — a status comment no file records

    $PY tools/img/scan2ocr/rules/r300_status_pairs.py issues/8609
    # FAIL 156 Tips und Tricks zu Vizawrite (Teil 9).html: carries a status
    #      comment citing 10/1986, but no prg/*.txt header ... names any of them

The aside claims `Disk-Version bereits korrigiert` for the 10/1986 erratum, and
nothing in `issues/8609/prg/` says so: `viza.patch.bas.txt` and
`viza.patch.quell.txt` carry only their `;name.prg ==addr==` line, while
`viza.key.prg` and `viza.umlaute.prg` are MSE-rendered BINARIES with no header
line to carry a note at all.

**Pre-existing, not a regression** — the check that preceded
`r300_status_pairs.py` failed on it identically, so the line has been red
(or unrun) since the status check was added. Two possible truths and the page
decides which: the claim is right and the record is missing (add the header to
`viza.patch.bas.txt`), or the erratum concerns one of the binaries, in which
case 8609 needs a `reviewed/errata_status.txt` line exactly as SH09 does. Read
8609's own Fehlerteufelchen and 10/1986's text before writing either.

**This is the same shape as SH09 article 113**, which is worth knowing: a binary
program with an erratum and nowhere to record it is not a one-off, it is a
condition the corpus already contains.

## 12. Fifteen assembler listings whose comment columns we collapsed

The print aligns an assembler listing's comment column; fifteen `<pre>` blocks
in four issues set every comment one space after the operand instead. That is
our normalisation over the paper, which r000's *CONSISTENCY WITH THE PAGE BEATS
CONSISTENCY WITH ITSELF* forbids, and it was found because SH09's reader L
cited `SH8608/79` as precedent for doing the same — the reprint's HTML was
evidence of the habit, not of the page.

MEASURED 2026-11-14. SH8608 p80 prints `LDA #$01`, a wide gap, then
`;LOGISCHE FILENUMMER 1`; `issues/SH8608/79 Dateiverwaltung mit dem C 16 in
Maschinensprache.html` line 120 has one space. Of 250 assembler `<pre>` blocks
in `issues/`, 15 collapse every comment this way, in **8601, SH8601, SH8602 and
SH8608**. The other 235 keep some column structure, so this is a 6 % residue
and not a house style to be undone everywhere.

Re-establish:

```bash
.venv/bin/python - <<'PY'
import glob, re
for f in glob.glob("issues/*/*.html"):
    h = open(f, encoding="utf-8", errors="replace").read()
    for m in re.finditer(r"<pre(?![^>]*data-filename)[^>]*>(.*?)</pre>", h, re.S):
        ls = [l for l in m.group(1).split("\n")
              if re.search(r"\b(LDA|LDX|LDY|STA|JSR|JMP|BNE|CMP)\b", l)]
        cm = [l for l in ls if ";" in l]
        if len(ls) >= 3 and cm and all(re.search(r"[^ ] ;", l) for l in cm):
            print(f)
            break
PY
```

The test is crude — it finds a block where EVERY comment is one space after the
operand, so a partly normalised block passes it. Treat 15 as a floor.

Each one needs its page measured at its own pitch (r325, *A SPACING QUESTION IS
ARITHMETIC*) and the arithmetic recorded beside the fix. **Do not run it from
SH09's reading**: each issue's own page decides its own columns.

## 13. Three published issues' step-330 tables are off by one

`r330_reprint_compare.py` paired a block by token bag normalised over the
SMALLER bag, so a short block matched any long block containing its words.
Fixed 2026-11-14 with a two-sided coverage test (`MOVED_COVER`). The fix
changes what the tool reports for pairs already dispositioned, and three
published issues now fail their own gate by exactly one difference:

| issue | pair | table says | the tool now reports |
|---|---|---|---|
| SH8604 | 8602/57 | 7 | 6 |
| SH8605 | 8602/57 | 15 | 14 |
| SH8608 | 8512/146 | 1958 | 1957 |

MEASURED on SH8608's `10 Basic-Kurs für C 16-Einsteiger.html` against
`8512/146`: **78 of its 85 MOVED pairings were spurious** — `FAST` against an
87-word paragraph, `POKE` against another, `Insert` against *Flagge für
INSERT-Modus*, table headings against unrelated prose, every one at sequence
similarity below 0.3. The D count barely moves because a dropped pairing
becomes two one-sided blocks, but the RECORD changes a great deal: 78 cascades
of invented differences become honest "block only in X" lines.

Re-establish:

```bash
for i in SH8604 SH8605 SH8608; do printf "%-8s " $i
  .venv/bin/python tools/img/scan2ocr/rules/r330_reprint_compare.py verify issues/$i | tail -1
done
```

Each needs its LOG table's count corrected and the one affected difference
re-dispositioned — small, but it is a published issue's record, so do it
deliberately and per issue. **The wider question is not queued and should be:**
every 330 record made before this fix rests partly on bag-only pairings, and
nobody has measured how many of SH8607's 23 pairs or SH8603's 17 are affected.

## 14. 8612/21 carries no reprint note, and SH10 is its ORIGINAL

MEASURED on SH10, 2026-11-15, at step 330 Step 0: article 27 matches
`8612/21 Schneider-Test` at 0.82–0.95 over three blocks, and **SH10 is the
earlier print** — it reached the kiosk "Ende September 1986", and 8612/40 cites
"Sonderheft 10/86" itself. So 8612 reprints SH10, and our corpus has the pair
the other way round purely because we publish chronologically and shipped 8612
first.

Step 140 had dismissed it as "not a lead" for exactly that reason: the
direction was inverted, so the usual test (is the OTHER issue already
published?) answered the wrong question.

**What is owed:** `8612/21` is published with no reprint note pointing at
SH10. Whether a reprint note belongs in the LATER-published but EARLIER-printed
direction is itself a question nobody has answered — the metadata has only ever
run one way. Decide the convention once, then apply it to this pair.

**Not urgent, and not SH10's work:** the pair was diffed as an OCR cross-check
with no credit claimed either way, per r330, *THE DIRECTION CAN BE REVERSED*.

## 15. The traced top/bottom line can take a skew the page does not have

SH10 p002 lost 869.9 mm² of print from a white wedge along the top of the page.
It looks exactly like the bed drop that `BED_REACH_MM` now caps, and it is a
different defect: measured per 500 px column the band is 0, 203, 174, 149, 123,
97, 71, 46, 20, 0 px deep — **a straight line falling 25.8 px per 500, i.e.
−2.95°**. A connected-component flood has a ragged boundary; a line fit is
straight. This is `t.keep`'s own top line, from `trace(tops, …)` at
`r005_masters_sheet.py:1977`, taken off an ink/bed edge on a page where print
runs to the scan edge, with nothing above the print for the tracer to find.

p002 currently carries a hand override (`regrade_002.py`, recorded in
`a4600-overrides.txt` with both-ways figures). **That override exists only
because this rule is not written yet.**

THE SHAPE OF THE GUARD, not yet measured: a top or bottom line more than about
1° off the page's own skew, where the opposite edge is near level, is not a
page edge — on p002 the bottom line sits at −0.09°, so the two disagree by
2.86°. Refuse the outlier and fall back to the scan edge, or to the opposite
edge's angle.

**MEASURED, SH10, 2026-11-16 — and the cause is not slant, it is bleed.** A
fit-residual pass over all 168 pages (`tmp/fitres/`) counted, per page per
edge, the samples lying more than 5 mm off the fitted line. Seven pages carry
essentially all of it:

| page | samples > 5 mm off | worst edges |
|---|---|---|
| 023 | 4,677 | L 4,651 |
| 002 | 3,292 | L 1,330, T 1,959 |
| 001 | 3,160 | R 1,430, B 1,725 |
| 008 | 1,620 | L 810, R 808 |
| 031 | 1,173 | R 1,044 |
| 163 | 849 | T 708 |
| 022 | 729 | R 729 |

After those it falls to ≤ 133 a page, 20-40 per edge almost everywhere — the
corner rows, which is background.

**Every one of the seven is a 2400 dpi colour or full-bleed page.** That is the
causal story for this whole family: **boundary detection fails exactly where
print runs to the trim**, because there is no paper-to-bed transition left for
the tracer to find. It is looking for an edge the page does not present.

**The slant hypothesis is dead.** Angle data from the same run: |angle| medians
0.00-0.19°, p90 0.20-0.51°, max 0.72° (147 B) — with 002's top at −2.95° the
lone outlier. p031's right edge at −0.64° is in the top ten, but nine other
page-edges are as steep (147, 151, 148, 001, 088, 143) and trace correctly. So
steepness does not predict failure; bleed does.

This also means the guard cannot be a pure angle test. A rule that refuses a
line for being steep would reject six good page-edges to catch 002. The guard
has to key on the EVIDENCE the line stands on — how many samples support it,
and how far they scatter — with the angle disagreement as corroboration, not as
the trigger.

STILL TO BE MEASURED, on other issues: the same `fail_gt5` count and angle
spread over every issue with a working tree, to see whether seven-in-168 is
typical and whether the bleed correlation holds. r005 already records that
**two printed straights that agree are a scan rotation, two groups that
disagree are the paste-up** (SH10 001/002 and 167/168), so some angle
disagreement is real and must survive any guard.

**Deliberately NOT bundled with `BED_REACH_MM`.** Both change `t.keep`, and
one 3 h re-derive that moves two things cannot say which one moved the result.
Land this on its own, with its own before-and-after ink sweep. When it lands,
p002's override should become redundant; its record says so.

**WHAT SH10 SHIPPED WITH THIS STILL OPEN, measured 2026-11-16.** The
`BED_REACH_MM` cap landed first and fixed the depth, not the line, so the
residue this item describes went into SH10's PDF. Named here so the next issue
can check whether it moved:

| page | residue | where |
|---|---|---|
| 031 | ~384 mm² light strip | between the traced right line and the true paper edge, beside the slate panel the cap restored |
| 008 | 149,657 px | L/R, 810/808 failed boundary samples |
| 022 | 61,012 px | R, 729 failed samples |
| 166 | 3 slivers, <1 mm2 | the card's TORN right edge, found by the late eye pass |

031 is the useful one to re-measure: the cap moved its deep loss from 5 mm to
0.5 mm and left this strip untouched, so the two defects are now cleanly
separated on a single page. `tmp/fitres/gain_031_look.png` shows both at once —
magenta is what the cap gave back, and the lighter strip to its right is what
this item still owes.

**AND THE SMALLEST ONE SETTLED THE REPAIR QUESTION FOR ALL OF THEM.** p166's
three slivers (0.25 x 1.35, 0.30 x 1.10, 0.08 x 0.47 mm, lum 153-165, chroma
~27) ship, because the cards are contone -- unlike the 15 bilevel torn-edge
residues in marks.txt, which vanish at the 35 % cutoff. So the standing label
`ours -- below the gate, not repaired` is false for them and they are recorded
as `ours -- ships, not repaired`. **A reason that holds for one member of a
class is not thereby the class's reason**; 18 residues filed under one
justification, 3 of which ship, is a record nobody can check.

They are not repaired, and the argument is scale within one defect: rebuilding
a delivered PDF to clear under 1 mm2 of the same mechanism this issue already
ships 384 mm2 of, on 031, is not defensible. When this item lands they all move
together and are re-measured together.

## 16. CLOSED — `issues/8502/152` »Räum« was ruled DIRT, and was ALREADY FIXED

SH11's step 330 reported `D-013` against the pair `84 ← 8502/152`: 8502's page
prints »Räum« with **two irregular specks above the a**, unlike that font's
round aligned umlaut dots.

**Owner, 2026-12-02, shown the 600 dpi context, the 2400 dpi specks and the ä of
»Klänge« and »erhält« cut from the same page, same column, same font: DIRT.** So
8502's printed page reads »Raum«.

**And the published HTML already says »Raum«.** `f0aef812` — *1985 Klang course:
38 transcription errors read off the plates* — made that exact change and is on
`origin/main`:

    git show f0aef812 -- "issues/8502/152 Dem Klang auf der Spur - Teil 3.html"
    # -... lassen also noch genug Räum für Experimente ...
    # +... lassen also noch genug Raum  für Experimente ...
    git show "origin/main:issues/8502/152 Dem Klang auf der Spur - Teil 3.html" \
      | grep -oE '[Rr]äum|[Rr]aum' | sort | uniq -c      # 1 Raum

So this is r330's `APPLIED` disposition, not a `THEIRS` awaiting work: the
difference is gone and the ruling only confirms the reading that shipped.
Nothing to assign.

### AND THE REASON IT WAS FILED AS OPEN IS WORTH KEEPING

`f0aef812` went out **from a worktree**, so it is on `origin/main` and NOT on
local `main`, which was 115 ahead and 1 behind. Every check run against the
local tree — including this item's own `grep` when it was written — sees the
pre-fix file and reports a problem that was fixed days ago.

**So a corpus finding about a published issue is checked against `origin/main`,
not against the local tree, whenever local is behind by anything at all.** Run
`git rev-list --left-right --count origin/main...main` before filing one, and
read the file with `git show origin/main:<path>`. The cost of not doing it here
was one owner question put twice and one queue item that described work nobody
needed to do — cheap this time because the ruling matched. It would not be cheap
in the case where the published file had been corrected DIFFERENTLY from the
ruling, which is the same evidence and the opposite conclusion.

## 17. `issues/8501/138` — five places where the published HTML corrected its own plate

SH11's article 72 reprints 8501's *Dem Klang auf der Spur*, and step 330 found
that **8501's printed page and SH11's printed page agree**, while 8501's
published transcription silently corrected both:

| the plate prints | 8501's HTML | 
|---|---|
| `a_o`, `f_o` — a lowercase round o | `a_0`, `f_0` |
| `(2b) a_k` — a plate error, mathematically `b_k` | `b_k` |
| `k=0,1,2...` / `k=1,2,3...` — no comma before the dots | commas added |

    $PY tools/img/scan2ocr/rules/r330_reprint_compare.py verify issues/SH11
    # D-038, D-071, D-064, D-063, D-066 in the post-f0aef812 numbering

**Read on both plates, then BLIND-CONFIRMED** (2026-12-02): a reader given only
three crops of 8501 p138's 2400 dpi master — no verdicts, no D numbers, no
SH11, no published HTML, and no hint that a difference was suspected — was
asked to transcribe every symbol in the formula block. It returned *"a lowercase
round o, not the tall oval 0"*, *"main symbol on the left is a, not b"*, and *"no
comma before the dots"*, certain on all five, and uncontested on every other
symbol it read.

**The direction is already ruled:** owner, 2026-11-26, on `$DCOD` —
*print errors stay as printed*, and the earlier transcription correcting the
magazine is the error. The same class, the same answer.

**What is NOT ruled is re-opening 8501.** `r330:543` keeps a `THEIRS` reported
and not fixed, and `:93` sends the decision to re-open a published issue to the
owner. He has been told it exists; he has not been asked to decide it, because
nothing waits on it — SH11's own pages are faithful to SH11's own plate, and
that is what SH11 ships. When he says do it: restore the five plate readings in
8501's HTML, then `r330:465`/`:475` and
[[remap-leaves-references-stale]] apply as always.

## 18. generate.py could build the issue PDF from `pdf/` — the committed blob is redundant given the tool

Filed by control's instruction, 2026-12-09 (8703). **Not for the live build; do not touch generate.py from an issue
build.**

Since 383a42da, `tools/img/issue_pdf/rebuild_from_repo.py issues/<ID> <out.pdf>` rebuilds an issue's PDF from
`issues/<ID>/pdf/{build.json,ocr/,img/}` plus the committed ICC ALONE, byte for byte, stamp included. So an issue that
commits `pdf/` also commits its assembled PDF only because `generate.py` does not invoke the tool at build time
(`copy_and_annotate_issue_pdf`, generate.py:2314, reads `issues/<ID>/<pdf>`). Wiring it in would halve what each
issue costs the repo from here on — 8703: 195,858,979 bytes committed, of which the PDF is 97,767,066 — and makes the
`pdf-streams-8702` branch's premise reachable without that branch. Published PDFs stay as they are (owner); this is
about issues from now on.

**The evidence that it is safe** (re-run it; nothing here is to be taken from memory):

    .venv/bin/python tools/img/issue_pdf/rebuild_from_repo.py issues/SH11 <scratch>/sh11.pdf
    #   assembled 293f861d…a8ed MATCH, stamped ef8b49de…cd35 MATCH = issues/SH11/64er_Sonderheft_1986-11.pdf
    .venv/bin/python tools/img/issue_pdf/rebuild_from_repo.py issues/8703 <scratch>/8703.pdf
    #   assembled 90cdf483…b252 MATCH, stamped 8d92ff54…b94b MATCH = issues/8703/64er_1987-03.pdf
    REBUILD_PLANT=stream …/rebuild_from_repo.py issues/SH11 <scratch>/p.pdf   # must EXIT 1 (both hashes differ)
    REBUILD_PLANT=stamp  …/rebuild_from_repo.py issues/SH11 <scratch>/p.pdf   # must EXIT 1 (stamped differs)

**What the change needs that the tool does not give it:** the assembly interpreter (`build.json` names the ocrmypdf
python with pikepdf 9.7.0 / qpdf 12.2.0; another pikepdf may change bytes — prove it before relying on it), exiftool
12.76 for the two stamp passes, and a cache keyed on `build.json` and every file it names (r006, *The cache key*).
Whether the blob then leaves the repo is the owner's decision, not this item's.


## 19. A gutter-edge check after the cut: a master's gutter columns must not carry a second page's ink

Filed by control's instruction, 2026-12-10 (8704). **Not for the live build.** The cut's own FOLD GATE prints, on every page whose fold is not
certified, "the fold is not certified (p5), so nothing checks the gutter edge". The system KNOWS it has no check there, and 8704's first cut
lived in exactly that blind spot for the one page class where it could do real damage: **pp 120 and 154 each carried ~17 mm of their NEIGHBOUR in
the gutter** (a table column; the Epromkarte/DELA ad with its own 64K-RAM and Eprom headings) after the window was placed on a false hole fold
(fixed in 9caa3b1d). No gate saw it; the pair test said "FALSE COLUMNS: none". It was found by looking.

**A cheap check exists** and is not built: after the cut, the gutter-side columns of a master should not contain a second page's ink. Either
(a) a column-ink profile against the fold's own position (the neighbour's content starts at a hard column; the page's own margin is blank), or
(b) cross-correlating the master's gutter strip with the CONJUGATE's (file N and 185-N are crops of one scan with an exact 1000 px overlap at
600 dpi: the strip should match the conjugate's content shifted, i.e. it should NOT be this page's own). Run it on every master, not only the
uncertified ones: a certified page cannot be wrong this way, and the check proves that rather than assuming it.

**Evidence that it is worth building:** 8704 pp 120 and 154 (before/after crops in ~/DNB/8704/refit_120_before_after.jpg and
refit_154_before_after.jpg); the 14 pages the cut's GUTTER MARGIN gate listed as LOOK AT (004 008 009 021 031 049 093 124 162 163 175 177 181
182) are the population such a check would classify.

## Filed by 8704 (build session), 2026-12-10 -- from the HTML chain r040-r325. NOT for the live build; workarounds are recorded in each issue file named.
20. **A step that spawns agents must inherit the serialisation.** `LANES=1` in the environment does not reach a child an agent decides to create. 8704: the r160 agent spawned a
    DFÜ child that ran beside its parent (the second breach of "dont parallelize any work" that day; the first was r020_evaluate / r145_judge_figures' bare `LANES = 4`). The brief
    must say "do not spawn agents", and the rule text for every dispatching step should carry it.
21. **r160 line 82 vs BOX ANATOMY 1 contradict for the same box** ("Auf einen Blick: ..."): one prescribes a figcaption, the other a `<th colspan>` first row. The corpus does what 8609/22
    does: figcaption only, no th row, no invented "Tabelle." (8704/138 follows it).
22. **r310 "<figure> splits the closing run" has no adjudication path** and fires when the last tip of a column is only a table (8704/77; published 8611/48 carries the same class).
23. **r210 text says Vorschau is excluded**, but 8703 carries head1 + head2 ("Die nächste Ausgabe erscheint am ...") on it; the text should say so.
24. **r280 verification block cannot run as written** (placeholders, a canary that must be hand-set, no baseline); **r320 has no heading called Verification** (its companion checks had to be assembled).
25. **r190 "a heading printed mid-sentence stays" vs r320 shape 2 "move the heading after the paragraph" contradict** (8704/16 "Jedes Bit ein Pieps", 139 "Funktionen über Tastatur").
26. **r300: "(Berichtigung aus Ausgabe M/YYYY, Seite N)"** suffix is on 10 chain-built asides in 8701-8703 and named by no rule; 8704's outbound aside in 8701 (MPS 802) lacks it. Decide which way.
27. **r220 sweep KNOWN has no 8703 (-1) entry** (8703 p94 removed by control 2026-12-04).
28. **r150 cutter weakness:** `is_paper` takes a whole-side fraction, so on a tall crop a 30 px glyph stroke counts as paper (8704/175-xb lost the last h of "weiblich"; caught by the mirror check only).
29. **r325_dump_crosscheck.py prints "findings: 0" without the number of rows it parsed**; it parsed none of 8704's dump forms (Hypra-Ass source, MSE rows in prose), so its silence is no coverage. It should say how many rows it read.
30. **r120 extractor** (see HARVEST 8704): no `;version=70` tag for C 128 BASIC 7.0; C 16 BASIC 3.5 at $252B goes down the raw-binary path; an assembler source is decoded as BASIC.
31. **r100 script self-stages with git add** (HAZARD, three sessions share the index).
32. **r150's trim passes must live in the repo, not in a build's tmp.** The seven passes that satisfied the owner on 8703 (`rule`, `fringe`, `blend`, `nocolour`, `inkbound`,
    `design`, `outside`, with `trims.tsv` as the per-edge record) exist only in `~/DNB/8703/tmp/tight/`, from a session that has ended; 8704 re-derived them and reproduced the
    fault (HARVEST 2026-12-15). Promote them beside r150 after 8704's re-cut proves them on a second issue, with the per-edge table as their output contract. Note item 28: the
    whole-side `is_paper` fraction is a weakness of the OLD cutter and must not travel with them.
33. **A crushed halftone can cost MORE as JBIG2 than as JPEG, so size is no argument for bilevel on a photographic page.** MEASURED on 8704 p120 (a full advert page carrying a large halftone cover reproduction): contone q94 504,588 bytes against 704,698 as JBIG2, 200,110 bytes smaller and visibly better (sun glare and cloud gradation survive; the 35 % threshold turns them into a coarse dot field). On p095 (small product photographs, type-heavy) the reverse: 690,534 contone against 194,775 JBIG2, and the type softens at 150 dpi -- bilevel stays. r006 class C should say: compare the two renderings at the same physical area (150 dpi pixels drawn 4x4, no interpolation, resolution in the label) before ruling; bytes are not the trade. Evidence: issues/8704/reviewed/p095_bilevel_vs_contone.png, p120_bilevel_vs_contone.png, pdf-build-record.txt.
