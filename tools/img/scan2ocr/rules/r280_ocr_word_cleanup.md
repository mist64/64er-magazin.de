# 280 — Word-level OCR cleanup sweep across every article

**Applies to:** all — OCR damage is a property of the scan, not of the issue kind.

**Goal:** after rule 080 (split) has produced one HTML per article, sweep
every `issues/<YYMM>/*.html` for the mechanical word-level OCR damage
that the import pipeline leaves behind: line-break hyphen rejoins,
character-level glyph confusions, and missing or extra spaces between
adjacent words.

This runs **once per issue** as a baseline cleanup. It does NOT do
heavy editorial OCR repair (dictionary lookup, hyphenation
correction by morphology rules, supplying punctuation the PAGE DOES
NOT HAVE) — those are issue #329 item 4 territory and the user
explicitly skipped them. Rule 280 only does the obvious, mechanical,
word-level substitutions the workflow's three passes cover.

**A mark the print has and the OCR dropped is restored, like a dropped
letter.** That is transcription, and it is in scope — see "Pass 2 must
sweep PUNCTUATION, not only letters" below. A mark the print does not
have is an editorial improvement to the magazine, and it is not.
Read literally, two agents split this sentence two ways on one issue,
so the test is the crop: if the mark is on the page, it goes in.
Correcting the 1986 page is never this step's job; where the print is
genuinely wrong, the machinery for saying so is the Futureteufelchen
(r330), and it needs the owner's authorisation.

## What word-level cleanup means

Per the r000 "OCR cleanup granularity" memory and rule 000's cross-cutting
granularity rule:

- **In scope:** single-token substitutions where the surrounding
  text confirms the fix.
- **Out of scope:** rewriting a sentence, fixing print typos,
  changing old German spelling (`daß`, `muß`, `Adreß`).

Diagnostic test before every change: **count characters.** Same
count, different glyph at one position → OCR; fix. Different count
→ either a real OCR add/drop (rare) or a print typo (leave alone).

## OCR vs print typo: character-count heuristic

**The rule. THE CROP DECIDES.** Open the 600 dpi crop and read the word. That
is the test, and nothing overrides it.

OCR is mostly a character-level substitution / spacing operation: glyph
confusion, line-break hyphen artifacts, lost spaces. So a candidate whose
letter count differs from the German-correct form **may** be a print typo —
treat that as **a hint, nothing more**, and settle it on the crop.

This rule used to say the opposite: that a wrong letter count proves a print
typo, that you should "leave it", and that the heuristic is applied FIRST
without even opening the block index. MEASURED over ~260 fixes on 8612, that
instruction would have KEPT `verlier`→`verliert`, `Textbildschirm`→
`Textbildschirms`, `emem`→`einem`, `Pawrn`, `zusätzliicher` and `COME!I` —
every one an OCR add or drop proven on the crop. It also contradicted this
file's own *Doubled letters* section.

**Valid OCR fixes** (same character count, or pure spacing / hyphen):

- `Druk-ker` → `Drucker` (old German line-break `ck` → `k-k`)
- `Uer` → `Ver`, `Uor` → `Vor` (U ↔ V)
- `0` ↔ `O`, `1` ↔ `l`/`I` (digit/letter glyph confusion)
- `Ghrom` → `Chrom` (G ↔ C)
- `Pmsel` → `Pinsel` (`m` ↔ `in` ligature break)
- `ausjedenfalls` → `aus jedenfalls` (lost space)
- `C 64II` → `C 64 II` (lost space)
- `Sinclair-Com-puter` → `Sinclair-Computer` (trailing line-break
  hyphen drops; leading compound hyphen stays)

**NOT OCR (leave alone)** — character counts disagree:

- `internsiv` (extra `r` vs `intensiv`) — canonical 8607/21 example
- `Akkumulatorl)` (extra trailing `l`) — 8607/139
- `Prinzessinen` (missing `n`), `Anwätte` (`lt` ↔ `tt`),
  `Egentlich` (missing `i`), `Löewe` (extra `e`)
- `muß`, `daß`, `Adreß` (old German spelling, not a typo)

**Compound-hyphen note.** For `X-Y-z` where final `z` starts
lowercase, only the LAST hyphen is the OCR line-break; keep
leading compound hyphens. `Sinclair-Com-puter` →
`Sinclair-Computer` (NOT `SinclairComputer`).

**A CAPITAL AFTER THE HYPHEN MEANS THE HYPHEN IS REAL, AND THIS IS NEVER AN
OWNER QUESTION.** German compounds are hyphenated, so a line-end hyphen
followed by an UPPERCASE continuation is part of the word and stays;
a LOWERCASE continuation is a line break and is joined (except the
suspended-hyphen set — see r330). The test is already encoded in this rule and
in r330's normaliser; what was missing is that it settles the question.
MEASURED on SH8605: the crop worklist and the owner decision list asked the owner (C10)
about 77's caption »Bildschirm-|Koordinatensystem«. Owner, 2026-10-08: *"it's a
capital K, so hyphen. not sure why you ask."* Applies wherever a line-end
hyphen is resolved — here, r150's captions, and the crop worklist.

**Lost-space heuristic.** A lowercase→capital boundary inside a
word (`derComputer`), or concatenated short German words
(`derComputerdabeiist`), are lost spaces from OCR — DO fix those.
The rejoined form matches the German letter count; only spacing
changed.

## Mandatory pre-fix check: the two-engine cross-check

This is the **second** gate. The character-count heuristic above is the first;
only candidates that survive it reach this step. Before applying **any**
word-level candidate in Pass 1, Pass 2 or Pass 3, confirm against an
independent reading that the print does not carry the same anomaly.

**Not `pdftotext`.** The delivered PDF's text layer is a re-OCR of the same
scan, so it reproduces our own OCR's errors and can never say "print typo" --
see r000, "the PDF has no usable text layer". This is not a theoretical
objection: rule 280 once "confirmed" `WerhatErfahrungen mitdem` as
print-faithful because `pdftotext` returned the same jam, while the 600 dpi
scan plainly prints "Wer hat Erfahrungen mit dem".

The independent reading is **step 010's block index** -- a *different OCR
engine* on the same paper:

```bash
# The repo venv, not bare python3 (CLAUDE.md): the step modules import
# numpy, scipy and PIL, which the system python here does not have, so as
# `python3` this check failed at the import rather than checking anything.
PY=${PYTHON:-.venv/bin/python}
OUT_DIR=$("$PY" -c 'import sys; sys.path.insert(0, "tools/img/scan2ocr/rules")
import r010_ocr_blocks as OB; print(OB.OUT_DIR)')
grep -i '<candidate-word>' "$OUT_DIR/blocks/p<NNN>.txt"
```

Read the disagreement, not the agreement:

- the two engines **drop different spaces or read different glyphs** -> the
  print has whatever the disagreement reveals. Apply the fix.
- both engines produce the **same** oddity -> that is weak evidence for a print
  typo and strong evidence of a shared failure mode (same paper, same screen,
  same broken letterform). It does NOT authorise "leave (print typo)".
- anything still ambiguous -> a **600 dpi crop of the master** at the block's
  bbox, read with your own eyes. That is the only source that settles it:

```bash
grep '<candidate-word>' "$OUT_DIR/blocks/p<NNN>.txt"     # gives bbox=WxH+X+Y
magick <SRC_DIR>/<NNN>.png -crop <W>x<H>+<X>+<Y> +repage /tmp/64er_check.png
```

`<SRC_DIR>` is the graded 600 dpi master, a constant at the top of
`r010_ocr_blocks.py`. The bbox is in that image's pixels -- never crop a PDF
render, the two spaces differ by a rotation and an offset.

The `internsiv` precedent (leave it) stands only on a reading that is actually
independent. It must be settled by the scan, never by a circular proxy.


Decision rule:

- The block index shows a **different** word matching the proposed fix -> the
  two engines disagree, the print has the correct word, **apply the fix**.
- The block index shows the **same** oddity -> undecided, NOT confirmed. Two OCR
  passes over the same paper share failure modes, so agreement is not evidence.
  Settle it on a 600 dpi crop before writing anything.
- The crop shows the oddity in print -> **it is a print typo. Do not touch.**

That middle branch is the one that used to be wrong. It read "the proxy agrees,
therefore the print says it", which is how a shared OCR failure gets recorded as
a 1986 typo.

### Anti-pattern: "it's not a German word, so it must be OCR"

This is the trap that produced the 8607/21 `internsiv` regression. The
1986 magazine **has print typos**, including non-words. The fact that
a token isn't in the German dictionary is **not** evidence that the
HTML is wrong — it is, at best, a signal worth checking. The decision
between "fix" and "leave" is always made against the scan, never by
dictionary lookup alone.

Canonical example to remember:

- **`internsiv`** in `issues/8607/21 Die Würfel sind gefallen.html`
  on page 176. Pass 1 candidate `internsiv` → `intensiv` looks
  irresistible; leaving it alone was the right call.

  ⚠️ The evidence originally recorded for it was a `pdftotext` reading, which
  this rule now treats as void. The *lesson* stands on its own — a non-word is
  not proof of an OCR error — but the finding itself has never been settled
  against the scan. **Re-verify it on a 600 dpi crop before citing it as
  precedent for leaving another token alone.**

The same applies to jammed-together compounds. 8607/33's `Derdritte`
and `angeschlossenwerden`, 8607/28's `aufgebautwerden`, 8607/49's
`kannjetztzwischendeneinzelnen`, and 8607/139's `Akkumulatorl)` were
all proposed Pass 1/Pass 3 fixes that were left alone on a `pdftotext` reading.
⚠️ Same caveat as `internsiv`: that evidence is void under this rule, so these
are *undecided*, not confirmed print typos. Leaving them alone remains the safe
default -- a fix needs positive evidence, a leave does not -- but do not cite
them as confirmed until a crop settles them.

### Verification step at the end of every Pass 1 / Pass 2 / Pass 3 candidate

```bash
# The repo venv, not bare python3 (CLAUDE.md): the step modules import
# numpy, scipy and PIL, which the system python here does not have, so as
# `python3` this check failed at the import rather than checking anything.
PY=${PYTHON:-.venv/bin/python}
OUT_DIR=$("$PY" -c 'import sys; sys.path.insert(0, "tools/img/scan2ocr/rules")
import r010_ocr_blocks as OB; print(OB.OUT_DIR)')
# labels.json carries the FULL block text; blocks/pNNN.txt truncates at ~300
# chars, so a grep there misses most body text.
$PY -c "import json,sys; d=json.load(open(sys.argv[1])); \
  [print(b.get('id'), (b.get('text') or '')[:200]) for b in d.get('blocks', []) \
   if sys.argv[2].lower() in (b.get('text') or '').lower()]" \
  "$OUT_DIR"/<NNN>.labels.json '<word>'
```

**EVIDENCE IS THE CROP, PLUS THE INDEX LINE AS A LOCATOR.** The evidence
section used to ask for block-index output "showing the other engine read the
**corrected** form", which this rule's own next sentence says the index cannot
do. All three of SH8608's 280 agents reported the contradiction independently:
for every fix they made, the index showed the UNCORRECTED form and the crop was
what decided. So the evidence for a fix is **the crop (path + box) and the
index line as a locator** — never the index as a second opinion.

**The block index is a LOCATOR, not a second engine.** It tells you which page
and which block to crop. It cannot confirm or refute anything, because it is
the HTML's own ancestor: it always shows the same oddity, and on 8612 the
"engines disagree → apply" branch **never fired once** in the whole build.
Every fix rested on the crop.

Read it through `labels.json`, not the `.txt`: the `.txt` truncates at about
300 characters, so a grep against it misses most body text.

## Pass 1 — line-break hyphen artifacts

Find every `X-y` token where the second half starts lowercase:

```bash
grep -hoE '[A-Za-zäöüÄÖÜß]+-[a-zäöüß]+' issues/<YYMM>/*.html \
  | sort -u
# NO `head`. The checks here used to pipe into `head`, which hid a planted
# fault as entry 20 of 23, and they never failed on hits. Print every hit.
```

Most are line-break artifacts: `Drucker` was printed at column edge
as `Druk-ker` and OCR'd as `Druk-ker`. Rejoin to `Drucker`. Also:

- **Old German `ck → k-k`**: `Druk-ker`/`Drük-ken`/`Tük-ken` →
  `Drucker`/`Drücken`/`Tücken`.
- **Multi-hyphen tokens** like `Sinclair-Com-puter` → only the LAST
  hyphen is the line break: `Sinclair-Computer`. Compound hyphens
  before that survive.
- **"X- und Y" enumeration**: `Hard-und` → `Hard- und`,
  `Adreß-oder` → `Adreß- oder`. The hyphen survived as a real
  compound hyphen; the space after it was lost.

Skip tokens whose right half starts uppercase or is digit-only — those
are genuine compounds (`Sub-D-Stecker`, `RS232/V.24-Kabel`,
`MPS-801`).

### A `¬` WITH A SPACE BEFORE IT IS A DASH, NOT A HYPHENATION

**The test is the space** — the same discriminator as r040's `#` and `>`
escapes, and for the same reason: a line-break hyphen is **word-final**, with
no space before it. `wort¬` at a line end is hyphenation. `wort ¬ wort` is a
spaced **dash** that 010 read as `¬`, and Pass 1's rejoin would silently glue
the two words together and swallow the dash.

MEASURED on SH8604, over `labels.json`: **37 sites** match `\w+ ¬\s*\w+`, of
which 13 are prose and were restored by hand — *"für jedes Spielkommando
intelligent reagiert ¬ also nie einfach nur stupide…"* is an em dash in the
print and ships as `reagiert – also`. The rest are noise blocks and listings.

Nothing downstream can find these afterwards: **no `¬` survives into any
issue's HTML**, corpus-wide, so once Pass 1 has joined the words the loss is
invisible.

**It is a risk, not a standing wound.** Checked on SH8603, which shipped
without this rule: of its 24 prose sites, **0 were joined** in the published
HTML and 7 carry a dash — so the hazard is real and did not materialise there.
Do not go back over published issues for it; find them before Pass 1 runs:

```bash
# every spaced ¬ in the OCR -- a DASH the engine misread, not a hyphenation
$PY - "$TMPDIR_ISSUE/ocr/out" <<'PYEOF'
import glob, json, os, re, sys
n = 0
for f in sorted(glob.glob(os.path.join(sys.argv[1], '*.labels.json'))):
    for b in json.load(open(f, encoding='utf-8')).get('blocks', []):
        for m in re.finditer(r'\S+\s¬\s*\S+', b.get('text') or ''):
            n += 1
            print('  p%s  %s' % (os.path.basename(f)[:3], m.group(0)[:60]))
print(f'{n} spaced-¬ site(s) -- each is a dash, not a hyphenation')
PYEOF
```

Each one becomes a dash, and **which dash follows r070's ruling**: a spaced
dash in body text is an en dash. Set it before Pass 1, so the rejoin never
sees it.

## Pass 2 — character-level confusions

Walk the article text and apply these only-when-context-confirms
substitutions:

| Pattern | Confusion | Examples |
|---|---|---|
| `U[a-zäöü]+` mid-word | U vs ll | `darsteUen` → `darstellen`, `eventueU` → `eventuell` |
| Initial `U` for `V` | U vs V | `Uerbesserungen` → `Verbesserungen`, `Uon` → `Von`, `uollen` → `vollen` |
| Digit `0` inside letter run | 0 vs O | `CL0SE` → `CLOSE`, `P0KE` → `POKE`, `T0 1000` → `TO 1000`, `0RD` → `ORD` |
| Digit `1` next to letters in code | 1 vs l | `peek(211)+l` → `+1`, `x=l` → `x=1`, `OPEN l,8` → `OPEN 1,8` |
| Capital `I` between lowercase | I vs l | `umherfIiegen` → `umherfliegen` |
| `Q[a-z]` mid-word | Q vs (J | `AQ)` → `A(J)`, `Qa/Nein` → `(Ja/Nein` |
| Stray `ö` for `o` | ö vs o | `geöWrite` → `geoWrite`, `Autöboot` → `Autoboot` |
| Stray `ä` | ä vs a or au | `äuf` → `auf`, `äussehen` → `aussehen` |
| Stray `Ä` for `A` in heading | Ä vs A | `FÄRB-DIGITIZER` → `Farb-Digitizer` (the uppercase Ä in print typeface was misread; the lowercase form is `Farb`, not `Färb`) |
| `<<` / `>>` | brackets vs « » | `»BASIC $B000<<` → `»BASIC $B000«` |
| Stray period | period vs space | `sicher.auch` → `sicher auch`, `Wer. selbst` → `Wer selbst`, `MSE.eingegeben` → `MSE eingegeben` |
| `rn` vs `m`, `cl` vs `d` | classic ligature breaks | `Pmsel` → `Pinsel`, `clas` → `das` (only when context unambiguous) |
| Final-position `l` for `t` | t vs l | Lowercase typewriter `t` with hooked descender OCRs as `l`, especially at word end: `Mini-Autostarl` → `Mini-Autostart` (8607/76). The common shape is `…stt` mis-read as `…sl`. Apply only when the t-form is a known German / 64'er-jargon word AND the l-form isn't (eyeball check, not memory): `Autostarl` is not a word, `Autostart` is. Same context-confirms test as the other Pass-2 substitutions. |
| `©` for `C` | C vs © | The model name's `C` before a space and a number is read as the copyright sign: `© 64`, `© 128`, `© 16`. Sweep `grep -n '©' issues/<YYMM>/*.html` — every hit but the Impressum's own `© 1986` is this. MEASURED on 8610: 12 hits, 11 defects, 1 genuine. It survives every other check because `©` is a legal character and the sentence still parses. |
| `]` for `1` | serif 1 vs ] | The serif digit `1` in this typeface is regularly read as `]`. Sweep `grep -n ']' ` over the whole issue, not just figure references — 8609 had 27, 8608 zero, so it is scan-specific and easy to miss entirely. Hits look like `Bild ]`, `Listing ]`, `Tabelle ]`, `(0 oder ])`, `VR]`, `CHR$(n])`, `($D60])`, `1541/70/7]`, `Monitor 190]`, `33] Seiten`, `&lt;]>`. Confirm the digit rather than assuming `1`: check the article's own figure list (a `Bild ]` in an article whose captions run Bild 1–3 is only `Bild 1` if the sentence fits Bild 1), or read the line on the scan. |

### The lone token is Pass 2's worst case — sweep it on its own

Every substitution above is written "only-when-context-confirms", and that
works because a wrong glyph inside a word makes a non-word. A token that is
NOT a word has no context to confirm anything against, and the magazine is
full of them:

| token | what it is | how it came out |
|---|---|---|
| `U1`, `U13` | chip designator | `Ul`, `Ul3` (8610 p50, five times) |
| `1` after a city | Zustellpostamt | `|`, `SO` (8610 p49, p164) |
| `1` as a register/bit | operand | `Register |`, `ansonsten aber Ol` (8610 p51, p84) |
| `11.` in a date | day of month | `Il. bis 15. November` (8610 p9) |

None of these is a misspelling, none breaks the grammar, and every one
survived r280, r310 and the build. Sweep them mechanically over the prose
(listings and tables excluded — a `<pre>` legitimately contains anything):

```bash
# The repo venv, not bare python3 (CLAUDE.md): the step modules import
# numpy, scipy and PIL, which the system python here does not have, so as
# `python3` this check failed at the import rather than checking anything.
PY=${PYTHON:-.venv/bin/python}
"$PY" - <<'EOF'
import glob, io, re
for f in sorted(glob.glob('issues/<YYMM>/*.html')):
    s = io.open(f, encoding='utf-8').read()
    i = s.find('<article'); b = s[i:s.rfind('</article>')] if i >= 0 else s
    b = re.sub(r'<(pre|table)\b.*?</\1>', '', b, flags=re.S | re.I)
    t = re.sub(r'<[^>]+>', ' ', b)
    for m in re.finditer(r'(?<![\w])(?:U|I|O|S)l\d*(?![\w])|\|', t):
        print(f.split('/')[-1][:38], '|', repr(t[max(0, m.start()-45):m.end()+35]))
EOF
```

MEASURED on 8610: 4 hits, 4 real defects, 0 false positives. Extend the
character class when a scan shows a different confusion; the shape of the
check -- *a token whose only content is the ambiguous glyph* -- is the part
that transfers. The district-code case has its own gated check in r310.

### The Briefing has been rewritten from this section

It used to tell a sub-agent to skip a candidate whose letter count differs
("do not even open the block index"), to leave `<pre>` alone, and to run a
"two-engine cross-check" whose evidence it then asked for — all three reversed
in this section, and the evidence unobtainable. This file said "where the
Briefing and the body disagree, the body wins, and the Briefing is to be
rewritten before the next build"; **two builds then resolved the contradiction
by hand instead.** An annotation that survives two builds is not a fix, so the
Briefing now carries the body's instructions directly. (SH8602: `spezieles` is
OCR damage — the print has `spe-zielles` — and the letter-count rule would
have kept it.)

## A token that is not valid hex is OCR damage

The hard exception — skip Pass 2 substitution when the token starts with `$` —
exists so that valid hex is never "corrected". It has **no case for OCR damage
that makes the token invalid hex**: `$ddOd`, `$ffel`, `10le`, `$FDO0` all
contain `O`, `l` or `I`, which are not hex digits. A token that cannot be hex
is damage; fix it from the crop. (8612 held these back until the crops were
checked, then applied them.)

### `<pre>` IS in this rule's scope

Every sub-agent's worklist on 8612 contained `<pre>` items while the briefing
forbade touching `<pre>`, and nothing said which won. It is in scope: word-level
OCR damage inside a listing is damage like any other. Line STRUCTURE inside a
hand-typed listing belongs to r325.

### Pass 2 must sweep PUNCTUATION, not only letters

MEASURED on SH8601, AFTER a full 280 run and after r310/r320 and the site build
had all passed: **100 mis-read glyphs across 20 of 29 articles.** The sweep
above is written around letters and digits, and the damage that survived it was
mostly quotation marks and one lookalike capital:

| what OCR gave | what the page prints | count |
|---|---|---|
| `©` | `C` — `im © 128-Modus`, `© 64` | 17 |
| `»SYS DEC(...)` | closing `«` simply gone | 9 |
| `%` | `?«` at the end of a quoted question | 4 |
| `s` / `$` | `»` — `sentprellen`, `sewig`, `$sprite«`, `$TRIM«` | 6 |
| `&` | nothing — a `&` in prose the page does not print | 1 |
| `O`/`0`, `l`/`1` | `$FFOO`, `$IFFF`, `157l`, `»l28er«`, `Z8OROM`, `Cl6` | ~40 |

Two cheap sweeps find nearly all of it, and neither needs a candidate list:
**count `»` against `«` per sentence**, and **grep the issue for `©`** (the
magazine's own copyright line in the Impressum is the only legitimate
population). Both are mechanical; neither existed before this issue.

**The printed population is real, and reading is what separates them.** SH8601
prints `»MANDELBROT1»` and `»Punkt löschen»` closing with a second `»`; prints
a `%` where the DIN charset would take `§`; and sets `lösch: O BS` with a wide
round capital `O` that is NOT a zero — the narrow zero of `textz: 0-24` sits
four lines below on the same page and settles it. Every one of these was
proposed as a fix and rejected AT 400% MAGNIFICATION. Nothing in this class may
be changed from the HTML alone.

## Pass 3 — missing or extra spaces

Find words with internal lowercase→uppercase boundaries:

```bash
grep -hoE '\b[a-zA-Z]+[A-Z]+[a-z]+\b' issues/<YYMM>/*.html \
  | sort -u
# NO `head`. The checks here used to pipe into `head`, which hid a planted
# fault as entry 20 of 23, and they never failed on hits. Print every hit.
```

**CRITICAL: the capital-boundary regex above misses the most common
jam class — lowercase-into-lowercase** (`dernoch`, `Sokann`,
`Beieiner`, `wurdeindenC`, `denEEinsteig`, `Computereizu`,
`neu zuladen`). These have NO internal capital, so the regex is blind
to them, and an 8608 review found ~20 shipping after a Pass-3 run that
relied on this regex alone. You MUST also detect these two ways:

1. **Function-word-pair grep** — jams almost always fuse a short
   function word to its neighbour. Sweep for a function word buried
   inside a token (no space before/after it):
   ```bash
   grep -hoE '[a-zäöüß]{3,}(dem|den|der|die|das|ein|eine|und|oder|nicht|auch|nur|noch|man|sich|ist|zu|jeweils|keiner|gemacht|sein|ich|schon|hat|mit|von|auf|für)([a-zäöüß]|C 6|C 1)' \
     issues/<YYMM>/*.html | sort -u
   # and its mirror (function word + following word):
   grep -hoE '(auf|mit|von|für|der|die|das|den|dem|ein|und|zu|so|da|bei|im|nach|wie)[a-zäöüß]{4,}' \
     issues/<YYMM>/*.html | sort -u
   ```
   Each hit still goes through the two-gate procedure (char-count +
   ground truth) — many are legit compounds (`aufwendig`, `damit`,
   `sobald`, `dabei`) so DO NOT apply blind.
2. **Word-stream diff against step 010's block index** (the most complete
   method): tokenise the article body and the corresponding
   `<OUT_DIR>/blocks/p<NNN>.txt` and flag every position where the two
   OCR engines disagree on a space. A disagreement is proof the print
   has a boundary there (two engines never independently invent the
   same split); settle the exact form with the block text or a crop.

Because the two OCR engines sometimes drop the SAME space (the 8608
`wurdeindenC 64ein` case — neither engine spaced it), the blocks index
alone can't catch everything; a 600 dpi scan crop is the final
tiebreaker for any function-word jam the greps surface.

3. **aspell non-word + function-word-split detector (PREFERRED — run
   this first).** The greps in method 1 are noisy (every `damit`,
   `sobald`, `aufwendig` fires). A far cleaner automated sweep: take
   every prose token, keep only the ones a German spell-checker rejects,
   and among those flag the ones that split into two valid pieces where
   one piece is a function word. That combination — *not a real word*
   **and** *splits around a function word* — is almost always a genuine
   lost-space jam, with very few false positives. This one pass found
   **69 real jams in 8608 that all three earlier methods had missed**
   (the R1 rule-280 sweep, the capital-boundary regex, and the
   function-word greps). hunspell on macOS/Homebrew usually has NO
   dictionary installed (`Can't open affix or dictionary files for
   dictionary named "de_DE"`) — use **`aspell -d de`** instead
   (`brew install aspell`; it ships the German dictionary).

   ```python
   # tools: aspell -d de (NOT hunspell — no dict on brew)
   import re, glob, subprocess, os
   os.chdir('issues/<YYMM>')
   words = {}
   for f in sorted(glob.glob('*.html')):
       s = open(f, encoding='utf-8').read()
       body = re.sub(r'<(pre|code|style|script|address)\b.*?</\1>', '', s, flags=re.S)
       body = re.sub(r'<[^>]+>', ' ', body); body = re.sub(r'&[a-z]+;', ' ', body)
       for w in re.findall(r"[A-Za-zÄÖÜäöüß][A-Za-zÄÖÜäöüß'-]*", body):
           words.setdefault(w, set()).add(f)
   def miss(wl):  # aspell list-mode: echoes only the words it does NOT know
       p = subprocess.run(['aspell','-d','de','--encoding=utf-8','list'],
                          input='\n'.join(wl), capture_output=True, text=True)
       return set(p.stdout.split())
   bad = miss(sorted(words))
   FW = set('der die das den dem des ein eine einen einem einer und oder aber '
            'ist sind war hat man sich noch schon nur auch für mit von zu auf an '
            'im am nach bei so da dann hier dort bereits jede jeder kann muß soll '
            'wird will sei uns ihm ihn sie es dies wie'.split())
   cand = [w for w in sorted(bad) if len(w) >= 7 and w.isalpha()]   # see blind spots below
   pieces = {p for w in cand for i in range(3, len(w)-2) for p in (w[:i], w[i:])}
   badpc  = miss(sorted(pieces))                                    # ONE batched call, not per-word
   for w in cand:
       for i in range(3, len(w)-2):
           a, b = w[:i], w[i:]
           if len(a) >= 2 and len(b) >= 2 and a not in badpc and b not in badpc \
              and (a.lower() in FW or b.lower() in FW):
               print(f'{w:24} = {a} + {b:12} :: {sorted(words.get(w, []))}'); break
   ```

   Then pull the on-page context for each hit (`grep -n`) and eyeball
   the split before applying — a handful are false positives you must
   SKIP: valid closed compounds the dict happens to miss
   (`ausliegen`, `durchprüft`, `durchstrukturiert`, `voreinstellbar`),
   **old-spelling forms** (`wieviel`, `jedesmal` — LEAVE per
   r280 "it's not a German word, so it must be OCR"), company/product names (`Profisoft`),
   Comal/BASIC variable identifiers (`MEINGABE`), and all-caps module
   names (`NEBENMODUL`). Everything else — `aufihre`, `istjede`,
   `dassonst`, `Somerktder`, `bereitshohe` — is a real lost space:
   re-insert it (both words are physically present in the fused token,
   so it is mechanical, not composition — no anti-memory violation).

   **Three blind spots — cover them with a targeted grep / a scan read:**
   - *Tokens shorter than 7 chars* are filtered out (`nurim`, `desC`,
     `soneu`, `Aderan`). Lower the threshold or grep the short
     function-word pairs directly.
   - *Jams where one half is itself a valid-but-not-in-dict compound*
     never satisfy "both pieces valid" (`Sortierprogrammtun` =
     Sortierprogramm+tun, `Zeitinvestiertwerden`, `Zuletztseinoch`).
     Catch these by greping for a bare function word / finite verb glued
     to the END of a long token (`…tun`, `…werden`, `…man`, `…noch`).
   - **Jams that are themselves a valid German word** — NO spell-checker
     (aspell, hunspell, this detector) can EVER flag them, because the
     fused token passes the dictionary. `Inder` is a real word (an
     Indian) hiding `In der`; likewise `Sieirgend`, `dasjenige`-lookalikes.
     8608 shipped a whole `…in`-class (`späterin`, `Meternin`, `Stellungin`,
     `Inder Tat`) that every automated sweep missed. **Only reading the
     prose in context / against the scan catches this class** — it is not
     a tooling gap you can close, it is why an automated pass alone is
     never sufficient.
   All three are why a single automated pass is never enough — always
   finish with a **contextual read** of the prose plus the method-2
   blocks-index diff and a scan spot-check.

Most hits are legitimate CamelCase (`dBase`, `KByte`, `geoWrite`,
`CompuServe`, `HiRes`, `MHz`, `gePOKEt`, `geSAVEt`, …) — skip those.
Real fixes look like:

- `derComputerdabeiist` → `der Computer dabei ist`
- `reichtderC 16` → `reicht der C 16`
- `aufPapier`, `aufBand`, `aufDiskette`, `aufIhre` → `auf Papier`, …
- `MitjedemdieserProgram-me` → `Mit jedem dieser Programme` (also
  has a hyphen artifact)
- `STOPTaste` → `STOP-Taste` (compare `RESTORE-Taste` if already
  correct nearby)

Run-together short words: `injedem` → `in jedem`, `Nachjeder` →
`Nach jeder`, `Beieinem` → `Bei einem`, `derjetzigen` → `der
jetzigen`, `ImJa-nuar` → `Im Januar`.

**Number/word boundaries:** `300,1200/75, 75/1200und` →
`300, 1200/75, 75/1200 und` (digits-then-letters with no
intervening space is almost always a missing-space artifact).

**Hyphen + word run-together:** `Übertragungsgeschwindigkei-tenvon300`
→ `Übertragungsgeschwindigkeiten von 300` (combines Pass 1 rejoin
+ Pass 3 space insertion).

The `C 64II` / `»C 641«` pattern: `C 64II` → `C 64 II`, `»C 641«`
→ `»C 64 I«` (digit `1` misread of Roman `I`, plus lost space).

## Pass 3 mechanised: `r280_word_jams.py` (a German dictionary decides)

Greps find the seam with a CAPITAL in it (`derComputer`). They cannot find
the seam without one, and that seam is just as common:

    warenalle  darfnicht  ganzrechts  einessolchen  verfügenüber
    Tagzum     Malliegen  Modusdurch  Taktfrequenzliegen

All grammatical-looking German, all valid HTML, all invisible to every
pattern in this file. So ask a dictionary instead:

```bash
brew install aspell            # standing permission, see r000
tools/img/scan2ocr/rules/r280_word_jams.py issues/<YYMM>
```

A word aspell does not know that **splits into two words it does know** is
a candidate. It prints them; a human reads the list. The dictionary cannot
tell `darfnicht` from `Diskettenbefehle` -- both split cleanly -- so the
reader applies the one test that separates them:

> **A noun or a verb stem may compound. A function word never does.**
> `nicht`, `doch`, `ganz`, `waren`, `eines`, `und`, `direkt`, `ebenfalls`,
> `anders`, `gestanden`, `würde` on the left means the space was eaten.

Use `de-alt`, the pre-1996 orthography -- the magazine writes `daß` and
`muß`, and plain `de` calls every one of them a misspelling.

MEASURED on 8610: 245 unknown lower-case words -> 94 candidates -> **17
real jams**; 1328 unknown capitalised words -> 135 candidates -> **8 real
jams**. 25 defects that survived the whole chain including r310, found by
reading two lists for two minutes. Run it on every issue.

The check never fails a build. Every finding needs a human, and the party
most likely to be wrong is the dictionary.

## A number in a `SYS`/`POKE` argument can be a lost operator

`↑` is BASIC's exponent operator and it is everywhere in this corpus (75
published files). OCR reads it as `1`, which leaves a plausible-looking decimal
number: `SYS 2↑14` arrives as `SYS 2114`.

The tell is that the number does not resolve to anything. `2↑14` is 16384,
`$4000` — a routine base a reader would recognise. 2114 is nothing. So when a
`SYS`, `POKE` or `PEEK` argument points nowhere sensible, suspect a swallowed
operator before you accept the digits, and check the crop. The same applies to
`π` and to `←`.

## Pass 2 hard exception: hex addresses and binary code

The `0`/`O` and `1`/`l`/`I` substitution rules from Pass 2 **must
NOT apply inside hex literals or assembler addresses**. Hex digits
use the characters `0`-`9` and `A`-`F`; the letter `O` is not a
valid hex digit. The same applies to binary digit `1`.

**Skip Pass 2 substitution when:**
- The token starts with `$` (assembler/hex literal: `$C0FE`, `$0801`,
  `$E000`, …) — the `0`s are digits, leave them.
- The token is inside a `<td>` cell whose surrounding row contains
  assembler mnemonics (`STA`, `LDA`, `JSR`, `JMP`, `RTS`, etc.) —
  the cell content is code, not prose.
- The token is part of a number written without `$` but in a context
  that's clearly numeric (an octal byte sequence, a memory dump line
  like `1E15 20 00 23`).

8607 regression caught: `<td>STA $C0FE,X</td>` was rewritten to
`<td>STA $COFE,X</td>` by an over-eager Pass 2 sweep. The fix is
the substitution rule itself — **lookback** to confirm the token is
prose, not code, before applying `0`→`O`.

## IS THAT A WORD SPACE? ASK THE LINE, NOT THE PAGE

Whether the plate sets `<CRSR up> – Der` or `<CRSR up>– Der` is a measurement,
and the measurement has one trap: **justification changes the word space from
line to line, so a gap measured against ANOTHER line decides nothing.** 070
read SH11's 133 one way from a neighbouring column, 325's reader read it the
other way from a different one, and both comparisons were invalid.

Within a single line the two populations are bimodal and far apart. MEASURED on
SH11, 600 dpi, every gap of 5 px or more in each line:

| line | inter-letter gaps | word spaces |
|---|---|---|
| p135 `<SHIFT+RETURN> … <CRSR up>- Der Cursor` | 8–18 | **45–60** |
| p136 (the `– Sie` line) | 5–10 | **22–47** |
| p137 (the `– wie` line) | 5–13 | **20–52** |

Nothing lands between the two clusters *inside a line*; the ratio is 2.5× to
4×. Across lines they overlap — a tight line's word space (20 px) is near a
loose line's letter gap (18 px) — which is exactly why the cross-line reading
fails and why two careful readers reached opposite answers from the same plate.

**So: take every gap in the disputed line, cluster them, and see which side the
candidate falls on.** On all three SH11 sites the disputed gap (18, 6 and 5 px)
sits in its own line's letter-gap cluster, so the plate sets no space there and
the tight form is right. A gap that genuinely lands between the clusters is a
finding to report, not a decision to make.

## A THOUSANDS GAP IS THE PLATE'S, PER NUMBER — NEVER NORMALISED FROM A COUNT

German typography sets a gap in a long number (`30 000`), and the magazine does
it inconsistently: SH11's article 72 prints `1 000-Hz-Ton` and `1000 Hz` on
neighbouring pages, and our HTML had one spaced against six closed on pp75-82.

**Read each number off its crop and set it as the plate sets it.** Do not
normalise an article to its majority, in either direction: the majority is a
count of what the OCR happened to keep, not a reading of the page. And do not
reason from the digit count — "five digits get a gap" is a rule the magazine
does not keep.

The corpus already carries the spaced form: **306 occurrences in prose across
51 published issues** (listings and `<code>` excluded), so a gap is normal and
needs no special pleading. Write it as a PLAIN SPACE, which is what those 306
are; a narrow no-break space would be better typography and would make this
issue disagree with every other one, so it is the owner's to change corpus-wide
or not at all.

**It is prose, not an argument.** These are quantities a reader reads — 20 000
Hz, 30 000 Nervenfasern, 40 000 Abtastwerte. A number the reader TYPES (a POKE
value, a SYS address, a line number, a chip designation like 6510 or a limit
like 32767) is never gapped, by the magazine or by us, and Pass 2's hex
exception already covers the machine-readable cases.

## A GLYPH QUESTION IS SETTLED BY A CONTROL IN THE SAME STRIP, NEVER BY THE SHAPE OR THE SIZE

Third of the same family as *IS THAT A WORD SPACE? ASK THE LINE, NOT THE PAGE*
and *A THOUSANDS GAP IS THE PLATE'S, PER NUMBER*: **the answer is beside the
question, in the image.** Describing a glyph — "it has serifs", "it looks like
a one" — is the weak method, and this face defeats it.

**Find a KNOWN instance of each candidate on the same strip** — same face, same
size, same exposure, same scan row — and compare. A page of digits always has
one.

8703 ran the trap four times and only the controls ever settled it:

| case | the weak reading | what settled it |
|---|---|---|
| 136's `$B0E7` / `$7B0B` | O against 0 by shape | the **printed decimals** 45287 / 31499 — arithmetic |
| 16's Tabelle 1 `lb` for `1b` | — | `$1B` = the printed 27 beside it |
| 8610/51 `(111)` for `(↑↑↑)` | three ones | the plate: three up-arrows |
| 8703/41 `MI8` against `M18` | serifs | **M13, M14, M16 on the SAME STRIP each print the FLAGGED 1; MI8 prints a symmetric unflagged I** |
| 8703/45 the price dash `198,—` | 46x8 px = **1.7 digit-widths, so "probably en"** | the same row's three ABSENT-value dashes measure **46x8 px exactly**, and those are already set as em |

The last is the general instrument, because it needs nothing but the image:
**glyph-redundancy**, beside the value-redundancy that settled the first two.
Where the artefact prints the same value twice in different notations, one
checks the other; where it prints the same character elsewhere in the same
strip, that is a control.

**Record which control was used.** `MI8` is kept as printed on the glyph
against three same-strip siblings, *and the record says the sibling series
M13/M14/M16 points the other way* — a product name has no internal redundancy,
so a decision that writes down its own counter-evidence is the only kind a
later reader can overturn honestly.

**Where no control exists**, say so rather than letting the record imply a
verification that did not happen.

**IT IS NOT ONLY LETTERS AND DIGITS.** 8703's price dash is the same problem in
punctuation, and it is the case that proves the method beats measurement. The
em dash runs two digit-widths on pp38-40 and only **1.7** on p45 — so a width
ratio carried from one page says "en" there, and says it wrongly. The control
is in the row: the three dashes that stand for an ABSENT value measure the same
46x8 px, and they are em. SAME GLYPH, SAME CHARACTER.
   This is also why *A THOUSANDS GAP IS THE PLATE'S, PER NUMBER* is not enough
on its own. Measuring per page found the ambiguity on p45; only the in-image
control resolved it. **A per-page measurement finds WHERE you cannot decide by
size. A control in the strip decides it.** Run both, in that order.

## What NOT to touch

Per r280 "it's not a German word, so it must be OCR" and the print-verbatim rule:

- Old German orthography (`ß`, `daß`, `muß`, `Adreß`, elided
  double-L like `Schnellade`).
- Original print typos (`Prinzessinen`, `Anwätte`, `Egentlich`,
  `Löewe`, `Letzendlich`, `Nahrungsmittteln`).
- Reversed `»` ↔ `«` direction errors in original print (the
  guillemets `»…«` open and close in fixed positions; if you see
  `»disk»` (both right-pointing), that is an original typo).
- CamelCase product/jargon names (`dBase`, `geoWrite`, `HiRes`,
  `CompuServe`, `StarDatei`, `ProDisc`, `FrameGrabber`, `GenLock`,
  `gePOKEt`).
- BASIC code variable names that look like substitutions but are
  deliberate (`zahl1`, `zahl2`).
- The `[NNN-NNN]` page-range markers at the end of headers.
- `<address class="author">` content (per
  r000 "OCR cleanup granularity" — bylines are never edited).

When unsure, **leave it**. Faithful OCR with original typos
preserved is more valuable than a "corrected" rewrite that
modernises print artefacts.

## Briefing for the sub-agent

The sub-agent must:

1. Run Pass 1 (hyphenated tokens) across every `issues/<YYMM>/*.html`.
   Build a per-article list of fix candidates first, then apply via
   small Python script with explicit `FIX = {old: new}` mapping (so
   the change is reviewable).
2. Run Pass 2 (character confusions) — same approach.
3. Run Pass 3 (missing spaces) — same approach.
4. After each pass, re-run the detection regex to see what
   remains. Don't loop indefinitely; two passes of each is enough.
5. Beautify touched files at the end.
6. **Do not commit.** Return a per-article fix count + sample
   substitutions per article (no need to list every fix — the count
   + 5-10 samples is enough for the orchestrator to spot-check).

For **every** candidate in Pass 1 / Pass 2 / Pass 3 the decision
procedure is:

1. **Read the glyph on the crop.** The character-count heuristic is NOT a
   reason to skip: SH8602's `spezieles` is OCR damage — the print has
   `spe-zielles` — and a letter count would have kept it. Use the count as
   one piece of evidence, never as a gate, and always open the page.
2. **Locate it, then decide.** The block index is a PREVIEW (r000): it is
   truncated at ~200 characters, so most mid-paragraph words and whole boxes
   are simply not in it — SH8603 could not find the p148 box there and ran
   its own tesseract word-box pass as a locator, which is the right move.
   Use `NNN.labels.json` for full text and the word-box pass for position.

**`<pre>` IS in scope**, together with body `<p>`, `<h1>`/`<h2>`, `<li>`,
`<td>` and `<figcaption>`: word-level OCR damage inside a listing is damage
like any other, and SH8603 fixed `JMP $DE60` on p164 accordingly. Line
STRUCTURE inside a hand-typed listing belongs to r325. Do NOT touch
`<address class="author">`, `<code>` or `<meta>` content.

(This replaces three instructions the body had already reversed. Two builds
read "where the Briefing and the body disagree, the body wins" and resolved
it by hand; an annotation that survives two builds is not a fix.)

## Evidence-in-report requirement

The `internsiv` regression happened because a prior sub-agent claimed
to have verified each fix against the print but actually skipped the
check. To make that failure mode impossible, every Pass-1 / Pass-2 /
Pass-3 fix the sub-agent applies must be backed by **runnable verifier
evidence pasted verbatim into the report**:

- For each candidate the sub-agent decided to fix, include the one-line
  block-index command + its grep output (showing the other engine read the
  **corrected** form), e.g.
  ```
  grep -i intensiv "$OUT_DIR"/blocks/p176.txt
  →  Bedienung des C 64'er sehr intensiv lesen
  ```
- For each candidate the sub-agent decided to SKIP, include the same one-line
  command + its output, e.g.
  ```
  grep -i internsiv "$OUT_DIR"/blocks/p176.txt
  →  block=42 label=body ... text= Bedienung des C 64'er sehr internsiv lesen
  ```
  Both engines reading it the same way is a SKIP, not a confirmation -- report
  it as undecided, and say so in the summary.

**No verifier output, no claimed fix.** A fix reported without the
block-index line is treated as un-applied; the orchestrator will revert
it and re-dispatch. "Trust me, I checked" is never acceptable. Skipping
a candidate is acceptable; claiming an unverified fix is not.

## Verification

```bash
PY=${PYTHON:-.venv/bin/python}
dir=issues/<YYMM>

# 1-2. hyphen-rejoin and lost-space candidates -- AS A DELTA, NOT A LIST.
#
# TWO DEFECTS, BOTH FOUND ON SH8608.
#
# These greps ran over the RAW HTML, so `data-filename`, `64er.id` and
# `text-decoration` counted as hyphen candidates: stripping tags takes
# SH8606 from 47 to 8 and SH8608 from 39 to 14.  A CHECK THAT GREPS MARKUP
# ALSO GREPS ATTRIBUTE VALUES.  <code> goes too -- this rule's scope excludes
# it -- while <pre> stays, because the scope includes it.
#
# And both lists are non-empty on a CORRECT issue BY CONSTRUCTION, so neither
# can ever be "cleared": the hyphen survivors are genuine German compounds,
# and all 29 of SH8608's lost-space survivors are right -- POKEn, PEEKs,
# POKEte, geLISTet, gePOKEt, DATAs, CLOSEn, KByte, HiRes, MHz, ROMs, CIAs,
# and "BInary digiT", which is the magazine's own capitalisation of B-I-T.
# So these are list-gates: record what was walked and report only what is
# NEW.  See r000, *A LIST-GATE REPORTS THE DELTA, NOT THE LIST*, and
# r000_reviewed.py.  Commit `issues/<ID>/reviewed/` or the next build reports
# the whole list again.
"$PY" - "$dir" <<'PY'
import glob, os, re, sys
sys.path.insert(0, 'tools/img/scan2ocr/rules')
import r000_reviewed as R
d = sys.argv[1].rstrip('/')


# AN ATTRIBUTE VALUE MAY CONTAIN '>'.  `<[^>]+>` ends the tag at the first
# one and spills the rest of the tag into the "text": SH8606's
# `data-name="G>WELLEN"` is why `data-name` was reported as a hyphen
# candidate.  Skip over quoted values instead.
TAG = re.compile(r'''<(?:"[^"]*"|'[^']*'|[^'">])*>''')


def text(p):
    s = open(p, encoding='utf-8').read()
    s = re.sub(r'<!--.*?-->', ' ', s, flags=re.S)
    # INLINE <code> ONLY, AND <pre> CONTENT STAYS. This stripped EVERY
    # <code>, including the inner <code> of a <pre><code> listing -- so every
    # candidate inside a listing vanished from the scan, while this rule's own
    # section "<pre> AND ITS INNER <code> ARE IN SCOPE" says listings are in
    # scope. The contradiction was DIAGNOSED on SH8607 and the expression was
    # never changed: the rule arguing against its own tool (HARVEST 42).
    # Protect the <pre> blocks, strip <code> only outside them, keep the rest.
    # (Control's first repair of this blanked the <pre> blocks instead, which
    # is the INVERSE of the instruction two sections down, and was caught by
    # testing it against a candidate planted inside a listing.)
    _parts = re.split(r'(<pre\b[^>]*>.*?</pre>)', s, flags=re.S | re.I)
    s = ''.join(p if p[:4].lower() == '<pre'
                else re.sub(r'<code\b[^>]*>.*?</code>', ' ', p, flags=re.S | re.I)
                for p in _parts)
    return TAG.sub(' ', s)


body = '\n'.join(text(p)
                 for p in sorted(glob.glob(os.path.join(d, '*.html'))))
for kind, rx in (('hyphen', r'[A-Za-zäöüÄÖÜß]+-[a-zäöüß]+'),
                 ('lost-space', r'\b[a-zA-Z]+[A-Z]+[a-z]+\b')):
    items = sorted(set(re.findall(rx, body)))
    key = 'r280-' + kind
    R.report(kind + ' candidates', R.delta(d, key, items), len(items), d, key)
PY

# 3. spot a known fix landed.
#
# PICK THE CANARY FROM THE ISSUE YOU ARE RUNNING ON.  The string below was
# 8608's, and on any other issue this check fails by construction: SH8601
# contains it zero times, so the whole verification block exited 1 on a run
# where nothing was wrong.  A canary is only evidence if it is a repair YOU
# made on THIS issue -- take one from your own worklist, quote its corrected
# form here, and say which page it is on so the next reader can check it.
#
#   8608 used: "Übertragungsgeschwindigkeiten von"
#   SH8601 used: "Fehlerbehandlung ohne Programmabbruch"   (p101 banner,
#                which OCR gave as "fehlerbehandlung c Programmabbhru ohne")
CANARY="<the corrected string, from this issue>"
# AND IT HAS TO FAIL IN BOTH DIRECTIONS. As written this was
#   grep -h "$CANARY" ... && echo "canary fix landed ✓"
# which prints nothing and returns 0 when the canary is MISSING, and equally
# when CANARY was never set at all -- so the block ended on a success. The
# fourth check of this kind found on SH10 (r005 7g could not pass, r005 4b
# could not run, r230 check 2 could not fail, this could not fail).
case "$CANARY" in
  *"<the corrected"*) echo "  FAIL: set CANARY to a repair YOU made on this issue"; rc=1 ;;
esac
if grep -haq "$CANARY" "$dir"/*.html; then
  echo "  canary fix landed ✓"
else
  echo "  FAIL: canary not found -- the repair did not land: $CANARY"; rc=1
fi

# 4. THE ALL-LOWERCASE JAM, WHICH CHECKS 1-3 CANNOT SEE AT ALL.
#    `bestehtaus` has no hyphen and no capital, so a planted one passed all
#    three greps above and only Pass 3 found it. Pass 3 IS the check:
#    It takes the issue DIRECTORY, not a glob, and it never fails a build --
#    every finding needs a human. Report its count.
"$PY" tools/img/scan2ocr/rules/r280_word_jams.py "$dir"
```

Two things about the sample lines above, both found on SH8604:

- **`sed -n '1,12p;$p'` prints the 12th entry twice when there are exactly
  13** — `$p` is line 13 only when the set is longer. Read the printed COUNT,
  not the length of the sample.
- The evidence command for a reported jam assumes `labels.json`'s text is
  line-split. It is not always; take the page and bbox from the block index
  and crop, rather than grepping the JSON.

## Notes / lessons

- This rule runs ONCE per issue, at its numbered position (280) — AFTER
  the table/listing transcription rules (160/170) so their transcribed
  text is also swept. (An earlier draft said "right after rule 080
  (split)"; that was wrong — running before 13/14 would miss all
  transcribed body text.) It produces one commit with many small word
  fixes; commit it separately so the diff is reviewable.
- Word-level only — see rule 000's "OCR cleanup granularity"
  cross-cutting rule and r000 "OCR cleanup granularity". Re-typing a
  sentence "more clearly" is forbidden even if every word change
  individually looks plausible.
- Pass 1 over-fires on tokens like `C 64-Modus` and `RS232/V.24-Kabel`
  if the right-half tokenisation is sloppy. Use the
  starts-with-lowercase filter and skim the candidates before
  applying.
- 64'er-specific known-typo list (do NOT "fix"): `Prinzessinen`,
  `Anwätte`, `Egentlich`, `Löewe`, `Letzendlich`, `Nahrungsmittteln`,
  `Schnellade` (elided LL), `Phytagoras` (in 49 Variosystem's
  C.A.C. box), `Course of live` (also Variosystem).
- The discount engine's older `<` escaping sometimes leaves stray
  `&lt;` constructs (`<RETURN>` becomes literal text) — those are
  rule 050 (escape_tags) territory, not rule 280.
- **t ↔ l word-end pair (8607).** Lowercase typewriter `t` with its
  hooked descender OCRs as `l` at word ends. `Mini-Autostarl` in
  8607/76 was the canonical instance. The shape to watch for is a
  short common German suffix that ends in `t` (`-start`, `-art`,
  `-port`, `-text`) showing up as `-starl`, `-arl`, `-porl`,
  `-texl`. When the l-form isn't a word and the t-form is, fix.

## The badge beside a teaser bleeds into the intro

Pages that carry the »64'er / Test« badge next to the stand-first get the badge
OCR'd into the front of `<p class="intro">`. It surfaces as a stray word or
digit before the real first word:

```
<p class="intro">Gier Können Sie sich ein Programm vorstellen …   -> drop "Gier "
<p class="intro">Test Nun gibt es auch ein eigenes …              -> drop "Test "
<p class="intro">9 Wie gut sind die Hardcopy-Module …             -> drop "9 "
<p class="intro">-F] Mit dem neuen Matrixdrucker …                -> drop "-F] "
```

`Gier` is the OCR of the 64'er wordmark. It is not universal — pages 21, 22, 42
and 151 carry the same badge and came through clean — so grep, do not assume:
an intro starting with `Gier `, `Test `, `64'er `, a bare digit, or punctuation
is suspect.

## Drop-cap sweeps must not bound the word length

The ornamental initial is dropped by the OCR, so the paragraph begins mid-word.
When sweeping for it, match the whole word: a regex capping the tail at ~12
characters silently misses `loppybeschleuniger` (18) → `Floppybeschleuniger`.
Better: check EVERY article opening against the page, since the defect also
appears as a wrong initial (`Bin Computer` → `Ein Computer`) or as junk in place
of the letter (`h n dieser` → `In dieser`, `i m Jahre` → `Im Jahre`), none of
which a lowercase-start grep can find.

## `®` is an OCR'd `?`

`»®FILE NOT FOUND ERROR«` is `»?FILE NOT FOUND ERROR«` — CBM BASIC prints its
errors with a leading `?`. The same substitution turns up in headings. Note the
`®` is already present in the OCR `.md`, so it is a scan misread and NOT
Discount's smartypants `(R)` expansion (that is disabled via `-smarty`).

## A `<br>` inside a running footer is a column wrap

`<p class="source">Info: Berthold Trenkel, Schlesienstr. 10,<br> 7320
Göppingen` — the break is where the narrow column wrapped, not structure. Join
it with a space. Keep `<br>` where it separates genuinely distinct entries (two
different `Info:` sources, a multi-company address block).

## Code lines wrapped by the column are ONE logical line

Where a listing line is too wide for the column, the magazine breaks it and
indents the remainder. That is typography, not program structure — join it:

```
50 BY=J+Y : HB=INT(BY/256) :
   LB=BY-HB*256                 ->  50 BY=J+Y : HB=INT(BY/256) : LB=BY-HB*256
```

This applies even when the wrap falls inside a string literal (p61's line 420
breaks between `H2$+"` and `"+MID$`).

## Model names always carry a space

`C 64`, `C 128`, `C 16`, `C 116`, `Plus/4` — the magazine sets a space in the
model name, and the OCR frequently loses it (`C64`, `C128`). Normalise, but run
it as a **verify pass against the page, not a blind replace**: where the print
genuinely omits the space, the print wins (period typos stay).

## Bold lead-ins are content, not headings

Glossary-style paragraphs set their opening term in bold and continue in body
text on the same line (`**Quartz (18)** — Damit das System …`). Two failure
modes, both in 8609's `124 Wie funktioniert ein Computer?`: the bold is dropped
entirely (term arrives as plain text), or the whole line is promoted to a
heading. Wrap the bolded run in `<strong>` and keep the paragraph a paragraph —
the sibling entries show which it should be.

## Listing/prose separation inside a paragraph

A monospace program line is often glued to the prose around it:
`POKE 2088,1:POKE 2100, 252 Jetzt endlich können Sie …` is a `<pre>` line
followed by a new sentence. Split at the boundary where the typeface changes in
print, and mind that the OCR also inserts a space inside the numeric argument
(`2100, 252` for `2100,252`).

## Scan speckles read as punctuation

A speck of dirt in the left margin OCRs as a leading `.` or `'` on the line, so
a paragraph arrives as `. Die erforderliche Anzahl…` or `'Nach der
Parameterübergabe…`. It is not punctuation and must not be re-attached to the
previous sentence — delete it.

How to tell: look for the same mark at the same x-position on other lines of
the same column, where no punctuation is grammatically possible. In 8609's `67`
an identical speck sits before `durch` and before `cherten`; in `58` before
`Nach`. A genuine sentence-final period is at the END of the preceding line,
not floating at the start of the next.

## Doubled letters are one glyph split in two, not a typing slip

`DDer`, `WWichtig`, `BBrillant`, `EEprom`, `FFunktion`, `PPas`, `MO®S`,
`WWichtig`, `POKESs`, `geLlISTet`, `Rüickumschlages`, `Eiditierung` — this class
recurs across every issue and had been cleaned up by hand each time.

**Where it comes from — CORRECTED.** I first wrote that the OCR over-segments
one glyph into two candidates and emits both. That is **wrong** for the
word-initial cases. Raw tesseract reads those lines correctly; our own
`splice_dropcap()` in r010 corrupted them (see r010's rule file). It is fixed at
source. Mid-word doublings (`Programmiierung`, `Rüickumschlages`, `MO®S`) ARE
genuine tesseract misreads and remain a manual matter. Measured on 8609's block JSON: 11
occurrences, **7 of them at the very first character of a block**. That is where
the initial is largest (display type, a bold stand-first, a drop cap) and where
the first glyph has no left neighbour to constrain segmentation. A speck on the
paper does the same thing mid-word: p69 of 8608 prints `MOS 6566` with a mark on
the O, and the OCR emitted `MO®S`.

Note the same root cause produces the OPPOSITE defect too. An ornamental initial
is a separate object of a different size, so the segmenter either drops it
(`asin Ausgabe 4/86` for `Das in …`) or emits it twice (`DDer`). Both classes
cluster at paragraph starts for the same reason.

**`read_alt` is NOT a way to fix this** — I initially thought it was, and it is
not. It holds an alternative *column segmentation* of a block: `rows` (read
straight across, interleaving columns) versus `down` (column by column), plus a
`span` score. It exists on 226 of 6308 blocks (3.6%), essentially all
multi-column matter such as advertisements. The p157 block that suggested the
idea is a two-column Fujitsu ad whose `down` reading happens not to duplicate
the `D`; that is coincidence, not a per-character alternative.

A real stage-A fix would need character-level confidence or the glyph boxes,
which the block JSON does not retain. Worth knowing before anyone tries: the
data to do it properly is not currently kept.

**Until then**, r310 flags `\b([A-ZÄÖÜ])\1[a-zäöüß]{2,}` as SOFT. It is not
HARD because a legitimate population exists: command mnemonics with a
placeholder tail, e.g. 8606's `Rechten Rand setzen RRxxx`.

## `<pre>` AND ITS INNER `<code>` ARE IN SCOPE; INLINE `<code>` IS NOT (SH8607)

Two internal contradictions, both met by every sub-agent on this issue:

1. The briefing says "`<pre>` IS in scope" and "do NOT touch … `<code>`", and
   the Verification strips `<code>…</code>` — **which removes every
   `<pre><code>` listing**, and nearly all of SH8607's listings are
   `<pre><code>`. Read as: **`<pre>`, with or without an inner `<code>`, is in
   scope; inline `<code>` in prose is not.** The Verification must strip only
   inline `<code>`, i.e. `<code>` that is not inside a `<pre>`.
2. *Evidence-in-report* asks for "block-index output showing the other engine
   read the **corrected** form", which this rule's own section *EVIDENCE IS
   THE CROP, PLUS THE INDEX LINE AS A LOCATOR* says is impossible. **The
   requirement is crop-plus-locator**; agents did that and were right to.

## IN A DUMP WITH BOTH COLUMNS, THE HEX DECIDES THE GLYPH

A monitor dump prints the bytes AND their ASCII, so an ambiguous character in
the ASCII column is not a judgement call: **decode the hex.** MEASURED on SH10
148, line `$13000 47 4F 36 34 0D`: `47 4F 36 34` is `G O 6 4`, so the ASCII
column reads `GO64m` with the LETTER O, whatever the typewriter face suggests.
The bytes settle what 0/O never can.

**And the same discipline unmade an earlier protection.** Set C of 190 reported
`kplot $FFO` as a print error to preserve; the 280 crop shows `$FF0`, a ZERO.
The print error is real but it is the THREE-DIGIT ADDRESS, not the glyph — so
"protect the O" would have published a misreading as though the magazine had
set it. A glyph claim is only as good as the last person who read the pixels.

## PASS 1 — `Hard-und → Hard- und` ONLY WHERE THE CROP SHOWS THE SPACE

The example assumes the OCR lost a space after a compound hyphen. It is not
always lost: SH8607 p79 prints "Die X-und Y-Register" and p77 "im HiRes-und im
Multicolor-Modus" **closed, in the plate**. Kept as printed.

**Read the crop before splitting.** And a note for the briefer: name the
baseline keys the Verification actually reads — `r280-hyphen` and
`r280-lost-space` — or the per-agent suffixes have to be merged afterwards.
