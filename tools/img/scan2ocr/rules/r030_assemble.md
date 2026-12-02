# 030 — Put the pages back together into articles

**Applies to:** all — article boundaries exist in every issue. The department / column vocabulary it feeds the model is read off THIS issue's running heads and TOC, not compiled in — see *Where the issue-specific facts come from*.

**Goal:** one consolidated `<YYMM>.md` for the issue — every article in reading
order, with its page range in the title — from the per-page corpus of step 020.
This is the file step 040 onward operate on.

This is a **program step** that makes **two kinds** of model call: one for the
article boundaries over the whole issue, and then one per batch of 200 distinct
broken words for the dehyphenation — 21 batches on 8611's 4196 marks. The "one
call" this used to claim was the boundary call only, and the difference matters
when a reply comes back wrong: the boundary verdict is cached in
`articles.json.boundaries` and survives a crash, a hyphen batch is not the whole
step, and **a batch that cannot be parsed is skipped, not fatal**. Those words
keep their `¬` and the WARNING line names every one.

## What only exists once the pages are back together

1. **Where an article begins and ends.** A page routinely holds the end of one
   article and the start of the next, so the unit is the **paragraph**, not the
   page. Grouping whole pages cannot express the issue.
2. **A paragraph running over a page break is one paragraph.** Same test as a
   column break — the continuation is not indented, or the paragraph before it
   ends on a German function word — because it is the same physical fact.
   Until this step existed every page boundary was a false paragraph break.
3. **Where an interrupted article resumes.** `Fortsetzung auf Seite 146`.
   However many the issue prints (8609 printed five; a Sonderheft that runs its
   listings inline may print none), each one is confirmed in **both**
   directions before joining — the foot of the interrupted page must name the
   page that resumes it, and that page's head must name the page it came from.
   A one-sided marker is not a jump; it is an OCR miss or a print error, and it
   is reported, not acted on.

   **And the NUMBER must be read, on both ends.** "Confirmed in both
   directions" is not satisfied by finding the word *Fortsetzung* at each end;
   a marker whose page number the OCR dropped confirms nothing. 8611 printed
   `Fortsetzung auf Seite 88` at the foot of p79 and `Fortsetzung auf Seite 99`
   at the foot of p94; OCR truncated both to `…auf Seite`, and this step paired
   the two headless markers with the two headless heads **the wrong way round**
   — p79→99 and p94→88. Both jumps were wrong, nothing failed, and the damage
   surfaced two steps later: the Laufschrift tail and its byline sat in the
   wrong article, and p94 claimed the p97 schematic.
   A marker with no number is a marker with no number. Report it and let a
   human read the page; two unnumbered markers do not make one jump, and they
   certainly do not make two.
4. **The line-break hyphens**, resolved over the distinct broken words.

Only (1) needs judgement, and it gets the one model call: the running heads, the
table of contents and the headline fragments are all evidence about the same
question and only make sense together. Everything else here is deterministic.

## Run

```bash
tools/img/scan2ocr/rules/r030_assemble.sh
```

## Outputs

```
<YYMM>.md         every article, in issue order   <- the handover to step 040
articles.json     the structure, machine-readable
hyphens.json      resolved line-break hyphens (cache)
```

**Then copy it into the repo:**

```bash
cp <tmp>/ocr/<ID>.md issues/<ID>/<ID>.md
```

That copy is what 040 onward edit — r040's verification and every later step
operate on `issues/<ID>/<ID>.md`, while `ISSUE_MD` points into the working
directory. Nothing else in the chain states this, and on 8612 it was found only
in 8611's `LOG.md` ("re-copied from `<tmp>/ocr/8611.md`"). The copy is not
committed (`.md` is ignored); step 060 commits the HTML.

## The three shapes an article can take

This taxonomy is general. **Which runs in THIS issue fall into which shape is
not** — it is read off this issue's own running heads and printed TOC, never
carried over from the last one.

| | title comes from | how to recognise it in this issue |
|---|---|---|
| **department** | the **running head** — the magazine prints no headline for the run | a run of consecutive pages under one standing running head for which the TOC and the pages themselves offer **no headline naming the run**. The head becomes the title; each item headline inside becomes a `##`. |
| **column** | the **printed headline** | a run under a standing running head that **does** print its own headline. That headline is the title; the item headlines inside become `##`. |
| **article** | its own headline | everything else — including any headline that names a specific product, program, machine or event |

Two invariants that hold in every issue:

- **A shared running head never merges by itself.** In 8609 `Tips & Tricks` runs
  over pages 62–96, most of which carry full articles. The head is evidence
  about the section, not about the unit.
- **A standing name recurs and names no subject of its own**; a headline that
  names a subject is an article even when it shares a page with others. When a
  headline names a subject and you are unsure, it is an article.

**Kind changes what you should expect to find**, and the classifier must not
invent what the print does not set:

| `kind` | what this shape usually looks like |
|---|---|
| `monthly` | several departments and standing columns — the news run, the reader-mail rubric, the tips columns — plus feature articles |
| `sonderheft` | one theme end to end. Typically **no departments and no standing columns**: the running head names the section of the book (`Anwendung`, `Statistik`, `Finanzen` in `SH8507`) and every piece under it prints its own headline, so every piece is an **article**. A `sonderheft` that shows a department is possible; it just needs the same evidence as any other — no headline for the run — and not a memory of how the monthlies look. |

## A TINTED BOX ACROSS THE COLUMNS SCRAMBLES THE READING ORDER

**Twice proven on SH8601, and it is this chain's most dangerous failure**,
because the damage reads as ordinary German.

When a band of tinted boxes or tables cuts across the text columns, tesseract's
`--psm 3` treats each half-column as an independent block and emits them in the
wrong order. Step 030 then joins them in that order, welding the head of one
column onto the tail of another. MEASURED:

- **p090** — a tinted box interleaved with the surrounding body columns; the
  reading order was scrambled and a truncation there would have been traded for
  an unknown reordering (recorded in r000).
- **p124** — three columns, each cut in half by a band of four tinted tables
  (Tabellen 1-4). The six half-columns came out in the wrong order, so the
  published article read:

  > Für die RS232-Routine nach einem Moment wieder »vernünftigen« Text liefern.
  > …kann die Basicsen, für die der Speicher des C 64 zu klein war.

  Two sentences, each half from one column and half from another. **Both are
  grammatical enough to survive every gate in this chain** — r310's invariants,
  r320's coverage count, a green build — and both are meaningless. They were
  found by a human reading the article (r325).

**So: whenever a page has a tinted box or table band interrupting its columns,
verify the reading order against the page BEFORE trusting the assembled text.**
The block index gives the geometry; column x-positions and band y-ranges are
enough to establish the true order:

```
p124: columns at x ≈ 330 / 1815 / 3305, bands at y ≈ 520-2020 / 4880-6650
      order = col1-upper, col1-lower, col2-upper, col2-lower, col3-upper, col3-lower
```

Confirm every join by reading the two fragments as ONE SENTENCE on the 600 dpi
master. A join that does not read as a sentence is the wrong join.

**Coverage counting cannot see this.** r320 asks whether every block survived,
and every block does survive — in the wrong place. The only detector is meaning.

## Where the issue-specific facts come from

Nothing in this step is allowed to be true only of one issue. Each fact has a
named source, and the source is the issue, not the rule:

| fact | source |
|---|---|
| page count, working paths, `kind` | `issues/<ID>/issue.json` via `r000_issue.py` (see the descriptor section of `r000_orchestration.md`) |
| **which pages hold the table of contents** | discovered from step 020's own labels: the pages carrying the most `toc`-labelled text, cover excluded. It was `(6, 7)` in 8609; it is 4–5 in some older issues and neither in a Sonderheft. Never a compiled-in page pair. |
| the running head on each page | step 020's `header` blocks for that page |
| the candidate department / column names | this issue's running heads plus this issue's printed TOC — the same two sources the model is shown, so it can see for itself which runs print a headline and which do not |
| the issue's article titles and start pages | this issue's printed TOC, used to **correct** titles and start pages, never assumed complete (it omits short items) |

The model call is briefed with those, and with nothing else. If a run in this
issue looks like a department, the evidence for that is on this issue's pages.

### THE PRINTED BANNER OUTRANKS THE CONTENTS PAGE

"Used to **correct**" above meant *where the page gives nothing* — a title the
OCR lost, or a start page the stream cannot place. It did not mean *instead of
the banner*, and without saying so it read as licence to prefer the contents
wording. **When the start candidate is a `role=title` paragraph, that
paragraph's text IS the title.** The TOC may only supply a title where the
start has none, or repair one that is visibly OCR-broken — and then only the
broken part.

MEASURED on 8701, where both of the issue's paired articles lost their
headline this way:

    #489 p49 role=title "Dame — Strategie ist alles"
                        -> {'action': 'start', 'title': 'Super Dame-Spiel'}
    #497 p50 role=title "Das Super-ROM für den MP$ 802"
                        -> {'action': 'start', 'title': 'MPS 802-Drucker grafikfähig'}

Both banners were in the stream and both had OCR'd correctly (one slip, `MP$`,
which is the *only* thing the TOC was entitled to touch). The contents page
lists those two under *Wettbewerbe* as "Listing des Monats / Super Dame-Spiel"
and "Anwendung des Monats / MPS 802-Drucker grafikfähig", and the model took
the column wording over the printed headline on both. Step 080 put them back
by hand.

The **Jahresinhaltsverzeichnis is the tie-breaker, and from 1987 we have it.**
It names the banner, not the contents:

    8701,52,Listings zum Abtippen,Spiele,Dame -- Strategie ist alles
    8701,55,Listings zum Abtippen,Drucker,Das Super-ROM für den MPS 802

So the order of authority for an `<h1>` is: **the printed banner, then the
Jahresinhaltsverzeichnis, then the contents page** — and the contents page only
where the two above are silent. See r080_split.md, which uses the same index
row to confirm a paired article.

## Conventions this step must produce, because step 080 (split) reads them

- `# Title [12-14, 17]` — the page range in the h1, comma-separated ranges. A
  page carrying two articles appears in **both**: lossy for the page, correct
  for both articles.
- a byline is **always its own paragraph**, kept verbatim — `(bs)` or
  `(Knut Smoczyk/tr)`.

## NOT EVERY MARK AT A LINE END IS A HYPHEN

`HYPHEN_PROMPT` named "exactly three cases" — soft hyphen, compound, suspended.
There is a fourth, and the prompt's own wording ruled it out: a 1986 German price
is printed **DM 14,–**, with a dash standing for the missing Pfennig, and at a
line end that dash is indistinguishable from a hyphenation hyphen. 010 marks it
like any other, and the resolver, told it must be one of three kinds of
hyphenation, joined the price to the next line's first word.

MEASURED on SH11: `14,¬Vertrieb` in the Impressum (p178) — "DM 14,–" at a line
end, "Vertrieb:" opening the line below — would have been resolved to
`14,Vertrieb`. One occurrence in the issue's **1750** marked words, which is why
this waited until the issue that happens to print a price at a line break.

The fourth case is now in the prompt, and the resolution keeps both words:
`14,¬Vertrieb` → `14,– Vertrieb`, with the en dash the magazine prints (the
published issues spell it `,–` far more often than `,-` or `,—`).

**The wording is narrowed to what was tested.** The first draft said "a mark
following a comma OR A DIGIT is this case". No German word is hyphenated after a
comma, so the comma half is safe — but the digit half had **no case in this
issue at all** (zero marks follow a digit in 1435 distinct broken words), and in
the next issue it would resolve `8¬Bit` to `8– Bit`. The prompt now names the
digit case as the compound it is.

Exercised on the live model (Opus, the model this chain specifies), both the case
and its neighbours, since a prompt change is untested until its case occurs:

| word | resolved |
|---|---|
| `14,¬Vertrieb` | `14,– Vertrieb` ✔ the case under test |
| `8¬Bit` | `8-Bit` ✔ the trap the first draft would have broken |
| `16-Bit¬Größen`, `10-Hz¬Rhythmus` | `16-Bit-Größen`, `10-Hz-Rhythmus` ✔ |
| `Zei¬chensatz` | `Zeichensatz` ✔ soft hyphen |
| `Groß¬und` | `Groß- und` ✔ suspended |
| `Druk¬ker` | `Drucker` ✔ pre-reform k-k |

### No article in the issue is a title with no body

```bash
$PY - <<'PYEOF'
import json, re, sys
sys.path.insert(0, 'tools/img/scan2ocr/rules')
import r030_assemble as R
arts = json.load(open(R.ARTICLES_JSON, encoding="utf-8"))
empty = [a for a in arts if not a["paragraphs"] or not a["chars"]]
print(f"{len(arts)} articles, {len(empty)} with no body")
for a in empty:
    print(f"   RED  {a['title']!r} {a['range']}")
assert not empty, f"{len(empty)} article(s) are a title with no body"
print("GREEN: every article has a body")
PYEOF
```

Read it together with the INHALT count: an article MORE than the contents page
lists is the shape this defect takes, and a title-only article is the reason to
look. SH11 after the fix: 24 articles for 24 INHALT entries.

### Every hyphen resolution is the word it resolves

`dehyphenate()` sends ~1500 words to a model and substitutes the answers into
the corpus unread. Nothing checked them: the only guard was that a key had been
asked about, which catches a hallucinated KEY and not a hallucinated VALUE. A
resolution is a mechanical claim — the same letters, minus the mark, plus at
most a dash and a space — so it can be audited without a second opinion.

```bash
$PY - <<'PYEOF'
import json, re, sys, pathlib
sys.path.insert(0, 'tools/img/scan2ocr/rules')
import r030_assemble as R
c = {k: v for k, v in json.load(open(R.HYPHEN_CACHE, encoding="utf-8")).items()
     if k != R.HYPHEN_KEY_FIELD}
def letters(s):
    return re.sub(r"[^0-9A-Za-z\u00c0-\u024f]", "",
                  s.replace("\u00ac", "").replace("\u00ad", ""))
bad = []
for k, v in c.items():
    a, b = letters(k), letters(v)
    # the one licensed change: pre-reform k-k is the "ck" of one word
    if a != b and a.replace("kk", "ck") != b:
        bad.append((k, v))
kk = [(k, v) for k, v in c.items()
      if letters(k) != letters(v) and (k, v) not in bad]
print(f"{len(c)} resolutions, {len(kk)} of them a pre-reform k-k join")
for k, v in kk:
    print(f"   k-k  {k!r} -> {v!r}")
for k, v in bad:
    print(f"   RED  {k!r} -> {v!r}  (letters changed, and not by the k-k rule)")
assert not bad, f"{len(bad)} resolution(s) are not the word they resolve"
print("GREEN: every resolution is its own word")
PYEOF
```

SH11: `1506 resolutions, 1 of them a pre-reform k-k join` — `drük¬ken` →
`drücken` — green. **Exercised red** on a copy of the cache in a scratch
directory with one answer replaced by a plausible invention
(`Bildschirm¬ecke.` → `Bildschirmecke.maske`): the check names that word and
fails, and does not count it among the k-k joins.

The audit is cheap enough to run on every issue and it is the only thing between
a model's 1500 silent substitutions and the corpus.

### The cache answers a question, not just a word

`hyphens.json` was keyed on the broken word alone, so this prompt fix — and
every earlier one — would have been **silently discarded for any issue that
already had a cache**: the old answers keep coming back and the sweep looks like
the rule did nothing. The same defect 020 fixed with `PROMPT_KEY` and 005b fixed
with its source fingerprint. The cache now carries `__prompt__` (`HYPHEN_KEY`,
the sha256 of the prompt), and one answering a different prompt, or carrying no
key as every existing issue's does, is discarded with a line naming both keys.

Tested in all four states with the model stubbed: no cache (asks, writes the
key), a matching cache (**0 words re-asked** — the cache still does its job), a
mismatched key, and a legacy unkeyed cache (both re-ask and say so).

SH11 had no cache when this landed, so the re-ask cost nothing. That is also the
only moment such a fix is free: a cache key cannot be corrected later without
paying for every answer it invalidates.

## AN ARTICLE WITH NO BODY IS NOT AN ARTICLE

SH11 assembled 25 articles for 24 INHALT entries. The extra one was
`# Wußten Sie schon... [179]` — a title, a page range, and not one word.

The page is the Zahlkarte leaf. Stage B called it `page_kind: ad`, labelled
every form field `ad` or `noise`, and then labelled the two blocks of the cyan
headline `heading` — so the only article-class text on an ad page was a
headline. Its body is the subscription teaser on the reverse of the leaf, p180
("...daß Sie jetzt bisher erschienene 64'er-Ausgaben und Sonderhefte
nachbestellen können?"), and that body is correctly **absent** from the corpus:
the publisher's own order promotion is `ad` by this chain's own rule, in stage
B's label list and in the truth prompt alike. Nothing was lost. What was gained
was a phantom.

**The headline was the mislabel, and a step downstream should not have to know
that.** 030 drops any article it could find no body for, naming it:

```
  dropping "Wußten Sie schon..." [179]: a title with no body under it
```

Paragraph accounting is unaffected — such an article holds no paragraphs — so
this cannot hide a loss behind a drop. Verified by replaying SH11's delivered
stream through `split_articles` and `merge_continuations` read-only: 25
assembled, exactly 1 with no body, 24 after, paragraph count identical.

An article that starts on one page and carries its body on the next is one
segment, not two, so this does not touch a headline page — and a `cont` that
merges into its article is merged before this runs.

## Verification

```bash
cd tools/img/scan2ocr/rules
PY=${PYTHON:-../../../../.venv/bin/python}
$PY - <<'PY'
import r030_assemble as A
stream, pi = A.page_stream()
c = A.candidates(stream); v = A.ask_boundaries(stream, c, pi)
segs = A.split_articles(stream, c, v); arts = A.merge_continuations(segs)
acts = {i: v.get(n, {}) for n, (i, _) in enumerate(c)}
drop  = {i for i, a in acts.items() if a.get("action") == "drop"}
title = {i for i, a in acts.items() if a.get("action") == "start"
         and stream[i]["role"] == "title" and not a.get("keep_heading")}
mark  = {i for i, p in enumerate(stream) if A.FORTSETZUNG.search(p["text"])}
kept  = sum(len(a["paras"]) for a in arts)
tot = kept + len(title - mark - drop) + len(drop - mark) + len(mark)
print(f"paragraphs {len(stream)}  accounted {tot}  UNEXPLAINED LOSS {len(stream) - tot}")
PY
```

**Every paragraph must be accounted for**: in an article, used as a title,
dropped as a headline fragment, or a cross-reference. Unexplained loss must be
**0** — this is the check that catches a boundary rule quietly eating text.

Also confirm: no `¬` survives, and every `#` line carries a page range.

```bash
md=$($PY -c "import sys; sys.path.insert(0,'tools/img/scan2ocr/rules'); import r030_assemble as A; print(A.ISSUE_MD)")
grep -c '¬'            "$md"    # expect 0
grep -c '^# .*\[[0-9]' "$md"    # expect = article count
```

`ISSUE_MD` is **derived** from the descriptor, not typed: the chain carries one
constant, `ISSUE = "<ID>"` in `r000_issue.py`, which `r030_assemble.py` imports,
and every path under it comes from `r000_issue.load(ISSUE)`. It points into the issue's working directory, not into
the repo -- ask the module for it rather than assuming a path.

Two more checks that the issue-specific facts really did come from the issue:

```bash
cd tools/img/scan2ocr/rules
PY=${PYTHON:-../../../../.venv/bin/python}
$PY -c "import r030_assemble as A; print(A.ISSUE, A.ISS.kind, A.PAGES, A.OUT_DIR)"
```

- the id, kind and page range must be **this** issue's, straight out of
  `issues/<ID>/issue.json`;
- the run prints `contents page(s): N, M` — the pages it FOUND. Confirm they are
  this issue's printed Inhaltsverzeichnis (8609: 6, 7). A `WARNING: no contents
  page found` line means the boundary call ran on running heads and headlines
  alone; that is a legitimate but degraded run and belongs in `LOG.md`.

## The splice this step makes is checked at r320

Joining two halves of an article across a page jump is this step's work, and
when the OCR lost the column at the seam the join is silent: the sentence reads
as German and every later check passes. 8610 lost twelve words and a paragraph
break at the `41 -> 48` splice that way. The check — crop both ends of every
`Fortsetzung` and compare — lives with the other omission companions in
[`r320_omission.md`](r320_omission.md), because it is an end-of-issue gate: a
later rule can break a join this step made correctly.

## The coverage gate moved to r320

The omission check that used to be documented here is now **r320**, because
it must run at the END of an issue (content can be lost at any later step)
and because it needs the OCR intermediates, which r310 does not. See
`r320_omission.md`.

## REPORT A ONE-SIDED CONTINUATION MARKER (SH8607)

A `Fortsetzung von Seite N` headline with no matching `Fortsetzung auf Seite M`
on page N is not a non-event: this step attaches the text to the page-order
predecessor **silently**, which on SH8607 put ~45 paragraphs of the Memory Map
table into *Rechnen in Maschinensprache*.

**Print a WARNING line naming both pages** instead, so 080 can splice it (see
r080, *A ONE-SIDED "FORTSETZUNG VON S. N"*).
