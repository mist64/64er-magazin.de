# 170 — Transcribe `<pre>TODO</pre>` listings from the printed scan

**Applies to:** all — listings printed but not shipped on disk occur in both kinds.

**Goal:** turn every `<pre>TODO</pre>` placeholder (and the lone
`<p>TODO LISTING</p>` if any) into a verbatim transcription of the
printed listing from the magazine scan. These are listings that the
print published but the source D64 did not ship — they're "additional
listings not on disk" (Pascal, Z80 asm, MSE hex blocks, raw 6502
disassembly of in-ROM code, short BASIC snippets).

This rule fires after rule 130 (place_figures) has done its work — that
step's "emit `<pre>TODO</pre>` for unfound listings" behaviour
generates the placeholders.

## What `<pre>TODO</pre>` means

Some listings are printed in the magazine but do NOT ship as a file
on the disk — either because they're a one-shot pre-step that
produces something else, the disk omitted them for space, the print
is an assembler disassembly of an in-ROM routine, or the language is
non-C64 (Pascal, Z80 asm). Even so, rule 130 emits a `<figure>` block
with the verbatim caption and `<pre>TODO</pre>` as the body so the
gap is visible in the rendered HTML. Rule 170's job is to OCR the
printed listing into the `<pre>` body.

## A COMPLETE MSE OR CHECKSUMMER LISTING IS RECREATED AS A DISK FILE

**The disk not carrying it was a mistake, not a fact to preserve.** The
magazine printed these two formats precisely so a reader could reconstruct the
program byte for byte: a Checksummer listing carries a per-line sum, an MSE
listing a per-line checksum over its hex. A transcription that satisfies those
numbers IS the program. So it does not stay as page text — it goes into
`issues/<ID>/prg/` like any disk file, and the article references it:

| printed as | recreate | markup |
|---|---|---|
| Checksummer BASIC | `petcat -w<ver> -l <addr>` the transcription, keep the petcat text as `prg/<name>.txt` (house opener `;<name>.prg ==0801==`, plus `;version=` where the dialect is not V2) | `<pre data-filename="<name>" data-name="<Name>" data-checksummer="<1\|2\|3>"></pre>` — EMPTY; the generator tokenises the file and recomputes the sums for display |
| MSE hex | decode the hex to the binary with `tools/mse.py`, write `prg/<name>.prg` | `<pre data-filename="<name>.prg" data-name="<Name>" data-mse=mse1></pre>`, plus `data-mse-name="<PRINTED>"` where our file's name is not the one the plate's header prints |
| A **monitor dump** (TEDMON, VC-20 monitor, C64 monitor) | assemble the bytes at their printed addresses, write `prg/<name>.prg` | `<pre>` carrying the dump **as printed** — not `data-mse`, which would render MSE's row format and addresses the magazine never set |
| A dump in the **program's own format with a row sum** | same, and verify every row sum | as printed |
| **A printed program the disk HAS, differing ONLY in numbering, layout, line splits or truncation** (anything more — different statements, control flow or output — is r300 case (e) and goes to the owner) | type the PRINT into the `<pre>`; ship the DISK file as a hidden download; add a German comment giving both numberings as FACTS and claiming no rule between them | as for Checksummer BASIC. MEASURED on SH10: `xlv 3.6` numbers 1–86 on disk against 10–860 in print, `datawandler v3.5` 1–115 against 10–1150, and four printed lines (135, 315, 355, 1115) correspond by nothing — so "renumbered by ten" is false and a comment that implied it would be checkable and wrong. No Futureteufelchen: the program is identical |
| **A printed BASIC program the disk lacks** — the general row | `petcat` the transcription as above; there is nothing to compare against, so a second independent read replaces the round trip | as for Checksummer BASIC, minus `data-checksummer` where the print has no sums |

### PACKED AND UNPACKED ARE TWO PROGRAMS: PUBLISH BOTH, MSE ON THE PRINTED ONE

Owner, 2026-11-30: *"for packed vs. unpacked: have both on the page (OCR and
checksum verify the print!), html carries MSE of the one in print, and other
version is available as download, w/o MSE"*.

The magazine sometimes prints a program PACKED — lines run together, remarks
stripped, the listing shortened for the page — while the disk carries the
unpacked working copy, or the reverse. Neither is a corruption of the other
and neither is "the real one", so this is not case (d) and there is nothing to
win silently.

| | the version IN PRINT | the other version |
|---|---|---|
| where it goes | the `<pre>` in the article | `issues/<ID>/prg/`, offered as a download |
| MSE markup | **yes** — `data-mse`, with the printed per-line checksums | **no** |
| why | the printed checksums are a PROOF: the OCR reads the hex and the per-line sum proves the read, so this is the version whose every byte can be shown correct | nothing was printed for it, so MSE rows and sums rendered against it would be numbers the magazine never set |

**The reason the printed one carries the MSE is the verification, not the
precedence.** OCR and checksum together make the printed listing the one we
can prove; the disk's version arrives already correct and needs no proof, and
dressing it in MSE rows would manufacture exactly the evidence it does not
have. Same argument as the monitor-dump row above, where `data-mse` is
refused because it would render addresses the magazine never printed.

**Both are on the page, and the page ranks neither.** No Futureteufelchen —
nothing was repaired. Where the article's own prose points at one of them, say
which in a German comment as a FACT, without a rule between them, exactly as
the renumbering row does.

MEASURED on SH11/133, where the ruling was made: the printed listing is the
packed one, and the 1/87 aside quotes rows of it (`3769`, between `37E1` and
`37E9`). The disk file is unpacked, so those rows are in sequence and the
aside has nothing to act on — which is the case for publishing both rather
than choosing.

### A CHECKSUM SELECTS AMONG READINGS. IT DOES NOT CREATE ONE.

The per-line sum is what makes a transcription provable, and that tempts the
opposite use: solving for the byte that would make a failing row pass. **A
value no reader has seen is not a reading, whatever arithmetic produced it.**

MEASURED on SH11/133's packed listing, 2,272 rows, 2,270 of them proven by two
independent readings that agree AND pass the sum. Two rows did not, and they
are different cases:

- **Row `21f1`, byte 8 `?f`.** Both readers saw `5f`; the glyph is **visibly
  broken at the top**; `5f` fails the sum; of the 16 possible values exactly
  **one**, `bf`, gives the printed `9a`, and a `b` missing its upper stroke is
  what the damage looks like. **Acceptable** — damaged glyph, unique solution,
  and the damage sits where the difference between the two readings lives.
- **Row `34b1`.** Both readers agree on all eight bytes and the sum fails
  (`61` against the printed `e3`). **Three** different single-glyph changes
  would satisfy it. **The sum does not decide here**, and the only thing that
  can is the glyph: byte 6's `a3` carries a mark exactly where a `d`'s
  ascender would stand.

So the gate, in three parts, all required:

1. **the glyph is visibly damaged** — not merely inconvenient;
2. **the sum's solution is unique**, or a targeted blind re-read of that one
   glyph independently supports the candidate;
3. **the record marks the byte as sum-derived**, never as read.

**AND NAME THE OTHER HYPOTHESIS, BECAUSE IT IS OFTEN THE RIGHT ONE: the
PRINTED SUM may itself be the misprint.** It is a number on the same plate,
set by the same process, and *print errors stay as printed*. Where the glyphs
read clean and only the sum disagrees, the row ships **as read**, the sum
ships as printed, and the disagreement goes in the log — not a byte invented
to reconcile them.

**And a repair that passes the sum proves nothing.** On this listing **64
rows passed their sum under two DIFFERENT repaired readings**. Only readings
count; the sum ranks them.

### A TRANSCRIBED FILE'S NAME IS OURS; A DISK FILE'S NAME IS THE DISK'S

The corpus has `prg` names with spaces and odd punctuation — `c_ligatab b1_a`,
`etiketten.comp  `, `p_computer g_g` — because those are **the D64 directory's
own entries, preserved verbatim** (r120). A file WE create by transcribing a
printed listing has no disk entry to preserve, so it takes a clean name:
lower case, hyphens, no double spaces, and **distinct from the disk file it
sits beside**. MEASURED on SH11/133: the disk's unpacked program is
`prg/partner.prg`, so the printed packed one is `prg/partner-gepackt.prg` —
not a space, and not a `p_`/`c_` prefix, which in this corpus means a disk
name and would imply an entry that does not exist.

**AND THEN THE MSE HEADER MUST STILL READ AS THE PLATE DID.** `generate.py`
built the header `PROGRAMM : <name>` from `data-filename`, so a file of our
own naming printed a program name the magazine never used —
`PROGRAMM : PARTNER-GEPACKT` where the plate prints `PROGRAMM : PARTNER`. The
file name is ours; **the header is the plate's**. `data-mse-name` now carries
it, defaulting to `data-filename`, so only the files we invented a name for
need the attribute.

**THE SUMS, HOWEVER, STAY COMPUTED.** The rendered listing is a
reconstruction FROM THE BINARY, not a facsimile of the typography — every MSE
and Checksummer listing in this corpus has its sums recomputed for display,
by design. So where a row ships AS READ against a disagreeing printed sum
(`34b1` above), the page shows the sum our bytes make, and the disagreement
lives in the proof file, the log and the marks census. **Printing the plate's
sum beside bytes that do not make it would publish a row that fails the very
check the format exists for**, and a reader typing it in would be stopped by
it. The plate's authority is over what was printed, not over a derivation we
perform.

Two shapes SH8608 had that the rows above do not name, both of which became
`prg` files under the general row: a **DATA loader with ONE total sum** (p79,
not per-row) and an **input program with no sums at all** (p110). Neither has
a per-line gate, so each needs the second read the general row calls for.

**VC 20 BASIC loads at `$1201` with ≥8K expansion, unless the article POKEs
otherwise.** The corpus is inconsistent — SH8501 uses $1201, SH8503 and SH8505
use $1001 and $0801, SH8603's `tacco` $0801 — so take the address from the
article's own POKEs where it gives them and default to $1201 only when it does
not.

**`-l <addr>` IS THE ADDRESS THE ARTICLE'S OWN POKES SET, not `$0801`.** The
table says `-l <addr>` and left the address to be assumed, and `0801` is what
gets assumed. A program that relocates BASIC says so in its own text: SH8604's
*"POKE 43,1: POKE 44,32: POKE 8192,0: NEW"* puts the start of BASIC at
`$2001`, so the file tokenises with `-l 2001` and tokenising it at `0801`
produces a file that loads and runs wrongly while every printed checksum
still matches — the sums cover the line bytes, not the link addresses. Read
the POKEs before choosing, and put the address in the report.

**THE DISK BINARY MAY CARRY BYTES PAST THE LOADER'S END POINTER.** "Where the
listing's DATA is a known binary, the bytes equal it" (below) has to say WHICH
bytes: compare only up to the end address the loader itself declares. A disk
file is a whole number of blocks and often holds trailing bytes after that
point — they are not part of the program and their absence from the print is
not a divergence.

**Two more things prove a transcription, and the table used to list only MSE
and Checksummer.** The rule's *prove it* assumes a printed checksum, so a
format without one looked unprovable:

- **A monitor listing proves itself.** The hex bytes, the disassembly beside
  them and the contiguous address column are three readings of the same data,
  and a misread byte breaks at least one of them. It found nothing wrong on
  SH8603, which is the point — it is a proof you can state, not a hope.
- **A program's own format can carry a sum.** SH8603's `tacco` dumps at
  file−$200 with a **16-bit row sum**, which proves a transcription exactly as
  MSE's per-line checksum does. `penco` uses 25-byte rows. Read the printed
  format before assuming it has no check.

`data-checksummer` is the Checksummer VERSION the article printed — 1, 2 or 3;
the corpus carries 81, 114 and 32 of each, so all three are live. Getting it
wrong changes every displayed sum.

### THE PRINTED LAST ROW MAY BE PADDED, AND WE DO NOT REPRODUCE IT

**Owner, 2026-10-05: "print sometimes has a few more hex values and will have a
different checksum. we don't reproduce this."**

An MSE1 row is eight bytes. A program whose length is not a multiple of eight
therefore ends in a SHORT row — and the printed dump sometimes pads that last
row out to full width with whatever happened to follow the program in memory.
Because the row checksum covers the bytes in the row, **a padded row carries a
different checksum than the real one**, and both the extra bytes and the sum
are artefacts of the printing, not of the program.

The page renders from the `.prg`, which ends at the program's real last byte,
so it emits the short row and the real checksum. That is correct and it stays.
MEASURED on SH8604:

| | the file | printed |
|---|---|---|
| `freiheit.prg` | 28,678 bytes, last `$7806`, final row **6 bytes** `D3 23 EA EA EA 60`, sum `0C` | `D3 23 EA EA EA 60 3D 22` sum `69` — two bytes of padding |
| `fenster.prg` | 331 bytes, last `$9D4A`, final row **3 bytes** `4C D5 FF` | padded likewise |

This is **not** a print/disk divergence and does not go to the owner under
r300's standing ruling, because nothing about the program differs — only the
printing of its tail. **No aside, no `data-range`, no note on the page.** Log
it and move on.

It is common: **90 of SH8604's 110 `.prg` files have a short final row**, so
any issue with MSE listings will meet it.

**Consequence for the proof below, and it is not optional.** "The recomputed
sums equal every printed one" is false by construction wherever the print
padded the tail. So: verify every row but the last against the print, and
verify the last row against the FILE — its bytes must be the program's real
final bytes and its sum must be the sum of those. A last-row mismatch of
exactly this shape is the expected result, and a build that "fixes" it by
transcribing the padding has put bytes into the archive that the program does
not contain.

**Two shapes that look like this and are NOT it** — both still owner
decisions, both seen on SH8604:

- the printed row and the file row are the **same length but different
  bytes** (`b.prg`: print `… 20 10 12 0f`, file `… 20 31 FF FF`);
- the **file** is longer than the printed span rather than shorter
  (`rueckwaerts.prg` runs 2 bytes past it, ending `4C 31 EA 01 08`).

Padding adds bytes to the PRINT. Anything else is a real divergence and goes
to the owner.

### THIS PRINT IS A PROGRAM ANOTHER ISSUE ALREADY PROVED — how to use that

A reprinted program (Checksummer, MSE, a course's framework) has a transcription
that has already been proven somewhere in `issues/`. **Do not re-transcribe it,
and do not copy it either.** The method:

1. Tokenise the PRECEDENT: `petcat -w2 -l <addr>` on the earlier issue's
   `prg/<name>.txt`.
2. Check **every printed sum on THIS page** against that file. If they all
   match, this print is that program.
3. **Compare the spacing by eye.** The sums are computed over the tokenised
   bytes and a BASIC line's internal spaces are not all tokenised, so two
   files can agree on every checksum and still differ in layout. The printed
   listing is the authority for what the reader sees.

What this buys is a proof, not a shortcut: a single differing sum means this
is a *different* print of the program, and the difference goes to the owner
under r300.

**Prove it before you write it**, and say so in the report: the recomputed sums
equal every printed one, and where the listing's DATA is a known binary, the
bytes equal it. 8610's MSE-Lader satisfied all 107 printed `<nnn>`, all 86 of
its own loader sums, and its DATA bytes equal `prg/mse.prg[$0801..$0EAB]`.

**What stays inline** is what cannot be a disk file:

- a PARTIAL listing — an erratum's corrected lines (8610's `80` Listing 2 is
  lines 1390-1450 of a program printed in `Sonderheft 3/86`), a fragment quoted
  inside prose;
- a listing in no reconstructable format — a screen dump, Pascal source, an
  assembler disassembly of in-ROM code, anything with no checksums to prove.

## Cropping listing regions from the page scan

### ONE AGENT PER LISTING, BECAUSE A LONG LISTING EXHAUSTS AN IMAGE BUDGET

A listing typed from the page is read in column crops, and a long one runs to
dozens of them. **An agent has a finite image budget and a long listing can
spend all of it**, after which it cannot see the page at all and the work has
to start again in a fresh agent. MEASURED on SH10, 2026-11-15: the agent typing
`xlv 3.6` and `datawandler v3.5` — two listings of ~86 and ~115 lines, printed
un-crunched — ran out of image budget before finishing and both had to be
re-dispatched.

**So dispatch ONE agent per listing, and for a listing over about 60 printed
lines, one agent per page-range.** Carry the crop coordinates in the brief
(step 010's block index already has them, below) so the fresh agent does not
spend its budget rediscovering them. r000's image cap is the same constraint
one level up: about four images survive a turn, and `[media removed: request
limit]` arrives with no error.

### THE LINE BREAKS COME FROM THE PAGE, AND A CHARACTER COUNT IS A MAXIMUM

A 1986 listing is set to a column width, so it is tempting to treat that width
as where the lines break. **It is a ceiling and not a rule.** MEASURED on
SH10's `xlv` and `datawandler`: the print breaks EARLY, before `PRINT` and
before `THEN`, so a wrap reconstructed from a character count lands in a
different place from the page's.

**Take every wrap from the page.** Nothing in this file ever said a number, so
nobody could check the assumption that produced it — which is the defect: a
belief that is not written down cannot be wrong in public.

### THE VERIFICATION COULD NOT SEE A TRUNCATED CROP — COUNT THE PRINTED ROWS

The Verification looked for empty bodies and leftover `TODO`s. **A crop cut
short passes both**: the body is full, the markup is right, and the listing is
simply missing its last rows. MEASURED on SH10: a crop region had dropped
**~15 rows** before it was re-cut, and nothing in this block could see it.

**So compare the number of typed rows against the number of ROWS PRINTED ON THE
PAGE**, measured from cell occupancy rather than from the transcription — the
page is the authority for how many rows exist, and the transcription is the
thing under test. SH10 read **87/87 and 118/118** this way, with an independent
GLM pass agreeing apart from artefacts that were each eyed, and an underline
scan matching the disk's shifted characters exactly.

A listing that is short by its last rows is the quietest possible defect in
this chain: it renders, it tokenises, and it runs up to the point where it
stops.

Don't guess crop coordinates by trial-and-error. Step 010 already wrote the
block index; grep it for the `Listing` caption line:

```bash
# The repo venv, not bare python3 (CLAUDE.md): the step modules import
# numpy, scipy and PIL, which the system python here does not have, so as
# `python3` this check failed at the import rather than checking anything.
PY=${PYTHON:-.venv/bin/python}
OUT_DIR=$("$PY" -c 'import sys; sys.path.insert(0, "tools/img/scan2ocr/rules")
import r010_ocr_blocks as OB; print(OB.OUT_DIR)')
grep -i "listing" "$OUT_DIR/blocks/p<NNN>.txt"
# → block=22 label=body bbox=825x84+195+1955 frac=... text= Listing 1. Komprimierte ...
```

The bbox tells you the caption's column (`X`, width `W`) and
top-edge (`Y`). The listing code sits **above** the caption in the
same column. Walk preceding blocks whose x-range overlaps the
caption's x-range — the topmost is your crop's top edge. Add ~50 px
padding.

One-shot crop — **from the master, not from a PDF render**:
```bash
# The repo venv, not bare "$PY": r010_ocr_blocks imports numpy and scipy,
# which the system python does not have, so `"$PY"` makes SRC silently EMPTY
# and every crop below then fails on "/NNN.png". MEASURED on 8611.
PY=${PYTHON:-.venv/bin/python}
SRC=$("$PY" -c 'import sys; sys.path.insert(0, "tools/img/scan2ocr/rules")
import r010_ocr_blocks as OB; print(OB.SRC_DIR)')
magick "$SRC/<NNN>.png" -crop <W>x<H>+<X>+<Y> +repage /tmp/64er_<YYMM>_listing.png
```

The bbox is in the master's pixels. The master is deskewed and cut to the sheet's own traced edges (exact A4 is
the delivered PDF, not the master) and
the delivered PDF page is neither, so the two spaces differ by a rotation and an
offset — cropping these coordinates out of a `pdftoppm` render lands in the
wrong place. See r000, "page block index".

## A LOCAL OCR MODEL READS CLEAN MSE PRINT BYTE-PERFECTLY — measured

MEASURED 2026-10-01 on 8611 p59, a page of MSE hex (45 lines of
`addr : b0..b7 cs`, the last 360 bytes of `3D-CODE`). The truth is not a
judgement here: `issues/8611/prg/3d.code.prg` is the hand-transcribed,
checksum-satisfying binary, load `$4000`, so every printed line must equal the
eight bytes at that address.

| reading | lines | addresses not in the prg | byte-perfect lines | wrong bytes |
|---|---|---|---|---|
| tesseract (`ocr/out/059.txt`) | 41 | 5 | 25/36 | **28/288 = 9.72%** |
| `mlx-community/GLM-OCR-8bit`, column crops | 45 | 0 | **45/45** | **0/360 = 0.00%** |

GLM-OCR's 45 addresses are contiguous `$4a60`–`$4bc0` with no gaps and the last
line ends exactly at the binary's final byte `$4bc7`. Where tesseract read
`42360`, `cA4`, `Aad8`, `4650` and `£fO £8`, it read `4a60`, `c4`, `4ad8`,
`4b50` and `f0 f8`.

**Two conditions, both necessary.** Fed a whole dense page it degenerates into a
token loop (a run of `20 20 20…`) and it reads *across* a three-column dump,
emitting one output line per printed row rather than per listing line. Both go
away on a **single-column crop with a modest `max_tokens`**, which is what the
0.00% was measured on — and cropping the region is what this rule already does.

**AND A THIRD CONDITION: the print has to be clean MSE.** The 0.00 % above is
one page of sharp, regularly spaced MSE hex. It is not a property of the model.
MEASURED on SH8603:

| print | reading |
|---|---|
| clean MSE hex, column crop (8611 p59) | **360/360 bytes**, 0.00 % wrong |
| Penco's faint dot-matrix dump | **~86 %** of bytes right — and still ~86 % on half-row crops, so cropping harder does not rescue it |
| a two-column TEDMON dump | sometimes emits the ADDRESS column and the DATA column as two separate lists, which silently drops the pairing |

So "byte-perfect" is a claim about one kind of page. On a faint dot-matrix
dump, **one byte in seven is wrong** and the output looks entirely plausible,
which is worse than an obvious failure. Read the model's output against a
printed check — a per-line checksum, a row sum, a contiguous address column,
or the disassembly beside the hex — and where the print carries none, the
transcription is a human's.

A two-column dump that comes back as two lists is detectable: the address
column is monotonic and the data column is not, and the line counts differ
from the printed rows. Check for that shape before trusting the output.

**What this does and does not say.** It is a comparison against *tesseract*, the
chain's general OCR. It is **not** a comparison against the vision sub-agent this
rule dispatches today, which has not been scored this way. What it establishes is
that a 1.6 GB local model is a credible transcriber for this step: free, offline,
repeatable, and — because an MSE line carries its own checksum and a complete
listing must equal the `.prg` byte for byte — **self-verifying**, so a wrong byte
is caught by the rule's existing gates rather than trusted.

Run it standalone, not through the oMLX server:

```python
import mlx_vlm                                     # in ~/.omlx-07
model, processor = mlx_vlm.load("/Users/mist/omlx-models-doc/GLM-OCR-8bit")
```

**Use the API, not `python -m mlx_vlm.generate`.** MEASURED on one 2825x3995
page: through the API it bills 14,415 prompt tokens and returns correct output;
through the CLI, with no `--resize-shape` passed, the same file yields boxes in a
~1000 px space and then a token loop. That is the observation. The *cause* is not
established — the CLI's `--resize-shape` defaults to `None` and it only resizes
when set, so the likelier culprit is how it builds the prompt rather than a
downscale. Either way the API path is the one that works; do not infer from this
that the model or the quant is at fault, which is what the loop first looked like.

## Briefing for the sub-agent

The sub-agent must:

1. Crop from the graded **600 dpi master** (`SRC_DIR`), not from a PDF render:
   the bboxes in the block index are in the master's pixel space, and 600 dpi
   is more resolution than a `-r 300` render anyway — small monospace listing
   text needs every pixel.
2. For every `<pre>TODO</pre>` placeholder in `issues/<YYMM>/*.html`:
   - Read the adjacent `<figcaption>` to identify which listing + page.
   - tesseract-locate the caption's bbox in the rendered page.
     **WHERE THERE IS NO CAPTION BLOCK, locate the listing itself.** This
     step assumed every boxed listing has a caption to anchor on; SH8603's
     L1, L14 and L16–L18 have none at all, and the locator returned nothing
     for five of its boxes. Fall back to a **page overview** — a
     `-resize 25%` render of `masters600/NNN.png`, read for the box's
     position — and crop from that, which is how those five were found.
     A monospace block is also findable without any OCR: it is the region
     whose rows have near-constant ink width and no ragged right edge.
   - `magick` crop the listing region above (or beside) the caption
     with ~50px padding.
   - Dispatch a **sub-sub-agent** to OCR the crop and return the text.
     The sub-sub-agent gets: crop path, language (BASIC / Pascal /
     6502 asm / MSE hex), the anti-memory rule, the verbatim-typo
     rule.
   - Splice the OCR text into the `<pre>` via the shell `head + cat +
     tail` pattern (NOT the Edit tool — multi-line code retyped via
     Edit is a memory write, forbidden).
3. Also resolve any `<p>TODO LISTING</p>` (the rule 060 markdown→html
   conversion sometimes emits this as a paragraph placeholder for
   inline declarations) — replace with an unwrapped `<pre>` block if
   the printed text is short and uncaptioned, or with a
   `<figure>`-wrapped one if it has a Listing N caption.
4. Beautify touched files — **skippable with a LOG.md line when `npx` cannot
   download the package, as it was refused on SH10 (2026-11-15); the
   formatting is cosmetic and the HTML is valid without it** —
   (`npx --yes js-beautify --type html
   --indent-size 4 --wrap-line-length 0 --replace`). **Verify
   beautify did not collapse `<pre>` content** — it shouldn't, but
   double-check.
5. **Do not commit.** Return a per-listing table: file, listing
   number, language, line count, source page, any `[ILLEGIBLE]`
   lines, any unfilled placeholders.

Critical preservation rules (per anti-memory + verbatim-typo
principle):
- Preserve exact whitespace, indentation, column alignment, line
  numbers as printed.
- Preserve old German spelling (`daß`, `muß`, `ß`).
- Preserve printed typos verbatim (`einstellungsjahr` vs
  `einstelljahr` inconsistencies, missing commas in floats, mixed
  case opcode bytes, `>91 AND <64` impossible logical conditions).
- Preserve BASIC checksummer brackets (`<238>`, `<004>`) on Checksummer
  listings — **and then USE them: a checksummed listing can be PROVEN, and
  proving it is mandatory.** The magazine printed those numbers so a reader
  could find a typo; they do the same for a transcription, and they are the
  only check in this rule that does not depend on someone's eyes.

  ```bash
  # BASIC: tokenise the transcription, recompute, compare to the print.
  # -w2 for V2, -w3 for BASIC 3.5 (C16/Plus4), -w70 for the C128 -- the
  # WRONG dialect gives wrong sums, so a mismatch may be the dialect, not
  # the transcription (see r120's round-trip check).
  petcat -w2 -l 0801 -o /<scratch>/l.prg -- /<scratch>/l.pet
  .venv/bin/python -c "from tools import checksummer; ..."   # v3 per line
  # MSE hex: every line carries its own checksum byte
  .venv/bin/python -c "from tools import mse; ..."
  ```

  MEASURED on 8610, where all three printed listings proved out:

  | listing | proof |
  |---|---|
  | `76` Listing 2, the MSE-Lader (107 lines) | all 107 printed `<nnn>` reproduced, all 86 of the loader's own line sums, and its DATA bytes equal `prg/mse.prg[$0801..$0EAB]` |
  | `80` Listing 1, the Viza.Key erratum (MSE1 hex) | all five line checksums recomputed, and the assembled bytes are identical to 8609's disk `viza.key.prg` |
  | `80` Listing 2, the Matrix-Editor erratum | all seven printed values reproduced under `-w3` (BASIC 3.5) |

  **The checksum does not only verify — it DECIDES.** A C64 graphic character
  is a glyph a human cannot reliably name from a scan: on 8610's Matrix-Editor
  the sums settled `CBM-@` in line 1410, `CBM-T` in 1420, ten `SHIFT-*` runs
  and a `SHIFT--`, none of which the eye could have called. Where a listing
  carries checksums, transcribe, compute, and let the arithmetic pick the
  character — then say in the report which lines the checker confirmed.

  A listing with NO printed checksums (a screen dump, a Pascal fragment) has no
  such proof: say so, and fall back to a second independent read.

  ### WHICH DIRECTION: read the print, or generate from the disk?

  **The checksums decide that too.** Both directions end in the same
  comparison — a computed sum against the printed sum — but they test
  different claims, and only one of them is the claim you need:

  | | tests | |
  |---|---|---|
  | read the print, then compute | *did I read the printed bytes correctly?* | no proof the disk matches |
  | generate from the disk, then check every printed sum | ***are the disk's bytes the printed bytes?*** | the stronger claim |

  So where the page carries checksums, **generating the lines from `prg/` and
  then verifying every printed checksum against them is sound, and better than
  reading hex by eye** — a human cannot match an arithmetic gate over a
  hundred lines of hex. 8611's 89 was done this way: 132 MSE lines, every
  printed checksum recomputed from the disk bytes, every one equal.

  Two conditions, and they are what make it not circular:

  1. **The printed checksums must be read from the PAGE, independently.**
     Generate the bytes if you like; never generate the sums you are checking
     them against. That is the whole proof.
  2. **A visual pass over the crops is then a sanity check, not the
     evidence** — and say so in the report. A reader primed by a generated
     line sees what it says, which is exactly why the arithmetic has to be
     the thing that decides. 8611 raised this against its own method, which
     is the right instinct; the answer is that the checksum does not care
     what you looked at.

  With NO checksums on the page, generate-first is unsafe for precisely the
  reason 8611 feared: there is nothing independent to catch a disk-print
  divergence, and the eye confirms what it was shown. Read first, twice.
- **NEVER fabricate the `<figcaption>`.** The caption belongs to the
  print, not to you. Transcribe it verbatim from step 010's block index
  or a 600 dpi scan crop (the PDF text layer is void, see r000); if you cannot read it, leave a bare `Listing N.` (no
  title) and flag it — do not compose a plausible descriptive title.
  A made-up caption is a defect even when it reads plausibly. Equally,
  do not delete a genuine caption as "invented" without a scan check:
  8608/142 `Listing 1. Laufzeit-Testschleife in »C«` IS printed in
  bold on p145, so it is correct, not a fabrication.
- Preserve assembler comment columns and semicolons.
- Pascal `:=`, `BEGIN`/`END`, `THEN`/`ELSE`, `ARRAY [n..m] OF`
  exactly.

## An unreadable PETSCII glyph is never guessed and never `[ILLEGIBLE]`

**Name the crop `<article-page>-l<N>.png`** — the `l` for listing, the number
the printed Listing number: SH8602's `20-l6.png`, SH8606's `114-l2.png`. Write
the worklist row that way every time, so r150 and the owner and this rule's
Verification are all talking about the same file.

A reverse or graphic PETSCII character in a listing that has **no checksum** to
verify against cannot be named from the scan with any confidence, and a wrong
guess ships looking exactly as certain as a right one.

**The listing is cropped from the page and placed as an image** (see r150), and
owner-crop-wins replaces the transcription. Never name the glyph by hand, and
never ship an `[ILLEGIBLE]` marker: a reader cannot type either.

> **BUT RUN r150's THREE QUESTIONS BEFORE WRITING THAT WORKLIST ROW** — see
> r150, *BEFORE A LISTING OR A TABLE GOES ON THE CROP WORKLIST, ASK WHETHER
> THE CHAIN CAN PRODUCE IT*. **`ls issues/<ID>/prg/` first.** A listing whose
> program is on the disk is TYPED from the disk with the printed differences
> applied; its control codes are named from the magazine's own table
> (`tools/checksummer.py`) and its shifted letters take the `<u>` convention
> (8610/80). Only a screen or a printout that no source reproduces is cropped.
>
> MEASURED on SH8606, 2026-10-17: `114-l2`, Grafik 2000's Listing 2, went on
> the worklist from the sentence above. `titel.prg` was on the disk the whole
> time and is named in the `binary_download` two lines below the `TODO` — which
> this rule's own Verification had been reporting as DEFERRED for seven days.
> The owner declined to cut it: *"it's a listing, isnt it on the disk? cant you
> type?"*



MEASURED on SH8602: 39 such glyphs across articles 20, 39 and 152. The build
first marked them `[ILLEGIBLE]`; the owner's ruling (2026-10-04) replaced all
39 with five whole-listing crops plus four box crops, and the issue shipped
with zero markers.

## Verification

```bash
# The repo venv, not bare python3 (CLAUDE.md): the step modules import
# numpy, scipy and PIL, which the system python here does not have, so as
# `python3` this check failed at the import rather than checking anything.
PY=${PYTHON:-.venv/bin/python}
dir=issues/<YYMM>

# 1. no <pre>TODO</pre> left
grep -l '<pre>TODO</pre>' "$dir"/*.html && echo "  FAIL: <pre>TODO</pre> survived"

# 2. no <p>TODO LISTING</p> left
grep -l '<p>TODO LISTING</p>' "$dir"/*.html && echo "  FAIL: TODO LISTING survived"

# 2a. A WHOLE-LISTING CROP NOT CUT YET IS NOT A FAILURE -- it waits on the
#     owner's crops,
#     exactly as r200 says of its banner.  An unreadable PETSCII glyph sends the
#     listing to r150's crop worklist as `<article-page>-l<N>.png`, and the crop
#     arrives with the rest of the cut figures -- so checks 1 and 3 report the placeholder on every run
#     until the owner delivers it, with nothing in the rule saying that is the
#     expected state.  On SH8606 it is Grafik 2000's Listing 2 (p120, a screen
#     printout with reverse-video glyphs and no checksums) waiting on `114-l2.png`.
#     So: list every such listing BY NAME in LOG.md, treat checks 1 and 3 as
#     DEFERRED for exactly those figures, and re-run both once the crop is placed.

# 3. every <figcaption>Listing N…</figcaption> has a non-empty <pre>
#    body before it (filled, not the placeholder)
"$PY" -c "$(cat <<'PY'
import os, re, sys
d = sys.argv[1]
bad = 0
for f in sorted(os.listdir(d)):
    if not f.endswith('.html'): continue
    s = open(os.path.join(d, f)).read()
    # for each <figure> with a Listing figcaption, ensure the <pre>
    # body is not empty / not "TODO"
    for m in re.finditer(r'<figure[^>]*>(.*?)</figure>', s, re.DOTALL):
        body = m.group(1)
        if not re.search(r'<figcaption>Listing\s+\d+', body): continue
        pre_m = re.search(r'(<pre[^>]*>)(.*?)</pre>', body, re.DOTALL)
        if pre_m:
            # A <pre data-filename=…> is EMPTY BY DESIGN: generate.py fills it
            # from prg/ at build time. Without this the check fails on every
            # issue that has disk listings at all -- 35 times on 8611 -- which
            # is the r040 all-zero case again: a check that reports the normal
            # state as a fault gets ignored, and then it is not a check.
            # ...BUT AN EMPTY <pre> MUST NAME A FILE THAT EXISTS.  Skipping
            # the data-filename case outright meant a missing prg/<name>.txt
            # passed this check in silence (8702) and surfaced only at the end
            # gate, as a KeyError out of generate.py's listings_bin lookup --
            # the one place nobody is looking for a transcription defect.
            # generate.py keys a .txt by its BASENAME and a binary by its full
            # filename, so the name resolves to prg/<name>.txt, prg/<name> or
            # prg/<name>.prg; anything else is a listing that will render
            # empty or stop the build.
            if 'data-filename' in pre_m.group(1):
                fn = re.search(r'data-filename="([^"]*)"', pre_m.group(1)).group(1)
                if not any(os.path.exists(os.path.join(d, 'prg', c))
                           for c in (fn + '.txt', fn, fn + '.prg')):
                    print(f"  {f}: data-filename={fn!r} names no file in prg/")
                    bad += 1
                continue
            inner = pre_m.group(2).strip()
            if inner in ('', 'TODO'):
                print(f"  empty Listing pre in {f}"); bad += 1
sys.exit(1 if bad else 0)
PY
)" "$dir"

# 3b. THE EVIDENCE THIS STEP EXISTS FOR: rows, and the sums it claims.
#     r170 recreates a listing from the PAGE, and its Verification checked
#     only that the <pre> was not empty -- neither the number of rows against
#     the print nor a single checksum, which is the whole content of the claim
#     (8702).  Nothing here can read the page, so this prints the evidence to
#     compare against it, in the rule's own "no verifier output, no claimed
#     action" style: paste it into the report beside the printed listing.
"$PY" - "$dir" <<'PY'
import os, re, sys
d = sys.argv[1]
# generate.py PARSES sys.argv AT IMPORT (CONFIG = parse_cli_into_config(),
# generate.py:185), so importing it for petcat2prg with the issue path still
# on argv dies in argparse: "invalid choice: 'issues/8702'".  Take the
# argument first, then hand argparse a valid one.
sys.argv = [sys.argv[0], "local"]
sys.path.insert(0, os.getcwd())
from tools import checksummer                      # the generator's own module
from generate import petcat2prg
for f in sorted(os.listdir(d)):
    if not f.endswith('.html'): continue
    s = open(os.path.join(d, f), encoding='utf-8').read()
    for m in re.finditer(r'<pre([^>]*)>', s):
        at = m.group(1)
        fn = re.search(r'data-filename="([^"]*)"', at)
        if not fn: continue
        txt = os.path.join(d, 'prg', fn.group(1) + '.txt')
        if not os.path.exists(txt): continue        # a binary listing: check 3
        rows = [l for l in open(txt, encoding='latin-1').read().splitlines()
                if l.strip() and not l.lstrip().startswith(';')]
        cs = re.search(r'data-checksummer="(\d)"', at)
        out = f"  {fn.group(1)}: {len(rows)} rows"
        if cs:
            blob, ver = petcat2prg(open(txt, encoding='latin-1').read())
            # parse() -> [(line number, text, sum), ...]
            sums = checksummer.parse(blob, int(cs.group(1)), ver)
            ends = [(r[0], r[-1]) for r in (sums[:1] + sums[-1:])]
            out += f", V{cs.group(1)} first/last line+sum: {ends}"
        print(out)
PY

# 4. spot-check: every transcribed BASIC listing has line numbers at
#    the start of MOST lines. A block that is CLEARLY BASIC (a majority
#    of lines already start with a line number) but where a sizeable
#    minority don't is the signal that OCR ate some line-number
#    prefixes — flag it. Pure-asm / Pascal blocks (0% digit-starts)
#    are NOT BASIC and are correctly left unflagged.
"$PY" -c "$(cat <<'PY'
import os, re, sys
d = sys.argv[1]
for f in sorted(os.listdir(d)):
    if not f.endswith('.html'): continue
    s = open(os.path.join(d, f)).read()
    for m in re.finditer(r'<pre[^>]*>(.*?)</pre>', s, re.DOTALL):
        body = m.group(1)
        if not body.strip(): continue
        lines = [l for l in body.splitlines() if l.strip()]
        if len(lines) < 10: continue
        digit_starts = sum(1 for l in lines if re.match(r'\s*\d', l))
        frac = digit_starts / len(lines)
        # 0% → not BASIC (asm/Pascal), fine. >=60% → healthy BASIC.
        # Between: looks like BASIC with some numbers eaten by OCR.
        # ONE LANGUAGE PER <pre> IS AN ASSUMPTION, AND THE PRINT BREAKS IT.
        # SH8603's C16 course prints "Basic:" and a TEDMON monitor listing in
        # ONE box: L9 has 9 digit-led lines of 30 and L11 1 of 10, so this
        # fires by construction on a box that is correct.  Where the <pre>
        # carries two languages, the mixed fraction is the expected reading.
        # A box like that is split by a blank line and a label in the print --
        # look for a line matching ^(Basic|Assembler|Monitor|Maschinen\w*):
        # and, if there is one, say so rather than flagging the fraction.
        mixed = re.search(r'(?mi)^\s*(basic|assembler|monitor|maschinen\w*)\s*:',
                          re.sub(r'<[^>]+>', '', body))
        if 0 < frac < 0.6 and mixed:
            print(f"  look {f}: <pre> mixes languages "
                  f"({mixed.group(1)}: label present), "
                  f"{digit_starts}/{len(lines)} digit-led -- expected")
        elif 0 < frac < 0.6:
            print(f"  {f}: <pre> looks like BASIC but only "
                  f"{digit_starts}/{len(lines)} lines start with a digit "
                  f"— OCR may have eaten line numbers")
PY
)" "$dir"
```

## THE COMMANDS, AS RUN — 8702, 2026-11-17

The Evidence-in-report section below asks for "the first and last 2 lines of
the splice output" and this rule named a head/cat/tail splice without ever
giving one. Here is the whole method as it was actually run, on an issue with
two recreated listings. Read the traps first: both of them fail SILENTLY.

**There was no OCR call.** Both listings were typed BY EYE from a 600 dpi crop.
Step 010's block index only located the boxes. That is the method for a
listing: tesseract on column-aligned code invents plausible digits, and a
plausible digit in a BASIC line is a defect no checksum catches until it does.

```bash
M=~/DNB/<ID>/tmp/masters600 ; S=<scratch>
# 1. LOCATE the box.  grep the page's own block index first --
cd ~/DNB/<ID>/tmp/ocr/out/blocks; grep -i "listing 14\|zsatz" p05*.txt
#    -- and when it is not there, look on the NEIGHBOURING pages' indexes.
#    8702's t3 is not in p091's blocks at all: it sits in p093 block 10, in a
#    box shared with another listing.  A listing printed across a spread
#    belongs to whichever page's analysis found the box, not to the page the
#    article starts on.
magick $M/093.png -crop 4466x2496+96+972 +repage -resize 30% $S/093-overview.png

# 2. CROP, GENEROUSLY.  First try, 1350x520: it cut the sum column and every
#    row from c260 on -- and nothing downstream could have told.  Used:
magick $M/093.png -crop 1500x800+3080+2500 +repage -resize 80% $S/91-l2.png
#    BEFORE typing a line, check the crop holds the header line AND the last
#    printed row AND the sum column.  A crop that is too small does not fail;
#    it produces a shorter listing that passes every check in this file.

# 3. TYPE the listing into prg/<name>.txt with the house opener, and type the
#    printed sums into a second file, from the page ONLY -- never from the
#    tokenised output, which would be the same number twice.
# 4. TOKENISE and PROVE:
petcat -w2 -l 0801 -o $S/zg.prg -- $S/zsatz-generator.txt
.venv/bin/python - <<'PY'
import sys; sys.path.insert(0, '.')
from tools import checksummer
b = open('<S>/zg.prg','rb').read()
pr = {int(l.split()[0]): int(l.split()[1]) for l in open('<S>/printed_sums.txt')}
for ln, content, cs in checksummer.parse(b, 3, '2'):
    print(ln, cs, pr.get(ln), 'OK' if cs == pr.get(ln) else 'MISMATCH')
PY
```

**PROVE THE VERSION BY ELIMINATION, NOT FROM THE CAPTION.** Run the comparison
for 1, 2 AND 3. On 8702's ZSATZ-GENERATOR the result is **0 / 0 / 19** — the
right version matches every row and the wrong ones match nothing. That spread
is what makes the 19 matches evidence: a single version that "works" could be
a coincidence of one or two sums, and the caption can be misread.

### Placing it: an empty body needs no splice, and the splice has a trap

A recreated BASIC listing's `<pre>` is EMPTY — the generator renders it from
`prg/<name>.txt` — so placing it is one line, anchored on a line number you
looked up:

```bash
grep -n -B8 -A6 '<pre>TODO' *.html          # -> 50:197, 91:175
sed -i '' '197s|<pre>TODO</pre>|<pre data-filename="zsatz-generator" data-name="ZSATZ-GENERATOR" data-checksummer="3"></pre>|' "50 Trickfilme mit dem C 64.html"
```

An INLINE listing (an MSE excerpt, a monitor dump: text that goes into the
HTML itself) is the only case that needs the splice, and 8702 found two faults
in the obvious form of it:

```bash
# WHAT FAILED, and how it failed:
n=175; { head -n $((n-1)) "$F"; printf '            <pre>'; \
         head -c -0 $S/t3.txt | sed '$ s/$/<\/pre>/'; \
         tail -n +$((n+1)) "$F"; } > $S/f.html && mv $S/f.html "$F"
```

- **`head -c -0` is not portable.** BSD/macOS `head` answers `illegal byte
  count -- -0`. GNU accepts it. Nothing in this chain needs `head -c` at all.
- **A `{ … }` group's exit status is its LAST command's**, so the failing
  piece in the middle did not stop the `&& mv`: the file was replaced by one
  with an unclosed `<pre>` and the anchor line gone. **A splice that half-runs
  destroys the line it was anchored on**, which is worse than not running.

The portable form: close the block with `sed`, guard the anchor BEFORE
writing, and chain every piece so nothing can reach the `mv` after a failure.

```bash
set -o pipefail
n=175; F="91 ….html"
sed -n ${n}p "$F" | grep -q '<pre>' || exit 1          # the anchor is where you think
{ head -n $((n-1)) "$F" &&
  printf '            <pre>' &&
  sed '$ s/$/<\/pre>/' $S/t3.txt &&
  sed -n ${n}p "$F" | sed 's/^ *<pre>//' &&
  tail -n +$((n+1)) "$F"; } > $S/f.html && mv $S/f.html "$F"
```

And prove an inline MSE excerpt the same way as a BASIC one: recompute each
row's sum from the disk binary at that address and compare with the page.
8702's t3 — six printed rows of a 125-row program — came back `sum ok disk ok`
on all six.

## Evidence-in-report requirement

A previous sub-agent on a different rule claimed verification it never
ran (the `internsiv` OCR regression). To make that failure mode
impossible here, every `<pre>TODO</pre>` the sub-agent transcribes
must be backed by **runnable verifier evidence pasted verbatim into
the report**:

- For each transcribed listing, paste the crop path used
  (the master page + the bbox from `<OUT_DIR>/blocks/p<NNN>.txt`) so the orchestrator can re-open the same
  image and spot-check 2-3 lines against what landed in the `<pre>`.
- For each listing, paste the first and last 2 lines of the splice
  output (the lines that anchor the OCR to a specific position in the
  print) so the orchestrator can confirm no header or trailer was
  silently dropped.
- For each `[ILLEGIBLE]` marker, paste the line number in the print
  and a one-line reason ("smudge across columns at line 47").
- For each unfilled placeholder, paste the page number and a one-line
  reason it could not be located.

**No verifier output, no claimed transcription.** A listing reported
without the crop path + first/last line evidence is treated as
un-applied; the orchestrator will re-dispatch. "Trust me, I OCR'd it"
is never acceptable — multi-line code retyped from memory is the
canonical anti-memory violation.

## Notes / lessons

- The 8607 sweep transcribed 9 placeholders across 4 articles
  (36 Modem, 79 T&T Profis, 85 C128 Reise, 136 Pascal-Kurs). Pascal
  is the most common "not on disk" language in any issue — the disk
  format is C64-specific, so non-C64 source code never ships.
- Watch out for the `<p>TODO LISTING</p>` pattern (single paragraph
  placeholder) vs. the rule 130 `<figure><pre>TODO</pre>` pattern
  (full figure wrapper). They're emitted by different upstream
  steps and resolve to different shapes.
- `js-beautify` is well-behaved with `<pre>` by default but worth
  checking once after the run.
- **300 dpi is the right target resolution for listing OCR — and it is
  reached by REDUCING the 600 dpi master, not by finding a 300 dpi scan.**
  This note used to contrast it with "the 150 dpi figure-placement scans",
  which no longer exist in the chain: since 005 there is one page artefact,
  `<tmp>/masters600/NNN.png` at 600 dpi, and the only 150 dpi images are the
  skew thumbs. Crop the listing out of the master and halve it — which is
  exactly what r010 does for its own OCR (`SCALE`, tesseract's sweet spot:
  below it small type falls apart, above it the halftone screen starts
  aliasing into the binarizer).
- The "Listing N body references without a `<figure>`" check this
  step's sub-agent can produce is useful follow-up data — sometimes
  the OCR pipeline dropped a whole listing, not just left a TODO
  placeholder.

## Listing captions: the MSE cross-reference STAYS. This section said drop it

```
Listing. Das Programm »fsd64.obj« bitte mit dem »MSE« abtippen. Hinweise siehe Seite 51
Listing 2. Demoprogramm zu »Shrinksprite«. Bitte die Eingabehinweise auf Seite 51 beachten.
Listing »Copy 1520« geben Sie bitte mit dem MSE (siehe Seite 51) ein
```

**These are kept, verbatim, page number and all.** This section used to say
"keep the instruction, drop the page pointer", on the reasoning that page 51
"does not exist as such in the HTML". That reasoning is wrong twice: the issue
IS published as a PDF with that page in it and as an article covering it, and
more importantly the owner ruled the opposite case explicitly.

Owner, 8612 review, 2026-10-03, on a paragraph that is ONLY a pointer: *"dont
add this to the HTML! ever! … it's a hint for you where to continue only!"* —
**and in the same breath, kept "page references that are the AUTHOR writing to
the reader inside prose", his example being `beachten Sie bitte die
Eingabehinweise auf Seite 78`.** That sentence is from 8612 itself, the issue
he was reviewing, and its four Eingabehinweise captions survived that review
and are in the published file today.

MEASURED: **147 figcaptions in the corpus end with an "Eingabehinweise … auf
Seite N" sentence**, across more than twenty issues, including 8611, 8612,
8701, SH09 and SH10. 8702 dropped two on the strength of this section and stood
alone against its own neighbours; its builder noticed the discrepancy and
asked, which is the only reason this was caught.

**The test is what is lost when the sentence goes.** Remove `Fortsetzung auf
Seite 97` and nothing is lost — the continuation is the next element on the
page. Remove `Beachten Sie bitte die Eingabehinweise auf Seite 78` and the
reader is no longer told that MSE input instructions exist, or where to find
them. The first is the layout talking to a print reader; the second is the
author talking to any reader. Captions are verbatim (r130), so it stays as
printed, trailing period and all.

What IS dropped is a pointer that is the WHOLE sentence: standalone
continuation pointers in the body — `Listing und
Beschreibung ab Seite 54`, `Fortsetzung auf Seite …` — these are layout
navigation and are omitted entirely.

**A continuation caption can carry real content, and then only the pointer
goes.** A listing running over two pages is captioned twice, and the second
one — "… (Schluß)" — sometimes adds an instruction sentence that appears
nowhere else. Drop `(Schluß)` and the CONTINUATION pointer — `(Fortsetzung auf
Seite 97)`, which is navigation and nothing else — keep the sentence, keep any
Eingabehinweise reference it carries, and fold it into the ONE `<figcaption>`
the one listing gets (r130, *a caption
repeated on every page*).