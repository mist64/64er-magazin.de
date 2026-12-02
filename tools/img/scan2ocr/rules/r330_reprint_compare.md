# 330 — Compare each reprint against its already-published original

**Applies to:** all — reprinting is a property of an **article**, not of an issue kind: the trigger is a confirmed lead in `issues/<ID>/REPRINTS.md`, which any issue may carry. `ls issues/[0-9]*/REPRINTS.md` is empty today, but that records what has been scanned so far, not a property of monthlies — and classifying `sonderheft` on it would repeat the spec's rule 300 mistake, whose `monthly` guess would have silently dropped 26 Sonderheft asides. A monthly with no leads runs this rule and records "ran, zero leads", which is a checked outcome; `not applicable — kind` would not be.

**Goal:** a Sonderheft reprints articles that had already run in the monthlies.
Each such article has therefore been transcribed **twice, independently** — once
for the monthly (published, in `issues/<YYMM>/*.html`) and once here, from this
issue's own scan, by the same chain as every other article. Nothing was copied
over.

Two independent transcriptions of the same printed text disagree **exactly where
one of them mis-transcribed**. So the diff is a transcription-error finder for
**both** sides: it is the only check in the chain that can catch an error in an
issue that shipped months ago.

## THE RECORD'S KEY IS STABLE, NOT UNIQUE

The key is a content hash so that an edit elsewhere in the article does not
renumber the rows — that is what it is for, and it works. It does **not** follow
that a key identifies a row. MEASURED on 8702: `9d394f37` appears twice in
`reviewed/r330-66-8611_99.txt`, as D-002 and D-003, because 8611 prints
»>SHIFT>-Taste« and the pair therefore contains two insertions of a single `>` —
identical content, identical hash.

**The gate is not affected**: `load_records` counts by CLASS, so both rows are
counted and neither is dropped. What is affected is any step that CARRIES
dispositions from an old record to a new one by key — a re-diff after an article
is split or renumbered. Two rows sharing a key can in principle carry different
dispositions, and matching on the hash alone picks one arbitrarily. **Carry on
the key AND its order of occurrence within the record**, and when a key repeats,
say so in the note that records the carry.

On 8702 both duplicates were PRINT, so nothing was mis-carried. That is luck,
not a property of the scheme.


## What this rule is NOT

Read this section before the procedure. Every failure mode of this rule is a
version of forgetting one of these three sentences.

1. **The two versions are not required to agree.** The magazine re-set and
   re-edited its reprints: a different standfirst, cut or added paragraphs,
   retitled headings, renumbered figures, a temporal reference removed
   (`Ab dieser Ausgabe` → nothing), a cross-reference repointed
   (`Seite 54` → `Seite 110`). Those are **real differences**, printed on
   paper, and both sides keep what their own page prints.
2. **Errors printed in the magazine STAY.** This rule finds *our* errors, never
   the magazine's. A difference where both sides faithfully transcribe what
   their own page prints is **closed**, not fixed — the same standing rule that
   keeps `eröfffnet` and `Machin Lightning` in the corpus. "It reads wrong" is
   not evidence; see r000's *know which source is authoritative before
   "correcting"*.
3. **When the two disagree, the arbiter is the SCAN — not the other
   transcription.** The monthly's published HTML is a transcription, exactly as
   fallible as ours. It is a *lead*, never a verdict. A difference is settled by
   reading the printed page on each side; a difference nobody looked at a page
   for is `UNRESOLVED`, not "probably theirs".

## Run order — TWO PARTS, AT TWO DIFFERENT TIMES

This heading used to read *"LAST, after rule 300"*, while a hundred lines below
the same rule said the leads are measured *"after 280 and before 325"*. Both
sentences are true, **of different parts of this rule**, and the rule never said
so. SH8608 read the heading, ran 330 before 325, and threw the partial run away.

**Step 0 — measure the leads: after 280, BEFORE 325.** It writes
`issues/<ID>/REPRINTS.md` from this issue's own prose and needs no finished
HTML. It belongs before 325 so the sense-readers know which articles have a
second independent witness to read against.

**The body — step 1 onward: LAST, after 300 AND after 325.**

Both parts write under a `## Step 330 …` heading in `LOG.md`, and so does a run
that gets killed mid-step. `verify` reads the **LAST** such heading, which is the
one the current run wrote; an abandoned partial or a Step 0 record above it is
harmless. It used to read the first, and on SH8608 — where a session limit
killed the first 330 agent and Step 0 then added its own heading — it was blind
to the real section at the end of the log until both earlier headings were
demoted to `###` by hand.

Later than everything, including rule 300 and rule 325:

- it compares **finished** HTML, so every text pass — heading case (260),
  autolink (270), OCR cleanup (280), hierarchy (290) and **read-for-sense
  (325)** — must already have run, or the diff reports our own pipeline against
  itself. 325 is the likeliest of them to change prose, being a human
  sense-read over every word: SH8606's reader F edited the Impressum, which is
  a comparison target here, and SH8606 had to re-key 320's record after a
  single 325 word fix;
- rule 300 may add an `<aside class="fehlerteufelchen">` to either side, which
  is a block present on one side only and pure noise here if it lands later;
- a `THEIRS` finding re-opens a published issue, and that decision wants the
  current issue otherwise finished.

## Inputs

- `issues/<ID>/REPRINTS.md` — the **leads**. See the warning below.
- The built issue: `issues/<ID>/*.html`.
- The published monthlies: `issues/<YYMM>/*.html`.
- **This issue's scan** — `<OUT_DIR>/blocks/pNNN.txt` and 600 dpi crops of
  `<SRC_DIR>/NNN.png`, per the *page block index* recipe in
  `r000_orchestration.md`. This is the authority for our side.
- **The monthly's page** — `issues/<YYMM>/64er_19XX-XX.pdf` when that issue is
  already imported (the repo has 32 of them), else its 2400 dpi scan in
  `/Volumes/S/png/<YYMM>/`. Rendered to PNG and **read with your own eyes**.
  (This rule used to name `~/DNB/64er_OCR/OCR-YYYY_MM_64er[_HIRES].pdf`; those
  files are gone -- see `r000`, *THE SCAN IS THE ONLY INPUT*.) This is the authority for
  their side. Render the *page image*; the PDF's **text layer is void** (r000,
  *the PDF has no usable text layer*) — it is a third OCR of the same paper and
  proves nothing either way.

### NO 2400 dpi SCAN IS NOT A DEAD END — UPSCALE THE PDF PAGE IMAGE

**8404 is the one issue with no masters** (`/Volumes/S/png/` runs 8405-8612
plus the Sonderhefte), and a reading taken off its PDF at 150 ppi was recorded
as unresolvable. It is not. Owner, 2026-10-07: *"the 150 dpi images are
actually pretty high quality. if you resize to 300, then make it K only and
high contrast, i'm sure tesseract will give you better info, and you can use
vision too."* MEASURED, and it settles glyph questions outright:

```bash
pdftoppm -f <pdfpage> -l <pdfpage> -r 300 -gray -png "issues/<YYMM>/<pdf>" out
```

then `ImageOps.autocontrast(img.convert("L"), cutoff=1)`, and crop the glyph at
3-6x. **Check the folio on the rendered page before trusting the page number**
— the offset is per-issue; 8404 happens to have none.

**What it settled:** SH8605's step 330 reported 7 THEIRS candidates on 8404's
*Tabelle 1, Registerübersicht des VIC-II-Chips* (pp 122-123) — a comma where
8404's published HTML has a full stop, in rows of the form `0 = …. 1 = …`.
At 300 dpi the glyph is a round dot on the baseline, with the descender of the
`g` in "Normaldarstellung" two letters earlier giving the baseline in the same
crop. **All seven are full stops; 8404's HTML is RIGHT and the claims are
refuted.** Recast as PRINT.

That is the direction this matters in: an unreadable original does not produce
a cautious silence, it produces THEIRS candidates against a published issue
that nobody can check. Upscale before reporting one.
- `tools/img/scan2ocr/rules/r330_reprint_compare.py` — the deterministic half:
  `resolve`, `diff`, `verify`.

### OUR `futureteufelchen` ASIDE IS NOT COMPARED — the magazine's IS

Same reason the reprint credit is excluded: a `<aside class="futureteufelchen">`
is **site apparatus printed on neither page**. r300 adds one where a reprint
lacks an erratum its original carried, so it exists on our side only, enters
the diff as a block-only-in-ours, and no disposition fits — `PRINT` would
claim both pages print it, `OURS` would claim we misread something. And since
D-numbering is positional, one aside shifts every difference after it: on
SH8605 the two asides would have hit **all 27 pairs** of articles 155 and 164.

**The class is the test and it is exact.** `fehlerteufelchen` is the MAGAZINE'S
own printed errata column — real transcribed prose, and it stays compared.
Only `futureteufelchen`, which is ours, is excluded.

### The leads are untrusted

`REPRINTS.md` says so itself. The list was carried over from a deleted
PDF-OCR file (`SH8601.md`, removed 2026-08-21; commit history has it) which is
trusted for nothing — five of its seven reprint entries had `TODO Wiederholung`
where the body text should have been, i.e. it never transcribed them at all. It
also carries a list of articles claimed *not* to be reprints, equally unverified.

So a lead is a hypothesis. **Step 1 confirms or refutes it against the printed
page, before anything is diffed.** "Not actually a reprint" is a legitimate,
expected outcome and is recorded as one.

## Step 0 — FIND the leads; a new issue has none

`REPRINTS.md` is an INPUT to step 1 and **no step produces it.** SH8601's was
inherited from a deleted PDF-OCR file; a fresh issue has nothing, and this
rule's fallback — "a monthly with no leads runs this rule and records *ran,
zero leads*" — then records a checked outcome that is simply false. MEASURED on
SH8602: it had no `REPRINTS.md` and reprints **nine** articles (Checksummer
0.92, MSE 0.96, Debugging 0.83, Ordnung 0.74, …). "Zero leads" would have been
recorded for an issue that reprints a quarter of itself.

**FIRST, READ `issues/<ID>/reprints.txt` IF IT EXISTS.** r140 says this step
reads it and this step never mentioned it, so SH8604's file — two confirmed
reprints, `93 Checksummer… → 8603/checksummer` and `94 MSE… → 8602/mse` —
sat unread while Step 0 derived the same list again. Whichever step runs the
overlap pass first writes that file (r140, *Check 4 CANNOT see a reprint*);
`REPRINTS.md` **extends** it with the leads this step's own pass adds, and
never replaces it. A lead already in `reprints.txt` has been confirmed against
the page and does not go back through step 1.

Then **measure the leads before step 1**, after 280 and before 325 — this is
Step 0 of the run order above, and the only part of this rule that runs early:

> For every article of this issue, compute the 8-word-shingle overlap of its
> normalised text against every article in `issues/`. Anything above ~0.5 is a
> lead; write the table to `issues/<ID>/REPRINTS.md`. On SH8602 this took about
> two minutes for 39 articles against the whole corpus.

Shingles rather than a diff because a reprint is re-set, not copied: line
breaks, hyphenation and typography all move, and an 8-word window survives
that while a line-based measure does not. The scores above are the measured
separation — a real reprint sat at 0.74-0.96, and the highest non-reprint well
below.

The leads this produces are still **hypotheses**, exactly as the warning above
says. Step 1 confirms or refutes each one against the printed page.

## Step 1 — confirm the lead against the printed page

For each row of the `## Leads` table in `REPRINTS.md`:

1. Find this issue's article and read **its printed page** (crop from
   `<SRC_DIR>`, per r000's block-index recipe).
2. Resolve the claimed original (step 2) and read **its printed page** from the
   monthly's scan PDF.
3. Decide, from the two pages, which verdict holds. `UNRESOLVED` is the
   honest answer whenever the pages did not settle it — including when step 2
   returns more than one candidate and neither page rules the other out:

| verdict | means |
|---|---|
| `CONFIRMED` | the same article, re-set. Same argument in the same order, same figures/listings, sentences recognisably shared. |
| `PARTIAL` | part of it. A multi-part series merged into one reprint (`8506/16 + 8507/17` is one lead with two originals — one row and one diff **per original**), or only a section reprinted. |

**THE NUMBERING OF RECORD IS THE WHOLE-ARTICLE ONE — FOR A PAIR WITH ONE
ORIGINAL.** `--partial` is a reading aid there, not a recording format: diff
without it to write the table, with it to read.

**BUT A MERGED REPRINT IS RECORDED `--partial`, PER ORIGINAL.** Where one
article is built from many originals, the whole-article diff is not a stable
instrument: most of the article is the OTHER originals' material, so the block
pairing against any one of them is mostly noise. MEASURED on SH11's 72, which
merges eight 1985 parts — of the whole-article rows, only **14 of 105 (8507)
and 53 of 122 (8501)** recur, so a whole-article numbering would drop most of
the word-level differences actually read. Numbering a record in a system where
four rows in five cannot be found again is worse for re-derivability than
numbering it in the one where all of them can. SH09's merged records are
`--partial` for the same reason; lane A's single-original SH8605 record here is
whole-article, and both pass.

**What makes either numbering honest is that the record NAMES THE COMMAND that
produced it** — the flag included — so the next reader reproduces the same
numbering instead of guessing which one they are holding.

> **AND THIS PASSAGE DESCRIBED A GATE THAT DOES NOT EXIST.** It said `verify`
> checks every D number against the whole-article diff, so a
> `--partial`-numbered table "cannot pass". `verify` parses the leads table,
> resolves the original, and counts dispositions; it does not re-run the diff
> or renumber anything, and it accepts both forms. A rule that states what its
> own tool enforces has to be checked against the tool — the same defect as
> r220's claim about the index CSV, found the same night.

**AND `--partial` IS NEVER THE ONLY READ.**

**A `PARTIAL` IS DIFFED WITH `--partial`.** The rule has always said to
restrict the diff to the reprinted blocks, and until 8701 the tool had no way
to: `8701/14 Leserforum` reprints eight quoted reader questions out of six
earlier letters pages, and each of the six pairs diffed whole-article at **216
differences**, almost all of them PRINT, with the blocks that matter word-diffed
by hand afterwards. `--partial` reports only the blocks that PAIRED and prints
the count of one-sided ones it suppressed — the un-reprinted remainder, which
is the normal case and not a finding. On that pair: **216 → 13**, with 203
suppressed and named. A whole-article `CONFIRMED` is unaffected and must be
diffed WITHOUT it (8701/70 against 8610/76: 98/100 paired, 2 diffs, identical
either way).

**A MOVED BLOCK LOOKS EXACTLY LIKE AN UN-REPRINTED ONE.** `align` is a
SequenceMatcher over block ORDER, so a paragraph that was re-set and moved
pairs on neither side, and the first version of `--partial` suppressed it as
remainder. MEASURED on 8701: 8607/13's »Technischer Defekt?« question IS
reprinted and IS moved, and suppressing it hid five differences including the
**STREHLOW / STEHLOW byline** and »in einer« against »in eine«. A
`--partial`-only run would never have examined it.

So before anything is suppressed, every one-sided block is checked against the
one-sided blocks on the other side by TOKEN BAG, which has no notion of order
(`find_moved`, floor 0.45). A good enough match is reported as `MOVED` and
diffed like any pair. On that case: 13 → **54** differences, 20 blocks
recovered as moved, 163 genuinely suppressed, and the byline is back. The
count is printed, so a run that recovers nothing says so.

**AND RE-RUN `verify` AFTER STEP 150, NOT ONLY AFTER 330.** The D numbers are
positions in a diff of the article as it stands, so anything that changes the
article renumbers them — and 150 places figures. MEASURED on 8701: 330 wrote
its tables, 150 placed the Leserforum banner, and `verify` then reported
`8611/16: table says D=175, the diff reports 174` and the same off-by-one on
8612/16. Nothing was wrong with either table when it was written. Remap by
CONTENT, never by a fixed offset — the tool says so itself when it catches
this.
| `NOT-A-REPRINT` | same *topic*, different *text*. `REPRINTS.md` names this trap itself: `Welche Floppy für den C128?` is "near 8601/44 in topic, different text". Record it and stop — nothing is diffed. |
| `UNRESOLVED` | the original could not be identified: the page resolves to nothing (issue not imported), or to more than one article that the printed pages could not separate. Report every candidate for human review; nothing is diffed. |

**The confirmation is the two pages, not the diff.** The script's
`ALIGNED: n/m blocks paired (p%)` line is a corroborating shape and nothing more
— a genuine re-set reprint pairs nearly every paragraph, two unrelated articles
pair almost none. A high rate does not license skipping the pages, and a low
rate does not by itself refute a lead: a heavily re-edited reprint and a
mis-split article look alike from that number.

Also work the other list: `REPRINTS.md`'s *Claimed original content* section is
unverified too. Do not diff any of it, but if this issue's scan of one of those
articles obviously reproduces a monthly you recognise, say so in the report as a
**new lead** — do not act on it.

### WHEN THE LEAD'S ORIGINAL IS NEAR THIS ISSUE'S COVER DATE, SETTLE DIRECTION FIRST

Before confirming anything else about such a lead, ask **who prints whose
errata** — an issue that carries another's Fehlerteufelchen necessarily came
out after it, and step 300 has already put that input in your hands. It is the
strongest direction test there is, and it is cheap. MEASURED on SH8605: lane A
credited 114's tables as reprinted FROM 8606/160 and 8607/92 because the site
pubdates say so, and both monthlies print SH8605's errata — so both are
younger and the credit had the direction of copying backwards, on its way into
reader-facing text. See *`pubdate.txt` IS A REPUBLICATION DATE* and the
`REVERSED` verdict below.

## Step 2 — locate the original article

The lead is `<YYMM>/<page>`, e.g. `8506/16`. The issue directory is
`issues/8506/`. The page is **not** the filename.

```bash
tools/img/scan2ocr/rules/r330_reprint_compare.py resolve 8506/16
```

It returns **every** article in that directory whose `<meta name="64er.pages">`
**range covers** the page — the same rule r300 step 1 uses, and for the same
reason. The filename carries only the *start* page, and four of SH8601's seven
leads point into the middle of a multi-page article: `8506/16` lives in
`16-24,26-28`, `8507/17` in `17-22`, `8512/78` in `78-82`.

**Never match by `<meta name="64er.id">`.** It is a rubric slug, not a key:
`bücher`, `leserforum`, `memory_map` and 197 others repeat across issues.

### A page number is not a key

A magazine page routinely carries the **end of one article and the start of the
next**, so a page can belong to two articles at once. This is not a corner case:
it happens on the very first live lead.

```
$ r330_reprint_compare.py resolve 8601/47
./issues/8601/44 Die neuen Laufwerke Commodore-1570_1571.html   pages=44-47
./issues/8601/47 Gestatten_ Wordstar.html                       pages=47-48

AMBIGUOUS: page 47 is shared by 2 articles.
```

Page 47 is the **last** page of the 1570/1571 drives review and the **first**
page of the WordStar test. The Sonderheft's `Test: WordStar` is a reprint of the
second — and the first is what sorts first, so anything that takes the leading
match takes the wrong article and never mentions that there was a choice.

So:

1. **`resolve` never selects.** It prints all candidates and exits **2** when
   there is more than one, so an ambiguous lead cannot be consumed as if it were
   settled. (Exit 0 = exactly one candidate; 1 = none; 2 = ambiguous.)
2. **Disambiguate by CONTENT, against this issue's article text** — which is the
   work step 1 is already doing. `--against` orders the candidates by how much
   prose they share with our article:

   ```bash
   r330_reprint_compare.py resolve 8601/47 \
       --against "issues/SH8601/<page> Test_ WordStar.html"
   ```

   On the case above that separates them 100%/100% against 2%/31%. The ordering
   is an **aid for which page to read first**; it does not pick, and `resolve`
   still exits 2. The verdict comes from the printed pages.
3. **The lead's title is a hint, not authority.** Two of the seven SH8601 leads
   are retitled in the Sonderheft — `Test: WordStar` for
   `Gestatten: Wordstar`, `Der C128D im ersten Test` for `Der C128 D im ersten
   Test` — so title agreement neither confirms a candidate nor eliminates one.
4. **A lead that cannot be disambiguated is `UNRESOLVED`**, reported for human
   review with every candidate named. Never a guess, and never "the one whose
   title looks closest".

Of SH8601's seven leads, exactly one is multi-candidate today: `8601/47`. The
other six resolve to a single article. That count is a fact about the current
corpus, not a property of leads — re-run `resolve` per lead every time; do not
carry this sentence forward as an assumption.

If **nothing** resolves, the original is in an issue that is not imported yet.
That is also `UNRESOLVED` — record it and move on; it is not a refutation of the
lead.

## Step 3 — normalise, then diff

```bash
tools/img/scan2ocr/rules/r330_reprint_compare.py diff \
    "issues/SH8601/<page> <title>.html" \
    "issues/8506/16 Erster ausführlicher Test PC 128 (Teil 1).html"
```

The script does the normalisation, and the exact boundary of what it normalises
is the whole point of having it:

**Removed, because it is an artifact of storage and would drown the signal:**

- **markup** — tags and attributes; text is extracted per block-level element
  (`p`, `h1`–`h6`, `li`, `figcaption`, `address`, `td`, `dt`, `dd`,
  `blockquote`), each block keeping its role so `p.intro` is visibly the
  standfirst;
- **entities** — `&amp;`, `&rsquo;` etc. resolved, so one side spelling a
  character as an entity is not a difference;
- **line breaks and indentation** — the HTML's own wrapping is invisible to the
  reader and must be invisible here; all whitespace collapses to one space,
  `<br>` becomes a space;
- **end-of-line hyphenation** — `Approximations- schleife` → `Approximationsschleife`,
  but **only** hyphen + whitespace + lowercase continuation, never a compound
  like `Assembler-Programm`, **and never a German SUSPENDED hyphen**:
  `RGB- und Composite`, `Ein- und Ausgabe`, `Kaypro- etc.` have a lowercase
  continuation and are still not broken words. MEASURED on SH8601: joining them
  gave `RGBund` / `Einund` / `Kayproetc.` — harmless where both sides carry the
  block, but it FABRICATES a difference wherever the block exists on one side
  only, and it makes the diff read as our error where the HTML is right. The
  continuation word is tested against a closed set (`und oder bzw sowie wie etc
  usw`). The joins are **counted and reported** at the foot
  of the diff rather than silently swallowed: a word left broken in published
  HTML is its own defect, so it must not vanish, but it must also not generate
  a difference on every wrapped line;
- **Unicode form** — NFC, plus no-break/thin/zero-width spaces mapped to a
  plain space or dropped.

**Deliberately NOT normalised**, because each is a place a transcription error
hides and normalising it would delete the finding:

spelling · case · punctuation · quotation marks (`»…«` vs `"…"`) · dashes
(`—` vs `-`) · numbers · `ß`/`ss` · spacing inside names (`C128` vs `C 128`).

**Excluded from the comparison:** `<pre>` / `<code>`. Program listings are not
transcribed prose — they come from the Programm-Service disk via rule 120, and
their errata state belongs to rule 300, not here.

**BUT NOT EVERYTHING IN `<code>` CAME OFF THE DISK, AND WHAT DID NOT IS
UNCHECKED BY ANY STEP.** The exclusion is keyed on the TAG; the reason behind
it is the SOURCE. A Programm-Service listing is a disk LISTing and rule 300
verifies it against the disk. A short direct-mode command in prose, or a worked
example typeset inside a Texteinschub, is marked up the same way and has no
disk to be verified against — so rule 300 has nothing to compare and this step
does not look. It is transcribed from the page like any sentence, and it falls
between the two.

**The discriminator is mechanical, because a C 64 LISTing has no spaces at
all.** `LIST` expands tokens without separators, so a real disk rendering reads
`70 B=8192:FORI=0TO7999:POKEB+I,0:NEXTI` — joined everywhere, including after
`FOR` and `NEXT`. A line that is spaced around its operators but joined at
`FOR`/`NEXT` is therefore not a LISTing, and the join is a lost space:

```
 FAITHFUL   1100 FORP=1TO3                      no space anywhere
 SUSPECT    50 FORI = 0 TO 111                   spaced at =, joined at FOR
 SUSPECT    FORJ = 40960 TO 49151: POKE J, PEEK(J):
```

MEASURED over the whole corpus, 2026-10-24: inside `<pre>`/`<code>`, **91
occurrences are faithful LIST style and 28 are inconsistent**, across 14
issues (8406, 8408, 8411, 8412, 8501, 8504, 8507, 8510, 8511, 8512, 8601,
8602, 8606, SH8604). The 28 are not only lost spaces — they are where the
costly damage sits, because nothing has ever read them: `FORI = 2060T03072`
and `1T0 40` (digit zero for `O` in `TO`), `FORJ=OTO 4` (letter for zero),
`FORA = 1 T 1000` (`TO` reduced to `T`), `S=1—S` (an em dash for a minus),
`20 FORX = 1 TO 10:READA 30 PRINT A,…` (two program lines merged). Several do
not run.

So: **when a reprint pair's prose yields a confirmed `THEIRS`, sweep the pair's
`<code>` blocks by hand before closing it** — the diff will never show them,
and all three of SH8607's listing-side findings (8411 `inRAM`'s neighbours,
8501's missing `A`, 8506's `PRINT #l`) were caught by eye for exactly this
reason. Report them as side findings, with the same blind second reading a
`THEIRS` in prose gets.

**AND THE GATE NOW REFUSES TO PASS WITHOUT THE DECLARATION.** `verify` cannot
do the sweep — `<pre>`/`<code>` are excluded from the comparison, which is the
whole reason the damage lives there — but it can insist that the sweep was
reported. A pair whose record carries a `THEIRS` needs a line in
`reviewed/r330-theirs.txt`:

```
CODE-SWEEP r330-30-8501_148.txt: 7 block(s) read, 0 finding(s)
```

MEASURED on SH09, 2026-11-14: `verify` passed 32 pairs, and this rule's own
requirement had been met by none of them — **ten pairs carry a confirmed
THEIRS and no reader had swept one**. The step was closed, reported and green.
A requirement that only a rule states is a requirement a gate cannot see, and
this one had been stated since SH8607, where all three listing-side findings
came out of exactly this sweep.

**AND DO NOT READ THE JOIN AS DAMAGE WITHOUT THE REST OF THE LINE.** The 91
faithful ones are correct and must not be "fixed": `FORI=1TO10` is what the
machine prints. The corpus count alone says nothing — it was 140 before the
LIST signature split it, and 112 of those would have been edits into correct
pages. This is the same trap as *corpus frequency is not evidence about a
printed page*, one level down: a pattern is not a finding until the line it
sits in, or the page, has been read.

The diff is two-level: blocks are aligned first (exact matches anchor it, the
rest pair by similarity), then differing blocks are diffed **word by word**.
That is what keeps a single re-worded sentence from reporting as two
whole-paragraph differences.

## Step 4 — present the differences for review

The report numbers every difference `D-001`, `D-002`, … in document order, and
that number is the handle everything downstream uses. Each entry shows the kind,
the block role, and the same window of context on both sides with the differing
tokens bracketed:

```
D-014  DIFFERS  <p>
  SH8601: …Ein 〈Rasterbildsdirm〉 setzt sich aus einzelnen Punkten ,…
  8506  : …Ein 〈Rasterbildschirm〉 setzt sich aus einzelnen Punkten ,…

D-015  ONLY IN 8506  <p>
  SH8601: …Punkte voneinander ist in 〈〉 Richtung der Achsen…
  8506  : …Punkte voneinander ist in 〈der〉 Richtung der Achsen…

D-016  BLOCK ONLY IN SH8601  <p.intro>
  SH8601: Der C 128 ist da — und mit ihm die Frage, was …
  8506  : (nothing aligned)
```

The kinds are named after the **side**, not after difflib's transform direction
(`ONLY IN 8506`, never `INSERT`), because at review time the only question is
which side has the words.

Present them to the user as the numbered list, grouped per pair, **with your
proposed disposition and its evidence against each one** — not as a wall of
diff for them to triage. The list is normally dominated by `PRINT`: a re-set
reprint differs from its original on purpose, and that is the expected shape,
not a problem to explain away.

## Step 5 — disposition every difference

Every `D-NNN` gets exactly one disposition. The vocabulary is closed — seven
values, so the whole issue's outcome is greppable and so nobody invents an
eighth that means "I did not look":

| disposition | means | what happens |
|---|---|---|
| `PRINT` | both sides faithfully transcribe what their own page prints; the printed pages differ | **nothing.** Closed. This is the common case. |
| `OURS` | this issue's transcription misread its own printed page | fixed **here**, in `issues/<ID>/`, word-level only |
| `THEIRS` | the monthly's published transcription misread **its** printed page | **reported, not fixed** — see step 6 |
| `MOVED` | both sides carry the SAME WORDS, in a different place on the page — the aligner cannot pair them, so the prose between them comes out unpaired on both sides as `BLOCK ONLY IN` | **nothing.** Closed, like `PRINT` |
| `MARKUP` | the words are the same and only the tagging differs — one side wraps a run in `<code>`, the other does not | **nothing.** Closed |
| `CROP` | one side publishes the content as a delivered owner CROP (*owner crop wins*) and the other as text. Same printed content, different **medium** | **nothing.** Closed |
| `APPLIED` | a `THEIRS` that has since been FIXED in the published issue — the difference is gone, and every later difference in the pair renumbered | **nothing.** Closed, but the section is rewritten, not re-diffed blind: see below |
| `UNRESOLVED` | the scan could not settle it (page not in the corpus, region illegible, original issue not imported) — **and neither could anything else: see r325, *"the glyphs are identical" means the glyph cannot decide*. Improving the render, the series the item sits in, a redundant encoding in the artefact, the external standard and the language all come first, and the entry says which were tried** | stays open in `LOG.md` as a known gap |

**A `PRINT` LINE MUST NOT CARRY A `THEIRS` CANDIDATE IN ITS PROSE.** The
disposition is the one the evidence supports, or `UNRESOLVED` — never the
closing one with the open question written underneath it, because `PRINT` is
*closed* and nothing will come back to the sentence. MEASURED on SH8605: D-274
in `155 ← 8404/14` was filed `PRINT` with the note that 8404's
»vorbeziehungsweise« looked wrong; the owner's render settled it as a plain
line-end hyphen, i.e. a real `THEIRS`, which had been sitting under a closed
label. If the evidence is not yet good enough to choose, that is what
`UNRESOLVED` is for.

**`CROP` is not `MARKUP`, and the difference is the point.** `MARKUP` says *the
words are the same*; on the cropped side there are no words at all, only
pixels. That is what a reader of the LOG needs to know, because it means our
page is **not searchable** there — something a tagging difference never
implies. It is also a different cause: a deliberate project decision
(*owner crop wins*) rather than a transcription difference, so counting it
separately says how often that decision creates divergence. MEASURED on
SH8605's 20 ← 8510/129: **51** cells of a User-Port pin table that we publish
as `20-3.png` and 8510 publishes as HTML. At that volume, folding them into
MARKUP would bury the tagging differences it exists to count.

**Why the two new values exist.** The four above all assert something about a
TRANSCRIPTION, and neither of these is one. SH8604's 93 produced 14
differences of which **8** were a single table placed at a different point in
the two articles: the words are identical, so `PRINT` is false (the pages do
not differ), `OURS` and `THEIRS` are false (nobody misread anything), and
`UNRESOLVED` is false (the scan settled it completely). Forcing one of the
four on such a block is how a disposition stops meaning anything.

**Each disposition must cite the evidence that produced it**, and the evidence
is always a printed page:

- for **our** side: the `<OUT_DIR>/blocks/pNNN.txt` line, or a 600 dpi crop of
  `<SRC_DIR>/NNN.png` at that bbox, read multimodally;
- for **their** side: the monthly's page rendered from
  `issues/<YYMM>/64er_19XX-XX.pdf`, or its scan, and read multimodally.
  Magazine page ≠ PDF page — the offset is per-issue (commonly −2, but it
  varies); confirm you are on the right page by its folio, not by arithmetic.

A `PRINT` disposition needs evidence from **both** sides — that is precisely the
claim it makes. `OURS` needs our page. `THEIRS` needs theirs. A disposition with
no page behind it is `UNRESOLVED`, whatever it looks like.

**AND CORPUS FREQUENCY IS NOT EVIDENCE ABOUT A PRINTED PAGE.** The tempting
substitute for reading the page is counting the corpus: `in RAM` appears in 22
files and `inRAM` in one, `PRINT#1` in 70 and `PRINT #l` in one, so the odd one
out "must" be our OCR dropping a space or misreading a digit. That reasoning is
about what 64'er USUALLY set. The disposition is about what THIS page set, and
the two come apart precisely where it matters, because a print error is by
definition the rare reading.

MEASURED on SH8607, 2026-10-24. Its Memory Map and 8512/146 both print
*Anfangsadressen der 4 Tabellen*, four keyboard decode tables. Row 4 differs:
SH8607 prints `ab 60536`, 8512 prints `ab 64632`. Every cross-check favoured
SH8607 — 60536 is `$EC78`, which makes the four addresses `$EB81 $EBC2 $EC03
$EC78`, consistent and correct; 64632 is `$FC78`, which is not a decode table
at all. By frequency, by arithmetic and by the KERNAL, 8512's HTML looked like
a transcription error. **It is not.** A blind reader sent to 8512 p147 — asked
to transcribe all four rows verbatim, not asked about this number — returned
`ab 64632`, sure of every digit, and the published 8512 HTML matches its own
print. 1985 printed `$FC78`; the Sonderheft corrected it. `PRINT`, each side as
printed, and under r000's default 8512 keeps its error.

So: **a reading that is demonstrably WRONG about the machine is still what the
page says.** "Our transcription must have dropped it" is a hypothesis, never a
disposition, and the corpus cannot promote it to one. The same trap catches the
supervisor relaying a list as readily as the agent building it — a candidate
whose only support is "this looks like OCR damage" has no page behind it and is
`UNRESOLVED` until a blind reading of the ORIGINAL'S OWN SCAN settles it.

**AND AN ORIGINAL CAN SPAN TWO PAGES, IN WHICH CASE BOTH ARE THE ORIGINAL.**
MEASURED on SH10's 108, whose source runs over SH8608/129 AND /130: the Bild 1
and Bild 2 captions sit on the facing Checksummer page because that is where
the house set them. **Diff against the UNION of the pages and say so in the
record.** Picking one would drop whatever the house put on the other, and the
captions are the usual casualty — they are the part most often set across the
fold.

**WHICH ORIGINAL TO CREDIT WHEN A HOUSE TEXT RAN MANY TIMES.** The
Checksummer and MSE articles are reprinted every few issues — 8603/55,
SH8602/6, SH8507/6, SH8603/76 are all the same text — and step 7's credit
line needs one of them. **Credit the MONTHLY original**, i.e. the earliest
monthly appearance, which is what SH8602 does; a Sonderheft reprint is not
the source of a later Sonderheft reprint. Record the chain in `LOG.md` so the
choice is visible.

And note for the dispatch brief: **step 7's credit line is part of this rule**,
not an extra. A brief that says "apply only the OURS fixes" has silently
dropped it; SH8603 is the precedent for including it.

**AND THE DIRECTION CAN BE REVERSED, BECAUSE WE PUBLISH IN OUR OWN ORDER.**
The chain assumes the already-published issue is the ORIGINAL, which is true
only because we publish chronologically — and a Sonderheft can predate a
monthly we shipped first. MEASURED on SH10: article 27 matches 8612/21 at
0.82-0.95 over three blocks, and SH10 is the EARLIER print (it reached the
kiosk "Ende September 1986"; 8612/40 cites "Sonderheft 10/86" itself). So
**8612 reprints SH10**, and our corpus has it the other way round only as an
artefact of publication order.

**What to do with a reversed pair:** diff it as an OCR CROSS-CHECK and claim
nothing. No credit line, no THEIRS correction against the older issue unless
the diff shows that issue misread ITS OWN page. Two independent transcriptions
of one text is a gift — every difference is an OCR error in one of them, and
the PRINT of whichever page settles each. And note the bookkeeping for later
rather than doing it now: the earlier-published issue carries no reprint note
pointing at the issue being built.

Never reason from the other transcription ("8506 says `Rasterbildschirm`, so
ours is wrong"). That is the same shape as the `internsiv` regression: a related
but non-authoritative artifact used as an authority, and a print typo
"corrected" into something the print never said.

**Granularity.** Applying an `OURS` fix is a **word-level substitution and
nothing larger** — r000's *OCR cleanup granularity* rule applies in full, and
this rule is the place most likely to tempt you past it, because a
better-reading sentence is sitting right there in the other column. Copying a
phrase across from the monthly is re-typing from another source, not
transcribing our page. If a passage needs more than word-level repair, hand it
back: OCR the region again, or escalate.

### EDITING A PUBLISHED ISSUE INVALIDATES EVERY PAIR THAT POINTS AT IT

A reprint comparison is a diff against a file in another issue's directory.
**That file is not frozen.** When anyone — the supervisor, a later build, a
correction run — edits a published issue, every in-progress pair whose original
is that article shifts underneath, and the shift is silent: the numbers still
line up, they just mean something else.

MEASURED, 2026-10-17: the supervisor changed a hyphen to an en dash in
`issues/8602/57 MSE – Abtippen sicher und leicht gemacht.html` (commit
`90e8bc76`), which was a `THEIRS` that SH8606's pair `7 ← 8602/57` had already
reported. Fixing it **removed D-001 from the pair** and renumbered all 22
differences to 21, `THEIRS 1 → 0`, while SH8606 was mid-build. The builder
caught it on a re-verify and rewrote the section by hand.

**So the vocabulary needed a word for it**, `APPLIED` — a `THEIRS` we have
since fixed. Without one, the only honest options were to call a resolved
difference `PRINT`, which is false, or to leave it listed as outstanding, which
is also false.

**Two obligations follow:**

- **Whoever edits a published article says so to every build in flight.** The
  edit is cheap; the renumbering it causes is not, and a builder that
  re-verifies without knowing why the count moved will reasonably suspect its
  own work first.
- **Rewrite the section, do not re-diff it blind.** The differences that remain
  are the same differences with new numbers. A plain index shift is NOT safe —
  see the SH8608 pair 10 case, where 17 old table-cell differences re-paired
  against newly typeset content instead of simply moving up.

### A SYSTEMATIC RENAME DEFEATS A SIMILARITY SCORE

Before concluding from a low score that an article was rewritten, **read the
aligned blocks.** A single token substituted throughout one printing drags
word-identity down far more than it should.

MEASURED on SH8601's *Das ist der C 128* against 8506/16: only **~9% of words
byte-identical**, which reads like a different article — and it is a full
reprint. The monthly calls the machine `PC 128`, the Sonderheft `C 128`; it was
renamed between the two printings, and that token sits in nearly every
paragraph. Figure and table numbers are renumbered with it, and the prose
carries light editorial polish.

The measures that DID show it, and are worth checking first when a score
disappoints:

- **headings** — 14 of 18 `<h2>` verbatim across the two monthly parts;
- **aligned block count** — 256 of 549, where identity said 10;
- **the shape of the differences** — one substituted token per block, the same
  token every time, is a rename; scattered unrelated wording is a rewrite.

This lead had been recorded as NOT a reprint on the strength of the score, and
its evidence sentence filed under a different article. Both were wrong.

### A CONFIRMED `THEIRS` IS CHECKED IN EVERY PRINTING OF THAT ARTICLE

A diff compares two printings. A popular article has more. **When a THEIRS
finding is confirmed, grep the corrected string across the whole corpus before
closing it** — the same OCR pass produced the same error in the other
printings, and no compared pair will ever surface them.

MEASURED after SH8605's 31 corrections were applied: sweeping all 31 strings
over 2023 published files found one more, `liegtvon $0146` in
`SH8506/124 Hypra-Save.html` — a THIRD printing of Hypra-Save (8508/79,
SH8506/124, SH8605/144) that was in no compared pair. One hit from 31 strings
is a low yield, and that is the point: it is two minutes of grep for a class of
error nothing else in the chain can reach.

**Beware the self-match.** A correction that only ADDS characters leaves the
old string inside the new one — sweeping for `verschiedene Fragesteller` after
writing `(verschiedene Fragesteller)` reports the file you just fixed. Check
the hit's context before believing it.

**AND THE SWEEP ONLY FINDS ERRORS OF COMMISSION, NOT OF OMISSION.** It looks
for a wrong string PRESENT in another file. It cannot find a right string
ABSENT from one. MEASURED: B28 restored a dropped continuation sentence to
`8602/57`'s figcaption; `SH8602/7` is a FOURTH printing of that same caption
and still carries the short form, i.e. the identical defect — and no sweep
over the 31 corrected strings could ever have reached it, because there was
nothing wrong to search for.

For a correction that ADDS text, sweep differently: find the other printings
of that article (`reprints.txt`, `REPRINTS.md`, or a title search) and check
each for the **new** text. Absent means the same defect, present means clean.

### AND A DISPOSITION CAN GO STALE IN MEANING WHILE STAYING VALID IN COUNT

`verify` checks the table's counts against the diff's. It cannot check what a
difference IS. **So a difference that changes CLASS under the same D number
passes the gate until a human re-reads it.**

MEASURED on 8701, `70 Checksummer V3 und MSE` against `8610/76`. D-001 was a
**CROP**: the figure and its caption were missing on our side. Then r150's
*a declined figure takes its label, not the prose* put the caption in as text —
and D-001 became a **PRINT** difference, the printed »die« that 8610 has and
1/87 does not. One difference before, one after. `verify` passed throughout. It
only failed once the entry was rewritten, because the summary table then said
CROP 1 / PRINT 0 against a diff saying the opposite.

So the gate is sound and its silence is not evidence. The tell is not in the
numbers at all: **anything that changes an article changes what its differences
MEAN**, even when it changes none of them. Placing a figure, restoring a
caption, merging a box, moving a `<br>` — each can turn a MARKUP into a PRINT
or a CROP into nothing, with the count untouched.

**So re-read the dispositions after any edit to a reprinted article, not only
after a remap.** The sweep below is for renumbering; this is for meaning, and
it is the same reading step done for a different reason.

### A REMAP LEAVES REFERENCES STALE, AND NO SCRIPT CAN CATCH IT

Dispositions get remapped by content after the originals change. **The prose
beside them does not.** An entry that names another entry — "counterpart
D-2253", "same spurious pairing as D-1067", "recorded as UNRESOLVED at
D-375…D-379" — still carries the number and the verdict that were true before.

MEASURED on SH8607, 2026-10-24, three in one day:

- a mark's description still carried the reading its verdict had just replaced
  (`d5e98cc3`);
- a pair head said *"New THEIRS candidate, NOT yet blind-read, so recorded as
  UNRESOLVED at D-375, D-376, D-378, D-379"* after the blind reading had
  confirmed it, after control had CLOSED it, and after the remap had destroyed
  all four numbers;
- four `MARKUP` lines still pointed at *"D-280…D-284 (UNRESOLVED, THEIRS
  candidate)"* after that candidate was closed.

**This cannot be scripted, and the reason is worth knowing: D NUMBERS ARE PER
PAIR.** `LOG.md` holds 23 pairs, each numbered from D-001, so `D-280` exists
several times over with different dispositions. A draft check that resolved
each reference and compared verdicts produced four true hits and six cross-pair
false ones on this issue — and a check whose output has to be sifted is a check
people learn to ignore.

So it is a READING step, and it belongs to whoever did the remap:

**After any remap or applied correction, re-read every entry that names another
D number or a disposition word, and bring its prose up to date.**

```bash
# the entries that make a claim about something other than themselves
grep -n 'D-[0-9]\+' "issues/$ID/LOG.md" | grep -c 'counterpart\|same \|see D-\|recorded as\|candidate'
```

The verdict and the sentence next to it are one thing, not two. A record whose
prose contradicts its own disposition is worse than one with a gap, because it
reads as settled.

### APPLYING A `THEIRS` CORRECTION REACHES BACKWARDS THROUGH THE CORPUS

Editing a published file does not only invalidate the CURRENT build's diff. It
invalidates **every past issue's recorded `## Step 330` table that compared
against that file**, and nothing announces it — the breakage surfaces the next
time somebody runs `verify` on an issue they were not working on.

MEASURED: the B28 correction to `8602/57` broke **SH8602's** recorded log
(`8602/57: table says D=4, the diff reports 5`), an issue finished long before.
Confirmed against the previous script, so it was the edit and not a tool
change.

So after applying any THEIRS correction: **`grep -l '<the edited file>'
issues/*/LOG.md` and re-run `verify` on every issue that names it.** Either
remap those tables in the same commit, or do the applying after every affected
issue's 330 is final — but know which issues are affected before you start,
not afterwards.

**AND THE FORWARD COST: APPLY ONLY AFTER THIS ISSUE'S 330 IS FINAL** — figures
placed, last difference dispositioned, `verify` clean. Applying earlier is
allowed and costs a full remap of every pair it touches, because each applied
item REMOVES a difference and the `D` numbers are positional. MEASURED on
SH8605: 31 approved corrections plus one sweep hit were applied while the issue
was still building, and together with step 150's figures (which also shift the
numbering on OUR side) `verify` failed **72 problems in 36 pairs**, every one of
which had to be remapped by content. Nothing in that remap was instructive.

The two radii are not equally visible, which is why the backward one is the more
important half: **a forward cost is paid by the build that caused it, a backward
one is invisible to everybody until a later `verify` trips over it.**

## A BLIND WORKLIST LOCATES BY POSITION, NEVER BY THE TOKEN'S TEXT

A `THEIRS` claim is a claim about somebody else's published page, so it is
read a second time by a reader who is given the token and its context and **no
verdicts**. That is right, and the worklist that drives it is where it can go
quietly wrong.

MEASURED on SH11, 2026-11-25: the first masked worklist located each site by
the PUBLISHED TOKEN's text, taking its first occurrence. For short or empty
tokens — `Um`, `dort`, `bis`, and three insertion points whose token is the
empty string — the first occurrence is somewhere else on the page, so the
reader examined the wrong rows and returned **17 MATCH**. Those 17 looked like
a disagreement between two readings; they were a defect in the instrument that
produced the second one. Re-run from hand-written row locations — which table,
which row, what the published HTML says there — all 17 came back DIFFER, and
all 37 sites reconciled.

**A MATCH from a blind reader is only evidence if the reader was looking at the
right place.** Give the worklist a position (table, row, cell, or an offset
into the file), never a search string; a search string is a derived reference,
and a reference derived from the thing under test is the defect this chain has
now recorded three times in three different files.

## Step 6 — a `THEIRS` finding is REPORTED, never applied

A fix to the monthly's published HTML changes an **already-published issue**.
That is not part of building this one.

- **The sub-agent executing this rule must not edit any file outside
  `issues/<ID>/`.** Not one word. Every `THEIRS` finding goes into the report
  and into `LOG.md`, with the page evidence, and stops there.
- The orchestrator surfaces the list to the **user** and waits. Same care as
  rule 300 takes when it reaches into another issue: the evidence quoted, both
  pages named, and nothing landing until the user has actually said so.
- If the user approves, the fix lands in its **own commit**, staged by explicit
  pathspec (r000, *Commit & staging discipline*), with a message naming this
  issue as where the finding came from — so a reader of `issues/8506`'s history
  can see why a two-year-old article changed.
- If the correction concerns a **listing** in `prg/*.txt`, it does not happen
  here at all: r000's *Changing a listing ALWAYS goes to the user first*.

Two **kinds** of `THEIRS` finding deserve extra care rather than routine
handling, because each has a plausible innocent explanation: a difference inside
a **figure caption or table cell** (the two issues may genuinely print different
captions), and a difference in a **number** (r000: a genuine print typo such as
a backwards address range stays verbatim). Flag those to the user as such.

### A THEIRS list is confirmed by a BLIND second reading before it is reported

A `THEIRS` item asks the owner to change another issue's **published** file, so
the evidence has to be stronger than one agent's reading — and by default it is
not: the agent that forms the hypothesis is the agent that reads the page to
confirm it. That is one reading, not two, which is exactly what this rule says
about leads.

**Before a THEIRS list goes to the owner:** one agent rewrites each item as a
neutral question — the location and what our HTML has, with the claimed printed
reading REMOVED — a different agent answers from the original's page images,
and the orchestrator compares the answers against the claims. The orchestrator
also states which items it checked itself. An item the blind reading does not
reproduce is dropped or marked UNCONFIRMED.

MEASURED on SH8602's 140 findings: **70 of 74 checkable claims reproduced, one
was REFUTED, three were unverifiable.** The refuted one was "Heimorgek" — a
kerning illusion at low zoom; the page reads »Heimorgel«, so applying it would
have put a typo INTO a correct page. One wrong in 71 is the case this pass
exists for.

**And an APPLIED THEIRS item loses its D number.** The D numbers are
positional, so once the originals change, `verify` fails on every pair that
moved: the differences vanish, the numbering shifts, and a renamed file breaks
its table row. Re-diff, remap the content, and record applied items in a
per-pair "THEIRS applied" table.

## `pubdate.txt` IS A REPUBLICATION DATE — IT DOES NOT ORDER THE ORIGINALS

Every issue's `pubdate.txt` is when **we** publish it, forty years on, and the
republication order is not the original order. MEASURED: SH8605's pubdate is
`2026-10-31` against 8606's `2026-05-16` and 8607's `2026-06-14`, so by
pubdate SH8605 looks *later* than both — while Sonderheft **5/86** plainly
precedes **6/86** and **7/86**.

**The original order is in the issue ID**, which is the cover date: `SH8605` =
5/86, `8606` = 6/86. Use that, never the pubdate.

And there is a second, independent test that settles direction outright: **an
issue that prints another issue's errata necessarily came out after it.** Both
8606 and 8607 carry Fehlerteufelchen entries for Sonderheft 5/86 — 8606 for
*Der leichte Umgang mit Sprites*, p90ff, and 8607 for *Ein geänderter
Zeichensatz*, p165 — which is our own step 300's input, and proof that SH8605
preceded them.

### `REVERSED` — the claimed original is younger than this issue

A lead can point the wrong way in time. SH8605's 114 shared its tables with
8606/160 and 8607/92, and a credit reading "Teilweiser Nachdruck aus 64'er
6/86 … 7/86" would have asserted a direction of copying that is false; if
anything the monthlies took the tables from this Sonderheft, or both from a
common source (lane A suspected Commodore's MPS 802 manual).

None of the other four verdicts fits. `NOT-A-REPRINT` is closest but makes
`verify` skip the diff, and the comparison is still a perfectly good OCR
cross-check — two independent transcriptions of the same table.

So: **`REVERSED` behaves exactly like `PARTIAL` for the diff** — every
difference is dispositioned, the counts must sum — **and it carries NO
credit.** Record the reason in one sentence beside the row: which issue is
older, and how you know.

## Step 7 — the reprint carries a reference to its original

A `CONFIRMED` or `PARTIAL` reprint is published on this site twice, in two
issues, with no way for a reader of either copy to know the other exists.
A `REVERSED` row gets no credit at all — see above. So
once the verdict is settled, the reprint **links to the article it reprints**.
This is the only step of this rule that adds anything to the page; it runs after
the dispositions are recorded, for the numbering reason in *What the credit must
never do* below.

### The markup — copy it, do not design it

The corpus already has this component. `SH8508` carries it on 12 paragraphs
across 7 articles, and it is the only form in the corpus that states "this
article previously appeared in issue X, page Y":

```html
<p class="nachdruck"><strong>Nachdruck aus <a href="../8404/drawline.html">64'er 4/84, S. 65</a>.</strong></p>
```

(`issues/SH8508/167 Ein schneller Drawline-Algorithmus.html:23`.) Every part of
it is fixed:

- **A plain `<p><strong>`.** No class, no `<aside>`, no `<meta>`. There is no
  reprint `<meta>` in the corpus — the nine `64er.*` names are `id`, `issue`,
  `pages`, `head1`, `head2`, `toc_title`, `toc_category`, `index_title`,
  `index_category`, and none of them is provenance. A `<meta>` nobody displays
  is not a reference to the reader, which is the whole point of the credit.
- **Not `<p class="source">`.** Rule 250 owns that class and defines it as a
  *third-party* pointer (vendor, publisher, address) in **section-tail**
  position. The credit is neither: it points at this site, and it sits at the
  head. Rule 250's verifier #4 walks every `<p class="source">` and reports the
  ones whose next block is not `<h2>`/`<h3>`/`<aside>`/`</section>`/`</article>`
  — a credit tagged `source` after the standfirst fires it on every reprint.
- **`href="../<YYMM>/<64er.id>.html"`.** The published filename is
  `out_filename() = <64er.id> + ".html"` (`generate.py:488`), not the
  `NN Title.html` the repo stores, so the link is built from the original's
  `<meta name="64er.id">` and resolves only after the build. This is the one
  place `64er.id` is the right key; step 2's *never match by `64er.id`* is about
  **finding** an article from a page number, where the slug repeats across
  issues. Here the issue directory is already known, so the slug is unique
  within it — **check that**, and if two articles in the target issue share the
  id, stop and report it rather than linking to whichever one wins.
- **`64'er M/YY, S. P`** as the link text, ASCII apostrophe, the issue label
  taken verbatim from the original's `<meta name="64er.issue">` and `P` the
  **start page of the original article** — the lead page, the one the LOG's
  `claimed` column holds. Not the Sonderheft's page, and not the page the
  reprinted passage happens to fall on.
- **Directly after `<p class="intro">`**, one blank line either side. That is
  where `SH8508` puts it, and it is where a reader looks for provenance —
  before the article, not buried after it.

The same corpus-wide convention shows up in every other kind of cross-issue
reference, which is why nothing here is invented: errata link the same way
(`issues/8405/22 Druckfehlerteufelchen.html:31`,
`<h3><a href="../8404/sx64.html">SX 64 im Test, Seite 32</a></h3>`), so do inline
cross-references (`issues/8405/14 Ein Wolf im Schafspelz – der 264.html:43`,
`<a href="../8404/264_364.html">Ausgabe 4, Seite 9 ff</a>`) and series
continuations (`issues/8407/154 Strubs …(Teil 4).html:226`,
`<a href="../8405/strubs.html">Teil 2 auf S. 121</a>`).

### The wording — `CONFIRMED` and `PARTIAL` say different things

A full reprint gets the bare house sentence, one link:

```html
<p><strong>Nachdruck aus <a href="../8510/monitor.html">64'er 10/85, S. 16</a>.</strong></p>
```

A `PARTIAL` must not say that, because it is not true of the article as a whole.
It opens `Teilweiser Nachdruck aus`, names **every** original the LOG gives it a
row for, says after each one **which part** was re-set, and says what the rest of
the article is:

```html
<p><strong>Teilweiser Nachdruck aus <a href="../8506/pc128.html">64'er 6/85, S. 16</a>
(nur der Abschnitt über MMU und Konfigurationsregister) und
<a href="../8507/c128.html">64'er 7/85, S. 17</a>
(nur Schlußfolgerung und Z80-Registertabelle).
Der übrige Artikel ist für dieses Sonderheft neu geschrieben.</strong></p>
```

The restriction in each parenthesis is the same fact the pair's `**Verdict
evidence.**` paragraph in `LOG.md` already states, in the same words — it is
copied from there, not re-derived, so the page and the log cannot drift apart.
`SH8508` words a multi-original credit the same way, with the restriction in a
parenthesis after the link: `(Teil 1, nur Kap. 3-6)` in
`issues/SH8508/4 Assembler ist keine Alchimie.html:26`.

**The failure this prevents** is the one a bare `Nachdruck aus` on a `PARTIAL`
would cause: a reader clicks through to a two-part hardware test, finds that
nine tenths of the Sonderheft article is not in it, and concludes the reference
is wrong. It is not wrong; it was over-claimed. `PARTIAL` is a verdict about
*how much*, and the credit is the only place the reader ever sees it.

`NOT-A-REPRINT` and `UNRESOLVED` get **no credit at all.** An `UNRESOLVED` lead
is precisely one where nobody knows what the original is, and a credit is a
claim; if the verdict later becomes `CONFIRMED`, the credit is added then.

### What the credit must never do: appear in the diff

The credit is **site apparatus, not transcribed prose**. It is printed on
neither page, so it can carry no disposition — `PRINT` would claim both pages
print it, which is false, and there is no fifth word. It is therefore excluded
from the comparison in `r330_reprint_compare.py`, next to `<pre>`/`<code>` and
for the same reason:

```python
REPRINT_CREDIT = re.compile(r"^(Teilweiser\s+)?Nachdruck\s+aus\b", re.I)
```

tested in `_Extractor._flush`, so a block whose text *begins* with the credit
sentence never becomes a `Block`.

This is not tidiness. **MEASURED**, and the reason the exclusion exists: adding
the credit to `issues/SH8601/70 Test_ WordStar.html` without it inserted a
`BLOCK ONLY IN SH8601` at D-006, moved the real `WordStar`/`Wordstar` difference
from D-006 to D-007, and shifted **every** disposition after it by one. `verify`
did not catch the shift — it matches a difference to its disposition **by
number, not by text** — so all it reported was one missing line at the end. In
the WordStar pair alone that is 93 lines (D-006 through D-098) describing their
neighbour, and the issue records 2047 dispositions in total (961 + 715 + 35 +
25 + 84 + 98 + 129), nearly all of them after their own article's credit. That is the same shape as this rule's `THEIRS` trap: an artifact that
looks authoritative used as one.

Two consequences follow, and both are binding:

1. **Add the credit only after the pair's dispositions are written**, then
   re-run `verify` and confirm it still passes. If a credit ever has to change,
   re-run `verify` again — the exclusion makes that a no-op, and a no-op is what
   you must see.
2. **The exclusion is anchored at the start of the block.** Prose that merely
   contains the word stays compared — `Es sei … mit Nachdruck darauf
   hingewiesen` in `issues/8605/16 Leserforum.html` is body text and is still a
   `Block`. Verify that with a negative control before trusting the filter;
   a filter that swallows too much deletes findings, which is worse than the
   problem it solves.

### Verification for this step

```bash
ID=SH8601
# a. every CONFIRMED/PARTIAL row in the LOG has a credit in that file, and
#    nothing else does.  Two traps, both hit on the first run of this check:
#    a row names TWO backticked paths (this issue's, then the monthly's), so
#    the sed must anchor on the FIRST -- `[^`]*` before it, not `.*`; and the
#    basenames contain spaces, so `xargs -n1 basename` shreds them into words.
grep -E '^\| (CONFIRMED|PARTIAL) \|' "issues/$ID/LOG.md" \
  | sed 's/^[^`]*`issues\/[^/]*\/\([^`]*\)`.*/\1/' | sort -u > /tmp/rows.txt
grep -l 'Nachdruck aus' "issues/$ID"/*.html | sed 's|.*/||' | sort -u > /tmp/creds.txt
# THE STANDING REPRINTS CARRY NO CREDIT, so drop them from the expected set or
# this fails on every issue that has one -- see "A REGULARLY REPRINTED ARTICLE
# GETS NO CREDIT BOX" below.  `grep -v` into a temp file and move it back is
# NOT safe here: when the removal empties the file grep exits 1, the `&&` short
# -circuits, and the stale file survives.  Build the exclusion list, then filter.
# AND THE STANDING FURNITURE IS THE BOX, NOT THE ARTICLE.  Keyed on 64er.id
# alone this misses every issue that EMBEDS the Checksummer/MSE box in an
# ordinary article -- MEASURED over the corpus: of the 5 articles carrying the
# box, 3 have ids the id-key cannot match (8609/46 `fsd`, 8612/74
# `tips_profis`, 8702/52 `kurvendiskussion`).  Only 8508/54 (`mse`) and 8611/99
# (`checksummer`) are whole articles.  So the check demanded a reprint credit
# for standing furniture on three issues.  Union both keys: the id, for a page
# that IS the furniture, and the box's own first sentence, for a page that
# merely carries it.
{ grep -lE '64er\.id" content="(mse|checksummer|abtippen)"' "issues/$ID"/*.html 2>/dev/null
  grep -l 'Der Checksummer und der MSE' "issues/$ID"/*.html 2>/dev/null
} | sed 's|.*/||' | sort -u > /tmp/standing.txt
# AND THE DELIBERATELY UNCREDITED PARTIALS, which are a second, per-issue
# exclusion.  Without it this check reports a correct record as broken: on
# SH8605 it named 20, 77, 90 and 188 -- four rows that are correctly PARTIAL
# (the tables really are reprinted, and the diff is a good OCR cross-check)
# and correctly uncredited.  Changing the verdict to make the check pass would
# falsify the record; leaving it red makes the check useless as a gate.  So the
# omission is DECLARED, in REPRINTS.md, and read from there.
sed -n '/^Recorded, not credited:/s/^[^:]*: *//p' "issues/$ID/REPRINTS.md" 2>/dev/null \
  | tr ',' '\n' | sed 's/^ *//;s/ *$//;s/^`//;s/`$//;s|.*/||' | grep . | sort -u \
  > /tmp/nocredit.txt
cat /tmp/standing.txt /tmp/nocredit.txt | sort -u > /tmp/excluded.txt
comm -23 /tmp/rows.txt /tmp/excluded.txt > /tmp/rows_x.txt
diff /tmp/rows_x.txt /tmp/creds.txt || echo "  credit set != CONFIRMED/PARTIAL set"

# b. every link target resolves to exactly one article in the target issue
#    (the published name is <64er.id>.html, so match on the meta, not the file)
# [A-Za-z0-9]\{4,6\}, NOT [0-9]\{4\}: a Sonderheft directory is SH8507, so the
# digits-only class skipped every ../SH*/ link -- and a Sonderheft reprinting
# another Sonderheft is exactly what this check exists for.  Measured on
# SH8603: 16 cross-issue links against the old regex's 15.
grep -ho 'href="\.\./[A-Za-z0-9]\{4,6\}/[^"]*\.html"' "issues/$ID"/*.html | sort -u \
  | sed 's/href="\.\.\///;s/\.html"//' | while IFS=/ read -r d i; do
      n=$(grep -l "content=\"$i\"" "issues/$d"/*.html 2>/dev/null | wc -l)
      [ "$n" = 1 ] || echo "  BAD ../$d/$i.html -> $n candidate(s)"
    done

# c. the credit is invisible to the diff -- verify must be unchanged by it
$PY tools/img/scan2ocr/rules/r330_reprint_compare.py verify "issues/$ID"
```

**A PARTIAL WHOSE REUSE IS A TABLE, A FIGURE OR A SINGLE ITEM GETS NO CREDIT.**
Owner, 2026-10-07 (SH8605 D87): credit only where the BODY TEXT is substantially
reprinted; table-only or single-item reuse is recorded and not credited. The
verdict stays PARTIAL — the reuse is real and the diff is worth having — and
the article carries no `Nachdruck aus` box. Declare those files in
`REPRINTS.md` on one line so check (a) can read them:

```
Recorded, not credited: `20 Die Ports des C 64.html`, `77 Rezepte für Grafik-Diners.html`
```

so that a deliberate omission is distinguishable from a forgotten credit. That
is the whole point of the line: without it the two look identical to every
check and to every later reader.

Check (a) fails when a confirmed reprint has no credit **or** an article that is
not a reprint has one. Check (b) is the one that catches a credit written from
the repo filename instead of `64er.id`: the link would 404 only after the build,
in a directory this rule never opens. Check (c) is the numbering guard — it must
report the same pair count and the same `D` totals as before the credits were
added, and if it does not, the exclusion is not working.

## Recording the result in `LOG.md`

One section, `## Step 330 (reprint_compare)`, in `issues/<ID>/LOG.md`. It is the
issue's disposition for this number, and `verify` parses it — the shape below is
a contract, not a suggestion.

First a table, one row per **lead × original** (so a `PARTIAL` lead with two
originals gets two rows):

**THE TABLE IS TWELVE CELLS WIDE**, because the vocabulary is seven. A nine-cell
row (the old four buckets) is still accepted for an issue written before MOVED
and MARKUP existed — but a nine-cell row carrying a MOVED or MARKUP
disposition FAILS, by name, rather than being folded into PRINT. That fold is
what this exists to prevent: `PRINT` asserts *both pages print it and the
printed pages differ*, which is false of a block that merely moved.

```markdown
## Step 330 (reprint_compare)

| verdict | this issue | claimed | monthly file | D | OURS | THEIRS | PRINT | UNRESOLVED | MOVED | MARKUP | CROP |
|---|---|---|---|---|---|---|---|---|---|---|---|
| CONFIRMED | `issues/SH8601/NN Ein Monitor ist genug.html` | 8510/16 | `issues/8510/16 Ein Monitor ist genug.html` | 12 | 0 | 0 | 12 | 0 | 0 | 0 | 0 |
| PARTIAL | `issues/SH8601/12 Rundgang durch die Hardware des C128.html` | 8506/16 | `issues/8506/16 Erster ausführlicher Test PC 128 (Teil 1).html` | 41 | 0 | 1 | 39 | 1 | 0 | 0 | 0 |
| PARTIAL | `issues/SH8601/12 Rundgang durch die Hardware des C128.html` | 8507/17 | `issues/8507/17 Erster ausführlicher Test_ C 128, Teil 2.html` | 28 | 0 | 0 | 28 | 0 | 0 | 0 | 0 |
| CONFIRMED | `issues/SH8601/NN Test_ WordStar.html` | 8601/47 | `issues/8601/47 Gestatten_ Wordstar.html` | 19 | 0 | 2 | 17 | 0 | 0 | 0 | 0 |
| NOT-A-REPRINT | `issues/SH8601/NN Welche Floppy für den C128_.html` | 8601/44 | — | — | — | — | — | — | — | — | — |
| UNRESOLVED | `issues/SH8601/NN Basic 7.0 – das starke Basic.html` | 8403/70 | — | — | — | — | — | — | — | — | — |
```

The two `PARTIAL` rows are the one merged reprint against each of its two
originals — one row, one `###` subsection and one diff per original.

Then one `###` subsection per diffed pair, its heading naming this issue's
**file basename**, with one line per difference:

```markdown
### `12 Rundgang durch die Hardware des C128.html` ← 8506/16

- D-001 PRINT — SH re-set standfirst; SH p12 crop and 8506 p16 crop both match
  their own page.
- D-022 THEIRS — 8506 p18 reads `32 KByte`; the published 8506 HTML has
  `32 KByto`. REPORTED, not applied.
- D-031 UNRESOLVED — 8507 p21 is a full-bleed photo spread in our render;
  cannot read the caption. Left open.
```

**The `OURS` column is 0 once the work is done, and that is correct.** A fix
CLOSES its difference: `verify` re-runs the diff against the repaired HTML, so
a difference we fixed is no longer reported and cannot carry a `D-NNN`
disposition — and because the numbering is positional, fixing anything
RENUMBERS every difference after it. So never write `- D-NNN OURS …`: the
number will not survive the fix that the line describes, and `verify` will
reject it as a disposition for a difference that no longer exists.

Record the repairs instead as their own table in the same `###` subsection,
NOT in `- D-NNN` form, which `verify` parses:

```markdown
**OURS fixes applied** — 3, each read off the printed page:

| was | is | read from |
|---|---|---|
| `Rasterbildsdirm` | `Rasterbildschirm` | SH p13, 600 dpi crop of block 14 |
| `$lfff` | `$1fff` | SH p60, crop of the table cell |
| `eitetwa` | `Seit etwa` | SH p87, drop cap plus the lost word space |
```

MEASURED on SH8601: 105 fixes, and every `OURS` column in the table is 0.

**A lead whose page resolved to more than one article must show its work in the
same subsection**, one line per candidate that was *not* chosen:

```markdown
### `NN Test_ WordStar.html` ← 8601/47

- REJECTED `issues/8601/44 Die neuen Laufwerke Commodore-1570_1571.html` —
  p47 is that article's LAST page (`44-47`), and it is the tail of the drives
  review; our article's text is the WordStar test that STARTS on p47.
  Confirmed on the 8601 p47 render.
- D-004 THEIRS — …
```

and an `UNRESOLVED` lead lists **every** candidate it could not separate, with
what was tried — or, when the page resolves to nothing at all, says so:

```markdown
### `NN Basic 7.0 – das starke Basic.html` ← 8403/70

`resolve 8403/70` → no such issue directory: 3/84 is not imported. No candidate
to compare against; the lead stands untested. Reported for human review.
```

```markdown
### `NN Ein Monitor ist genug.html` ← 8510/16

- CANDIDATE `issues/8510/16 Ein Monitor ist genug.html` — p16 is its first page.
- CANDIDATE `issues/8510/14 …html` — p16 is its last page; the two share the
  page and our render of SH p9 is too dark along the gutter to tell which
  column our text continues. Left open.
```

`verify` re-resolves every lead itself and requires this: a `CONFIRMED` or
`PARTIAL` row on a shared page needs a `REJECTED` line for each other candidate,
and an `UNRESOLVED` row needs a `CANDIDATE` line for each. A single monthly file
named in the table is **not** evidence that there was only one to choose from —
that is exactly the gap this closes.

The table's columns are **positional** — `verify` reads them by index, so keep
the order and keep `—` in every cell a `NOT-A-REPRINT` row has nothing for. Each
`###` heading must name this issue's file basename, and when a lead has more
than one original (`PARTIAL`) it must also name the lead, `← 8506/16`, so the
two subsections are told apart.

Rules that make this an audit trail rather than a note:

- **Every lead in `REPRINTS.md` has a row**, including the refuted ones. A lead
  with no row is indistinguishable from a lead nobody got to — the exact failure
  r000 wrote the `not applicable — kind` discipline against.
- **The monthly file named must be one the lead page actually resolves to**, and
  where the page is shared, every other candidate carries a `REJECTED` line. A
  lead that could not be identified is verdict `UNRESOLVED` with a `CANDIDATE`
  line per candidate — never a quiet pick.
- **Every `D-NNN` the diff currently reports has exactly one disposition line**,
  the `D` column equals what the diff reports, and the four counts sum to `D`
  *and* match the lines below. `verify` checks all four of those, so a summary
  row cannot quietly say "all editorial" over a list that says otherwise.
- **`THEIRS` lines say `REPORTED`** (and, once the user has ruled, `APPLIED in
  <commit>` or `declined`).
- **`UNRESOLVED` is a known gap** and falls under r000's end-of-issue gate: by
  issue end it is closed or explicitly acknowledged by the user as permanent.
- If this issue has **no** `REPRINTS.md`, or it has zero leads, the section still
  exists and says so with the evidence line — `ls issues/<ID>/REPRINTS.md` →
  absent, or the leads table is empty. Ran-and-found-nothing is an outcome;
  silence is not.

## Anti-memory (mandatory)

Every word of evidence traces to a printed page you rendered and looked at.
Never settle a difference from what you know about the C 128, from what the
sentence "should" say, or from the other transcription. Write each rendered
page's reading into `issues/<ID>/_tmp/` first and read it back before editing
anything — the same discipline rule 300 uses for erratum text. Scratch renders
live in `issues/<ID>/_tmp/` or `/tmp/64er_<ID>_*`, never loose in the issue
directory.

## Evidence-in-report requirement

Per r000: a fix reported without evidence is treated as un-applied and
re-dispatched; the orchestrator does not re-do the verification itself. For this
rule the evidence form is, inline in the report, per disposition:

- `OURS` — the `blocks/pNNN.txt` line or the crop geometry read, and the
  before/after word;
- `THEIRS` — the monthly PDF page number rendered, the folio confirming it, and
  what that page reads;
- `PRINT` — both of the above, stated as "each side matches its own page";
- `UNRESOLVED` — what was rendered and why it did not settle it.

Bare counts are not evidence. A report that says "37 differences, all editorial"
is un-evidenced and gets re-dispatched.

### `--partial` IS A REQUIRED READ FOR EVERY PARTIAL PAIR, NOT AN OPTION

A MOVED block is paired on content and then diffed, and the word-level
differences INSIDE it come out classified `EDITORIAL` — so a default run shows
the pairing and not the words. MEASURED on 8702: `Modus`/`Modul`,
`Program`/`Programm` and a whole extra sentence lived inside MOVED blocks and
appeared only under `--partial`.

Those are exactly the differences r330 exists to find: a one-letter divergence
between two transcriptions of one printed text is an OCR error in one of them.
So **run and READ `--partial` for every pair whose verdict is PARTIAL**, and
say in the LOG that you did. A flag that has to be remembered is a check that
is sometimes not run.

## A REGULARLY REPRINTED ARTICLE GETS NO CREDIT BOX

**Owner, 2026-10-06:** *"mse and checksummer articles are reprinted regularly.
do compare them for cross checking ocr errors, but dont have the text box that
says reprint."*

The Checksummer, the MSE and the Abtippen/Eingabehinweise pages are standing
furniture: the magazine reprints them issue after issue so a reader can type in
that issue's listings. Telling that reader the page is a reprint of another
issue is noise — they are not reading it as an archival curiosity, they are
reading it because they are about to type a program.

**THE STANDING THING IS THE BOX, NOT THE ARTICLE.** This rule said "for
`64er.id` in mse, checksummer, abtippen", which is only true where the furniture
is a whole page. MEASURED over the corpus: five articles carry the box, and
**three of them embed it in an ordinary article** whose id matches nothing —
8609/46 (`fsd`), 8612/74 (`tips_profis`), 8702/52 (`kurvendiskussion`). Match
EITHER the id or the box's own opening, `Der Checksummer und der MSE`, which is
the first sentence of all five including 8508's older wording.

So, for an article that IS one of `mse`, `checksummer`, `abtippen` **or carries
the box**:

- **run the comparison** — it is the point of r330 here. Two transcriptions of
  one printed text disagreeing names an OCR error in one of them, and these
  articles recur often enough to be the best cross-check the corpus has;
- **record the result in `LOG.md`** as CONFIRMED or PARTIAL as usual, and
  dispose of every difference;
- **write no `<p class="nachdruck">`** and no link to the earlier issue.

Applied across the corpus 2026-10-06 on the owner's instruction: **5 credits
removed** — SH8602's Checksummer and MSE, SH8603's Checksummer 20 V3 (a
*Teilweiser Nachdruck*, restriction and all), SH8604's Checksummer and MSE.
MEASURED: 39 such articles exist in the corpus and the other 34 never carried
one, so this was drift in three issues rather than a convention being undone.

Check (a) above subtracts them from the expected credit set.

## `class="nachdruck"` on the credit paragraph

The example above carries it. This rule used to show a bare `<p><strong>`,
while **SH8601, SH8602 and SH8603 all set `class="nachdruck"`** — 27
paragraphs — so each build copied the corpus and the rule went on disagreeing
with it. Use the class: it is what the published Sonderhefte have, and the
monthlies carry no reprint credits at all for it to conflict with.

The reasoning in *What the credit must say* is unchanged — the credit is
neither a `source` trailer nor a standfirst, and tagging it `source` fires the
`<p class="source">` handling on every reprint.

## Step 0's ~0.5 overlap threshold misses a MERGED reprint

The rule says anything above ~0.5 is a reprint. MEASURED on SH8603: its 8
reprints scored **0.05 to 0.26**, every one below the threshold, and were
found only by a per-block pass over the whole corpus. The reason is
arithmetic rather than editorial — article 31 is merged from THREE monthly
parts (8409, 8410, 8411), so each pairwise overlap is at most a third by
construction, and a partial reprint that drops half its original sits in the
same place.

So **0.5 is a floor for a whole-article reprint and says nothing about a
merged or partial one.** Run a per-block measure as well — the longest common
run of normalised blocks, scored against the SHORTER of the two articles —
and read anything above ~0.4 on that. r140's check 4 needs the same list, so
**record the reprint set where both steps can read it** instead of deriving
it twice.

## `verify` must parse D-1000 and up

`DISP_LINE` and both Verification greps are `\d{3,}` / `[0-9]\{3,\}`. They
were `\d{3}` / `[0-9]\{3\}` — exactly three digits.

SH8603's article 31 is merged from three monthly parts and each pair runs past
999 differences, so `verify` reported **2311 undispositioned D-numbers and
exited 1** although every one was dispositioned in LOG.md. Seen both ways
during that build: the old tool `FAIL: 6 problem(s)`, exit 1; the fixed tool
`OK: 18 pair(s) verified`. **Fixed under the build** as a blocking defect per
r000, and recorded in the errata as having moved mid-run.

A three-digit assumption anywhere in this file is the same bug. The D-numbers
are positional, so they also renumber whenever the diff is re-run — see
*re-run r330's diff remap* in the crop hand-over.

## The disposition vocabulary has two gaps

Both found on SH8603, both needing a value this rule does not define:

- **a figure not yet placed** when the comparison runs — the difference is
  real but scheduled, not a defect;
- **a dash-glyph-only difference**, one side `-` and the other `–`, which
  after the 2026-10-04 en-dash ruling is expected on every pair that straddles
  it.

Until they are named, dispose of them explicitly in LOG.md with a sentence.
Do not fold them into `THEIRS` or `UNRESOLVED`, which mean something else.

## A 150 ppi PDF cannot settle a comma

The monthly PDFs of **8405, 8503, 8506, 8507 and 8407 are 150 ppi**, too
coarse to tell a comma from a full stop or an en dash from a hyphen — and
those are most of what a reprint comparison turns up. SH8603 had to go to the
2400 dpi scans for all five.

Check the PDF's resolution before trusting it as the authority, and where it
is 150 ppi, read the scan. A difference "confirmed" against a 150 ppi render
is not confirmed.

## Verification

```bash
ID=SH8601                       # the issue being built
R=tools/img/scan2ocr/rules/r330_reprint_compare.py
fail=0

# 1. The gate: every lead has a verdict, every current difference has exactly
#    one disposition from the closed vocabulary, and every file the LOG names
#    exists.  Re-runs the diff, so the numbering it checks is the numbering the
#    next reader will see -- not the one the sub-agent happened to have.
"$PY" "$R" verify "issues/$ID" || fail=1

# 2. Nothing outside this issue was touched.  A THEIRS finding is REPORTED;
#    if the user approved a fix it is its own commit, so the tree is clean here.
git status --short -uno issues/ | grep -v "^.\{2\} \"\?issues/$ID/" && {
  echo "  a published issue was edited by this rule -- must be reported, not slipped in"; fail=1; }

# 3. Every THEIRS finding carries its disposition word.
#    READ THE WHOLE ENTRY, NOT THE ONE LINE.  An early version grepped the
#    `- D-NNN THEIRS` line alone, and this rule's OWN LOG examples wrap the
#    state onto the following line -- so a correctly recorded finding failed.
#    AND DO NOT ANCHOR ON `- D-`.  A SIDE FINDING HAS NO D NUMBER: the ones
#    found inside a MOVED pair or inside <code> read "side finding inside
#    <code> THEIRS", so a D-anchored pattern never sees them and their state
#    goes unchecked.  MEASURED on SH8607, 2026-10-24: of four applied side
#    findings, three carried their state only in a comment ABOVE the group
#    and the fourth carried it inline -- the check passed while the file
#    contradicted itself.  Match on THEIRS, and check BOTH files.
for f in "issues/$ID/LOG.md" "issues/$ID/reviewed/r330-theirs.txt"; do
  [ -e "$f" ] || continue
  $PY tools/img/scan2ocr/rules/r330_theirs_state.py "$f" || fail=1
done

# 4. Every UNRESOLVED is a known gap the end-of-issue sweep will see.
grep -c '^- D-[0-9]\{3,\} UNRESOLVED' "issues/$ID/LOG.md"

exit $fail
```

`verify` alone fails when: the `## Step 330 …` section is missing; a lead in
`REPRINTS.md` has no row; a verdict is not one of the four; a file named in the
table does not exist; a pair has no `###` subsection; a difference has no
disposition, has two, uses a word outside the four, or is dispositioned but no
longer reported by the diff; or the table's counts disagree with the diff or
with the disposition lines beneath it.

It **re-resolves every lead itself**, and additionally fails when: the monthly
file named is not one of the articles covering that page; the page is shared and
another candidate has no `REJECTED` line; an `UNRESOLVED` lead has no
subsection, or lists fewer candidates than the page resolves to; or a lead that
does not resolve at all is recorded as `CONFIRMED`/`PARTIAL`.

One more trap it closes: a `REJECTED` line proves a choice was *written down*,
not that it was *right*. So `verify` also scores each rejected candidate's
shared text against this issue's article, and fails when a rejected one shares
far more of it than the chosen one does — a first-hit pick wearing a rejection
line as cover. The scores never decide which article is the original; they only
refuse to let the recorded decision contradict the text unexamined. When it
fires, re-read both printed pages.

**A PAIR `verify` DID NOT REPORT AS `OK` IS NOT VERIFIED.** A pair is
(lead × our file), not a lead, and a Sonderheft drawing two articles from one
monthly is ordinary. `verify` used to skip any row whose LEAD already appeared
in a problem, so a failure in one pair silently took its sibling with it:
MEASURED on SH8605, 77 and 90 both compare against 8404/119, and with 77's pair
failing in a scratch LOG, 90's pair reported neither OK nor FAIL — it took
removing 77's row from a second scratch copy to see
`OK: 90 … 704 difference(s)`. It now scopes the skip to the pair's own problems
and prints a `NOT CHECKED` list. **Re-run after fixing the pair that shares its
lead**, and read the `NOT CHECKED` list as failure.

**AND THE FINAL LINE USED TO OVER-COUNT.** It printed the number of ROWS, not
the number of pairs it had checked — so `OK: 59 pair(s) verified` on SH8605 was
four short of the truth and nothing said which four. The count is now the pairs
that actually reported. Two verdicts legitimately report without a diff and are
counted as reported: **`NOT-A-REPRINT`** (nothing to diff by verdict — SH8605
has four: `142 ← 8410/67`, `30 ← 8601/21`, `155 ← 8610/23`,
`155 ← 8611/29`) and **`UNRESOLVED`** (its candidates are the record). Keeping
those out of the `NOT CHECKED` list is the whole difference between a list worth
reading and a gate that always reports — the first version of this fix put all
four of SH8605's `NOT-A-REPRINT` rows in it.

**SCOPE A REMAP FROM THE PAIRS THAT FAIL, NOT FROM A TALLY OF ONE LINE.** Every
`table says D=…, the diff reports …` line names a pair, and so does every
`N difference(s) with no disposition` line — a remap sized from only the second
kind misses any pair whose symptom is the first. MEASURED on SH8605: sizing the
72-problem remap by the undispositioned-D lines gave 36 pairs and missed
`90 ← 8404/119` entirely, whose only line was `table says D=701, the diff
reports 704`. That pair needed remapping for two independent reasons at once
(figures placed at 150, and a THEIRS fix to 8404/119), and a lane found it only
because its own `verify` run listed the remaining failures.

**And a pair whose D count does not change can still carry stale THEIRS lines.**
`155 ← 8412/14` took two applied corrections with the count unchanged, so
`verify` passed it while its prose still described the old text. So after any
THEIRS commit, re-check **every pair whose ORIGINAL file that commit touched** —
not only the pairs `verify` names.

**A four-cell table anywhere in the `## Step 330` section used to be read as a
lead row.** The per-pair "THEIRS applied" table written as
`| was | is | commit | original D |` therefore failed with
`verdict 'was' not one of […]`. `verify` now parses only the table whose header
row begins with `verdict`, and a table ends at the first line that is not a `|`
row — so the three-cell OURS and THEIRS-applied tables are ignored here
whatever their shape. Write the THEIRS-applied table with **three** cells,
`| was | is | original D, commit |`, as the OURS tables already do.

Spot-check by hand, per r000's re-entry procedure: re-run one `diff` and read
three of its dispositions against the `LOG.md` lines.

## Notes

- **Precedent, and why this rule is shaped the other way round.** `SH8508` was
  built by *copying* each monthly's HTML into the Sonderheft and editing it to
  match (`issues/SH8508/CLAUDE.md`, "Step 4 — Create HTML from original"). That
  makes the two versions dependent: they agree because one is a copy, so their
  agreement proves nothing and their diff finds no transcription errors. This
  issue transcribes independently — that independence *is* the evidence, and
  it is why `REPRINTS.md` insists nothing be copied over.
- **`SH8508`'s `Nachdruck aus` credit is now step 7, and it is editorial, not
  transcribed.** An earlier version of this note told the executor to record
  such a credit if the *page* printed one and otherwise leave it alone. That
  framing was wrong on the facts: a printed page cannot print an `<a href>`, the
  page numbers in `SH8508`'s credits are the site's resolved start pages, and
  `issues/SH8508/4 Assembler ist keine Alchimie.html:24` carries an
  `<em>Hinweis: Die Reihenfolge der Teile im Sonderheft weicht von der
  ursprünglichen Veröffentlichung ab…</em>` that is plainly a note written from
  the comparison, not set in 1985. The credit is **added by this rule** from the
  verdict, per step 7. Nothing about it is a transcription fact, so no earlier
  step owns it and none of them will produce it.
- The `ALIGNED:` percentage in the diff header separates the cases cleanly in
  practice (100% for the same text, 4–5% for two unrelated articles), which is
  exactly why it is tempting to use as the confirmation. It is not the
  confirmation. Step 1 is.

## A MERGED REPRINT BREAKS THE PER-D RECORD (SH8607)

SH8607's Memory Map is merged from **18 monthly parts**. This rule asks for one
`- D-NNN` line per difference per lead x original, so each diff of the whole
article against one part reports ~3,900 differences — the other 17 parts'
material all reads "block only in SH". The section came to **23 pairs, 74,621
lines, ~19 MB**, and ~2 h of agent time for the record alone.

Three consequences:

1. **The lines are positional**, so every edit to the article — an OURS fix,
   the credit line, step 150's figures — renumbers all 18 pairs. The record had
   to be regenerated by content after the fixes, and again after the owner's
   crops landed.
2. **LOG.md is git-ignored**, so the evidence that 74,621 differences were
   looked at does not survive a clone.
3. **Three agents with three different tools** produced the dispositions, and a
   fourth mapped them onto this rule's numbering with heuristics of its own
   (MOVED at 3-gram coverage >= 0.6, and so on).

**For a merged reprint:**

- **(a)** diff each part against the SECTION of ours it supplies
  (`diff --range`), so "block only in SH" stops being 97 % of the record;
- **(b)** key dispositions by **content hash, not position**, so a fix does
  not renumber them (and see *A REMAP LEAVES REFERENCES STALE*);
- **(c)** keep the disposition record in `issues/<ID>/reviewed/r330-<pair>.txt`,
  which is durable, and leave only the summary table in LOG.md.

> **BUILT, 2026-11-14 — and for a month this section prescribed tooling that
> did not exist.** SH09's builder sized the step before spending (13,000
> differences whole-article, 2,700 with `--partial`), found that none of (a),
> (b) or (c) was implemented, and stopped rather than hand-adjudicate. What
> exists now is **(b)** and **(c)** as `diff --record PATH`, which writes
> `reviewed/r330-<pair>.txt` keyed by a content hash; **(a)** is served by
> `--partial` plus the pairing fix below rather than a separate `--range`.

## THE PAIRING WAS MEASURED OVER THE SMALLER BAG, AND A FRAGMENT CAPTURED A PARAGRAPH

`bag_similarity` divided the shared tokens by the **smaller** of the two bags,
so a short block scored high against any long block that happened to contain
its words. MEASURED 2026-11-14:

- SH09's 39-word *"Zugegebenermaßen ist das »Datei-Handling«…"* paired with
  SH8608's 8-word *"die sequentielle Datei »test« zum Schreiben zu öffnen."* at
  **0.800** on four shared words, sequence similarity **0.085** — and the whole
  paragraph was then diffed against the fragment.
- On SH8608's Basic-Kurs against `8512/146`, **78 of 85 MOVED pairings were
  spurious**: `FAST` against an 87-word paragraph, `Insert` against *Flagge für
  INSERT-Modus*, table headings against unrelated prose.

`MOVED_COVER = 0.35` now requires the overlap to cover the LARGER bag too,
because **a MOVED block is the SAME block in another place**. The case the
feature was built for survives: 8701's STREHLOW/STEHLOW byline at cover 0.50
and its 97-word moved letter at 0.97. Three published issues' tables are off by
one as a result — CORPUS_QUEUE 13.

## THE CLASS DECIDES WHO LOOKS, AND MOST DIFFERENCES NEED NOBODY

`diff --record` classifies every difference, and this is what makes a merged
reprint affordable. MEASURED on SH09's article 64 against SH8608/79, 300
differences:

| class | n | what it is | who reads it |
|---|---|---|---|
| `MECHANICAL` | 56 | whitespace, case or punctuation only | nobody — counted and stated in aggregate |
| `CANDIDATE` | 105 | 29 near-identical spans, 76 dropped words | **a reader, one at a time** |
| `EDITORIAL` | 139 | the magazine re-wrote the passage | nobody — stated in aggregate with its count |

**Only a CANDIDATE can be a transcription error**, which is the only thing this
step can fix. An OCR slip looks LIKE its original, so it shows as a
near-identical span (`Kommatas`/`Kommata`, `Variablen`/`Variable`,
`Maschinensprache-Äquivalent`/`Maschinenspracheäquivalent`); a dropped word
shows as a short span absent on one side. A DIFFERENT word is the magazine
re-editing, at any length — the first cut of this classifier called every span
of three words or fewer a candidate and put `erläutern`/`klären` and
`wieso`/`warum` in front of a reader, which is a verdict nobody can give.

**So a merged pair's record is: every CANDIDATE dispositioned, and one
aggregate line each for MECHANICAL and EDITORIAL with their counts.** That is
the per-pair record (c) asks for, and it is 105 judgements instead of 300.

### `verify` READS THE RECORD — a merged pair is NOT dispositioned in LOG.md

`verify` used to want one `- D-NNN DISPOSITION` line per whole-article
difference under a `###` heading in LOG.md, which for SH09's thirty pairs is
thousands of lines of a file git does not track. **A pair that has a
`reviewed/r330-*.txt` written by `diff --record` is now verified FROM IT**, and
LOG.md keeps the summary table only, exactly as the merged-reprint section
asks. The gate's question becomes: is every CANDIDATE dispositioned with a word
from the vocabulary? MECHANICAL and EDITORIAL carry their class and need no
reader.

**Records are indexed by the two FILES their header names, not by filename** —
so a renamed record still verifies, and, more to the point, **not by basename**:
article 94 merges fourteen letters pages and **eight of its originals are all
called `Leserforum.html`**. Keyed by basename, six records vanished from the
gate without a word. MEASURED on SH09, where fixing it took 21 loaded records
to 27.

**And a record file the loader cannot read is NAMED, not skipped.** SH09's
three small pairs were recorded by hand before `--record` existed, in a
different shape; the gate prints each one and requires its pair to verify the
older way. A record silently ignored is the same failure as a difference
silently unnumbered.

### THE LEADS CELL IS SCANNED FOR EVERY LEAD IT NAMES

The REPRINTS lead cell used to be split on `+` and the whole PART added. A
merged reprint's cell is comma-separated — SH09's article 30 names
`8410/153, 8411/117, 8412/139, 8501/148, 8503/130, 8505/145, 8506/116` — so
**all seven went in as one string that could never match a LOG row**: the gate
reported a phantom missing lead and checked none of the seven. It is now
`re.findall` over the whole cell.

**A lead with no page is reported rather than dropped.** `8406` alone matched
nothing and disappeared, so a claimed original was never required to have a
row. A lead is `issue/page`; without the page it can be neither resolved nor
diffed, and saying so is the gate's job.

**Vocabulary closed on this issue, as this rule asks:** a figure not yet placed
is **CROP**; a dash-glyph-only difference is **PRINT**, with a sentence saying
so.

## `verify` NEVER RE-DIFFS, SO A RECORD CAN ROT AGAINST ITS OWN HTML AND STAY GREEN

`verify` (`r330_reprint_compare.py:825`) checks that every lead has a verdict
and every difference a disposition — **of the record's own rows**. It never
re-runs the comparison. So a `reviewed/` record describes the HTML as it was
when the record was written, and nothing notices when the HTML moves
underneath it.

**MEASURED on SH11, 2026-12-02.** Its nine r330 records were stale in two
independent ways and `verify` reported `OK 11 / rc 0` throughout:

- **Against the originals.** `f0aef812` applied 38 corrections to the six 1985
  pages on 2026-11-26. Every one of those differences was gone, and every row
  describing them still said `REPORTED, NOT APPLIED`, for a week.
- **Against OUR OWN pages.** The 11-29 edits to article 72 — Bild 4's formulas
  typeset in TeX, the step-150 captions — created *new* differences the records
  never had: 8501 +16, 8507 +11, SH8605 +33, and a few elsewhere. Re-diffing on
  the UNCHANGED originals already produced them, so this half has nothing to do
  with the worktree commit; a record simply does not track the file it is about.

Both halves were invisible to the gate, and the second is the dangerous one: the
first at least had a commit on the remote to find it by.

**So `verify` must RE-DIFF.** Run the comparison into scratch and FAIL on any
difference between that and the record — a row the record does not have, a row
the record has and the diff does not, or a changed token pair. Nothing else
closes it: the record cannot be trusted to report its own staleness, and the
only check that would have caught this is the one that reads the pages again.

**AND WHEN IT FAILS, THE REWRITE IS BY CONTENT AND BY HAND.** Carrying
dispositions to the new rows by their KEY alone mis-carries generic tokens: on
SH11 a key-only carry put two table-cell full stops' applied `THEIRS` onto two
DIFFERENT figcaption full stops, and a prose comma's `PRINT` evidence onto a
formula comma. The rule already says *rewrite the section, do not re-diff it
blind*; this is why. Remove the applied rows first, then map every surviving
difference to its old D number by what it SAYS, and give every re-paired or
duplicated-key row its own evidence.

Until the code does this, a pair's `OK` means "the record is internally
complete", not "the record is true". Read it that way, and say so when reporting
a green `verify` on a tree whose HTML has moved since the record was written.
