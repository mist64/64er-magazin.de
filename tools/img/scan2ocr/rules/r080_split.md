# 080 — Split the consolidated `.html` into one file per article

**Applies to:** all — one file per `<h1>` in any issue. The *Listing/Anwendung des Monats* case is the monthlies' commonest instance of the paired-article rule, not the rule itself — a Sonderheft's multi-part features (`SH8506` HI-EDDI, Hypra-Load/Hypra-Save) are the same shape.

**Goal:** turn the single `issues/8607/8607.html` into one HTML file per
article (e.g. `issues/8607/8 Aktuelles.html`, `issues/8607/19 Der Neue.html`,
…) with the per-article `<head>` template, derived metadata, and authors
collected from `(byline)` paragraphs.

## What the script does

**The `<h1>` is the printed headline, COMPLETE.** Not a shortened, tidied or
more-convenient form of it. The headline arrives from step 030, which took it
from the page, and the temptation to trim is strongest exactly where the
headline is a long standing one: 8611 split `Wir suchen die Anwendung des
Monats` as `Anwendung des Monats` and `Einmal im Monat gibt es 2000 Mark für
das Listing des Monats` as `2000 Mark für Listing des Monats`. The page prints
the long forms, and 8608, 8609 and 8610 all carry them in full — a shortened
h1 here makes the same recurring page look like a different article each year.

**READ THE HEADLINE OFF THE SPREAD, NOT THE START PAGE.** A display headline
can run across the gutter onto the facing page, in the same type, and a crop of
the start page alone shows a headline that looks complete. MEASURED on
SH8605/20: the print sets `Die Ports` on p20 and `des C 64` on p21 — one
headline across two pages. The crop brief said "the headline from its start
page", so the reviewer saw only `Die Ports`, read 030's longer form as the
Inhalt's wording rather than the page's, and SHORTENED the h1 to match the
crop. It took step 190 reading p21 to find the other half, and the repair was a
content edit plus the danger-zone rename. **Crop both pages' top halves side by
side**, and when 030's form is longer than what you see, suspect the crop
before suspecting 030.

Fix it AT THIS STEP. The filename derives from the `<h1>`, so by rule 260 a
correction means a content edit and a `git mv` staged together, which r000
calls the danger zone; and by then 090, 100 and 140 have all built on the
wrong name.

For every `<h1>` block (each `<h1>` text ends with `[page-numbers]`):

- **filename** = `<first-page> <h1-without-page-numbers>.html`. The
  filename derives from the **escaped HTML text** of the `<h1>` (the
  raw markup, not the rendered text), so an entity like `&amp;`
  appears **literally** in the filename (e.g. a file named
  `… Tips &amp; Tricks.html`, not `… Tips & Tricks.html`).
  Filesystem-illegal chars are sanitised to `_` — the full set the script
  uses is `< > : " / \ | ? * +`, not just `? / :`.
- **`<title>`** = the cleaned `<h1>` text
- **`64er.pages` meta** = the bracketed page numbers
- **`64er.issue` meta** = the issue id passed in (or auto-derived from the
  directory name; e.g. `issues/8607/` → `7/86`). **A monthly is `M/YY`; a
  Sonderheft is WHAT ITS COVER NUMBERS IT — never the directory name.** The
  magazine changed scheme after 8/86, and the corpus follows it: `Sonderheft
  N/YY` for SH8501–SH8608 (per year, which is why those directories are
  `SH YYMM`), and a plain `Sonderheft N` from SH09 on (sequential, which is why
  those are `SHNN`). MEASURED over the 19 published Sonderhefte, 2026-11-25:
  `Sonderheft 1/85` … `Sonderheft 8/86`, then `Sonderheft 9`, `Sonderheft 10`,
  `Sonderheft 11`. This file said `Sonderheft N/YY` flatly, which was true when
  it was written and has been wrong for three issues; SH11's sub-agent followed
  the corpus over the rule, and was right to. The auto-derive
  only understands `YYMM`, so a Sonderheft MUST be passed explicitly. This was
  shown only in the Usage example below, never stated, and SH8601 consequently
  shipped `SH8601` as its key for all 29 articles — the lone outlier against
  nine Sonderhefte. It is not cosmetic: `64er.issue` is the dictionary key for
  the whole issue in `generate.py` (`db.issues[issue_key]`) and code parses its
  shape (`issue_key.endswith("/84")`, and the regular/special split on
  `k[0].isdigit()`). Corrected across SH8601 on 2026-10-04.
- **bylines** `<p>(name1/name2)</p>` → `<address class="author">(name1/name2)</address>`
  AND collected into `<meta name="author" content="name1, name2, …">` —
  **by TOKEN, in body order, REPEATS AND ALL** — r180's DEFAULT: one entry per
  `<address class="author">`, in the order the page prints them, including
  repeats (`bs, bs, hm, ev, hm` for a roundup whose five items are written by
  four editors). MEASURED: 68 of the 1,967 author metas in the published
  corpus repeat a token. Deduping is r180's EXCEPTION for tip columns and
  belongs to a reader who can see the sub-sections, never here. This was a
  `set` of whole byline strings joined with `sorted()`, which gets both halves
  wrong: it collapses two identical bylines the rule wants twice, and it
  alphabetises what should be body order.
- **a parenthesis with a finite VERB in it is a sentence, not a name.** The
  shape tests (no digit, no `=`, not a single all-caps token) describe a
  lowercase parenthetical sentence just as well as a byline, and 8702
  published `(dieses Programm ist nur bei der geringeren Auflösung verfügbar)`
  as an author. MEASURED over the 1,599 distinct bylines in the published
  corpus, the verb list matches exactly **one** — `Näheres siehe
  Plotter-Anleitung.`, itself a false byline already shipped — and rejects
  none of the real ones: not `gk`, not `aa/gk/rg/M. Kohlen`, not `Die 64'er
  Redaktion`, and not the nine `X und Y` name pairs, because the list holds
  verbs and not the conjunctions and prepositions a name can contain.

  **Two gaps this does NOT close**, both measured on 8702 and both needing a
  reader rather than a test:

  - **a Q&A asker is not the article's author.** In a Leserforum the name in
    parentheses after a question belongs to the person who asked it. It has a
    name's shape, and nothing here can tell the two apart; r200 owns the
    rubric and is where the distinction belongs.
  - **an unbracketed signature is never collected.** The collector reads
    `<p>(…)</p>` only, so `Michael Scharfenberger, Chefredakteur` set without
    parentheses is left as prose. Accepting a bare final paragraph as a byline
    would publish a wrong author on every article whose last paragraph happens
    to look like a name; until there is evidence that separates them, this is
    a known gap and the orchestrator adds the author by hand.
- **`64er.id` meta** = a unique placeholder `XXX<N>` per article, where `<N>`
  starts at `0` and increments in the order the `<h1>` sections are walked
  (first article → `XXX0`, second → `XXX1`, …). The sequence resets per
  issue. This guarantees the build doesn't choke on duplicate `64er.id`
  values and gives the meta-fill step a stable per-article handle.
- each per-article file is beautified with **js-beautify** (same engine
  Nova's `nova-beautify` extension uses), 4-space indent, no line wrapping
  — so `<article>` children land at 8 spaces, `<ul>`/`<ol>` children at
  12, `<br>`-continuation lines at +4 from their opener, and inline
  elements (e.g. `<address class="author">(xy)</address>`) stay on a
  single line. Requires Node/npm available on `PATH`; on first run `npx`
  fetches `js-beautify` from the network.
- a small text cleanup pass (idempotent with step 070 because the same
  substitutions are applied):
  - `<blockquote><p>` → `<p class="intro">`
  - `</blockquote>` → *(removed)*
  - `<br/>` → `<br>`
  - `&lsquo;`, `&rsquo;` → `'`; `&ldquo;`, `&rdquo;` → `"`; `''` → `"`
- strips any `id=` attribute that snuck in (Discount doesn't emit them, but
  this is defensive).

## Three conventions the splitter does not know about

**A continuation is joined at the jump, not appended.** When 030 hands over a
`[Fortsetzung von Seite N]` section, splice its text **where the host's
`Fortsetzung auf Seite M` line was** — reading order, not the end of the file —
drop both printed `Fortsetzung` lines, and add M to the host's `64er.pages`.
(Decided from precedent on 8612: `git grep` finds no kept `Fortsetzung` line
anywhere in 85xx or 86xx.)

**A standalone page pointer is NEVER article text.** A paragraph whose entire
content is a page reference — `Fortsetzung auf Seite 195`, `Anleitung auf
Seite 58`, `Listing auf Seite 54` — is the LAYOUT telling a reader where to
turn, not the author writing to them. In a single-page HTML it says nothing and
misleads. Drop the whole paragraph.

The test is not the words. A sweep of 8612 found 16 occurrences of "auf Seite
N" and exactly **one** was a pointer; the other 15 are prose a reader needs
("beachten Sie bitte die Eingabehinweise auf Seite 78", "in Ausgabe 10/86 auf
Seite 18"). Ask who is speaking: the author, or the layout.

**If the start page carries NO display headline, the h1 comes from the printed
Inhalt.** Some openers — a Vorwort, an editorial — have no article-level
headline at all: the first bold line has the same bullet and weight as the
other section heads, and the only other name on the page is the running-head
banner. Take the h1 from **the article's entry in the printed table of
contents**; the banner is `head1`, not the title.

(Owner, 2026-10-04, on SH8602's p3. The import had promoted the first SECTION
head to h1. The banner reads EINLEITUNG and was proposed as the title, which
the owner also rejected: p5's Inhalt names the piece "Das Salz in der Suppe",
and the printed TOC is what names an article. r210's headerless-start-page case
is the same class seen from the other side.)

**Two articles starting on the same page get lettered pages.** They take
`64er.pages` `NNNa` and `NNNb` **in printed order — the one starting higher on
the page is `a`**. Read the order off the crop; it cannot be derived from the
file order. 8611 lettered 182a/182b on instruction and it never became a rule,
so 8612 repeated the defect twice: 169 (Preiswerter Schnellader above, 1000 Mark
zu gewinnen! below) and 193 (Wir suchen die Anwendung above, Einmal im Monat
below).

## A RECURRING TITLE IS GREPPED AGAINST THE CORPUS BEFORE THE SPLIT

**The split is where the name is fixed**: the filename comes from the `<h1>`,
every later step addresses the file by that name, and 220's index keys on the
title. So a recurring title — `MSE – Abtippen sicher und leicht gemacht`,
`Checksummer`, `Fragen und Antworten`, a `Kurs` instalment — gets one grep
across `issues/*/*.html` BEFORE 080 runs, not after.

```sh
ls issues/*/*MSE* ; grep -ho '<h1>[^<]*</h1>' issues/*/*MSE*.html | sort -u
```

**AND A MISMATCH IS A QUESTION, NOT A CORRECTION. THE PAGE ANSWERS IT.**
MEASURED on SH10 p109: its title came out `leichtgemacht`, joined, against
**20 of 21 printings in the corpus that separate it** — an outlier that looks
exactly like an OCR join, and the builder's own report had even written it as
two words while the file said one. Read on the page, the headline is set in
three lines, `MSE – Abtippen / sicher und / leichtgemacht`, with the word whole
on the third line and no hyphen or break inside it. **The print joined it, not
the OCR.** So it stays as printed, per the owner's standing rule, and the
variant goes in `LOG.md` with the corpus count beside it so the next reader
does not "fix" it.

A 20-to-1 corpus count is strong enough to make you look and never strong
enough to overrule the page. r090 carries the same instruction for the TOC
entry; this one is for the `<h1>` and the filename, which is what readers see.

## WHICH PAGES BELONG IN `64er.pages` — and how it is written

030 omits a page carrying only an article's listing by design, so the page is
not in the consolidated `.md` and the splitter never learns about it. **A page
that carries only an article's listing still belongs in that article's
`64er.pages`.** An **ad spread inside the run does not** (SH8604's Odyssey
98-99). The SH8603 precedent for both lived only in a brief, so SH8604 had to
rediscover it; it is a rule now.

**AND A PAGE CARRYING ONLY A TABLE IS CLAIMED THE SAME WAY.** This said "only
an article's listing", which reads as a rule about listings. SH09's p47, p81
and p83 carry **only a table**, and 030 omitted all three exactly as it omits
a listing page — their text with them. A table-only page inside an article's
run belongs in that article's `64er.pages`.

### AND ENUMERATE THE PAGES NO SPEC CLAIMS — THAT LIST IS THIS SECTION'S INPUT

The rule asks which pages belong in a spec and never says how to find the ones
that are in no spec at all, though that is the only place a page omitted by 030
can show up. SH09 built the list by hand from its 28 specs and then read 46
pages at thumb scale. Run this **before** the section is applied:

```bash
$PY - issues/$ID <<'PY_END'
import glob, io, os, re, sys
d = sys.argv[1]
N = int(sys.argv[2]) if len(sys.argv) > 2 else 0     # the scan's page count
claimed, by_page = set(), {}
for f in sorted(glob.glob(os.path.join(d, '*.html'))):
    s = io.open(f, encoding='utf-8').read()
    m = re.search(r'64er\.pages" content="([^"]+)"', s)
    if not m:
        print('NO SPEC:', os.path.basename(f)); continue
    for part in m.group(1).split(','):
        mm = re.match(r'^(\d+)[a-z]?(?:-(\d+)[a-z]?)?$', part.strip())
        if not mm:
            print('UNPARSEABLE SPEC %r in %s' % (part, os.path.basename(f))); continue
        a = int(mm.group(1)); b = int(mm.group(2) or a)
        for p in range(a, b + 1):
            claimed.add(p); by_page.setdefault(p, []).append(os.path.basename(f))
hi = N or (max(claimed) if claimed else 0)
missing = [p for p in range(1, hi + 1) if p not in claimed]
print('%d pages claimed, 1..%d' % (len(claimed), hi))
print('UNCLAIMED (%d): %s' % (len(missing), ' '.join(map(str, missing))))
over = {p: len(v) for p, v in sorted(by_page.items()) if len(v) > 2}
if over: print('claimed by 3+ articles:', over)
PY_END
```

### AND HOW TO FIND THE OWNER OF AN UNCLAIMED PAGE, in order of strength

The enumeration above says WHICH pages no spec claims and nothing about whose
they are, which left SH10 to invent the method. It worked, so it is the rule
now — read in this order and stop at the first that settles it:

1. **The printed caption on the page.** `Listing N. …`, `(Schluß)`,
   `Fortsetzung`, `Teil 2` name the piece and often the article outright.
2. **The running head**, which carries the rubric or the article's own words.
3. **The dump's load address**, matched against the addresses the candidate
   article's own text and `prg/` files use. A listing tail belongs to the
   program it continues, and the addresses say which program that is.
4. **The facing page at thumb scale**, for a schematic or a table with no
   caption: the article that references it is usually the one it sits inside.

MEASURED on SH10: 030's specs left **41 pages unclaimed**, and **21 of them were
listing, schematic and table pages that this method gave to their owners** —
p87–90 Schaltplan to *Hardware-Tips*, p98 the BDOS table to *CP/M*, and the
listing tails at 107, 110, 116, 118, 120, 122, 125, 130–131, 137–140, 149,
154, 158. What was left is 20 pages: the covers, the Inhalt, the ads and ad
spreads and the Zahlkarte — and **none of them a page 030 had dropped**.

**AND A LISTING TAIL CAN LAND ON ANOTHER ARTICLE'S START PAGE.** SH10's 119 and
126 carry the tail of one article's listing and the start of the next. That is
the tail-plus-start case, not the lettered case: the page number goes in BOTH
articles' `64er.pages` undecorated, exactly as for prose.

**It is a readout to be disposed, not a pass/fail.** Every unclaimed page is
either a cover, an ad spread, a card, or a page 030 dropped — and only the
last kind is a defect. MEASURED on published issues: **8701 81 unclaimed of
1..187, SH8607 11, SH09 12.** Pass the scan's page count as the second
argument; without it the range stops at the highest claimed page and an
unclaimed tail is invisible.

**And fix a spaced spec in the CONSOLIDATED file, before the script runs.**
030 writes the spec spaced (`[30-34, 36-38]`) and the splitter copies the `<h1>`
verbatim, so a spaced spec reaches the metas and gets corrected afterwards —
by which time the FILENAMES have already been derived from the uncorrected h1.
Correct the h1s in `issues/$ID/$ID.html` first, and one pass of the wrapper
then produces specs that need no rewriting.

**A page holding one article's tail and the next one's start is NOT the lettered
case.** Lettering is for two articles *starting* on the same page (above).
SH8604's 49, 126, 133 and 161 are tail-plus-start: the page number simply
appears in both articles' specs, undecorated.

**The separator is a bare comma, no space:** `a-b,c`. MEASURED over the
published corpus: 240 specs comma-without-space against 58 with. The spaced
form is concentrated in the recent issues (8609-8612, SH8601, SH8602) and
SH8604 wrote both forms in one issue, so "look at the latest" misleads here —
and Verification 4's character class accepts a space, so nothing catches the
drift. Existing spaced specs stay as they are; the issue you are working on is
the scope.

The splitter is adapted from `tools/split.py` and **embedded inline in
`r080_split.sh`** -- there is no `split.py` in this directory. The original
still works standalone; the embedded copy is canonical for this chain.

## Usage

```bash
# auto-derive 64er.issue from the dir name (8607 -> 7/86):
tools/img/scan2ocr/rules/r080_split.sh issues/8607/8607.html

# explicit (needed for Sonderhefte / unusual paths):
tools/img/scan2ocr/rules/r080_split.sh issues/SH8607/SH8607.html 'Sonderheft 7/86'
```

After the script:
- the consolidated `issues/8607/8607.html` is `git rm`'d
- the per-article `*.html` files are `git add`'d

## Verification

**`ID` IS SET FROM `ISSUE`, NOT WRITTEN INTO THE COMMANDS.** This block was
literal `issues/8607` in all five checks — the same stale-literal class this
rule records two sections below for the pair check, and r020's `seq 1 176`
before that. On SH09 all five had to be substituted by hand in a scratch copy
before they could be run, which is how a check stops being run at all.

```bash
ID=${ISSUE:-$(cat tools/img/scan2ocr/rules/ISSUE.txt)}; echo "ID=$ID"

# 1. how many articles came out
ls issues/$ID/*.html | wc -l                           # expect dozens

# 2. each file's <h1> matches its filename (modulo sanitisation).
#    split sanitises `< > : " / \ | ? * +` → `_` (sanitize_filename), so
#    apply the SAME substitution to the h1 before comparing — else a
#    file `146 Billiges Vergnügen_.html` vs h1 `Billiges Vergnügen?`
#    false-MISMATCHes.
for f in issues/$ID/*.html; do
  base=$(basename "$f" .html | sed -E 's/^[0-9]+ //')
  h1=$(grep -oE '<h1>[^<]+</h1>' "$f" | head -1 | sed -E 's#</?h1>##g' | tr '<>:"/\\|?*+' '_')
  [ "$base" = "$h1" ] || echo "MISMATCH: $f  (file:'$base'  h1:'$h1')"
done

# 3. no stray <h1> in the body (each file should have exactly one).
#    DOCUMENTED EXCEPTION: Leserforum legitimately has ZERO <h1> —
#    rule 200 restructures it with a <header> banner instead of an
#    <h1>. Expect n=0 for the Leserforum file; that's not a failure.
for f in issues/$ID/*.html; do
  n=$(grep -c '<h1>' "$f"); [ "$n" -eq 1 ] || echo "n=$n  $f"
done

# 4. every <meta name="64er.pages"> looks like a page spec
# A LETTERED page (169a, 193b) is required by "Three conventions" above, so the
# class must admit a trailing letter -- as written this check flagged every one
# of them.  The FILENAME keeps the plain number (the corpus does: 8507, 8508),
# AND THE SCRIPT NOW DOES THAT ITSELF: it derived the name from `pages`
# verbatim, so [21a] produced "21a Title.html" and the letters had to be put
# back into the metas by hand afterwards, which the rule never said to do.
# The two siblings' filenames still differ -- their titles do.
# NO SPACE IN THE CLASS: the rule says the separator is a bare comma, and the
# class used to accept a space, so a spaced spec passed silently.  030 writes
# the spec SPACED (`[30-34, 36-38]`) and the splitter copies the h1 verbatim,
# so SH8605 got four spaced specs from the script and they were rewritten by
# hand.  Verified on SH8605: this form fires on a planted `content="90 - 97"`
# and stays silent on the issue.
grep -h '64er.pages" content=' issues/$ID/*.html | grep -vE 'content="[0-9a-z,-]+"'

# 5. consolidated file is gone
[ ! -f "issues/$ID/$ID.html" ] && echo "consolidated removed ✓"
```

## THE HEADLINE CAN BE SET INSIDE THE LEAD PHOTO — the OCR cannot see it

A feature sometimes has its title typeset ONTO its opening picture, not above
it. There is then no headline in the text layer at all, and the transcriber
reaches for the nearest words that exist — usually the TOC entry — producing an
`<h1>` the page never prints.

8611/8 shipped as *"Messebericht aus London"*, which is the TOC's wording. The
page prints **"PCW—Show 1986"** in large red display type across the lead photo.

**There is no mechanical detector, and two plausible ones fail.** An `<h1>` that
shares no word with `index_title` gives 55 hits corpus-wide, nearly all
legitimate, because the annual index title is descriptive rather than the
headline. An `<h1>` that is a substring of `toc_title` gives 278, because the
TOC routinely prefixes a rubric (*"Listing des Monats: X"*) to a headline of
*"X"*. Do not build either.

**A THIRD PLAUSIBLE DETECTOR ALSO FAILS.** An `<h1>` that does not CONTAIN its
`toc_title` flags 4 of SH8608's 5 articles with one and 12 of SH8606's 19, and
the three SH8606 hits shaped exactly like the real case — *"Name – headline"*,
articles 122 ROM 80, 134 Charset-Master, 155 Super-Hardcopy — print no prefix
at all. Measured by the builder, 2026-10-17. That is three dead detectors now;
stop looking for a fourth and do the look instead.

**AND THE MISSING PIECE IS NOT ALWAYS THE WHOLE HEADLINE. IT IS OFTEN A
PREFIX.** This section used to begin *"if the headline did not come from the
page's own text"*, which made the look conditional on finding no headline. The
commoner case is a headline that IS in the text layer with a **program or
product name set above it in display type** that is not.

MEASURED on SH8608's p94, 2026-10-17: the article shipped as *"Briefe
schreiben leichtgemacht"*. The page prints **"Text-Manager"** above it, white
out of a grey band between the lead drawing and the headline. OCR returned no
block for it at all — heading block 16 reads only *"Briefe schreiben
leichigemacht"* — and the `94-0` crop stops at the drawing's frame, ABOVE the
band. So the prefix appeared nowhere in the edition: not in the text, not in
the image, not in any check. The owner found it by reading the page.

**Reversed display type is the signature.** White or light type knocked out of
a black or tinted band does not survive binarisation as text, so it is absent
rather than garbled — and absence is what no downstream check can see.

**AND WHEN YOU FIND ONE, IT JOINS THE HEADLINE — print sets the distinction
with a typeface, and HTML has to use punctuation.** The separator is ours, not
the print's, so take it from the corpus:

| the prefix is | separator | corpus |
|---|---|---|
| a **standing rubric** — *Listing des Monats*, *Wettbewerb*, *Vorschau*, *Leserservice* | **colon** | 91 titles |
| a **program or product name** — *Strubs*, *Merge*, *Fast Tape*, *Text-Manager* | **dash** | 221 titles |

**En or em dash follows the ISSUE's own existing titles, not the corpus
average**, which is near even (107 en, 114 em). SH8608 and SH8606 use the en
dash — *"Cave – Sternenkampf im Labyrinth"*, *"Grafik 2000 – eine
Basic-Erweiterung"* — while the 1986 monthlies lean em. Decide it from the
issue in hand; this is r150's *TEXT IS THE PRINT'S. POSITION IS OURS.* applied
to typography.

Then apply it through **r260**, never by hand, so the `<title>`, the filename
and the TOC move with the `<h1>`, and check for an r220 title-match orphan
afterwards.

What to do instead, at the moment the `<h1>` is decided:

- **For EVERY article with a lead image, look at the page from the top of that
  image down to the first body line before accepting the `<h1>`.** Not only
  when the headline is missing: read what is printed in that strip and check
  that all of it is in the heading. Display type inside a photograph, or
  reversed out of a band beneath it, is invisible to every check downstream,
  including the filename rule below.
- **Check the crop's top edge too.** A lead crop cut to the artwork's frame
  excludes a band sitting below it, so "it is in the image" is not a defence
  unless the delivered crop actually contains it.
- **Decide "has a lead image" FROM THE PAGE, not from the placed crops.** An
  article can open with artwork that was never cropped — because the worklist
  judged it a cartoon, because it is a frame the headline sits inside, or
  because nobody asked for it. Scanning only the articles with a `<page>-0`
  file looks in the places where someone has already looked.

**How the look is actually done, measured on SH8606, 2026-10-17** — a clean
negative over a whole issue, for the shape of the evidence rather than the
result:

1. a 1/6-scale overview of the FIRST PAGE of all 27 articles, each classified
   lead image / no lead image. 12 had one; only 9 had a placed `-0` crop;
2. for those 12, the strip from the top of the image to the first body line
   cut at 600 dpi and read at 1/3 scale;
3. everything printed in each strip grepped against that article's HTML —
   headline, deck, caption — 1 hit each, all 12 present.

Nothing was found: no reversed display type out of a band, no product name set
above a headline in another style, and no gap between artwork and headline
that could hide one. Note what the report does NOT say — it does not say "the
issue is clean", it lists the 27 articles read and the 12 strips cut. A claim
about a set states which members it counted (r000).

**And record the negative in `issues/<ID>/reviewed/`, not `LOG.md`.** A check
that found nothing is the one most likely to be repeated, and `LOG.md` is
git-ignored.
- The genre that does this is the feature opener with a full-width lead image
  (`-0` / `-00`). It is not universal: 8408/10, 8503/8 and 8508/8 are the same
  kind of trade-show report and their lead photos carry no headline at all.
- `index_title` is worth reading when it disagrees — 8611/8 already carried
  `PCW-Show 1986 in London`, from the annual index, while the `<h1>` said
  something else. It is evidence, not proof.

## Paired articles — never split

64'er occasionally runs **two pieces on the same topic in one issue** on
non-adjacent pages — typically a long technical deep-dive and a short
consumer-facing overview / *Anwendung des Monats* blurb. Print gives
each piece its own h1-style banner and its own intro paragraph, so they
*look* like two separate articles. Editorially they are one. Project
policy is to **merge them into a single `.html` file**: one `<article>`,
one `<h1>`, both intros and both bodies preserved in print order.

If the consolidated `.md` already has the two pieces collapsed into one
`<h1>`-rooted section (the only correct upstream state), the splitter
will Do The Right Thing automatically — there's only one `<h1>`, so
only one file comes out. The trap is: **do not "fix" such a section by
re-introducing a second `<h1>` because the printed page has a second
banner.** The visual banner is per-print-piece; the editorial unit is
per-product / per-topic.

### Signals that two banners belong to one article

Any **one** of these is sufficient to treat the pair as a single article:

**»Listing des Monats« and »Anwendung des Monats« are ALWAYS this case.**
The magazine prints the overview blurb and the listing/description apart, on
non-adjacent pages, essentially every issue. **We always combine them into one
article.** Do not treat the split as editorial intent and do not wait for the
other signals to confirm it — if `head1` reads *Listing des Monats* or
*Anwendung des Monats* on two pieces about the same program, they are one
article. The `Jahresinhaltsverzeichnis` agrees: it carries a single row with a
page range spanning both (`8609,48—56` for Bar-Codes, `8609,46—54` for the
1570/71 FSD-System). A tell that the split slipped through: only the first
piece carries `index_category`, and the two ids read like `foo-system` /
`foo-listing`.

**A SINGLE PAGE IN THE INDEX IS NOT EVIDENCE AGAINST A PAIR, AND IT NAMES THE
LISTING.** The span above is how the 1986 index prints it; the 1987 index
prints one page, and it is the LISTING's, not the intro's. 8701 has two
instances, and in both the index row sits on the second piece:

    8701,52,Listings zum Abtippen,Spiele,Dame -- Strategie ist alles
    8701,55,Listings zum Abtippen,Drucker,Das Super-ROM für den MPS 802

against banners printed on 49 + 52 and on 50 + 55—58. So one row for two
banners confirms the pair whether it carries a span or a single page; what
settles it is that there is ONE row, not where it points.

**And the row's title is the printed headline.** On both of these, step 030
took the title from the contents page instead (*Super Dame-Spiel*, *MPS
802-Drucker grafikfähig*) and the index names the banner (*Dame — Strategie
ist alles*, *Das Super-ROM für den MPS 802*). The printed headline wins over
the contents, and from 1987 on the index is a second witness to it — check the
pair against the index before settling the `<h1>`; it costs one grep.

When the two banners carry **different** titles, use the
`Jahresinhaltsverzeichnis` title for `<h1>` (e.g. *Vollgas für die Floppy
1570/1571*, not the deep-dive's *Die 1570/71 gibt Gas*) and demote the other
banner to an `<h2>` at the seam, so the file keeps exactly one `<h1>`.

- **Same product/topic name in both banners**, literally or near-literally
  (e.g. *"Variosystem — die gelungene Erweiterung von Vizawrite 64"* on
  p.49 and *"Variosystem druckt für Sie"* on p.56; *"Das Rhythm Construction
  Set (R.C.S.)"* on p.50 and again on p.52).
- **Same author byline** across the two pieces, or one shared author
  appearing in both bylines with different `xx` editor suffixes
  (e.g. `(Georg Brandt/dm)` on both R.C.S. pieces).
- **One piece is a short overview / *Anwendung des Monats* blurb** for
  the same product the other piece deep-dives into, regardless of which
  one prints first.
- **The two pieces are non-adjacent in print** (an unrelated article sits
  between them), and the signals above hold. Adjacent pieces are usually
  legitimately separate; the non-adjacent layout is the editorial
  fingerprint of a deliberate pair.


### a/b FOLLOWS THE READING ORDER — PROMINENCE IS NOT ORDER

When two articles start on one page they are lettered `NNNa` / `NNNb`, and the
letter follows **the printed reading order: column by column, left to right.**
A banner that starts at the top right is not first because it is bigger.

MEASURED on 8701, where two of the three lettered pairs were reversed and both
the same way — the big banner lettered `a`, the left-column piece `b`:

| page | was | is | the print |
|---|---|---|---|
| 144 | Axt im Haus `144a`, Bücher `144b` | **Bücher `144a`**, Axt `144b-146` | the Bücher review, its cover and its byline are the LEFT column; *»Die Axt im«* banners across the top right |
| 8 | Unter die Lupe `8a`, editorial `8b` | **editorial `8a`**, Unter die Lupe `8b-10` | the editorial is the LEFT column; *»UNTER DIE LUPE GE…«* starts top right |

**AND THE LETTER IS NOT COSMETIC.** `generate.py` sorts articles on
`(first_page_number(), pages_raw)`, and `pages_raw` carries the letter — so the
letter decides the order within a page, that order becomes `sort_index`, and
`sort_index` sets each article's staggered publish time across the month and
its place in the issue sequence. On 8701 the editorial, which carries
`category_index −1`, still sorted AFTER the article beside it, because the page
key is compared first. A wrong letter publishes two articles in the wrong order.

Nothing checks this: neither r080 nor r310 looks at letter order. It was found
by the owner opening a page.

**The principle is the same one as the section below.** The contents page
indexes but does not define; prominence ranks but does not order. Both are the
magazine telling you what it thought was IMPORTANT, and neither is evidence
about SEQUENCE or about what a thing IS. The page decides, by position and by
measurement.

### THE CONTENTS PAGE INDEXES; IT DOES NOT DEFINE

**A printed TOC entry does not make an article. Measure the heading.**

MEASURED on 8701 p44: the yellow box *»99 Spiele für Ihre Meinung«* was split
into its own file because the printed contents lists it under *Wettbewerbe*.
Nobody measured it. Its heading is **124 px** against the host article's
**524 px** banner, and **106 px** for that article's own section head on the
same page — a section head to within the noise. The content agrees: same
byline, and the host's closing sentence points straight at it (*"Wer anderer
Meinung ist, sollte deswegen gleich den nächsten Artikel lesen"*). It is a box
inside *Computerspiele des Jahres 1986*, and the owner said so on sight.

**This is the third instance of one principle in a single build**, so it is
written here, in r030 and in r000:

| where | what the contents page was allowed to decide | what it cost |
|---|---|---|
| r030 | an article's `<h1>` | two headlines replaced by contents wording (Dame, Super-ROM) |
| the site index | how an article is listed | the owner could not find *"Unter die Lupe genommen"* by its printed name and reported it missing |
| r080 | whether a box is an article | p44 split out of its host |

The contents page is evidence about what the magazine considered notable. It is
never evidence about what the page IS. **The page decides, by measurement.**

Keep the printed entry in `toc_entries.txt` either way — it is a transcription,
and after a merge the site TOC and the printed contents simply differ, which is
allowed and is the same arrangement an omitted article uses (`omitted-<page>`
in `adjudicated.txt`, see r100).

**AND A RULE THAT IS CORRECT BUT NEVER RUN LOOKS EXACTLY LIKE A RULE THAT IS
ABSENT.** The size test below did not fail on p44 — it was skipped. The tell
was in the issue's own LOG: step 080's entry does not mention p44 at all. When
a split looks wrong, check first whether the measurement was made.

### Heading SIZE decides article vs. section — measure it, don't guess

Within a rubric like *Aktuelles* the news items carry small headings while a
full article on the same spread carries a **display headline several times
larger**, usually with its own bold stand-first. The OCR flattens both to the
same `<h2>`, so the distinction is invisible in the text and must be read off
the page:

- 8609 p8 sets the editorial and *Commodore Deutschland — auf Erfolg
  ausgerichtet* side by side. The latter is a display-headline interview with a
  bold intro and its own `(aw)` — a separate article — while the Aktuelles items
  that follow on p9 have small headings. It shipped buried inside `8 Aktuelles`.
- Corollary: after splitting, the rubric article's own `64er.pages` and filename
  usually move (Aktuelles became `9 Aktuelles.html`, pages `9-12`).

**The `<h1>` may not be typeset as text at all.** Where the opening spread is a
full-bleed image, the title is set *inside the artwork* and the OCR never sees
it: `34 Marktübersicht Drucker` should be `<h1>Punkt für Punkt</h1>`. When the
h1 looks like a rubric label rather than a title, check
`64er.index_title` — the annual index records the real one (here already
`Punkt für Punkt (Druckerübersicht)`).

### What the merged HTML looks like

- **One `<article>`, one `<h1>`.** Use the longer / more topical title
  (the deep-dive's title, not the short overview's title). For R.C.S.
  this means *"Das Rhythm Construction Set (R.C.S.)"* (which both
  banners happen to share); for Variosystem it's *"Variosystem — die
  gelungene Erweiterung von Vizawrite 64"*, not the shorter
  *"Variosystem druckt für Sie"*.
- **Two `<p class="intro">` paragraphs**, one per piece, each sitting at
  its print-order position inside `<article>`.
- **Two `<address class="author">` bylines** if both pieces are signed.
- **`<meta name="64er.pages">` covers both spans**, comma-joined and in
  print order — e.g. `content="49,56-66"` for Variosystem,
  `content="50,52-56"` for R.C.S.
- The second piece's content (sub-headings, figures, asides, listings,
  *Lebenslauf*-style author box, etc.) sits **inline at its print-order
  position**, never reordered or hoisted.

### Anti-pattern

*"Two h1-style banners on different pages → must be two articles."*
Wrong. The banner is per-print-piece. Check for the signals above
first; if any one holds, it's a paired article and must stay merged.

### Concrete examples (do not touch)

These files are already correct and are the canonical pattern to
match against:

- `issues/8607/49 Variosystem — die gelungene Erweiterung von Vizawrite 64.html`
  — merges the p.49 deep-dive (intro begins *"Varioprint bietet die
  Möglichkeit…"*) and the p.56 consumer overview (intro begins
  *"Variosystem verwandelt Ihren Drucker in eine kleine Druckerei…"*).
- `issues/8607/50 Das Rhythm Construction Set (R.C.S.).html` — merges
  the p.50 *Anwendung des Monats* piece (intro begins *"Rhythmen und
  Rhythmussequenzen, ja sogar ganze Schlagzeug-Begleitungen…"*, with
  byline `(Georg Brandt/dm)` and a *Lebenslauf* aside) and the p.52
  deep-dive (intro begins *"R.C.S. ist ein Programm, das zur
  Erstellung von Rhythmen und Rhythmussequenzen dient…"*).

History: commit `1e661a47b` ("split Variosystem into two articles") was
reverted by `b1ce6c2b6` ("merge Variosystem back to single article")
after user feedback *"i did not want the article to be split. i need it
combined"*. The lesson generalises: **always keep these merged.**

### Verification — list multi-intro / multi-byline files for eyeballing

After split, list every `*.html` whose `<article>` carries more than
one `<p class="intro">` or more than one `<address class="author">`,
together with its `<meta name="64er.pages">`. Each entry in the list
should be a known paired article; if anything else turns up, the
splitter (or a previous edit) mis-handled the section.

```bash
$PY - issues/<YYMM> <<'PYEOF'
import glob, io, os, re, sys
d = sys.argv[1]
# A byline is not only <address class="author">. It also occurs INSIDE a
# paragraph -- "(Jesko Schwarzer/dm) Listing auf Seite 54" on 8611 p50 -- and
# counting only the tag undercounts, which is how a paired article can pass a
# check whose whole job is to find paired articles.
# AN INLINE BYLINE OPENS OR CLOSES ITS PARAGRAPH.  Unanchored, this matched
# any two-or-three-letter word in brackets anywhere in running prose: 281 hits
# over the corpus, 135 distinct, led by (von) 11, (low) 8, (en) 8, (ind), (ein),
# (rot), (nur) -- and on SH8603 3 of its 4 hits were false.  Anchored to the
# start or the end of the paragraph: 93 hits, 16 distinct, every one an editor
# code or a full-name byline, and it still catches the shape it was written for
# ("(Jesko Schwarzer/dm) Listing auf Seite 54", 8611 p50) as well as a
# paragraph-final "... ist gut. (sc)".
# A BARE EDITOR CODE IS EXACTLY TWO LETTERS.  With {2,3} this still matched a
# key table: SH09's `&lt;+> = Blaettern (vor)` ends a paragraph in `(vor)` and
# reported bylines=2 in a file with one byline -- the same class as the 135
# distinct words the anchoring was added to remove.  MEASURED over the corpus's
# 2,928 bylines: all 31 distinct editor codes are TWO letters, and narrowing
# {2,3} -> {2} loses exactly one corpus hit, `(str)`, which is not a byline.
# 99 hits/17 distinct before, 98/16 after.
#
# DISPROVED, the first fix proposed for this: "require a name-like token
# (a capitalised word, or /xx)".  Adding a bare capitalised word as an
# alternative takes the corpus from 99 hits to 343, 210 distinct, led by
# (Ltg.), (RETURN), (Listing 1), (User-Port), (Floppy) -- it reintroduces the
# noise the anchoring removed.  The capitalised name is only ever valid in
# front of a slash.
_BY = r'\((?:[A-ZÄÖÜ][\w.\- ]{2,28}/)?[a-z]{2}\)'
INLINE = re.compile(r'(?:^\s*(?:<(?:strong|em|b|i)>\s*)*' + _BY +
                    r'|' + _BY + r'\s*(?:</(?:strong|em|b|i)>\s*)*$)')
for f in sorted(glob.glob(os.path.join(d, '*.html'))):
    s = io.open(f, encoding='utf-8').read()
    i = s.find('<article'); body = s[i:s.rfind('</article>')] if i >= 0 else s
    intros = body.count('<p class="intro">')
    tagged = body.count('<address class="author">')
    inline = sum(1 for m in re.finditer(r'<p[^>]*>(.*?)</p>', body, re.S)
                 if INLINE.search(m.group(1)))
    if intros > 1 or tagged + inline > 1:
        pages = re.search(r'64er\.pages" content="([^"]+)"', s)
        print('intros=%d bylines=%d (tagged %d + inline %d) pages=%-14s %s'
              % (intros, tagged + inline, tagged, inline,
                 pages.group(1) if pages else '?', os.path.basename(f)))
PYEOF
```

Three things this used to get wrong, two found on 8611 and one on SH8603:

- **It hardcoded `issues/8607/*.html`**, so on any other issue it listed that
  issue's paired articles and said nothing about the one being built. The same
  stale-literal class as r020's `seq 1 176`; take the directory as an argument.
- **It counted only `<address class="author">`.** A byline also occurs INSIDE
  a paragraph — 8611 p50 carries `(Jesko Schwarzer/dm) Listing auf Seite 54`
  as running text — so a genuine paired article reported `bylines=1` and never
  reached the list. A check whose whole job is to find paired articles must
  not be blind to the commonest way one is signed. The count now breaks out
  `tagged` and `inline` so the operator can see which it found.
- **The inline regex was not anchored**, so it matched any bracketed two- or
  three-letter word in running prose. MEASURED over the corpus: 281 hits, 135
  distinct, led by `(von)` 11, `(low)` 8, `(en)` 8, then `(ind)`, `(ein)`,
  `(rot)`, `(nur)` — and on SH8603 three of its four hits were false, which
  is noise in a check an operator is asked to eyeball. An inline byline opens
  or closes its paragraph; anchored that way the corpus gives **93 hits, 16
  distinct**, every one an editor code or a full-name byline, with the 8611
  p50 shape still caught.

Operator eyeballs the list and confirms every entry is **either a legitimate
paired article OR a signed collection**. Anything else is the actionable
signal — fix that file, not the rule.

**THE SIGNED COLLECTIONS ARE ALWAYS IN THIS LIST AND ARE NOT FINDINGS.** The
text here used to say every entry should be a paired article, which makes the
commonest entries look like defects: a Tips & Tricks column has one byline per
tip and a Bücher page one per review. MEASURED on SH10: *Tips & Tricks* reports
**16 bylines** and *Bücher* **4**, both correct and both expected every issue.
Read them as a count to recognise, not as a pair to verify.

## A RUN OF SHORT SIGNED ITEMS THE PRINTED INHALT DOES NOT LIST IS ONE ARTICLE

Owner, SH8603. The splitter gave p21's two signed one-liners — *Reaktionstest*
and *RESET ohne Reset-Schalter* — an article each, which put two unlisted
fillers into "Alle Ausgaben" as peers of a four-page feature. The ruling:
**collect them into one article**, each item an `<h2>` with its own signature,
on SH8602's *Kurz und nützlich – Einzeiler* model. The collection is lettered
in printed order like any other shared start page.

Metadata is only what the print gives: a `toc_category` from the running head,
and **no `toc_title` and no index entry**, because neither the printed Inhalt
nor the index CSV lists them.

**These are not "fillers" in the sense of SH8602's cartoon ruling, and that
ruling must not be read as reaching them.** A filler cartoon is dropped
because it belongs to the layout and not to any article. These are signed,
authored, typeset text that happens to sit in leftover space, and they are
**kept**. The test is the signature: authored content stays.

## Eingabehinweise beside the Checksummer — TWO PAGES MEANS TWO ARTICLES

SH8603 p77 prints *Wie unsere Basic-Programme einzugeben sind* under the
EINGABEHILFE band at section-head size (smaller than the display headline of
*Sparen mit dem VC 20* on the same page); its Bild 1 and Bild 2 are printed on
p76, the Checksummer's page; and **the printed Inhalt lists it on its own
line** (`77 Eingabehinweise für Basic-Listings`, beside `76 Checksummer 20
V3`). 080 split it out as article `77a`. The owner folded it into the
Checksummer as an `<h2>` section — *"combine on my authority. special case.
not a rule."*

**The corpus genuinely disagrees and this does not settle it.** SH8507 prints
the same text INSIDE its Checksummer article (step 140 measures 0.67 text
overlap with SH8507's `checksummer`), while the monthly 8507/77 *Hinweise zum
Abtippen unserer Listings* is a standalone article with its own id
(`abtippen`).

**BUT THAT IS ONE SHAPE, AND IT IS THE RARE ONE.** This section used to send
every later issue meeting "Eingabehinweise beside a Checksummer" to the owner.
That over-fires, because it does not distinguish SH8603's ENTANGLED shape from
the ordinary one, and the corpus is not ambiguous about the ordinary one at all.

**The discriminator is whether the Eingabehinweise has its OWN PAGE and its own
Inhalt line:**

| shape | disposition |
|---|---|
| its own page, its own Inhalt line, 030 split it | **two articles.** Not a question. |
| the PRINT gives the pair ONE combined headline (`Checksummer 64 V3 und MSE`, `Eingabehilfen mit Checksummer 64V3 und MSE`) | **one article**, by the Inhalt principle |
| SH8603's: shares a page with a THIRD article, and its own figures are printed on the Checksummer's page | the owner — this is the entanglement that made it a question |

**AND THE CORPUS DOES NOT SETTLE THIS PAIR — be careful which pair you count.**
The first version of this table cited "fifteen or more" precedents for splitting:
SH8602 6/7, SH8604 93/94, SH8605 135/136 and the rest. **Every one of those is
Checksummer + _MSE_, which is a different second article** (its own id, `mse`,
its own subject). SH8608's builder caught that at step 140 and it is worth
recording as the error it was, because a count of the wrong pair reads exactly
like evidence.

What the corpus actually says about THIS text, measured on the exact headline:

- `Wie unsere Basic-Programme einzugeben sind` appears in **two** files in the
  whole archive — `SH8603/76` as an `<h2>` inside the Checksummer (the fold
  above), and `SH8608/130` as an `<h1>`.
- The curly-brace Eingabehinweise TEXT sits inside the `checksummer` article in
  nineteen files and has never had an id of its own.
- But the subject plainly CAN be a standalone article: the monthly `8507/77`
  *Hinweise zum Abtippen unserer Listings* is one, with the id `abtippen`.

So the split is decided by the PRINT of the issue in hand, not by a tally. The
second row of the table is the print's own decision and needs no ruling either:
8509, 8510, 8511, 8512, 8610 and 8611 all set one headline over the pair.

So SH8603 stays what the owner called it — *"combine on my authority. special
case. not a rule"* — and it is a special case because of the entanglement, not
because of the subject matter. **Two Inhalt entries on two pages are two
articles**, which is nothing more than this rule's own principle that the
printed Inhalt is what names an article, applied without flinching.

Applied to SH8608: `129 Checksummer VC 20 V3` and `130 Wie unsere
Basic-Programme einzugeben sind` are two Inhalt lines on two pages with nothing
entangled, so they are two articles — on the print's evidence, which is the only
evidence this rule ever claimed to rest on. SH8603 had its own Inhalt line TOO
and was still folded, so the Inhalt line is not sufficient by itself; what
separates them is that SH8603's piece shared a page with a third article and had
its figures printed on the Checksummer's page, and SH8608's does not.

## A LEADING `>` IS AN INTRO, AND A MONITOR PROMPT LOOKS THE SAME

030 marks an article's intro paragraph as a Markdown blockquote, which 060
converts to `<blockquote><p>` and 070 to `<p class="intro">`. So a line that
starts with `>` for any **other** reason silently becomes an intro. SH8603 14
reported `intros=2` because a C16 monitor prompt did exactly that.

MEASURED on the 030 handovers, line-start `>` outside fences: SH8603 45,
SH8604 17. SH8603's set contains both kinds — real intros
(`> Mit der Datasette kann man nicht nur Programme laden …`) and two monitor
lines (`> (ADRESSE) (BYTES) =`, `>1000 1F 10 2B Bytes eingeben, zum Beispiel:
D (ANFANG) (ENDE) = …`).

**The no-space form is mechanical and r040 escapes it** — same test as the
`#` escape, since a Markdown blockquote needs no space but prose never omits
one. The spaced form is not mechanical: `> (ADRESSE) (BYTES) =` is shaped
exactly like an intro. So r040 also **reports** every line-start `>`, and this
step's `intros > 1` check is the backstop. Confirm each one is an intended
intro before 190.

## Notes / lessons

- **An all-parenthesised paragraph is not automatically a byline**, and the
  script used to promote every one of them — SH8603's 72 took the author
  `(Kassette nr = 1; Diskette nr = 8)`, SH8604's a `<p>(RETURN)</p>`. The
  test now applied, MEASURED against the 1,355 distinct bylines in the
  published corpus, accepts **1,353** (the two it rejects are hand-added
  `<a href>` links whose URLs carry digits, which this script never writes)
  and rejects `(RETURN)`, `(ADRESSE)`, `(BYTES)`, `(Listing 2)`, `(Bild 3)`,
  `(Fortsetzung auf Seite 62)` and the Kassette line:
  no `=` and no `;` (a parameter list has them); no digit, except the
  magazine's own name (`Die 64'er Redaktion`) and a link's URL; and **not a
  single ALL-CAPS token** — 0 of the 1,355 is one, and a key name or a
  monitor keyword always is. Rejected paragraphs are printed and left as
  paragraphs, never dropped.
- **AND IT ALSO REJECTS A TOKEN THAT CHANGES CASE INSIDE ITSELF** —
  `ungeSHIFTet`. SH09 p113 heads a key list with `(ungeSHIFTet)`: no `=`, no
  `;`, no digit, and `.isupper()` is False because of the leading `unge`, so
  every clause above passed it. It became an `<address class="author">` and
  then went into the author meta **beside the real author** — a published
  false byline, found only by reading the wrapper's output against a heads
  list. The multi-byline check does count it, as one more byline in a file
  that has one, which is the value it reports for a correct file.
  **The test: reject a bracketed token containing a lowercase letter
  immediately followed by an uppercase one** (`[a-zäöüß][A-ZÄÖÜ]`).
  MEASURED over the corpus's 1,558 distinct byline texts: **3 carry that
  shape** — `(goloMAK)`, `(Endurion, goloMAK)`, `(ClausS)` — and all three are
  modern contributors who typed in a listing, credited by hand, with a German
  comment saying so. Like the two `<a href>` bylines this test already
  rejects, **the splitter never writes them**, so rejecting the shape costs
  nothing the script produces.
- **AND CROSS-CHECK EVERY NEW `<address>` AGAINST THE AUTHOR META.** The false
  byline above survived because nothing compared the two. r180's check 6 is
  that comparison (added from the same SH09 finding): each file's author meta
  against its `<address>` tokens, order included.
- the embedded splitter's text replacements overlap with `r070_html_cleanup.sh`. That's
  intentional — running 070 first means the .html is already clean when split
  starts, and split's own replacements become no-ops. Either order is safe.
- Bylines must look like `<p>(Author Name)</p>` or `<p>(Name1/Name2)</p>`
  on their own paragraph. Bylines embedded mid-sentence won't be picked up.
- The `[pages]` spec on `<h1>` is the only way the script learns the
  article's page range — make sure every `<h1>` in the OCR `.md` ends
  with `[N]` or `[N-M]` or `[N,M-O]`.
- **Paired articles never get split.** See the "Paired articles — never
  split" section above. If a consolidated `.md` section contains two
  intros / two bylines / two h1-banner-looking lines for the same
  product, it stays one section (one `<h1>`) so the splitter emits one file.

## A ONE-SIDED "FORTSETZUNG VON S. N" IS STILL A CONTINUATION (SH8607)

The splice rule assumes the host page prints `Fortsetzung auf Seite M`. **It
is not always there.** SH8607's Memory Map table ends on p65 with no forward
pointer at all; only p106 carries the headline `Fortsetzung von S. 65`. Step
030 requires BOTH directions to see a marker pair, found none, and glued
p106's table to the end of the article that merely precedes it in page order
— *Rechnen in Maschinensprache*, after its byline. ~45 paragraphs in the wrong
article, caught by reading the page.

**A page whose headline is `Fortsetzung von S. N` is a continuation even when
page N prints no forward pointer.** Splice it at the END of the article that
holds page N, and add the page to that article's `64er.pages`.
