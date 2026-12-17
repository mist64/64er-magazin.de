# 000 — Orchestration: how to execute every other rule in this dir

**Applies to:** all — the meta-rule itself; it defines the `Applies to:` contract below and is read at the start of every issue of either kind.

**Goal:** define the meta-process that every numbered rule in this
directory is run under. Read this once at the start of an issue build;
re-read whenever a new agent or session takes over.

## BEFORE ANYTHING ELSE: name the issue

Every step imports one name for the issue being built, from `r000_issue.py`. It
has **no default**, so nothing runs until you set it:

```bash
echo 8612 > tools/img/scan2ocr/rules/ISSUE.txt     # one line, the issue id
```

`ISSUE.txt` is git-ignored: which issue a working tree is building is a local
fact. `ISSUE=8612` in the environment overrides it for a single run.

It used to be a hardcoded string in `r000_issue.py` that each issue had to
remember to edit, and **forgetting did not crash** -- every step read the
previous issue's descriptor and wrote the new issue's pages into the finished
issue's directories, on top of published work, silently. A build that cannot say
which issue it is now stops and tells you how to say so.

### TWO ISSUES AT ONCE: `ISSUE.txt` IS A SINGLE SHARED RESOURCE — EMPTY IT

One working tree, one `ISSUE.txt`. Two builds running in parallel share it, and
the failure it was invented to prevent comes straight back: **a step run without
the environment variable falls back to the file and silently builds the OTHER
issue** -- into its `<tmp>`, over its masters, into its `issues/<ID>/`.

MEASURED, all four cases:

| `ISSUE` in env | `ISSUE.txt` | what the chain builds |
|---|---|---|
| `SH8606` | `SH8608` | `SH8606` -- the environment wins |
| *(unset)* | `SH8608` | **`SH8608`** -- the silent wrong-issue build |
| *(unset)* | *(empty)* | **refuses**, and says how to set it |
| `SH8606` | *(empty)* | `SH8606` |

So for a parallel build:

1. **EMPTY `ISSUE.txt`** -- `: > tools/img/scan2ocr/rules/ISSUE.txt`. It is
   git-ignored, so this costs nothing and commits nothing.
2. **Every builder exports `ISSUE` in every shell it uses**, and passes it
   explicitly to any sub-agent or background job it starts. A sub-process that
   does not inherit the export is exactly the case row 2 describes.
3. **Nobody writes `ISSUE.txt` while another build is live.** Setting it to
   your own issue is the dangerous move, not the helpful one: it makes YOUR
   build work and converts the other builder's forgotten export from a loud
   refusal into a silent wrong-issue write.

The point of the empty file is that it turns the undetectable failure into an
immediate one. A single build can still use `ISSUE.txt` normally; it is only
shared concurrency that makes it a hazard.

The build pipeline is a chain of substantive, sometimes editorial
transformations. It has **two kinds of step**, and they are run differently:

- **Program steps** (010, 020, 030) are code that runs to completion:
  `tools/img/scan2ocr`, scan -> per-page corpus -> one consolidated `.md`.
  The orchestrator **runs them itself**, checks the exit status, and runs the
  step's Verification block. There is nothing to dispatch: the judgement inside
  them is already a model call the program makes per page.
- **Editorial steps** (040 onward) are prose specs applied to the HTML. These
  are the ones dispatched to a sub-agent, per the rule below.

Both kinds carry a mandatory Verification block. The dispatch rule below applies
to editorial steps; for a program step, "verify the sub-agent's work" becomes
"verify the program's output".

Numbers go in **tens**, zero-padded to three digits so they sort lexically.
Tens so a step can be inserted forever without renumbering a single reference --
which is exactly what `9b` and the missing `23` were symptoms of.

Running the editorial steps in-line in the main conversation thread is the wrong
shape: each one chews up context the user is paying for, and it skips the second
pair of eyes the verification block in each rule was designed to provide.

## THE FILES ARE THE DELIVERABLE, not the issue

An issue is published once. These files are read by every agent that builds
every issue after it, so **the point of a build is not that the agent working
it learns something — it is that this directory learns it.** The next agent
should need less help than the last one, and the run after that less again.

Two habits follow, and they are not optional.

**Write the rule BEFORE you send the correction.** When a run goes wrong and
someone supervising it works out why, the fix belongs in the `.md` first and
the message to the runner is then a pointer: *"pull, read r005 §the gate"*.
A correction delivered as prose in a message teaches one agent and evaporates.
8611's supervisor caught itself doing exactly that and had to go back.

**Record what was DISPROVED, not only what was true.** A plausible wrong
hypothesis costs the next agent the same cycle it cost this one, and nothing
in a rule warns them off it unless someone writes it down. `r005_masters_spread.md`
now carries "the thumb pool is not too smooth — measured, 2-6 levels" and "if
joint clamp is ~95 % then `W` is not the defect" for precisely that reason:
both were reasonable, both were wrong, both cost a cycle.

The test of a rule is not whether it is true. It is whether an agent who has
never seen this issue can act on it without asking.

## `Applies to:` — the issue-kind contract

Not every step exists for every issue. A **monthly** (`8609`) carries a
Leserforum and gets errata columns; a **Sonderheft** (`SH8601`) is one theme
end to end, with its own table-of-contents categories and none of the monthly's
recurring rubrics. Steps written for one and run against the other used to be
"skipped", which is indistinguishable in the record from a step nobody got to.

So **every `rNNN_*.md` in this directory carries an `Applies to:` line in its
header**, on its own line immediately under the H1 and before `**Goal:**`:

```
# 220 — Fill `64er.index_category` / `64er.index_title` from the annual CSV

**Applies to:** all — a monthly takes the annual Jahresinhaltsverzeichnis
CSV; a Sonderheft takes `Gesamtinhaltsverzeichnis Sonderhefte.csv`, keyed
`N/YY` in column 3 (`SH8602` → `2/86`). RE-CLASSIFIED 2026-10-03: the old
`monthly` rested on "no Sonderheft has a row in any of them", which is true
of the ANNUAL CSVs and ruled out one file rather than the input. SH8601
shipped with no index metadata as a result.

**Goal:** …
```

The value is exactly one of `all`, `monthly`, `sonderheft`, optionally followed
by ` — ` and the one-line reason. Machine-readable:

```bash
# -m1: the header line is the first hit in every file, so the illustrative
# examples further down THIS file do not pollute the listing.
grep -m1 -H '^\*\*Applies to:\*\*' tools/img/scan2ocr/rules/r[0-9][0-9][0-9]_*.md
```

The issue's kind comes from **`issues/<ID>/issue.json`**, field `kind`, loaded by
`r000_issue.py`. Never from the issue id, never from the directory name, never
from the orchestrator's memory of what this issue is.

### A kind mismatch is a RECORDED OUTCOME, never a silent skip

When the rule's `Applies to:` value is neither `all` nor the issue's `kind`, the
orchestrator does **not** dispatch it — and does **not** just move on. It writes
the outcome into `issues/<ID>/LOG.md`, in the same place and shape every other
step's result goes, before advancing to the next number:

```markdown
## Step 240 (rubric_banners) — not applicable — kind

Rule header: `Applies to: monthly`. `issues/SH8601/issue.json` → `"kind": "sonderheft"`.
Evidence: SH8601's `92 Bücher zum C 128.html` carries no `92-0.png`, and the
issue has no Editorial/Vorwort or Fehlerteufelchen article at all.
No files touched.
```

**The evidence must rule out the INPUT, not one file.** This example used to be
step 220, with `grep -c '^SH8601,' Jahresinhaltsverzeichnis 1986.csv` → 0 as
its evidence. That grep is true and the conclusion was wrong: a Sonderheft's
index lives in `Gesamtinhaltsverzeichnis Sonderhefte.csv`, keyed `N/YY`, so
220 applies to both kinds and has been re-classified. SH8601 shipped with no
index metadata because this example taught the skip. Before writing
`not applicable — kind`, ask what the input for THIS kind would be, and show
that it does not exist.

**AND "NOBODY DOES X" IS VOID EVIDENCE WHEN THIS RULE IS WHY.** r200's header
read *"`grep -l 'article class="qa"' issues/SH85*/*.html` finds zero files"* —
true, and circular: no Sonderheft carried `class="qa"` BECAUSE that header told
every Sonderheft build to skip the step. An absence the rule itself caused is
not a finding about the magazine. Ask what would have had to happen for the
evidence to come back non-empty; if the answer is "a build would have had to
ignore this header", the line proves nothing.

**WHEN A RULE'S HEADER AND ITS BODY DISAGREE, THE HEADER IS WRONG UNTIL SHOWN
OTHERWISE — and the header is what gets read first.** That is the general
defect behind SH8605's r200 stop, and it is worse than either half alone.
r200's header said `monthly`; its body said the Q&A shape *"is the project's
shape for ANY reader-question article"* and even warned that such an article
*"can pass the whole chain unrestructured"*. A build that trusts the header
never reaches the warning. SH8605's `155 Fragen & Antworten` is a
reader-question article that the printed Inhalt files under a band named
Leserforum, and it was the builder stopping at the header — as this section
requires — that surfaced the contradiction. When you find one, fix the header
in the same commit; do not run the step "because the body says so" and do not
skip it "because the header says so".

Three things are mandatory in that entry and all three are checkable:

1. **The literal phrase `not applicable — kind`** in the heading, so the whole
   chain's dispositions can be counted with one grep. Any other wording
   ("skipped", "N/A", "does not apply") is a defect — it makes the audit trail
   ungreppable.
2. **Both sides of the comparison, quoted**: the rule's `Applies to:` value and
   the descriptor's `kind`. A reader must be able to re-derive the decision
   without opening either file.
3. **One line of positive evidence that the step really had nothing to do** —
   the empty glob, the zero row count, the absent rubric. `Applies to:` says
   what we *expect*; the evidence line says what we *found*. This is what makes
   it a verified outcome rather than a declaration: the same discipline as every
   `## Verification` block in this directory. If the evidence line comes back
   NON-empty — a Sonderheft that does turn out to carry the thing — the
   classification in the rule header is wrong. Stop, tell the user, and fix the
   header; do not run the step behind the contract's back.

At the end of the issue, every number in the chain has exactly one `LOG.md`
disposition: ran-and-verified, `not applicable — kind`, or `not run — disabled`
(a step whose own rule header says DISABLED, as r145 does). A number with
neither is an unfinished issue, and that is precisely the state the old silent
skip made invisible.

`Applies to:` is a property of the RULE, not of the issue at hand. Do not edit a
rule's header to make a particular build go through. A rule that turns out to
apply to both kinds is re-classified `all` **with the evidence in the commit
message**, permanently, for every issue after it too.

## THE SHAPE OF A BUILD: FOUR OWNER INPUTS, EACH BLOCKING ONE THING

**There are no pauses.** Owner, 2026-11-06: *"pause 1 isn't a pause any more...
pause 2 isn't a pause, it just blocks progress on two things."* The word is gone
from this chain, because it described a build that stops, waits and resumes, and
that is not what happens. What happens is that **two artefacts are each blocked
on owner input, and they are independent of one another.**

| # | the build hands over | the owner returns | **what is blocked until it comes back** |
|---|---|---|---|
| 1 | the cover source, `<tmp>/title_source_150.png` | `title.png`, retouched by hand | **the PDF** |
| 2 | the build's cut crops in `<tmp>/crops_v1/` (three files each), `LOOK_AT.txt`, and `<tmp>/sheets600/` to re-cut from | **his GO**, a re-cut, or a ruling | **the final HTML.** The build does not stop — it goes on with the PDF and everything else that needs no crop |
| 3 | the marks census, each mark with a magnified crop | `dirt` / `a previous hand` / `the plate` for each, and a repainted master for the first two | **the PDF** |
| 4 | every Futureteufelchen candidate, each with the page, our divergence and the question in one sentence | `yes` / `no` for each, one at a time | **the HTML** |

**The PDF is blocked on TWO owner inputs, 1 and 3. The HTML is blocked on TWO,
2 and 4.** Neither artefact waits for the other: the PDF can be finished while
the figures are still being cut, and the HTML can be finished while the marks
are still being ruled on. The issue is done when both are.

So there is no single moment the owner is "at" the build, and no moment the
chain is idle. There are four deliveries out and four answers back, each one
unblocking exactly what the table says and nothing else.

**Input 4 is the one that is usually EMPTY, and that is not the same as absent.**
Owner, 2026-11-15, verbatim: *"they ALWAYS need to be OKed by me"* — so a
Futureteufelchen never ships on the chain's own judgement, and r300 is where the
candidate list is built and filtered. Its default answer is no: of the six put
to the owner on 8701 he took **none**. Two consequences, and they pull in
opposite directions on purpose. A build with no candidates still reports "0
Futureteufelchen candidates" rather than saying nothing, because silence does
not distinguish none-found from not-looked. And a build with candidates asks
them **one at a time, with the page and the divergence**, never as a batch to
be waved through. The list travels with input 2's hand-over rather than as a
fourth delivery of its own; it is a fourth ANSWER, not a fourth parcel.

**Binding and paper are NOT owner inputs.** The chain derives both from the scan
and records them — binding on 2026-10-08, paper on 2026-11-02. What this file
called "PAUSE 1" ceased to exist then; the heading here still announced it for a
month afterwards, and the 8701 build read that as licence to ask.

Apart from those four, the chain runs unattended -- it does not ask, it does
not wait, and it does not experiment. Everything it needs is either in these
files or derivable from the scan; where it is not, that is a **defect in these
files** and fixing it is part of the work (see *THE SCAN IS THE ONLY INPUT*).

**AND THE SCAN IS OF ONE PHYSICAL COPY, WHICH A PREVIOUS READER MAY HAVE
WRITTEN ON.** Pen or pencil scans as ink, the OCR reads it as print, and it is
PLAUSIBLE — a reader annotates where the text is wrong, so the mark sits
exactly where a correction belongs and says exactly what a correction would
say. MEASURED on SH8605: p165 has an ↑ drawn in grey pen into a gap in a
printed listing line, and p95 has `2040` struck through with `2041` written in.
Both were transcribed as print before anyone noticed. The second was
corroborated three ways — the disk file, and 8606's own Fehlerteufelchen,
which prints that same fix — so the previous owner had read the published
erratum and applied it by hand.

**So: a correction that looks too apt may be somebody else's.** Suspect pen
wherever a listing's defect is repaired in place, check the stroke against the
printed type at 3x (pen is grey, uneven, and sits off the type's baseline), and
say in the report which it was. Every reader of this issue's scan should be
told to look for it.

### AND NOT OUR OWN KNOWLEDGE OF THE SUBJECT, EITHER

The plate rule is usually read as being about MARKS — dirt, a previous reader's
pen, a damaged letter. It is also about what we KNOW and the magazine did not
say.

MEASURED on SH10, 2026-11-15. Typesetting article 126's `PIN-Belegung` wiring
diagram as a table, the builder found that the print draws Userport 1 and A
tied to ground (Centronics 16, 33, bracket 19–30) and draws 12 and N as a
JOINED PAIR WITH NO LINE to ground or to the printer. **On the real hardware
12 and N are ground too.** The table says only what is drawn, and that is
correct: we are republishing a 1986 wiring diagram, not correcting one.

**So do not supply what the page omits, even when you are right.** No extra
ground row, and no German comment explaining the hardware either — a reader
comparing our table with their copy of the magazine must find the same thing.
The Futureteufelchen exists for OUR divergences, not for our expertise.

**The line this does NOT cross:** identifying a GLYPH is reading, not
improving. The same figure prints `DO` for the data line `D0`, and setting it
as `D0` is the 0/O substitution r280 already prescribes — the magazine's
intent is not in question there, only the shape of the character.

### WHAT WE PUBLISH IS THE ORIGINAL PRINTING PLATE, NOT THIS COPY

Owner, 2026-10-08: ***"we always want the original printing plate info, no notes
or markings."*** The pen above is one instance of a general rule, and it reaches
further than text:

- **A hand's COLOUR marking is not colour.** The owner scans colour pages at
  2400 dpi, so a page marked in felt-tip or highlighter looks exactly like a
  colour page to the dpi witness and may measure as colour to r006's
  classifier. Owner, priming SH8608: *"careful, some pages have manual color
  markings, these pages dont count as color!"* **A page whose only colour is a
  marking is a BILEVEL page** — `FORCE_BILEVEL` it, and say why in the log.
- **A hand's correction is not print.** r280/r300 keep what the plate printed,
  errors included, and a reader's fix is not an erratum (see
  *print errors: leave as printed*).

**AND IF A NOTE OR MARKING SURVIVES INTO THE PDF, FLAG IT TO THE OWNER.** Owner,
2026-10-08: *"if you encounter notes or markings that survive into the PDF, flag
this for me — i need to patch the input master file."* The fix belongs upstream,
in the scan, not in our pixels: **do not retouch it in the chain, and do not
ship it silently.** This is one of the few findings that goes to the owner
rather than being settled by the rules, because only they can repaint the
master.

**A MARK THAT DOES NOT SURVIVE INTO THE DELIVERED ARTEFACT IS NEVER PUT TO THE
OWNER.** Owner, 2026-10-24, on being handed marks annotated *vanishes*:
***"dont give me those, they will vanish!!"*** The sentence above says
*survives into the PDF*, and that is a GATE, not a description — run it before
anyone sees a crop. A mark the reader will never see is not a decision; it is
a line in the record.

**"SURVIVES" IS MEASURED AGAINST THE PATH THAT PAGE ACTUALLY TAKES**, and the
paths differ inside one issue:

| where the mark sits | the test |
|---|---|
| a page the PDF ships **bilevel** | does it survive the PDF's threshold (35 %)? |
| a page the PDF ships **contone** (covers, card, colour ads) | does it survive the REDUCTION to the PDF's 150 dpi? Contone keeps every TONE — it does not keep every mark |
| inside a **crop** | its bucket decides: `bw`/`dots` threshold it away or keep it, `gray` keeps it at 150 dpi |

**"CONTONE KEEPS EVERYTHING" WAS FALSE AT THE DELIVERED RESOLUTION**, and this
table said it until 8702. A contone page is not thresholded, so no tone is
clipped — but the PDF ships 150 dpi, and a sub-millimetre speck at 600 dpi is
averaged into its surroundings by the reduction exactly as a bilevel one is
clipped by the threshold. 8701's census already applied a 150 dpi contrast
gate to contone pages for this reason, against a rule that says they need
none. MEASURED on 8702: **71 marks** are read differently by the two — surfaced
under "contone keeps everything", gone under the gate. The gate is the right
reading, and the principle is one line: **the test is the DELIVERED artefact,
on whatever path that page takes** — threshold on a bilevel page, reduction on
a contone one, the bucket inside a crop.

So the same speck is a finding on p181 (card, contone, and still visible at
150 dpi) and nothing at all on p123 (bilevel, pale brown, gone at 35 %). MEASURED on SH8607: of 26 marks
censused, `044c` (a purplish pen hairline, almost all of it paler than the
cutoff) and `123x` (a pale-brown dash in the gutter) vanish outright, and
`140x` mostly drops. Those three should never have reached the owner. On the
same issue, a dirt spot in the corner of crop `164-1` disappeared the moment
the crop went through `bw` — nobody had to rule on it either.

**RECORD THEM, DO NOT SURFACE THEM.** They still go in `marks.txt`, with the
path and the verdict `below the cutoff — not surfaced`, precisely so the next
build does not find them again and ask. The census is complete; the owner's
queue is not the census.

**BUT THE GATE ASKS WHETHER THE READER SEES SOMETHING, NOT WHETHER THE OWNER
SHOULD PATCH.** Those are different questions and the gate only answers the
first. The owner's reason for wanting marks is upstream: *"i need to patch the
input master file."* So a mark that reduces to a few scattered pixels has NOT
answered the owner's question — the master still carries whatever made them, and
the next render (a different threshold, a page reclassified contone, a re-scan)
may show all of it.

**So a HAND that survives in any amount is surfaced, however little of it
survives.** MEASURED on SH09 p111: a pen note reading roughly "M Blöcke",
**26 x 3.8 mm on the master**, reduces to **49 scattered black pixels** at the
35 % threshold and reads as faint dust in the PDF. Under the survival gate alone
it would not be surfaced; it is surfaced, because the master has writing on it.
Hand it over with **both** facts side by side — what it is on the master, and
what it becomes in the artefact — so the owner is not asked to rule on dust.

The three SH8607 marks that correctly did NOT reach the owner (`044c`, `123x`,
`140x`) are the other case: pen hairline and pale-brown dashes, small on the
master too. **The test is what the MASTER carries, with the survival gate
deciding only how it is described** — not dirt that mostly drops, but a hand,
a note, a stroke, anything a person put there.

### "OURS" IS NOT A VERDICT THAT CLOSES A MARK — IT REASSIGNS IT TO US

A mark the chain put there is correctly kept off the owner's queue: the owner
rules `dirt` / `a previous hand` / `the plate`, and our own residue is none of
the three. **But taking it off that queue does not take it out of the artefact**,
and if `ours` is recorded like a verdict the mark is closed with the defect
still shipping.

MEASURED on SH09 p130: the raw scan shows the torn edge beside the bed and **no
mark on the paper**, while the delivered bilevel page carries specks there — bed
residue surviving the threshold. Right to withdraw it from the owner. The specks
were still in `a4600` and in PDF page 130 when it was withdrawn.

**So `ours` opens a repair obligation, with a gate, in the same breath as the
withdrawal:**

- record it in `marks.txt` with the verdict `ours — repair pending`, never a
  bare `ours`, and keep the crop (SH09 used `marks_work/withdrawn/`);
- **open the override record immediately**, in the `reviewed/` shape, so the
  obligation is durable and a check reads RED until the pixels are fixed. An
  obligation that lives only in a message is gone at the next context;
- the repair may ride along with a rebuild the owner's verdicts force anyway —
  that is scheduling, and it is fine. **Deferring the FIX is allowed; deferring
  the RECORD is not.**

**AND ONE INSTANCE IS A QUESTION ABOUT THE POPULATION.** Residue at a torn edge
is not a property of p130; it is a property of how torn edges threshold.
**Measure how many pages carry it before deciding what to do about it** — a
survey is cheap, and choosing to defer a fix without knowing whether it is one
page or forty is not deferring, it is guessing.

SURVEYED on SH09: **15 of 144 bilevel pages**, 73 components, 132 black pixels
in all — and only **two** carry anything a reader can see (p130, and p132 at
44 px with a run of 4; the other 13 have at most 3 px, run 2). **Repair what
passes the gate; record the rest** as `ours — below the gate, not repaired`, so
the next build does not find them again and re-ask.

**IT IS NOT IN THE BED STRIP, AND CALLING IT THAT SENDS THE FIX TO THE WRONG
PLACE.** This section said "outside the traced edge" until the survey measured
it: **0 of 4099 candidates lie outside the traced box.** The residue is INSIDE
the traced edge, in the **torn fringe** of the paper itself — so a repair aimed
at the fabricated fill zone would miss every one of them, and so would a 005
mask change defined that way. The fringe is paper, which is why it is inside the
trace; it is dark, which is why it survives the threshold. A fix belongs there,
not at the bed.

**Verify the ones you intend to repair against the raw**, one at a time. The
survey's own criterion — neutral (median chroma < 25) within 1.5 mm of the bed —
**cannot tell our residue from a genuine dirt speck sitting that close**, and a
speck wrongly called ours is a mark taken off the owner's queue by a
measurement. On SH09 both repair candidates were checked against the raw and
showed no mark on the paper; the other 13 are below the gate, so the
misclassification risk never reaches the owner either way.

### A WHOLE-PAGE GROUND IS NOT A MARK

A mark is something ON the page. The page's own colour, fibre and ageing are the
**substrate**, and they are not `dirt` / `a previous hand` / `the plate` — so
they do not belong in the census, where every verdict is one of those three.
Put a whole-page finding to the owner as an **observation**, labelled as one,
carrying no verdict and expecting none.

MEASURED on SH09 p168: a grey-green mottle over the entire back-cover ground,
**205.6 x 282.3 mm** at lum<200 — which is to say, the page. Checked against the
raw and found to be fine green fibres in the paper, not a grade artefact, so it
is real and worth one line. It is still not a mark, and listing it as one asks
the owner to rule that the paper is dirt.

**The test is whether a verdict would mean anything.** `the plate` is a claim
about printing, `a previous hand` about a person, `dirt` about something resting
on the surface. None of the three can be true of the stock itself. If no verdict
fits, it is an observation, and the right place for the measurement is the
grade record.

### A WITHDRAWN DELIVERY KEEPS ITS ORIGINAL `handed` LINE

If a deliverable goes over and turns out not to be usable, the owner's clock did
not restart. Record `WITHDRAWN <time>` and a `re-delivered <time>` line beside
the original `handed`, and leave that `handed` alone. The total then reads
correctly from either end, and the time lost to a withdrawal is visible instead
of being quietly removed from our side of the ledger. SH09 did this unprompted
on the marks census.


**YOU ARE SURFACING A FINDING, NOT REQUESTING A REMOVAL — THERE ARE THREE
OUTCOMES.** This used to read as though flagging and removing were the same
act. They are not, and on SH8608 the owner's answer split three marks two ways:

| the owner's verdict | what it means | what happens |
|---|---|---|
| **dirt** | on the paper, not in the ink — a speck, a smudge, a blot | the owner repaints the master; it is not the plate |
| **a previous hand** | pen, felt-tip, highlighter, a reader's correction | same: not the plate, the owner repaints |
| **the plate** | a printing fault — a plate defect, ink spatter, a broken letter | **it stays.** It is what the magazine printed, and we publish the plate |

MEASURED on SH8608: p37's brown tick and p121's brown blot were **dirt**;
p104's black dot, which no measurement could separate from print ink (chroma 9
against ink's 9-10), was ruled **a printing plate problem and left in**
(2026-10-17). So the mark you cannot attribute by measurement is not
automatically a hand — it may be the press.

**AND THERE IS A FOURTH, WHICH NEVER REACHES THE OWNER: OUR OWN DAMAGE.** The
three verdicts above all ask *what does this belong to on the magazine's side* —
the paper, a reader, the press. A mark we made ourselves belongs to none of
them, and asking the owner to rule it wastes their attention on our mess. Fix
it and record it; do not surface it.

| it is ours when | example |
|---|---|
| the same mark lands on the same spot of the SCAN on several sheets | a hair or fibre in the optical path — one artefact, not N marks |
| it is a trace of disbinding or scanning | 8701's clip punches: 74 of 192 pages filled fewer than six, so the teardrops survive at 35 % in the master |

**THE FIRST IS A MEASUREMENT, NOT AN IMPRESSION, AND IT MUST BE MADE IN RAW
SCAN COORDINATES.** Master coordinates cannot tell a scanner artefact from a
coincidence, because every page is levelled and windowed independently. Undo
the levelling rotation and the window offset from each page's geometry sidecar,
then compare. A fixed thing in the optical path lands within a pixel or two;
anything looser is on the sheets.

MEASURED on 8701, and it came out the other way: five near-identical 1.35 x 2.4
mm brown diagonal strokes in the head margin of p043, p045, p145, p149 and
p151 looked like one artefact at master scale. In raw scan coordinates they sit
at (1988, 238), (2098, 187), (2010, 250) and (1969, 266) — a spread of 5.5 x
3.3 mm on a 5184 px frame, far too loose for the platen, and p145's is on a
different part of the page altogether. **They are four separate marks on four
sheets and each went to the owner on its own.** Likeness of shape is what made
them look common; only the raw coordinates settled it.

**SHOW IT, DO NOT DESCRIBE IT.** "Page, what the mark is, and where" is not
enough and was measured not to be: given exactly that for all three, the owner
checked all three pages and could not find any of them — they are 1.0 x 1.7 mm
to 2.2 x 2.8 mm. Hand over **a crop at magnification, the colour scan beside
the same spot in the delivered PDF, at the same scale**, with the size in mm.
That is what let the owner decide in one pass.

**"THE COLOUR SCAN" MEANS THE 2400 dpi MASTER, NOT A GRADED PAGE.** The left
panel is cut from the scan as it arrived — the only input — and never from
`a4600`, `masters600` or `sheets600`, all of which have been colour-corrected
and levelled. The whole purpose of that panel is the mark's **own colour**, which
is the owner's main evidence for `dirt` / `a previous hand` / `the plate`, and
grading is precisely the thing that moves it: SH09's census has a blue mottled
speckle (p004, p009) and a magenta-and-black line (p017), and a corrected page
is the one place those colours cannot be trusted. **Name the file each panel was
cut from**, so a panel pair can be checked rather than believed.

**AND THE TWO PANELS MUST BE THE SAME SPOT.** A mis-registered pair is the
failure mode this delivery has, and it cannot be caught by reading a sample of
them — a wrong panel looks like a right one. **Check every pair mechanically**:
each panel contains the recorded bounding box, both are at the stated scale, and
neither is blank. Reading a handful by eye is a check on the generator's
judgement, not on its arithmetic, and 110 crops is far past where eyes are the
instrument.

**No size floor.** The survival gate is the filter; a second one by size would
drop marks silently and for no stated reason. 8701's census ran to 95 lines and
SH09's to 110, which is the same order and the owner has not asked for fewer.

**BUT THE FLOOR IS NOT WHERE A MARK GOES MISSING — THE POPULATION IS.** A rule
against a reporting floor says nothing about the set the census was drawn from,
and SH09's was drawn twice over a gate no pale mark could pass: the population
is built from `lum < 153`, and the **chromatic** class additionally required
**≥ 12 black px**. A pale coloured pen stroke has no dark core at all, so it has
neither — it was in no sheet, no tile, no crop, and nothing in the census said
it had been looked for. MEASURED on SH09: a red pencil stroke **3 mm long on
p110**, found by chance at 190B by an agent reading the page for another reason.
The re-read that followed — all 488 chroma components on the bilevel pages
across 40 tiles, plus the 48 largest of 2240 pale components — added **four
marks to a census of 111**.

**SO A POPULATION GATE OWES A RECALL TEST, AND THE KNOWN MARKS ARE THE TEST
DATA.** Precision is what a crop shows you; recall is invisible by
construction, which is why it has to be measured instead of assumed. Run each
population against the marks the census ALREADY holds and count how many it
would have found. It costs one script run, needs no new eye work, and it is the
only way the hole above announces itself before a reader does. This is the same
defect as a gate that cannot represent the right answer (HARVEST §7, §13, §19),
one layer earlier: the gate could have reported the mark correctly, and the mark
never reached it.

**AND THE RECALL TEST IS BIASED BY CONSTRUCTION — SAY SO WITH THE RESULT.**
MEASURED on SH09's 112 surfaced marks, by bbox overlap, the misses per
population: dark 20, cluster 104, pale 108, chroma 88, `lum<153` components 9,
chromatic gate 92. The pale population's 108 looks damning and means almost
nothing: **111 of the 112 marks reached the census through a `lum<153`
population in the first place**, so the test measures each net against a catch
the other nets made. A recall test over a census built by one instrument cannot
measure a second instrument's recall on what the first never saw. It is still
worth running, and it earned its keep here: of the four known hands, p110 is
held by the **chroma population alone** — one net, no redundancy — which no
amount of reading crops would have shown.

**THE HOLE THAT REMAINS IS BOUNDED BY ARITHMETIC, NOT BY HAVING SWEPT ENOUGH.**
What evades every population is a **pale, neutral** stroke: pale, so no chroma
net holds it, and neutral, so it has no second net at all. It may stay recorded
rather than hunted, for two reasons that are measurements and not judgement:

- **On a bilevel page it cannot reach the reader.** `pale` means no pixel below
  `lum 153`; the PDF's bilevel threshold is 35 %, i.e. `lum 89`. 153 > 89, so
  such a component cannot produce one black pixel in the PDF, ever.
- **On a contone page the faint sweep is the net**, and it works: the only two
  marks in NO population at all — p012 and p168 — are both contone and both
  came from that sweep.

So the gap is a gap against the MASTER, not against the artefact, which is
precisely why it is recorded (the owner's reason for wanting marks is upstream)
and not dismissed. Record it with its numbers, as here, so a re-scan, a changed
threshold or a page reclassified contone re-opens it; an unrecorded gap is
indistinguishable from a clean sweep, which is the whole of the lesson above.
**Closing it would mean a NEW population, not more reading of this one** — do
not open one on the strength of a hypothetical example.


### AND A POPULATION LIST NAMES THE WHOLE SET OR NAMES ITS EXCLUSION

The census records which pages were read BY EYE, because that is the part no
net can vouch for. SH10's line read *"… and the cards 165, 167, 168."* There
are four cards. New 166 was not read, and nothing anywhere — not the census,
not LOG, not the build's own messages — gave a reason. It was not blank, not
special, and not covered by some other pass: it was simply missed, and the
record's phrasing ("the cards") read as though it had not been.

**That is the defect, independent of what is on the card.** A list introduced
by the name of a set is read as the set. When it is a subset, every later reader
inherits a coverage claim nobody ever made, and the gap is undiscoverable from
the record itself — it took counting the members to see it.

So: **a population list is complete, or it names what it leaves out and why.**
"the cards" means four. Three cards with the fourth named and excused is a
record; three cards called "the cards" is a false one.

**AND THE GAP WAS WORST EXACTLY WHERE THE NETS WERE WEAKEST.** The argument for
letting it stand was that the automatic nets ran on all 168 pages. But these
cards are printed CYAN ONLY — `level_cards.py` measured **0.0 % ink** on them
at `lum < 90/130`, which is why r005 could not even find their skew. The nets
lean on dark ink; on this stock they are nearly blind. The by-eye pass was not
redundant cover for these four pages, it was the only cover, which is almost
certainly why the other three got one.

**When deciding whether a missed check is worth running late, ask what the
remaining coverage is actually made of on that page** — not how many other
checks nominally touched it. Eight nets that cannot see cyan are not eight
checks.

**AND THE OUTCOME IS PART OF THE RECORD, BECAUSE IT DECIDES THE NEXT CASE.**
The card was read. It carried no hand — the question only a person can answer,
and the answer was clean. But it also carried two plate specks and **three
torn-edge residues of OUR OWN making** that the eight nets had surfaced as
nothing at all. So the gap was not theoretical: one person looking found five
things on one page that the automatic cover had missed entirely.

Write down which way it came out. *"We read it and found nothing"* and *"we
read it and found five things"* are opposite evidence about whether the missed
check mattered, and the next person deciding whether to run a late pass has
only the record to go on.
### AND ITS SIZE IS NOW MEASURED, NOT ASSERTED — THE PLANTED-STROKE TEST

r000 has always asked for a planted-stroke test and no build had run one. SH10
ran it, 2026-11-15, on COPIES of p121 (bilevel) and p024 (contone), eight
strokes each, with the census itself untouched:

| planted stroke | result |
|---|---|
| any stroke in a margin or white space, dark | caught by the `dark` net |
| the same, pale | caught by `faint` / `pale` |
| a RED stroke across a word | caught by `chroma`, on both paths |
| **a NEUTRAL 3 mm stroke across a word, dark (lum 60)** | **caught by NO net, on either path** |
| **the same, pale (lum 185)** | **caught by NO net, on either path** |
| a pale (185) stroke in bilevel white space | **0 px in the PDF — it vanishes** |

So the hole below is not merely "a mark that touches print may be missed": a
**neutral** stroke across a word is invisible to every net we have, and the
dark one would have put **353 black pixels** on that bilevel page. Colour is
what saved SH09's p110 — it was RED, and `chroma` is the net that caught the
planted red stroke too. A grey pencil would not have been found.

**NOT COVERED by the test and therefore still unknown:** a stroke ~10 mm across
a word, and mid tones between 60 and 185.

**So a census reports its bound with its result.** SH10's `marks.txt` header
carries exactly that sentence — no hands found, and here is the size and tone
of hand this issue's bilevel pages could not have shown — and a census without
it is a claim about an uncalibrated instrument.

### KNOWN DEFECT, OPEN — THE ISOLATION RULE DROPS EVERY MARK THAT TOUCHES PRINT

**And this one is NOT bounded by the arithmetic above.** The section before this
closes the pale-and-neutral hole by showing such a mark cannot reach the reader.
A mark that touches print can be any darkness, and a **dark** one survives the
threshold and lands in the PDF. The two holes are different in kind; I ruled the
first closed and must not be read as having ruled this one with it.

**MEASURED on SH09 p110**, with the census's own code, after the stroke turned up
by chance at 190B:

- the red pencil stroke is component `+4610+2322`, 44 x 30 px at half
  resolution (about 3 mm), `lum min 163`;
- it **passes** the pale population's `no pixel under 153`;
- it **fails** `iso(..., r=6)`. Its nearest neighbour is 0.68 mm away, `lum min
  46` — the `e`/`g` of *ausge-*. A second fragment of the same stroke,
  `+4602+2342`, is **merged into the print's own component**;
- at full resolution the stroke is 594 px at `chroma >= 22`, median `lum 206`,
  and touches a `lum < 153` pixel at distance 0.

**What that reaches, read off `census.py`:** `dark` applies the same `iso` at
r=10 (about 0.85 mm) and `pale` at r=6, so **a mark within that distance of
print is dropped by both.** A mark that crosses a glyph joins the glyph's
component and can then surface only through the size limit or `cand.py`'s
word-box route, which skips anything centred inside an OCR word. `chroma` has
no isolation test at all — **which is the only reason p110 was ever seen.** A
neutral hand mark touching print has no such net.

So the census is weakest exactly where a reader's hand is most likely to have
been: on top of the text. **And `marks.txt`'s LIMIT line is wrong about why.**
It admits to missing marks "under 0.5 mm near a glyph", which reads as a size
limit; a 3 mm stroke was dropped. State the real limit — *a mark touching print,
or within about 0.85 mm of it, is not detected at any size, unless it is
coloured* — and give the owner that sentence with the census, since their reason
for wanting marks is to patch the master and this names what the list cannot
contain.

**DO NOT OPEN A NEW POPULATION ON THIS EVIDENCE, PLANT ONE AND MEASURE.** p110
proves the mechanism but it is a COLOURED mark, so it cannot measure a neutral
net's recall, and the recall test over the surfaced marks is biased by
construction (above). The instrument that escapes the circularity is **ground
truth we make ourselves**: on copies, draw synthetic strokes of known length and
known luminance — dark and mid-tone, 3 mm and 10 mm — across a word, through a
margin, and in white space on a couple of bilevel pages, run the census
unchanged, and report which surface. That is one scripted run with an answer
key, and it says both whether a new net is needed and what it has to be
sensitive to. Planting is how r120's separator check was validated; use it here.

**SH09 SHIPS WITHOUT IT.** The hole is recorded here with its mechanism and its
measurement, the owner is told what the census cannot contain, and nothing in
the queue is wrong — p110 is in it. Opening a population mid-build, against a
census the owner is already reading, would cost a second owner pass for a
finding nobody has demonstrated yet.

**AND RECORD THE VERDICT WHERE THE NEXT BUILD WILL READ IT:
`issues/<ID>/reviewed/marks.txt`**, one line per mark — page, what it is, its
size in mm, and the verdict in the owner's own word (`dirt`, `hand`, `plate`).

**A SIZE IN THAT FILE STATES THE CUTOFF IT WAS MEASURED AT, and every mark in
it uses the SAME one.** A bare "1.6 x 2.0 mm" cannot be checked, and the first
version of SH8608's file mixed two measures without saying so: p037 and p121
from a chroma locator, p104 from `lum < 25`. The builder re-measured p104
independently, got 1.65 x 2.16 against the recorded 1.6 x 2.0, and only the
cutoff explained the gap — both numbers were right about different things.
Use the connected component at **`lum < 153/255` after a 2x2 opening**: at
`lum < 25` a brown mark has no solid core to measure (p037 and p121 reduce to
2x2 px), while 153 isolates all three without running into neighbouring print.
Record the pixel size beside the mm so the conversion can be recomputed.
A re-scan or a later build will detect the same mark again and must read the
verdict instead of re-asking; asking the owner the same question twice is its
own defect (see *leser-info!* and the standing page-input review waiver).

**Not `LOG.md` — it is NOT durable.** `.gitignore` is whitelist-governed here:
`issues/*/*` ignores everything and nothing un-ignores `LOG.md`, so **zero
issues in this repo have a tracked one**. It is a local working file and it
does not survive a clone. `reviewed/` is whitelisted precisely so that a
"we looked at this and dispositioned it" record outlives the build
(r000_reviewed.py, *THE FILE MUST BE COMMITTED, or the mechanism is
pointless*). Write the LOG entry too, by all means — but the LOG is the
working record and `reviewed/` is the durable one.

Every step that reads the page therefore has to attribute what it sees to the
PLATE or exclude it: the colour classifier (r006), the dpi witness (r005), and
every transcribing step. Corroborate a suspected mark against the disk file or
the issue's own printed erratum, as SH8605's p95 was.

**NEVER COPY THE PREVIOUS ISSUE'S DESCRIPTOR.** `binding` and `paper` are
properties of the PHYSICAL COPY in the owner's hands, and the next issue in a
series is not bound or printed the same way just because it is next. 8612's
descriptor was copied from 8611's and silently inherited its `colors` path;
SH8601 is `binding: "sheet"` and the Sonderheft after it may be anything.
Write the descriptor fresh: copy only the SHAPE (which keys exist), never the
values. Both values are derived by the chain itself, before step 005.

**BINDING AND PAPER — derived before step 005, asked of nobody.** This section
used to open *"they cannot be answered from a scan"* and was the build's first
stop. **Binding can, and as of 2026-10-08 it is not an owner question at all.**

### BINDING IS DERIVED FROM THE SCAN, NOT ASKED

Owner, 2026-10-08, after two issues running where the builder's evidence and the
owner's answer agreed: *"from now on, it seems you can detect the binding
yourself. codify. don't ask any more."*

**Read the four edges of one leaf at full thumb resolution** — take a
consecutive verso/recto pair from the middle of the issue, where the binding is
least disturbed — and decide:

| what the edges show | binding |
|---|---|
| ONE sheet per frame; **no facing half**; no fold; no clip holes; gutter edge a **torn fringe**, fore edge a **flush cut**. Bed beyond the gutter; **bed on the fore-edge side is usual but NOT required** -- see below | `sheet` |
| TWO printed halves in one frame, a **fold** or gutter shadow down the middle, or **clip holes** along one edge | `spread` |

MEASURED, and it is not a close call either way: SH8606's leaf 100/101 reads one
sheet per frame on a 214 × 304 mm frame, bed on both sides, no facing half, no
clip holes, no fold, gutter a torn fringe (verso right, recto left — the same
side as SH8601), fore edge flush — `sheet`, and the owner confirmed `sheet` from
the copy. SH8608 the same. Every Sonderheft so far is `sheet`; the monthlies
8609-8611 are `spread` and show the fold.

**BED ON BOTH SIDES IS AN ACCIDENT OF A CENTRED SHEET, NOT A REQUIREMENT.** This
table asked for "black bed visible on **both** sides" until 2026-11-24, when
SH11's leaf 092/093 showed one of each. MEASURED on the raws, mean luminance
over the middle half of the page: p093 has bed down both margins; **p092 has
none on its fore-edge side** -- its left 40 columns mean 180.7, which is paper,
against 32.4 on the right, and the only columns reading under 60 are 4976-5039.
The sheet was laid off-centre, so its fore edge runs past the frame. SH10 p101
reads the same. None of that bears on how the issue was bound, and the clause
survived only because every leaf read before it happened to be centred.

**The discriminating signals are the facing half, the fold, the clip holes and
the torn-fringe/flush-cut pair** -- all four unambiguous on SH11, which is
`sheet`. So do not escalate a leaf to the owner, and do not reach for the other
variant's edge maths, because one margin shows paper instead of bed.

**Write it into the descriptor yourself and say in LOG.md which leaf you read
and what its four edges showed.** r000 still forbids copying the previous
issue's descriptor: derive it from THIS copy's scans every time. If the edges
genuinely disagree with each other — a fold on one side and a torn fringe on the
other — that is a real question and it goes to the owner; agreement is not a
question.

### PAPER IS DERIVED TOO — THE WITNESSES, THEN THE LEAF PARTNER

The paper answer has three witnesses (r005, *What the step offers as evidence*):
the own-white gap read per dpi, the edge-finder pre-fill, and the scan dpi.
**When all three point at the same set, take it — do not ask.** MEASURED:
SH8606's three agree exactly on `high_pages = [1, 2, 179, 180]`, and on SH8605
and SH8608 the owner's answer was what the witnesses already said.

**When they disagree, or one of them is blind, settle it against the LEAF
PARTNER** (n/n+1 — one sheet of paper cannot be two stocks; see *PAPER: THE
LEAF PARTNER SETTLES A DISAGREEMENT BEFORE THE OWNER DOES*). The blind witness
is not rare: SH8605's bound-in Zahlkarte p198 was offered by the own-white gap
alone (paper frac 0.116 against 0.10), and a full-bleed cover has no own white
to read — SH8607's p180 and p001 were both settled by their partners in three
minutes.

**AND ON A BOUND-IN CARD THE EDGE FINDER IS BLIND BY CONSTRUCTION, FOR THE
SAME REASON THE SKEW MASK IS.** MEASURED on SH10, 2026-11-15: paper came out
`high = [1, 2, 163-168]` on the own-white gap plus the leaf partner, and **the
edge-finder pre-fill missed all four cards** (163-166). It was not a tuning
problem. A card page is a small card in a large scan frame, so there is no
own-white margin BEYOND the card for an edge finder to find — the dark border
it sees is the scanner bed, not the leaf's edge. That is the same root cause as
r005's skew mask reading the bed as ink on exactly those four pages
(r005_masters_sheet.md, *THE SKEW MASK MUST EXCLUDE THE BED*, OPEN): on a card
page, the frame is not the page.

So on a card, **expect two of the three witnesses to be blind** and settle it
on the own-white gap and the leaf partner. That is a derivation, not a
fallback, and it does not go to the owner.

**Owner, 2026-11-02: *"have it detect binding and paper type."*** Paper is
derived, like binding. Only a disagreement the leaf CANNOT settle — both sides
of one sheet in doubt — leaves the build, and it goes to **control**, not to
the owner. Record which leaf settled each page in LOG.md.

005 grades nothing until both are settled, however they were settled.

For `binding: spread` the paper answer is **fixed** until the spread variant
learns per-page classes: one measured profile under the legacy `colors` key,
wrapper graded with the interior (decided 2026-09-27, 8610 and 8611). A spread
descriptor carrying `paper` with `high_pages` is not honoured — every page is
graded with the single profile, silently. **Record that in LOG.md; it is not a
question** (2026-11-02 — see *WHAT THE OWNER IS ASKED FOR*, which is the list,
and binding and paper are not on it).

## WHAT THE OWNER IS ASKED FOR: THREE DELIVERABLES, AND NOTHING ELSE

**Owner, 2026-11-02:** *"have sibling agent do all the work, have it detect
binding and paper type, ask me for crops and title once the graded files are
ready and ask me for confirming the handwritten notes so i can remove them
from the master files."*

**A QUESTION GOES TO CONTROL. A DELIVERABLE GOES TO THE OWNER.** The difference
is whether the owner has to *do* something with their hands. A point the rules
do not settle is a question, and it is control's to answer — every one that
reaches the owner is evidence the rules fell short. These three are not
questions; they are work only the owner can do:

| # | deliverable | ready after | what the owner does |
|---|---|---|---|
| 1 | the **cover source**, `<tmp>/title_source_150.png` | 005, or 005b on a `sheet` binding | makes `title.png` by hand |
| 2 | the **cut crops** + the worklist | the HTML is complete but for figures | passes over the build's cuts, re-cutting what he wants |
| — | `<tmp>/sheets600/`, the graded pages themselves | **005** | looks them over; cuts from them once 2 arrives |
| 3 | the **marks**, each with a crop at magnification — **ours already removed, not listed** | the mark census, before the PDF ships | rules each `dirt` / `a previous hand` / `the plate`, and repaints the master for the first two |

**Hand each one over the moment it exists and keep going** — see *An OWNER
DELIVERABLE is handed over the MOMENT it exists*. 3 goes over as soon as the
census is complete and gated (*A MARK THAT DOES NOT SURVIVE INTO THE DELIVERED
ARTEFACT IS NEVER PUT TO THE OWNER*).

**THE PAGES AND THE WORKLIST ARE NOT ONE DELIVERABLE, AND THIS TABLE SAID THEY
WERE.** Until 2026-11-06 row 2 read "the crop worklist + `<tmp>/sheets600/`"
and the paragraph here said 1 and 2 arrive together once the graded pages are
ready — while the table below, correctly, dated `sheets600` to **005**. Three
statements, two of them wrong, and the error is structural: **the pages exist at
005 and the worklist cannot exist until the HTML does**, because the worklist is
the list of figures the finished pages call for. They are separated above.

The owner's *"ask me for crops and title once the graded files are ready"*
(2026-11-02) is what got bundled. It names the moment the owner can start
looking, not the moment a worklist can be written: 1 and the pages go over at
005, the worklist follows when the HTML is complete but for figures. SH09 read the rule correctly against this
file and asked, which is the only reason it was found.

**And each of the three is timestamped at both ends** -- see *TIMESTAMP
EVERY BLOCK ON THE OWNER*.

**Everything else the build decides for itself**, and that includes the two it
used to ask about: **binding** (*BINDING IS DERIVED FROM THE SCAN*) and
**paper** (*PAPER IS DERIVED TOO*). A build that reaches the owner with a
fourth thing has either found a gap in these rules — say so, in
`WORKFLOW_ERRATA.md` — or has not read them.

**THE IMAGE BOUNDARY — where the HTML runs out of work, and only the HTML.**
The chain runs from 005 to the end of the HTML with **no cut figures**. At that
point input 2 is the one thing between it and finished pages, so it hands over
and **carries on with the PDF side**. What it delivers:

1. `issues/<ID>/*.html` complete in every respect that does not need a figure --
   text, tables, listings, metadata, headings, errata, the lot;
2. **the cut figures themselves**, with the crop worklist behind them: for
   every row, `<name>.png` and `<name>_1cm.png` in `<tmp>/crops_v1/`, raw 600
   dpi RGB, named as they will ship, with a paired contact sheet and the
   directory opened. Owner, 2026-11-17: *"crops are great, they will need
   another pass by me, but will make everything WAY easier. make it a formal
   rule, and create all crops with the proper naming, plus the 1cm versions."*
   **The build cuts the first version; the owner passes over it** and his
   re-cut wins where he makes one. The procedure is r150, *THE BUILD CUTS THE
   FIRST VERSION OF EVERY CROP*. Input 2 is still what blocks the HTML — what
   changed is that it now starts from cut pictures instead of ninety-odd rows
   of `WxH+X+Y`;
3. the **cover source** for `title.png` -- step 006 blocks on a hand-made 150 dpi
   `title.png` and the owner makes it from the scan. **This is handed over at
   005, not here** -- see *An OWNER DELIVERABLE is handed over the MOMENT it
   exists*, below. By this point it should already be in the owner's hands;
   re-state it here only as a reminder of what is outstanding;
4. **every owner decision accumulated since the build started** (below).

Then the owner cuts the figures and makes `title.png`. Then the chain resumes:
place the images (150), build the PDF (006), re-run the end-of-issue gates.

**BUT THE PDF DOES NOT WAIT FOR THE FIGURES — that sentence is an ORDER OF
CONVENIENCE, not a dependency.** Owner, 2026-10-08: *"PDFs don't need crops.
PDFs only need title.png."* The two deliverables come from different places:

| deliverable | built from | waits for the crops? |
|---|---|---|
| the **PDF** (006) | `<A4>` + the OCR layer + `title.png` | **NO** |
| the **HTML** (150 onward) | the articles + the placed figures | yes |

So as soon as `title.png` exists, the PDF can be built — the issue's A4 pages
are final from 005b, and nothing in 006 reads a crop. Reading this paragraph as
a dependency cost both SH8606 and SH8608 a day of being described as blocked on
figures when only their HTML was.

The crop worklist still goes over when the HTML is otherwise complete, because
the HTML genuinely does wait on it. The PDF does not.

**Step 006 is numbered early and RUNS LATE.** It is the issue PDF, it blocks on a
hand-made input, and the PDF comes last anyway (*THE PAGE IMAGE IS `masters600`*).
Numbering is not a schedule.

### An OWNER DELIVERABLE is handed over the MOMENT it exists — and the chain does not stop

The image boundary is the point at which **the HTML** cannot make progress
without the owner. It is not the point at which the owner first hears from the
build, and it does not block the PDF.

Two of the things the owner needs are **ready long before the HTML is**, and
both are work the owner does by hand, so every hour they sit unmentioned is an
hour of the owner's time the build is holding:

| deliverable | ready after | hand over |
|---|---|---|
| the **uncut, deskewed, colour-corrected 600 dpi pages** — `<tmp>/sheets600/` | **005** | `open <tmp>/sheets600` |
| the **150 dpi cover crop** for `title.png` | **005**, and on a `sheet` binding **005b** (it is a 25 % reduction of `<A4>/001.png` — `a4600` for `sheet`, `masters600` for `spread`; see r006) | `open <tmp>/title_source_150.png` |

**AND `sheets600` IS A DIFFERENT COORDINATE SYSTEM FROM `masters600`.** The
owner cuts from the sheet; every rule in the chain reads the master. The master
is the traced page lifted out of the sheet and anchored at the canvas's
top-left, so `sheet = master + sheet-box.x0/.y0` from
`<tmp>/masters600/NNN.stamp.txt` — a pure integer translation, verified
r = 1.00000 on SH09 pp 030/119/139, and non-zero on 162 of SH09's 168 pages, up
to 86 px. Anything measured for the owner is measured on, or converted to, the
sheet; see r150, *THE WORKLIST'S GEOMETRY IS IN THE `sheets600` FRAME*.

**Owner, 2026-10-05:** as soon as either is available, **tell the owner and
`open` it — and do NOT stop.** Carry on with the next step in the same breath.
This is a notification, and nothing is blocked by it: the owner works on the
title and reviews the pages while the chain runs on.

So, at the end of 005:

```bash
# the pages: all of them, uncut, deskewed, graded
open "$TMPDIR_ISSUE/sheets600"

# the cover crop, which is a FILE and not a recipe -- see below
open "$TMPDIR_ISSUE/title_source_150.png"
```

and say in the same message which is which, how many pages, and that nothing
is blocked.

**The cover crop is a FILE, not a recipe.** SH8602 documented the source
master, the traced page box, the target size and an export warning in its crop
worklist, and **made no file**, so the owner had to ask where it was. SH8603
produced `title_source_150.png` and that is the precedent. Make the file.

### AND EVERY BLOCK IS `open`ed, AND POINTED AT IN EVERY MESSAGE UNTIL IT COMES BACK

**Owner, 2026-11-16:** *"when waiting for me, `open` the file/folder so i will
see"* and *"point me to it after every message with an emoji prepended"*.

The rule above is from 2026-10-05 and covered inputs 1 and 2 only. It is now
all four, and it has a second half:

1. **The moment the build blocks on the owner, `open` the thing.** Not a path
   in a sentence — the actual `open`, so it appears on his screen.
2. **Every message sent while still waiting ends with a pointer line to it,
   with an emoji prepended**, so it is findable in a scrollback full of
   progress. One line per outstanding input, naming the full path.
3. The pointer stops the moment the answer is in. A pointer to something
   already answered is noise, and noise is how a real block gets missed.

| input | what is `open`ed |
|---|---|
| 1 the cover source | `<tmp>/title_source_150.png` |
| 2 the crops | `<tmp>/crops_v1/` **and** `<tmp>/sheets600/` **and** the worklist file itself |
| 3 the marks census | `<tmp>/marks/` — the magnified panels and their INDEX |
| 4 the Futureteufelchen candidates | the candidate list file |

**Which means inputs 3 and 4 must BE a file or a folder.** A census that lives
in a chat message and a candidate list that lives in `LOG.md` cannot be
`open`ed, and `LOG.md` is explicitly not durable (*Not `LOG.md` -- it is NOT
durable*). Write them out, then open them. The precedent is the cover crop:
*"The cover crop is a FILE, not a recipe"* — SH8602 documented the recipe and
made no file, and the owner had to ask where it was.

This applies to **control as much as to a builder**: the supervising session
asks the owner nothing it cannot point at.

### TIMESTAMP EVERY BLOCK ON THE OWNER -- both ends of it

**Owner, 2026-11-05:** *"and record the time when its blocked on me"*.

The owner's hands are the scarcest input this chain has, and until now nothing
measured them. Every point at which the build is waiting on the owner gets
**two lines in `LOG.md`**, one when it hands over and one when the input lands:

```
OWNER-BLOCK  title.png            handed 2026-11-05 14:02  (005b complete)
OWNER-BLOCK  title.png            received 2026-11-06 09:41  (19h39m)
```

Rules for the lines:

1. **Read the clock, do not estimate it.** `date '+%Y-%m-%d %H:%M'` -- local
   time, the same zone for every line. A model has no clock; a timestamp it
   composed from context is a fabrication and worse than no line at all.
2. **Both ends, every time.** A `handed` with no `received` means the build
   never noticed the input arriving, which is the thing being measured.
3. **One pair per input, and there is nothing else to count them by** -- the three
   block different things at different times (`title.png` blocks 006, the crops
   block the figures, the marks verdicts block the PDF shipping), and a single
   single number for "the owner" hides which of the three was actually on the
   critical path, and which artefact it was holding.
4. **Note what the chain did in between.** A hand-over is not a stop
   (*An OWNER DELIVERABLE is handed over the MOMENT it exists*), so `handed`
   says which step ran next. Blocked-on-owner wall-clock during which the chain
   was busy is not time the build lost, and the two must be told apart --
   SH8606 and SH8608 were each described as blocked on figures for a day when
   only their HTML was.
5. **Total it at close.** The issue's closing report to the owner carries the
   sum per deliverable and the build's own wall-clock beside it. `LOG.md` is
   git-ignored and dies with the build (*Not `LOG.md` -- it is NOT durable*), so
   a figure that is not in the closing report is not recorded anywhere.

### Owner decisions ACCUMULATE; they are not raised when found

Several steps turn up something only the owner can settle:

| step | what it finds |
|---|---|
| 300 | a Futureteufelchen -- our own correction to the printed page. **Each one needs the owner's authorisation**, every time: it is OWNER INPUT 4 above, and it blocks the HTML |
| 325 | a passage that reads wrong and may be the scan or may be the print |
| any | a reader-visible defect the rule cannot resolve from the page |

None of these is a reason to stop and ask. **Write it to `LOG.md` the moment it
is found** -- with the page, the evidence, and the question in one sentence --
and carry on. They are delivered as one list with the crop worklist, where the
owner is already looking at the issue. A question asked the moment it occurs costs the
owner a context switch and the chain its momentum; the same question asked with
nineteen others costs one sitting.

### What legitimately CANNOT pass while the figures are out

The end-of-issue gates are written for a finished issue. With input 2 outstanding
the issue is finished *except* for figures, so:

- **Gate 1, "No stray TODO", cannot pass** -- every unplaced figure is a `TODO`
  by design. That is the deliverable, not a failure. Report the count; do not
  hunt for a way to make the grep empty.
- Any check that renders or inspects the issue PDF cannot run -- 006 has not
  happened yet.

The per-rule verifications that touch a **cut figure file** are likewise partly
deferred. SURVEYED 2026-10-01 -- the blocks containing such a check are in
**r150** (6, it is the placing step), **r160** (1), **r200** (2), **r240** (2) and
**r300** (2). Defer only the checks that name a figure, not the whole block: the
rest of each verification is about text and must pass then like any other.

Run every other gate. An agent that treats its own correct output as a failure
will keep working past the hand-off and start inventing figures.

### Keep `WORKFLOW_ERRATA.md` from the first confusion onward

The build is also a test of these files, and step 340 is where it reports.
**Its entries are written the moment the confusion happens, not at the end** --
once you have worked out what a rule meant you can no longer reconstruct what you
thought it meant, and that misreading is the finding. Signed off last; started
the first time a rule does not say what you need. See `r340_workflow_errata.md`.

**IF THE FILE IS HARVESTED WHILE THE BUILD IS STILL RUNNING, IT IS REOPENED IN
THE SAME COMMIT — EMPTY, NOT ABSENT.** A harvest empties the file; it does not
end the build's obligation to keep one. MEASURED on SH8608, 2026-10-17: a
mid-build harvest's hand-back said *"open a fresh one if you start another
build"*, the builder read "another build" as another ISSUE, and step 150 ran
with no errata file open at all. See r340, *A HARVEST EMPTIES THE FILE*.

Record the cost too -- wall-clock, and how many commands it took to recover.
Nobody can recover that number afterwards, and it is what ranks the fixes.

### If you are blocked, escalate to the ORCHESTRATOR, never to the owner

Giving up is allowed and is useful information. Say what you tried, which rule
sent you there, and what was missing. The orchestrator either tells you to carry
on -- the instructions were sufficient and you stopped early -- or fixes these
files and points you at the change. **The owner is interrupted for the four
inputs in the table at the top of this file, and for nothing else.**

## THE CHAIN'S FIRST ACTION — DERIVE the binding, and which pages are which paper

**Before step 005 grades anything — before a scan is opened, before an output
directory is made — two facts about the physical copy are settled.** They are
the first thing that happens in an issue build.

> **They are DERIVED, not asked** (2026-11-02). This section was written when
> the operator answered both, and the wording survived the ruling that replaced
> it. The binding is read off the centre spread and the paper from the leaf
> partner — see *BINDING IS DERIVED FROM THE SCAN, NOT ASKED* and *PAPER IS
> DERIVED TOO* above — and the owner is asked for three things only, neither of
> them among them. Read the rest of this section for WHAT the two facts decide
> and what goes in the descriptor; read "asked" in it as "settled, and recorded
> in LOG.md".

**`first_action()` lives ONLY in `r005_masters_sheet.py`.** The spread variant
has none, and this is a trap, not a detail: with `binding` absent — which is
the prescribed starting state, since `r000_issue.py` leaves it absent so 005
can ask — the only variant that can ask is the sheet one, and for a clip-bound
issue it answers *"this belongs to r005_masters_sheet"*, which is wrong.
`r005_masters_spread.py` refuses to load at all on an absent `binding`. Found
on 8611.

So for a SPREAD issue the two questions are answered before 005 is run at all,
as follows.

| question, in the owner's terms | descriptor key | what it decides |
|---|---|---|
| **How is this issue bound?** A3 sheets held with **clips**, or A4 sheets torn off a **glued** spine? | `binding` | the **edge maths** — which variant of step 005 runs |
| **Which pages are printed on which paper?** the good white stock, or the cheap interior stock? | `paper` | the **grade** — which colour profile makes each page |

This is the **only** thing step 005 refuses over. Everything else it publishes
and notes: parity, skew residual, page class, canvas fit, every number the grade
reports. Those are defects of a page, visible to a human in the artefact it
published. These two are neither defects nor measurements — they are decisions
only the owner can make, with the copy in hand, and **guessing either produces a
plausible-looking wrong result that no downstream check can see.**

### 1. `binding` — clip-bound or glue-bound

```
"spread"   CLIP-BOUND -- A3 sheets held with clips. The frame holds a facing
           pair; the inner edge is the facing page's colour boundary, with the
           clip holes as the fallback, and the holes get inpainted.
           -> r005_masters_spread          (8609 and the monthlies)
"sheet"    GLUE-BOUND -- A4 sheets torn off a glued spine. The frame holds one
           loose sheet; there is no facing page and no clip hole, and the inner
           edge is a torn fringe (verso) or a flush cut (recto).
           -> r005_masters_sheet           (SH8601)
```

The field is not new — `r000_issue.py` has validated it against that closed set
all along, and the VARIANTS section below is built on it. What was missing is
that **nothing asked for it**: an absent or wrong value picked the other
variant's edge maths in silence, and the other variant traces the facing page's
outer edge as this page's inner one, or hunts a torn fringe on a sheet that has
none. So `binding` is now optional in the *loader* — precisely so that step 005
gets to ask the question rather than the loader dying with "missing binding" —
and present-but-wrong is still fatal on the spot.

### 2. `paper` — which pages are on the good stock

**A magazine issue is not printed on one stock, and one white point cannot serve
two.** The separation works in the density domain, `d = -log10(rgb/W)`, so `W`
is the reference every tone is measured against. Grade a good white sheet
against a profile measured off yellowed paper and every light tone is reported
as carrying **less ink than it does** (highlights clamp to zero), and mid-tone
hue skews, because each channel is normalised by a differently wrong number.

The measurements this rule came out of, from SH8601:

- The whole issue was graded with **one** profile, measured off the **interior**
  stock: `W 209 175 157` with `LC 5 100 / LM 4 100 / LY 5 100 / LK 3 100`. That
  white point is the *yellowed 5th percentile* of the interior paper, chosen to
  stop yellow corners. Right for 144 pages.
- The interior is cheap paper that was **yellowish-grey when new** and has
  browned further. The **cover** is a folded A3 wrapper on high-quality stock —
  pages **001, 002, 147, 148** — and pages **149–152** are a bound-in Zahlkarte
  on high-quality white card.
- On those eight pages the profile is wrong, and step 005 **already said so**
  every run: they are the eight that take the ink-vs-bed edge finder, because a
  coated white sits 100+ city-block from that `W` and the paper mask cannot see
  them as paper at all. p151 (Zahlkarte) reported **ink kept 0.36, dark contrast
  91** on a master that is excellent by eye. The code's own note said the fix
  was *a second measured profile for that stock — a decision, not a looser
  constant here.*

**The decision:** two classes, one profile each, chosen per page.

| class | what it is | profile |
|---|---|---|
| `high` | white stock that was white when new — a cover wrapper, a bound-in card or insert | the **built-in anchor set**: `W 201 195 188, C 38 140 165, M 192 37 66, Y 201 159 61, K 16 17 17` and its overprints, with identity levels |
| `low` | the cheap interior stock, yellowish-grey from the start | the issue's **measured** `colors.txt` |

In the descriptor, `issues/<ID>/issue.json`:

```json
"binding": "sheet",
"paper": {
  "high": null,
  "low":  "/Users/mist/DNB/SH8601/master_2400/SH8601/colors.txt",
  "high_pages": [1, 2, 147, 148, 149, 150, 151, 152] }
```

- `high` / `low` — a path to a `colors.txt`, or `null` meaning **the built-in
  anchors with identity levels**. `null` is an answer, not a gap; a path that
  does not exist is a loud error rather than a silent fallback.
- `high_pages` — the printed page numbers on the good stock, 1-based, cover
  counted as 1. Everything not in the list is `low`. It is a **list and not a
  measurement** on purpose: the paper mask is blind to the other stock, which is
  the same fact that makes the grade wrong there, so there is nothing to defer
  to. `r000_issue.py` validates all of it loudly — unknown key, wrong type, a
  page outside `1..pages`, a duplicate, or a descriptor carrying both `paper`
  and the legacy whole-issue `colors`.

Every artefact step 005 writes stamps `grade-sha` **and** `paper-class`, so a
mixed-stock issue stays auditable: a master is stale when its `grade-sha` does
not match the current grade **of its own class**.

### AN OWN-WHITE STEP MID-ISSUE IS A STOCK CHANGE — AND THE SCAN TIMESTAMPS PROVE IT

**The own-white plot is read for STEPS ANYWHERE, not just for browning towards
the back.** 8703 (2026-12-03) carries a step inside the interior: pages 53–140
measure ~203–211 / 189–200 / 180–196 with R−B 12–25, while pages 5–52 and
141–188 measure ~195–207 / 176–186 / 164–175 with R−B 25–37. Flat on both
sides, so it is not browning. It falls exactly at the **sheet 26/27 boundary**
— between leaf partners 52/141 and 53/140 — so the inner 22 sheets are a
different stock from the outer 26.

**The trap: the boundary alone proves nothing.** With the usual imposition,
file N holds pages N and 193−N, so the file index IS the sheet index. A
contiguous block of sheets is a contiguous block of scan files, and a
scan-session white-balance change predicts exactly the same step in exactly the
same place. "It lands on a leaf-partner boundary" is not evidence of paper.

**What discriminates is the scan file timestamps.** Read them and locate every
session break, then ask whether the white steps at the breaks or at the sheet
boundary:

```
stat -f "%N %Sm" -t '%s' /Volumes/S/scan/<ID>/page-*.tif
```

On 8703 that settled it outright. The scan ran 2026-10-30 to 2026-12-02 with
**twelve** breaks over an hour, including **487.4 h** (20 days) before file 49
and 94.9 / 60.3 / 59.1 h elsewhere. Across the 487-hour break both sides are
the same white class — the white point did **not** move. Between files 52 and
53 there is no break at all, 7.6 minutes apart, and the white **steps**. A
scanner whose white is stable across twenty days does not shift in seven
minutes, so the step is the paper.

Cheap, read-only, and decisive. Run it before recording "cannot tell from the
scan alone".

**What to do about it is another matter**, and today the answer is nothing: the
defect below means a clip-bound issue has no paper classes to assign it to. One
profile grades everything, its `W` p2 comes from the yellower stock, and the
inner 88 pages therefore sit 20–30 DN above `W` in blue with their highlights
clamping — the wrapper defect's mechanism over 88 pages instead of 8. Keep the
measured `W`: a brighter `W` would make the yellower stock's paper read as ink,
which is the yellow-corner failure p2 exists to prevent. Record the step, the
evidence and the affected page ranges in `LOG.md`, and do not chase the
resulting ink-kept and dark-contrast readings on those pages as page defects.

### KNOWN DEFECT, OPEN — `paper` IS CONSUMED BY THE SHEET VARIANT ONLY

**MEASURED 2026-12-03, on 8703.** `high_pages` appears in exactly one place in
the tree: `r000_issue.py`, the descriptor validator. `r005_masters_spread.py`
never reads `paper`, never reads `high_pages`, and never calls `r005_field.py`
at all — the per-paper-class field flattening above is implemented in the
**sheet** variant only. So on a clip-bound issue a `paper` key is validated
loudly and then **ignored in silence**, and every page is graded against the
interior profile.

Every monthly is clip-bound, so this is live on all of them. 8610 through 8702
carry it; nobody decided that, it was never noticed.

What it costs, with 8703's own numbers: the interior stock measures 166–211 on
its own white, the folded A3 wrapper (**pages 1–4**) and the bound-in card
(**pages 189–192**) measure **227–242**. Those eight pages are graded against a
white point **30–70 DN too low**, which is the error this whole section exists
to stop — see SH8601's p151 reporting *ink kept 0.36, dark contrast 91* on a
master that is excellent by eye.

**How to act on it until it is fixed:** derive `paper` anyway and record it in
`LOG.md` with the evidence — the measurement is cheap and it is the input a fix
will need. Do **not** write the key on a spread issue; it would read as a
setting that does something. Record the gap in `WORKFLOW_ERRATA.md` as a defect
rather than as a convention. And expect step 005's own numbers to look wrong on
the good-stock pages — low ink-kept, high dark-contrast — without chasing them
as page defects: that is the profile being wrong, and 005 has been saying so
every run.

### What the operator gets asked with

The question is not a bare demand. Step 005 measures, on the 150 dpi thumbs and
in about 0.1 s a page, the evidence for answering it: **which pages took the
ink-vs-bed edge finder** (the strongest signal there is — and one-sided, since
it finds only the pages the paper mask is blind to) and **each page's own
white** against the low profile's `W`. It pre-fills `high_pages` from that and
says in the output that it is a guess to be checked against the copy.

Record both answers in `LOG.md` with the rest of step 005's disposition. A
descriptor that already carries them is not asked again — the questions are per
issue, not per run.

## VARIANTS — two programs at one step number

A step can exist in **two mutually exclusive variants** that do the same job for
physically different input. They live at the SAME number, distinguished by a
descriptive suffix on the name:

| file | for | selected when |
|---|---|---|
| `r005_masters_spread` | the scan frame holds a clipped SPREAD (the monthlies) | `"binding": "spread"` |
| `r005_masters_sheet` | the scan frame holds one loose SHEET, torn off a glued spine (SH8601) | `"binding": "sheet"` |

The closed set of legal values lives in `r000_issue.py` (`BINDINGS`), which
rejects a wrong one at load time and leaves an ABSENT one to step 005's opening
question — a typo'd `binding` would otherwise match
neither variant, or worse, be read as the other one.

Both write the identical contract — `<tmp>/masters600/NNN.png`, 600 dpi,
levelled, cut, graded, one per page — so every downstream step reads one
directory and neither knows nor cares which variant filled it.

**The selector is the issue descriptor's `binding` field**, from
`issues/<ID>/issue.json`, read via `r000_issue.py` — and it is **asked for as
the chain's first action** (see above), never assumed. "Never assumed" is not
"never measured": the binding is a fact of the paper and the thumbs show it in
one look, so bring the operator the evidence rather than the bare question.

| on a 150 dpi thumb | `spread` | `sheet` |
|---|---|---|
| inner side | the FOLD, then the neighbour half of the same A3 sheet, in frame | a torn or cut paper edge, backing beyond it |
| on the fold | **6 clip holes**, 3 vertical pairs, ~0.6 mm | nothing |
| foot | the yellow prop, ~7 mm | the bed |
| parity | even page -> neighbour RIGHT, odd -> LEFT | none |

One montage of `thumb/100.png` and `thumb/101.png` settles it. 8611 was
answered this way in about a minute; the operator confirms, they do not
divine it. Exactly one variant runs for a given issue. The other is recorded in `LOG.md` exactly like a kind mismatch,
with `binding` in place of `kind`:

```markdown
## Step 005 (masters_spread) — not applicable — binding

Variant selector: `issues/SH8601/issue.json` → `"binding": "sheet"` → the
`masters_sheet` variant runs. No files touched.
```

### This is NOT the `9b` mistake

The `9b` suffix, and the missing `23`, are why this directory numbers in tens
(see above). It is worth being explicit about the difference, because the two
look alike from a distance and only one of them is allowed:

|  | `9b` — forbidden | a variant suffix — allowed |
|---|---|---|
| what it meant | a step **inserted after** another one, once the numbers had run out | two **alternatives at one step**, one of which runs |
| how many run | both, in sequence | exactly one, chosen by the descriptor |
| why the suffix | there was no free number left | the number is right; the suffix names *which* variant |
| the fix | renumber in tens — done | nothing to fix; this is the intended shape |

A suffix that means "and then also do this" is a numbering failure: insert it at
its own number in tens. A suffix that means "or, for this kind of input, this
one instead" is a variant, and belongs at the shared number.

**The numbering-in-tens rule is unchanged.** Variants do not consume extra
numbers and do not license a `b` step. A third variant of the same step is
another suffix at the same number; a genuinely new step is the next free ten.

Naming: `rNNN_<step>_<variant>` — the step name first so the variants sort
together, the variant last and descriptive. Never `a`/`b`, never a number: the
suffix has to say what the variant is *for*, because the orchestrator picks it
from the descriptor and has to recognise it on sight.



## Where the issue PDF comes from

Step 006 owns it, and **the recipe is not in this directory**: it lives in
`tools/img/issue_pdf/README.md` beside the scripts that implement it —
searchable PDF/A, OCR rendered at 402 dpi, the delivered image 150 dpi
the colour-free pages as 600 dpi lossless JBIG2 and the rest 150 dpi guetzli,
quality binary-searched to land under the 100 MB ceiling -- that mixed build
(`make_issue_pdf_mixed.sh`, `MODE=allbw`) IS the default: on a full issue pure
guetzli does not fit at all, 103.3 MB on 8609 and 103.6 MB on 8610, both at
q84, which is guetzli's floor before the halftone smears. `r006_issue_pdf.md` says when it runs and
what is checked; it deliberately does not restate the recipe, because two
copies of a measured procedure drift.

Two things about its position. It comes **after 005**, because its only input
is the graded masters and re-grading a page makes every PDF page built from it
stale. It comes **before the editorial chain**, because the PDF's text layer
is an INDEPENDENT OCR of the same pages at 402 dpi where step 010 reads 300 —
and `issue_pdf`'s README records the measurement that at 300 dpi tesseract
truncates words at the image edges. Where the corpus shows a column-edge
truncation, that text layer often has the word.

### The one page a human always makes

The cover is cut and graded by step 005 like every other page, and then the
issue owner makes a cleaned-up `title.png` **at 150 dpi** from it by hand.
That single file serves twice: it is the cover the site shows, and it is
**page 1's image in the issue PDF** — not re-derived from the master, but used
as the 150 dpi master for that page. Every other page of the PDF comes
straight from step 005.

Step 006 therefore waits for it. A PDF built without it disagrees with the
published cover about what the cover looks like.

## The chain, and what the numbers used to be

The scan-to-corpus steps and the issue-build rules were two chains that met at
the `.md` with no shared vocabulary. They are one chain now, numbered in tens.
`LOG.md` entries in `issues/8607` and `issues/8608` name the OLD numbers and
were deliberately **not** rewritten — they record what was actually run. Read
them through this table.

| now | was | step |
|---|---|---|
| 005 | — | masters — the raw scan to the 600 dpi masters (variant by `binding`) |
| 005b | — | a4_window — the A4 crop, anchored on the 64'er logo (see r005_a4_window.md). **`sheet` only**: a `spread` issue's step 005 already writes the exact A4 window |
| 006 | — | issue_pdf — the searchable issue PDF, built from those masters. **Blocks on a hand-made `title.png`** — see below |
| 010 | — | ocr_blocks — OCR the scans into measured blocks |
| 020 | — | classify — labels, reading order, roles, per-page markdown |
| 030 | — | assemble — pages back into articles, one `<YYMM>.md` |
| 040 | 1 | escape_asterisks |
| 050 | 2 | escape_tags |
| 060 | 3 | md_to_html |
| 070 | 4 | html_cleanup |
| 080 | 5 | split |
| 090 | 6 | toc_txt |
| 100 | 7 | toc_category |
| 110 | 8 | pubdate |
| 120 | 9 | prg_from_d64 |
| 130 | 10 | place_figures |
| 140 | 11 | 64er_id |
| 145 | — | extract_figures — **DISABLED** 2026-08-22. Do not run it; its `LOG.md` disposition is `not run — disabled` |
| 150 | 12 | place_images |
| 160 | 13 | fill_tables |
| 170 | 14 | transcribe_todo_listings |
| 180 | 16 | author_meta |
| 190 | 17 | layout_fixups |
| 200 | 18 | leserforum |
| 210 | 19 | head_meta |
| 220 | 20 | index_meta |
| 230 | 21 | formulas_mathjax |
| 240 | 22 | rubric_banners |
| 250 | 24 | p_source |
| 260 | 25 | heading_case |
| 270 | 26 | strip_autolink_artifacts |
| 280 | 27 | ocr_word_cleanup |
| 290 | 28 | heading_hierarchy |
| 300 | 29 | fehlerteufelchen_errata |
| 310 | — | issue_invariants — the whole issue's structural invariants, re-checked regardless of which rule last touched a file. HARD must be 0. **Code only — `r310_issue_invariants.py`, no `.md`**, so its contract is the module docstring |
| 320 | — | omission — "is anything MISSING" (`r320_omission.md`, `r320_coverage_check.py`, `r320_dropped_listings.py`). Needs the OCR intermediates as well as `issues/<ID>/` |
| 325 | — | read_for_sense (added 2026-08, SH8601) |
| 330 | — | reprint_compare — each reprint against its already-published original (`r330_reprint_compare.md`). **Two parts, run at different times** — see below |
| 340 | — | workflow_errata — what these rules got wrong, written while it hurt. **Kept from the first confusion onward, signed off last** |

Two rules were removed rather than renumbered:

- **9b** (blocks index) — step 010 already OCR'd every page and knows every
  bbox; a second tesseract pass over the same paper could and did disagree.
- **15** (author bio `<aside>`) — a bio box is one more tinted box, and the
  reliable evidence for a tinted box is the scan, not the prose inside it.
  Rule 190 owns every aside now.

There was never a 23.

**This table omitted 310, 320 and 330 until 2026-10-10.** A build driven from it
went 300 -> 325 -> 340 and skipped all three end-of-issue gates; they survived
only in prose elsewhere in this file. That is the r006 by-product defect in
another costume -- the authoritative artefact could not tell the complete case
from the incomplete one. If you add a rule, add its row here in the same commit.

### THE RUN ORDER AT THE END OF AN ISSUE IS NOT THE NUMERIC ORDER

    300  ->  330 Step 0  ->  325  ->  310  ->  320  ->  330 body  ->  340

- **330 Step 0 measures the leads** into `REPRINTS.md` and runs BEFORE 325, so
  the sense-readers know which articles have a second independent witness. It
  needs only the post-280 text.
- **325 is the step most likely to change prose** -- it is a human sense-read,
  so everything that reasons over finished text waits for it.
- **310 and 320 reason over the WHOLE article set** and cannot be trusted until
  325 has touched its last file. Running them earlier is a free smoke test; the
  BINDING run is after 325. MEASURED: SH8606 re-ran 320 after a single 325 word
  fix (`a20be620`, the dup-passage record had to be re-keyed), and SH8608 re-ran
  r310 after 325.
- **330's BODY needs finished HTML**, because it diffs our text against a
  published original and 325's fixes are part of our text.

**310 and 320 are issue-wide; 330 is per-article.** That is what decides whether
a gate may start while readers are still working. 330 may run on articles that
finished readers have frozen, provided no `REPRINTS.md` lead is still in flight
-- SH8606's 330 legitimately started early on exactly that basis. 310 and 320
cannot start until the last article is done: run r310 against an incomplete set
and it flags things it could never clear.

## The rule

For every numbered rule in this directory:

1. **Dispatch the actual execution to a sub-agent.**
   - Brief the sub-agent with the rule's path (`tools/img/scan2ocr/rules/N_<name>.md`),
     the relevant inputs (issue dir, worklist files, PDF text, existing
     mapping decisions, etc.), and the variant-specific calls it has to
     make. The rule `.md` is designed to be self-contained — pass it as
     the agent's primary instruction source.
   - Tell the sub-agent to **not commit** anything; the orchestrator
     verifies first.
   - Ask for a structured summary: files touched, per-target table,
     TODOs, orphans, anything the sub-agent skipped or couldn't decide.
2. **Verify the sub-agent's work yourself, in the orchestrator.**
   - Run the `## Verification` block of the rule. Every rule .md in
     this directory has one (or must — see "Verification rules
     mandatory" below).
   - Spot-check a sample of the touched files by reading them — not by
     trusting the sub-agent's summary.
   - If verification fails, decide whether to re-dispatch with
     corrections, fix locally for a small slip, or escalate to the user.
     Always flag the failure to the user; don't silently retry.
3. **Only then surface the result to the user.**
   - Report the sub-agent's summary + your verification result + the
     proposed next step (commit, redispatch, ask for input, …).

## When the rule is "do it once for this issue"

A few rules are inherently editorial and one-shot per issue (e.g. the
`toc.txt` transcription, the `pubdate.txt` write). Those still go to a
sub-agent — the sub-agent's job is the transcription work, and the
orchestrator validates against the project's conventions (formatting,
spelling, cross-references). Don't shortcut just because the output is
small.

## When NOT to dispatch

- Truly trivial single-file edits the user explicitly directed (e.g.
  "fix this typo on line 17 of file X"). The sub-agent overhead isn't
  worth it.
- Status checks / lookups that don't write anything (`grep`, `git
  log`, `ls`, reading a file). Just do them in-line.
- Tool / dependency setup — run it inline, **without asking**. A missing
  tool is not a decision to escalate: `brew install <formula>`, `pip install`
  into the repo `.venv`, `cargo build --release` in `tools/img/*`. The user
  has standing permission for this (stated 2026-09-21, after `guetzli` —
  which `tools/img/issue_pdf` needs — had stopped a step for want of one
  command). Do it inline rather than in a sub-agent so the output is visible,
  say which version landed, and carry on. What still goes to the user is a
  tool that is not installable (a licence, a login, a missing input file),
  never the install itself.

The trigger for sub-agent dispatch is an **editorial** rule (040 onward) under
`tools/img/scan2ocr/rules/`. Program steps (010-030) the orchestrator runs
itself. Anything outside that directory is at the orchestrator's discretion.

## Verification rules mandatory

Every rule `.md` in this directory **must** include a `## Verification`
block with at least one runnable check. Without it, the orchestrator
has nothing to validate the sub-agent against. If you're writing a new
rule, write the verification block before the procedure section — that
forces clarity about what "done" means.

**A check that names a specific issue is a WORKED EXAMPLE from that issue, not a
command to run.** Thirteen of them across r060, r070, r080, r120 and r140 say
`issues/8607/…`, with expected values -- "expect 0", "~90+" -- measured on 8607
and true of no other issue. Substitute the issue you are building before running
one, and read its expected value as "this is what it looked like there", never
as a target for your own. Pasted verbatim, such a check reports on a finished
issue and passes while saying nothing about yours.

The verification block should:
- be runnable as shell (with `python3 -` heredocs where useful);
- exit non-zero or print a clearly flaggable result on failure;
- be cheap enough that running it after every sub-agent dispatch is
  acceptable.

### And the WRAPPERS are code, so run them

A `.sh` in this directory gets edited like prose and committed like prose,
and it is neither. Three ways it bit on one afternoon, all in one commit that
was read carefully and never executed:

- a `LANES=$("$PY" …)` line inserted **above** the `PY=` that defines it —
  `bash -n` passes, because the syntax is fine; the run dies in one second
  with `: command not found` and `xargs: -P : invalid`
- `$(basename "$0")` in a message, which is the caller's name, not the
  script's, whenever the header is sourced or piped
- `PY="${PYTHON:-python3}"` in two of the three wrappers, where bare
  `python3` has no numpy — a pre-existing trap that only surfaced when
  something finally ran the header

> **`bash -n` is not a test. Run the thing.** For a wrapper whose body is a
> long job, run its HEADER — everything above the first `seq`/`xargs` — and
> look at what it prints:
>
> ```sh
> sed -n '1,/^seq /p' rNNN_step.sh | sed '$d' | bash
> ```
>
> It exits 0 and prints the lane line, or the edit is not finished.

**RUN IT FROM `tools/img/scan2ocr/rules`, AND JUDGE IT BY THE LANE LINE, NOT
THE EXIT STATUS.** Both halves of that were wrong in practice. Piped, the
wrapper's `BASH_SOURCE[0]` is EMPTY, so its `DIR="$(cd "$(dirname …)" && pwd)"`
resolves to the current directory and `PY` to a path four levels above
wherever you happen to be — from the repo root it printed
`…/64er-magazin.de/../../../../.venv/bin/python: No such file or directory`.
And it **exited 0 anyway**, because the failing command is inside a `$(…)`
and the pipeline's status is `bash`'s. So the recipe's own pass condition
passed on a broken run. The lane line is the evidence; its absence is the
failure.

**AND A SCRIPT PIPED ON STDIN CANNOT USE `multiprocessing` ON macOS.** Python
there starts workers with **spawn**, which re-imports `__main__` in the child —
and a script fed on stdin has no importable `__main__`, so the child cannot be
built and the parent waits for a worker that will never report. It does not
raise; it **hangs**, which reads like a slow step rather than a broken one.
MEASURED on 8702. Any step that fans out over pages or lanes is **run from a
file**, never heredoc'd into the interpreter. `fork` would have worked and is
not the default any more, so a recipe that ran on an older machine is not
evidence that it still does.

### A CHECK IS RUN BOTH WAYS BEFORE IT SHIPS

Against a file you know is **good**, and against one you know is **bad**. Not
one or the other. A check written from a defect and never run on a clean file
fails on correct output; a check written from a clean file and never run on a
defect passes everything.

This is not a theoretical risk: seven shipped, trusted checks were found
broken in one issue's build. They had five recognisable shapes — compare yours
against them:

- **a comparison that can never be true**: an awk field split landed on the
  data's own separator, so the test became `"bbo" < 350`, a string comparison.
  Zero hits on every page of three issues.
- **flagging by-design output as a defect**: every `<pre data-filename=…>` is
  empty on purpose; the check called each one an error.
- **a single-line grep against beautified HTML**: step 080 runs js-beautify,
  so markup the check expects on one line never is.
- **counting the whole file after the transform learned to skip part of it**:
  the transform started skipping fenced code; the check did not.
- **a threshold above its own documented calibration**: a finder shipped at
  1.40 against a docstring worked example of 1.35, and found nothing all issue.
- **a GNU flag that means something else here**: `grep` on this machine is a
  shell function that execs **ugrep**, where `-Z` is `--fuzzy`, not NUL-output.
  `grep -rlZ … | while read -d ''` therefore looped zero times on every issue.
  This line used to say "use `--null`" — **and that is wrong too.** MEASURED
  2026-10-10 on an explicit file list: neither ugrep nor `/usr/bin/grep`
  emits a NUL byte for `grep -rl --null … *.html`; both print newlines. So
  `read -r -d ''` never sees a terminator and the loop **blocks forever** —
  r300's trailer check hung until the 120 s timeout and every check after it in
  the block was skipped (SH8606).
  **Do not build a NUL pipeline at all.** Loop over the shell's own glob,
  which handles the spaces in every article filename without help:

  ```bash
  for f in "$dir"/*.html; do
    grep -q 'class="fehlerteufelchen"' "$f" || continue
    # … the per-file check …
  done
  ```

  `find -print0 | xargs -0` stays fine — that NUL comes from `find`, not grep.
  And prefer the long flag whenever the short one is doing something
  structural.
- **a tag pattern that matches a longer tag**: `<p[^>]*>` matches `<pre>`,
  because `[^>]*` eats the `re`. A sweep for code-in-paragraphs built on it
  reported every correct `<pre>` listing as a defect, and the corpus counts
  taken with it measured `<pre><code>` while claiming to measure `<p><code>`.
  Match the tag exactly: `<p(?:\s[^>]*)?>`.

**A check that fails on a good result is worse than no check**, because it
gets "fixed" by undoing the transform — that is how a corrected bug returns.
A check that never fires is worse still: it reports success, and an agent
writing "0 candidates" is telling the truth about nothing happening.

So: keep a known-bad fixture, or reconstruct one (`git stash` is forbidden —
copy the tree, or read the file out of an earlier commit). Plant a fault if
you have no natural one. **Say in the report that the check was seen to
fail**, not only that it passed.

### A check that matches MARKUP also matches comments ABOUT markup

An HTML comment explaining `<div class="q">` contains `<div class="q">`, and
every grep-based count over the file sees it. On 8611 a sub-agent's own
explanatory comment hid one excerpt from `r200`'s section count until it
noticed and reworded. `r270` learned this once already. Strip comments before
counting, or write the comment without the literal markup.

## Briefing template for a sub-agent dispatch

Use this skeleton when invoking the `Agent` tool for a rule:

> You are executing rule `tools/img/scan2ocr/rules/N_<name>.md` for issue YYMM.
> **Read that file first and follow it as the spec.** Below are the
> inputs and what I need back.
>
> ## Inputs
> - `<paths to worklist / PDF text / mapping files / etc.>`
> - any pre-flight decisions the user has already made
>
> ## Output
> 1. The transformations described in the rule.
> 2. **Do NOT commit.** Leave changes uncommitted; I'll verify and
>    commit.
> 3. Return a structured report: `<table or list per the rule's
>    end-of-session summary section>`, plus every TODO/orphan/skip.

The template is intentionally short — the rule itself carries the
procedural detail.

## How the orchestrator re-enters after the sub-agent

When the completion notification arrives:

1. Read the sub-agent's summary message.
2. **`ls` every file the summary says it wrote.** A report that names an
   output is a claim, not evidence. On SH8604 a 160 sub-agent reported
   recording two `reviewed/` baselines with `R.record` — naming both paths,
   and quoting a re-run that said "all previously reviewed" — and neither
   file existed anywhere, in the repo or under `<tmp>`. Nothing downstream
   notices: a missing baseline reads as an empty one, which is exactly what a
   first run looks like. Check the path, and check the mtime.
3. Run the rule's `## Verification` block in the main session.
   **MEASURED, SH10, 2026-11-15: of ELEVEN steps re-checked, nine came back
   identical, and the two that did not failed in OPPOSITE directions.** At 190
   set A the agent reported a defect that was not there (article 28's Bild 15
   and Bild 23 called "figures EMPTY, tables missing"; both held their step-160
   tables, 11 and 15 `<tr>`), so a repair of something unbroken was averted. At
   250 the agent counted 7 source paragraphs as 8 — it had counted a two-line
   footer twice — and **the orchestrator wrote "IDENTICAL: 8" before reading
   the 7 its own grep had printed**, then caught and corrected itself.
   **THE RE-CHECK IS WORTH NOTHING IF THE REPORT IS WRITTEN BEFORE THE OUTPUT
   IS READ.** That is a third failure mode, distinct from both of the others:
   the check was run, it was right, and the sentence about it was wrong. Set A of 190 reported article 28's Bild 15 and
   Bild 23 as "figures EMPTY, figcaption only, tables missing"; the re-check
   found both holding their step-160 tables, 11 and 15 `<tr>`. Nothing was
   lost, and a repair of something unbroken was averted.
   **So the re-check earns its place by catching what an agent INVENTS, not by
   finding what it missed.** That is a different value from the one it looks
   like, and it is cheap either way on a text step. So keep doing it, but know what it is: a CONFIRMATION, and
   not where the catches come from. On the same five steps every finding of
   consequence came out of the SUB-AGENTS' OWN REPORTS — r040's pair-parity
   defect and the line it shipped on, 060's stray block, all five of 070's
   items, 080's 21 page placements and three rule-fit notes. The orchestrator's
   own two were a placeholder it hit raw and one documented behaviour that was
   not a defect at all.
   **Which means the BRIEFING buys more than the re-check does.** A sub-agent
   told what the rule is for reports the gap in the rule; one told only what to
   run reports that it ran it. Step 2 above (`ls` the outputs) stays mandatory
   regardless, because that is the claim-versus-evidence check and SH8604 shows
   it firing.
   Control had this backwards and said so in a brief — "you have re-run every
   sub-agent's checks and found something each time" — and the builder
   corrected the attribution unprompted, giving away its own credit to be
   accurate. Record where a finding came from, not where it was confirmed.
4. Read a few sample touched files (3–5 is usually enough).
5. Diff `git status --short` against the expected set of changes:
   files that should have been touched, and only those.
6. Report to the user with: sub-agent summary + verification result
   + suggested next action (commit / re-dispatch / decision needed).

## Commit & staging discipline (MANDATORY)

### A STEP'S CODE CAN CHANGE UNDER A RUNNING STEP, AND WHO NOTICES IS THE BUILDER

**When you commit a change to a step's code, say in the hand-over whether a
running instance of that step is affected.** Control changed `r005_field.py`
and `r005_masters_sheet.py` and committed (`49050f02`) at 00:15:14 on
2026-11-25, four minutes into SH11's 005 sweep, having reasoned that Python
loads a module once at start so a running sweep cannot see an edit. **That is
false for this chain.** The sweep is one interpreter PER PAGE through `xargs`,
so every page started after the commit reads the new file: the run splits in
two at a line nobody wrote down, and only the builder who started it knows
where the line falls.

The SH11 builder caught it, worked out the exposure itself -- exactly one page,
p001, in flight at the moment of the commit -- and logged it. That is the right
response, and the reason it was cheap is that the diff only touched pages whose
first trace had already failed.

So, both ways:

- **Control**, committing a tool: name the step, say whether a run of it is
  live, and state what a split run would differ in. If the change can alter a
  page that currently succeeds, say so and ask for the run to be restarted
  rather than hoping.
- **The builder**, receiving one: you know the start time and the shape of the
  run. Work out which pages fall either side, say so, and re-run the ones that
  need it. A run that cannot be split cleanly gets restarted, and that is a
  cost control pays for committing mid-run, not an argument for leaving the
  fix out.

**And the general shape:** a long step is not atomic just because one command
started it. `nohup`, `xargs`, a `Pool`, a shell loop and a single long-lived
process all behave differently when the file on disk changes underneath them,
and the only person who knows which one is running is the one who ran it.


Two real incidents on the 8608 build trace to loose staging:
a rename-only commit that silently dropped four files' content edits
(the `git mv` staged instantly, the content edits never got staged and
were lost until re-applied), and 25 image crops swept into an unrelated
commit by `git add -A`. Both are preventable:

1. **Never `git add -A` / `git add .` during an issue build.** Stage by
   **explicit pathspec** of the rule's expected file set. Several rule
   scripts self-stage (`r060_md_to_html.sh`, `r070_html_cleanup.sh`,
   `r080_split.sh`, `r100_toc_category.sh` run `git add`/`git rm`), so the index may already
   be partly populated when you arrive — reconcile it deliberately, per
   file, before committing.

   **AND `git commit -- <path>` COMMITS THE WORKTREE FILE, NOT WHAT YOU
   STAGED.** A pathspec on `git commit` bypasses the index for those paths
   entirely, so a file you deliberately staged in part — `git add -p`, or a
   change you were holding back for the owner — goes in whole. The two
   defences in this section pull against each other here: committing by
   pathspec is what stops a sibling's self-staged output being swept
   (*Commit by pathspec while a sibling builds*), and it is also what
   defeats partial staging.

   MEASURED on SH8605's step 330: the 14 reprint credits were being held
   uncommitted for an owner ruling, and a pathspec commit of one article took
   the held credit with it. Caught and amended before any push.

   **So: a file you are holding back in part does not go in the same commit
   as a file you are committing by pathspec.** Either finish the holding-back
   by keeping the held hunk out of the worktree (stash it, or keep it in a
   scratch copy), or commit that file separately from the index with no
   pathspec on `git commit`. And before any commit during a build, read
   `git status --short` and `git diff --cached --stat` and check that what is
   about to go in is what you meant — the pathspec is not the whole answer.

   **When TWO agents share one working tree, an explicit pathspec is not
   enough — commit by pathspec too.** The index is shared, so a rule script
   that `git add`s its output and a supervisor that commits a rule change
   land in the same commit, whichever of them runs `git commit` first. It
   happened three times on the 8611 build; on the third,
   `issues/8611/8611.html` — step 060's output, staged by its own script —
   went into a commit about r040 and r050's verification blocks.

   ```bash
   git commit -m "…" -- path/one path/two     # ignores the rest of the index
   ```

   **And a dispatched agent NEVER runs `git stash`.** It is the one git verb
   that reaches outside its own file scope by design: `git stash` takes the
   WHOLE working tree, including the other session's uncommitted work and
   your own edits to files the agent was never told about, and a
   `git stash pop` that hits a conflict leaves them half-restored. On 8611 a
   helper sub-agent ran `stash … pop` around its work while two sessions were
   writing; it happened to be clean, and it was luck rather than design.

   Nor `git checkout -- .`, `git restore .`, `git reset --hard`, or
   `git clean`. An agent that wants a pristine file reads it from `HEAD`
   (`git show HEAD:path > /tmp/…`) and leaves the tree alone. Put this in the
   dispatch briefing; the agent cannot infer it from the rule it was given.

   A pathspec commit takes those paths' working-tree content and leaves
   everything else staged for whoever staged it. `git add -A && git commit`
   is the exact opposite and must not be used by either side.
2. **Rules that BOTH edit content AND rename** (rule 260 is the prime
   case: it rewrites the h1/`<title>` *and* `git mv`s the file) are the
   danger zone. `git mv` records with 100% similarity ("0 insertions")
   if the content matches; if you staged the rename before the content
   edit landed, the content is silently lost. Stage the content edit
   and the rename together, then verify (next step).
3. **Post-commit verification is mandatory — verify HEAD, not the
   working tree.** After every commit run:
   ```bash
   git show --stat HEAD          # file list matches the expected set?
   git status --short            # MUST be clean; a dirty tree = something unstaged
   ```
   For a content+rename rule, additionally `git show HEAD -- "<new path>" | head`
   and confirm the content diff is non-empty (not a bare rename).
   Checking the *working tree* passed verification while the *commit*
   was empty is exactly how the rule 260 loss went unnoticed.
4. **Commit large binary source assets in their OWN commit.** The scan
   PDF (`64er_19xx-xx.pdf`, ~95 MB) and image-crop batches are permanent
   git objects — don't let them ride along in a metadata/content commit.
   On 8608 the 94 MB source PDF landed inside the "rule 100 toc_category"
   commit, making a metadata change weigh 206 MB and muddying the diff.
   Stage binaries deliberately, on their own, with a message that says so
   — the commit boundary is the only place this stays legible in history.

## Scope confinement (every sub-agent brief)

Add to every dispatch: **the sub-agent may write only the files its
rule owns.** All scratch/rendered artifacts go under
`/tmp/64er_<YYMM>_*` or `issues/<YYMM>/_tmp/` — never loose in the issue
directory. (8608 accumulated `Archive.zip`, `out.txt`,
`png/{bw,c,…}/` and stray page crops in the issue dir from agents
overstepping.) A sub-agent that renders/crops for its own OCR must
delete or /tmp-scope those files; the issue dir holds only shippable
content.

## Cross-cutting rule: A CHECK IS BROKEN IN FOUR WAYS, AND ONLY ONE OF THEM SHOWS

SH10 found four of control's checks broken, each in a different way, and
**every one was found by READING the block, not by running it** — three of them
could not have been found by running it:

| rule | the break | what a run showed |
|---|---|---|
| r005 7g | **could not pass** — `Path("issues")` against a cwd where it does not exist, so the ruling file was never read | red for ever, on a correctly ruled page |
| r005 4b | **could not run** — called `R.drop_area_inside_mm2()`, a function that has never existed | AttributeError, the first time anyone tried |
| r230 check 2 | **could not fail** — printed its findings and exited 0, so `\|\| rc=1` never fired | green for ever |
| r280 canary | **could not fail** — `grep … && echo "✓"`, which returns 0 when the canary is MISSING and when it was never set | green for ever, silently |

**The two that report green for ever are the dangerous ones.** A check that
cannot pass annoys somebody into looking at it within one issue. A check that
cannot fail is indistinguishable from a passing check, and nobody looks again.

**SO EVERY CHECK IS EXERCISED IN THE FAILING DIRECTION BEFORE IT SHIPS** —
r000 has said this for months, and these four shipped anyway because the
sentence was read as advice. Plant the defect, see red, remove it, see green.
If the check cannot be made to go red by any input, it is not a check.

### A SELF-REFERENTIAL GATE IS ONLY AS GOOD AS ITS BACKSTOP — AND THE BACKSTOP WAS NEVER MEASURED

**This is not a newly found broken check, and an earlier draft of this section
wrongly claimed it was.** That `fold_gate()` measures its own arithmetic on a
certified page is already recorded in two places, and has been for a month:
`r005_masters_spread.md` and the code comment at `r005_masters_spread.py`,
which signs it *"(control, 2026-11-03)"*. Both say the same thing — `x0` was
set from the fold two lines earlier, so "gutter vs fold" is zero by
construction (8701: every certified page ±0.02 mm), and the gate therefore
says only whether anything vouches for the gutter. Both then name what is
supposed to read the artefact instead: **`gutter_margin_mm`**, master edge to
this page's first ink, which owes nothing to `x0`.

**What 8703 p010 adds, 2026-12-03, is the measurement nobody had taken: that
designated backstop is too coarse to be one.** It compares a page against the
median of its own half's certified pages at `GUTTER_MAD_K` = 4 sd, and the sd
is ~1 mm (8701), so **a 0.4–1.4 mm shift sits inside its own noise**. The
self-referential gate was acceptable only because something else was believed
to cover it. Nothing covers it.

What it let through, measured: p010's fold was the right fold wrongly fitted —
68 inliers for six punches dragged the line to +0.41° against the holes' +0.17°,
so the fitted line ran beyond the true fold by +0.36 mm at y 30, +0.86 at y 148
and **+1.41 mm at y 280**. The strip between the two lines is never painted,
because the fill starts at the fitted line. In this frame that strip is **bare
scanner bed** — p010's conjugate is p183, whose Zahlkarte was torn out of this
copy along the fold — so the master takes a 0.9–1.4 mm sliver of navy-black bed
and torn fibre down its lower gutter: dark pixels 0–4 % to y 190, 12 % at
190–215, 30 % at 215–240, **57 % at 265–290**. Reader-visible.

**Neither available gate saw it.** `fold_gate` is tautological, and the
gutter-margin check compares the half's median against K=4 MAD (sd ~1 mm on
8701), so a 0.4–1.4 mm shift sits well inside its own noise.

**The rule this gives:** a gate must compare the quantity under test against
something measured **independently of it**. For the fold, that independent
measurement exists and costs nothing — the conjugate page on the same sheet
side, through `d(N) + d(193−N) =` the sheet's overlap (see *AN OWN-WHITE STEP
MID-ISSUE*'s neighbour, the pair identity). Any gate that can only be computed
from the artefact it is judging is decoration.

### AND A FIFTH: A CHECK THAT ANSWERS A NEIGHBOURING QUESTION

The four above are broken. This one works perfectly and is still misread,
which makes it harder to catch: it answers a question next to the one you
asked, and the answer sounds like the one you wanted.

MEASURED, SH10, 2026-11-16. Control asked for a sha over every page's
`masters600` stamp, before and after the re-derive, to prove nothing but the
six moved pages had changed. It came back clean — 158 of 160 byte-identical,
the two differing only in override notes — and that **does** settle what it was
asked: the trace is deterministic and the new cap moved no traced box.

**The builder then said what it does not settle: the stamp carries no pixel
hash.** `BED_REACH_MM` acts on `keep` AFTER the trace, so by construction it
cannot change a stamp — identical stamps are exactly what a working cap
produces, and a broken one produces them too. Whether any page's PIXELS changed
is a different measurement, the per-page sha over the images themselves.

So, before accepting a green: **name the thing that would still be green if the
change had done nothing, and the thing that would still be green if it had done
something terrible.** If the same check is green in both worlds, it is evidence
about the machinery, not about the output. Metadata identity is not output
identity; a log line saying a step ran is not the step's result; a row count
matching is not the rows matching.

### AND A SIXTH: A GATE WHOSE ANSWER THE CHANGE ITSELF ALREADY FIXES

The fifth answers a neighbouring question. This one asks the right question in
a form the change has already settled, so the measurement is real, the number
is correct, and it carries no information at all. It is "cannot pass" from the
table above, but arrived at by reasoning rather than by a bug, which is why
exercising it in the failing direction would not have caught it — there is no
input that makes it go green.

MEASURED, SH10, 2026-11-16. Control made one condition non-optional before the
PDF: after cutting `BED_REACH_MM` from 5.0 to 0.5, **no page may gain retained
bed**, split by which side of the traced line the gained pixels fall on. Bed
kept OUTSIDE the line is cropped at the a4 window and costs the reader nothing;
bed kept INSIDE it is damage.

The builder refused the split and was right. Read `r005_masters_sheet.py`: the
cap only withdraws the drop from pixels between D and 5 mm **inside** the line
— `near` is true outside the page as well, so a bed sliver still goes whole at
either cap. **Every pixel a smaller cap restores is inside the line by
construction.** The split could only ever return 100 % inside / 0 % outside,
and it did, on all three moved pages: 031 112,847 px, 163 5,823 px, 001
2,566 px, all inside, all at depth 0.5–5.0 mm, with `keep(0.5) ⊇ keep(5)`
holding everywhere. A gate that returns the same answer whether the change
repaired the page or ruined it is not a gate.

**So before making a check a gate, state what a PASS would look like and
check that the change can produce one.** If the mechanism forces the answer,
the question is about the mechanism, not the output — ask a different one.

**THE QUESTION THAT DID WORK WAS NOT GEOMETRIC.** The restored pixels are
inside the line either way; what matters is whether they are print or bed. That
is a colour question, and it separated instantly against each page's own bed
(luminance, and blue-minus-red, measured on bed > 1 mm outside the line):

| page | restored | that page's bed | verdict |
|---|---|---|---|
| 031 | 54.9 / −10.4 | 39.8 / −0.3 | the slate panel — PRINT |
| 163 | 49.7 / −25.0 | 33.9 / +1.3 | the olive field's own dots — PRINT |
| 001 | 41.6 / −3.4 | 32.3 / +2.6 | too close to call on colour |

001 is the instructive row: nine luminance apart and six on B−R is not a
separation, and colour alone would not have cleared it. It was cleared by
geometry after all — its 2,559 px lie at sheet x 19–361 and its a4 window
starts at x 383, so none of them ship. **Two different questions were needed
for three pages, and neither one answered all three.**

And both were confirmed by eye on `gain_{031,163}_look.png` before the gate was
called satisfied. The crop settles in a second what the statistics argue: on
031 the magenta carries the panel's halftone grain while the bed is flat and
plainly separate beside it.

### AND A DETECTOR'S POSITIVE CLASS CAN SWALLOW THE THING IT PROTECTS

The sweep built to guard this change classed bed as **dark and neutral**. So
does a slate halftone panel. On 031 the sweep therefore reported 35,605 px of
"retained bed" that were the panel itself — it called the repair the damage.

**A detector is measured against the page's own print before it is trusted, not
only against the page's own bed.** Plant print in the positive class and see
whether it is rejected. If the test for X also accepts not-X, a page that
"gains X" may have gained not-X, and the sweep will argue confidently for
reverting a fix.

**AND THE SAME TEST CHANGES PRICE WHEN IT CHANGES JOB.** SH11, 2026-11-25:
`prop_mask` asks "is this the yellow prop under the sheet?", and it was used in
two places. In the PAPER mask its false positives are free — printed orange is
not paper either, so mistaking one for the other costs nothing. OR-ed into the
BED mask it decides what the SHEET IS, and there the same false positives let
the flood climb a page's own full-bleed orange from the trim: p001's detected
foot collapsed by up to 61 mm and the master lost 3.3 mm of print at the
fore-edge corner. The test never changed; the question it was answering did.

So when a predicate is reused, **re-price its errors for the new question**:
name what a false positive does HERE, not what it did where the test was
written. A mask that merely excludes is cheap; a mask that defines the thing
being measured is not.

### AND A BEFORE/AFTER WINDOW MUST NOT BE DERIVED FROM WHAT CHANGED

The same sweep measured bed-coloured pixels **within 2 mm of the bed the drop
removed**. The smaller cap removes far less bed, so the window shrank with the
change it was measuring, and 163 read 8,312 px BETTER — a page cannot be
cleaner for having cleaned less, and that impossibility is the only reason it
was questioned. Re-anchored to the traced line, which does not move, 163
rises 44,329 → 47,177, the opposite direction.

**So both runs are measured in a frame fixed by something the change cannot
touch.** A window defined by the altered quantity reports the change as
improving whatever it worsened, and the sign of the error is the convenient
one.
### AND A GATE THAT READS A SUMMARY IS BLIND TO WHAT THE SUMMARY THREW AWAY

MEASURED, SH11, 2026-11-25. 005's size gate asks whether a traced page is one
of the sizes this issue actually has, and it reads the traced box's **extent**.
Four lines in any arrangement have an extent. p180's tracer put the bound-in
card's left line at +3.08 deg and its right at −6.64 — 9.72 deg out of parallel
— and that wedge measured 150.1 × 207.3 mm, a Zahlkarte to within a millimetre.
The gate passed it, and the master shipped cut on the slant with the right
column of the order table clipped away.

**Nothing was broken.** The gate asked the right question about the right
object and got a correct answer: the extent really was 150 × 207. What it
cannot do is tell that shape from the rectangle sharing its extent, because the
summary it reads — two numbers — has no room for the difference. This is not
the fifth above, which measures a neighbouring object, nor the sixth, which
asks a question the change has already settled. This one measures the right
thing through a lens that cannot see the failure, and reports green in perfect
honesty.

So when a check reduces a structure to a number, **name what the reduction
discards and ask whether a defect can live there.** A size does not carry a
shape. A total does not carry a distribution. A page count does not carry which
pages. A byte-identical artefact does not carry whether it was rebuilt.

**And the giveaway, in hindsight, was that the step already held the missing
dimension.** Every page's log line prints its four edge tilts; p180's said
`edges L +3.08 R -6.64` in plain sight in the sweep log, and the step's own
PAPER MAP cross-check had flagged the page as well. A quantity that is measured
and published but never gated is a defect waiting for somebody to scroll past
it — if it is worth printing, say what value of it is wrong.

### AND A CHECK IS UNTESTED UNTIL ITS CASE ACTUALLY OCCURS

SH11, 2026-11-25. In one night, five checks and one tool mask were found
wrong, and **not one of them had been broken by a change.** Each was waiting
for the first instance of the thing it was written for:

| what | the case it had never met |
|---|---|
| r005 size gate | a traced box that is a wedge |
| r005 `prop_mask` in the bed | a full-bleed page whose own ink reaches the trim |
| r005 check 4b | a page rescued by the `INK/BED RETRY` |
| r005 check 3 | a cyan-only card, where the projection finds the cut |
| r005 check 4a | a colour cover, where dark AND prop are both print |
| r005b window cache | a page re-mastered after it was measured |
| r005b check 5 | a previous run to compare against — still never met |

Every one had been green for issues, and the greens were honest: the input
that would have exposed them had not been built yet. **A check that has never
met its case has not been tested by having passed**, however many times it
passed, and that is a different claim from "a check you have not seen fail",
which is about the check's own wiring.

So two things follow. When a STEP gains an outcome it did not have before —
a new branch, a new class, a rescue path, a cache — **every check that reads
that step has just acquired an untested case**, and the ones worth re-reading
are named by that outcome, not by the diff. And when a check's case arrives
for the first time, the first green is the one to distrust: read the figure
against the artefact by hand, once, the way the SH11 builder read a trim line
against a page class and an a4 pattern against a real stamp. Four of the seven
above were found that way. None were found by a run.

### AND READ THE COUNT BEFORE THE ROWS — A CHECK CAN MEASURE ITSELF

SH10, 2026-11-16. Hunting for pages whose PDF cache predated their repair,
control ran three checks before the one that answered. The first reported
**160 of 168** pages stale; the second and third reported **168 of 168**.

All three were wrong, and none of the three was wrong about the pages. mtime
was reading r005b's whole-issue re-cut. A PIL `LANCZOS` reduction is simply a
different image from `magick -resize 25%`. And `case "$ae" in 0)` never matched
because `magick compare -metric AE` prints `0 (0)`. The right check found
**166 at AE 0**, one page genuinely stale, and one differing by design.

The tell was available in each case before a single row was read: a finished
issue that has passed every step does not have 168 broken pages. **When a check
fires on its whole population, or on all but a handful, the first hypothesis is
the check, not the corpus** — and the cost of testing that hypothesis is one
page compared by hand against a known-good answer.

This is the same family as a check that cannot fail, seen from the other end:
one that cannot pass tells you nothing for the same reason, and both are
diagnosed by the SHAPE of the output rather than its content.

### AND A NEGATIVE CLAIM NEEDS THE SWEEP THAT WOULD HAVE FOUND A POSITIVE

"None of X" is the easiest sentence to write and the hardest to support. Twice
on SH10 the builder reported a clean negative it had not checked, and caught
itself both times:

- at 250, "IDENTICAL: 8" was written before reading the **7** its own grep had
  printed;
- at 190, "no own-line head went to `<p><strong>` in set A" was written having
  checked only set B. **290 found one** — article 20's
  `Besonderheiten im CP/M-Modus:` — and the sweep that followed showed 4
  whole-bold paragraphs in the issue, none of them a heading.

Both were self-caught, and in the second case a LATER STEP caught it first,
which is the gates doing their job. But the cost is a reversal arriving after
the report that said there was nothing to reverse.

**So a negative claim is reported with the sweep behind it or not at all:** say
what was searched, over what set, and what the count was. "No X in the 27
files, by `grep -c` over each" is a finding. "No X" is a belief.

**AND THE CLAIM MAY NOT OUTRUN THE POPULATION IT WAS TAKEN OVER.** SH11,
2026-11-25: control swept `prop_mask` over all 184 RAW thumbs, found prop-like
colour only in three cover-leaf edge bands, and told the builder "there is no
prop in this issue". The sweep was sound and the sentence was not — it was a
claim about the issue, and the population was the raws. Measured on the
MASTERS, every levelled page in the issue carries "prop": the rotation fill is
black, and black graded through the low profile renders as a saturated yellow
that passes the test. The builder, measuring there, found exactly that and was
right to. **Say the population in the claim**, so the next reader can see what
it does not cover: "no raw frame carries it outside three edge bands" survives
contact with the masters; "this issue has no prop" does not.

### AND A DICT KEYED BY PAGE COLLAPSES EVERY RECORD BUT THE LAST

The fifth shape, and the one that spread furthest. SH10's override check held
its records in `listed[page] = record`, so **a page's second record replaced
its first** — and p023 ended the build with THREE overrides. The check reported
green while covering less and less of the page as the work on it grew.

**DEMONSTRATED, not inferred**, which is the right way to retire a defect:
with p023's `masters600 OVERRIDE field` line deleted, the repaired check goes
RED naming `regrade_023.py`, while the old one prints
`4 override(s) recorded, 0 defect(s)` — **green over a missing override.** It
had a second fault beside it: any `OVERRIDE` anywhere in a stamp satisfied any
record, so the wrong override counted as evidence for the right one.

**Two of control's own checks had the same shape and are fixed with it:**
r005 check 7g's `accepted[page] = line`, which silently dropped a second or
revised ruling for one page (proven on a two-line ruling file: 1 of 2 lost,
and the one shown was the LAST), and r100's `misprint[printed] = real`, where
two entries printed at the same wrong page would have left one declaration
clearing both.

**So: accumulate a LIST per page, and print the COUNT.** A missing record then
shows up as a number rather than as silence — which is the only form in which
anybody notices it.

**AND TEST THE REPAIR, NOT ONLY THE DEFECT.** Fixing r280's `<code>` strip,
control wrote the INVERSE of the instruction two sections below it — blanking
every `<pre>` block instead of protecting it — having read that instruction
minutes earlier. A candidate planted inside a listing showed it at once:
`listing candidate kept = False`. The repair needs its own two-way test, and a
plausible-looking diff is not one.

## Cross-cutting rule: A MEASUREMENT ON A DERIVED ARTEFACT MEASURES THE DERIVATION TOO

SH11, 2026-11-25 — twice within the hour, by both sessions, in opposite
directions.

**Control** tried to reproduce p001's runaway foot trace on `sheets600`,
because it is 600 dpi and already on disk while the tracer's real input is a
2400 dpi scan that costs six minutes to level. The proxy gave **+2.34 deg**
where the step's own log line said **−1.10**. The arithmetic was fine;
`sheets600` is the GRADED sheet and the tracer reads the levelled RAW array,
and those are not the same pixels. The proxy was thrown away and the real
`level_and_trace()` was run read-only, which reproduced −1.10 exactly and then
gave the cause.

**The builder** measured the yellow at 074's left edge on the MASTER and
reported the prop. In the raw thumb that strip is dark neutral, R−B +5. The
yellow is the levelling rotation's black fill rendered through the separation:
R 255 G 242 B 45, p50 equal to p99 to the digit, in a wedge running 27 px to 3
over 7000 rows — which is that page's 0.2 deg rotation, not an object.

**So measure on the artefact the step you are reasoning about actually reads.**
When that is expensive, pay for it, or name the proxy and what it cannot show.
Both tells here were cheap and available: a number that disagrees with the
step's own log, and a statistic with no spread at all. A scanned thing has
noise; a generated thing is constant.

## Cross-cutting rule: ONE STRAY CONTROL BYTE DROPS A FILE OUT OF EVERY COUNT

**BSD `grep` treats a file containing a NUL as BINARY and prints
`Binary file ... matches` instead of counting it** — so the file silently
leaves every grep-based tally in this chain, and a tally is how almost every
check here works.

MEASURED on SH10, 2026-11-15: a paragraph join at 190 wrote a NUL into article
28's working copy (`»PRINT CHR$(Code)x«\0ausgegeben`), and 210's check 1 then
read **25 of 27** head1 values instead of 26. **A shortfall that looks exactly
like a missed article** — the one shape an operator is trained to chase — with
nothing wrong at 210 at all. The builder found it, replaced the byte with a
space, and scanned all 27 files: that was the only one.

**Two requirements, because they do different jobs:**

1. **`grep -a` in every check that counts**, so a stray byte cannot change a
   number. Without it the number is wrong and looks plausible.
2. **An explicit control-byte scan at every boundary from 190 on**, because
   `-a` makes the count right and HIDES the byte. The byte itself is a defect:
   it is in the published HTML, and no reader's browser should meet it.

```sh
for f in "issues/$ID"/*.html; do
  n=$(LC_ALL=C tr -d '\11\12\15\40-\176\200-\377' < "$f" | wc -c | tr -d ' ')
  [ "$n" != "0" ] && echo "  $n control byte(s) in $(basename "$f")"
done
```

VERIFIED 2026-11-15 after the repair: SH10's 27 files clean, plain `grep`
counting all 27, and **no control byte in any of the 1400+ published files** in
the corpus — so this has not happened before, and the scan is cheap insurance
rather than a known recurring fault.

**AND THE `-a` SWEEP IS NOT DONE, DELIBERATELY.** MEASURED: **63 `grep`
invocations across these rules read an issue's HTML without `-a`, 30 of them
counting** (`-c`, `-l`, piped to `wc`). Patching all of them blind, mid-build,
across thirty files would be a large change for a fault the corpus has never
had — and `-a` only makes the COUNT right while hiding the byte, which is the
actual defect. So **the scan above is the primary defence**, and `-a` goes in
when a check is next touched for its own reasons. r250's check 1 was the first
to be fixed that way, 2026-11-15.

## Cross-cutting rule: NEVER ADDRESS AN ARTICLE BY ITS FILENAME

An article's filename is DERIVED from its printed headline, so it changes with
every issue — and a rule that types one in is wrong on the next issue, silently,
because a missing file reads as an absent rubric rather than as a broken check.

**THREE OF THESE SURFACED IN ONE DAY**, 2026-11-15, on SH10:

- **r200** hard-coded `issues/<YYMM>/<START> Leserforum.html`; SH10's rubric is
  `6 Fragen und Antworten zum C 128.html`, so every check in that block was
  unrunnable. And the stable id is no key either: 46 `class="qa"` articles in
  the corpus carry **six distinct ids**.
- **r240**'s Bücher check globbed `*[Bb]?cher*` and reported
  `Bücher: N/A (no article in this issue)` on an issue whose Bücher article is
  `92 Buchbesprechungen` — false, and it needed a page read to rule out a lost
  input. `head1` is no key on its own either: ten pre-chain Bücher articles
  carry none, and 8701's reads `Hardware`.
- **r080**'s Verification typed `issues/8607` into all five checks, so on SH10
  they had to be substituted by hand before they could be run at all.

**The three answers, in order of preference:** take the file as an ARGUMENT;
find candidates by SHAPE (`class="qa"`, a `head1` band, a `64er.id`) and then
verify the one you chose; take the UNION of two keys where neither is reliable
alone, and say which matched. **Never type a name, and never trust one key.**

## Cross-cutting rule: PROVE THE REPLACEMENT IS RUNNING BEFORE YOU WRITE THE NOTE

A job you stopped and a job you restarted look identical from the inside: the
bookkeeping is the same, the log entry is the same, the message to control is
the same. The only difference is a process, and that is the one thing a
narrative does not contain.

MEASURED on SH10, 2026-11-15. The builder sampled the 3-lane peak correctly
(`peak 10499 MB over 90 s`), killed the 3-lane run as instructed, let the three
in-flight pages finish, wrote LOG.md and two errata entries, and reported the
drop to 2 lanes. **The 2-lane run never started.** The build sat idle from
12:39 to 12:45 and nothing in the issue's own record showed it: masters600 had
stopped at 45 PNGs, the newest three stamped 12:39:19, no `r005`, `xargs` or
`magick` process alive, and two background task outputs of ZERO bytes whose
processes were gone. Control found it on a five-minute watchdog tick that read
`2 processes, 0.0 GB resident, 0 CPU seconds`.

**So: after stopping a job, confirm the replacement with a PID and a NEW
ARTEFACT before writing anything about it.** One `ps` line and one output file
whose mtime is after the restart. Report both.

**AND THE MIRROR: AFTER STOPPING A MIS-DISPATCHED AGENT, PROVE IT WROTE
NOTHING.** MEASURED on SH10, 2026-11-15: the builder started 325's reader B on
TEDMON pp41-55 while reader A was still on the same file — against the
one-writer-per-file rule it had itself stated — noticed within a minute, and
stopped B with `TaskStop`. What makes that a non-event rather than a near-miss
with unknown consequences is the EVIDENCE it then gave: **no `r325-B.txt`
exists, and article 28's mtime is still 21:29:37, before either reader
began.** Absence of the output file plus an unchanged mtime on the shared file
is the proof; "I stopped it quickly" is not.

It reported the slip unprompted, having cost nothing and left no trace anybody
else would have found. That is the behaviour to want: **a near-miss reported
with its evidence is worth more than a clean report**, because the next
dispatch is written by someone who knows the rule can be broken in a minute of
inattention.

### AND `pgrep -f` IS NOT A WAITER — TWO OF THEM DEADLOCK EACH OTHER

The root cause was a waiter loop built on `pgrep -f <pattern>`, and the trap is
not the obvious one. VERIFIED on this machine, 2026-11-15:

- **Self and ancestors are excluded automatically.** `pgrep -f FOO` inside a
  shell whose own command line contains `FOO` returns **0** matches, because
  macOS pgrep excludes the pgrep process *and all of its ancestors* unless
  `-a` is given (so does `pkill`). A self-match test therefore PASSES and
  teaches the wrong lesson.
- **A SIBLING is not excluded.** A second waiter whose command line carries the
  same pattern is matched (verified: count 1). So **two waiters watching one
  pattern see each other and both wait for ever**, which is exactly what
  happened here: neither was waiting on the job, each was waiting on the other.

Wait on what you started, or on what it produces, never on a name:

```sh
"$PY" step.py & pid=$!; wait "$pid"          # the PID you have
until [ -s out/046.stamp.txt ]; do sleep 10; done   # or the ARTEFACT
```

A pattern match is a guess about identity; a PID and an output file are facts.
If a name really is all you have, `pgrep -f '[r]005_masters_sheet'` keeps the
bracketed form out of the matcher's own argv — but prefer the two forms above.

### AND `pkill` STOPS A CHILD, NOT THE LOOP — CONFIRM BY THE ARTEFACT

MEASURED on 8702, 2026-11-16, and it is the same family as the waiter above. A
backgrounded `for` loop reading each page's `pHYs` with `magick identify` was
"stopped" with a `pkill`. The kill landed on the `identify` that happened to be
running; **the loop spawned the next one and went on appending** to
`<tmp>/phys.txt` for as long as nobody looked. The file was then read as
finished, and what caught it was not the stop but a later thumb check tripping
over a malformed row — the half-written line where the kill landed.

A kill is not a stop until the thing it was producing stops growing:

```sh
wc -l <tmp>/phys.txt; sleep 5; wc -l <tmp>/phys.txt   # equal, or it is still running
```

Better, stop the loop and not its child — `TaskStop` on the background task, or
the PID captured when it was started — and then **rewrite the output rather
than trust its tail.** A loop killed mid-write leaves a truncated last row that
every reader after it takes for data.

## Cross-cutting rule: AN AGENT CAN BE STOPPED MID-STEP — LEAVE NOTHING STRANDED

A sub-agent can be halted by the harness at any moment, with no report and no
warning ("no safety verdict for 10 responses in a row" is one way). You cannot
prevent it. Make it harmless instead:

- **The parent commits per ITEM, not per batch.** This is the whole difference.
  A stop during 8611's step 290 left three files edited, unverified and
  unattributed; a stop during the r190 pass left a clean tree, because each
  finished item had already been verified and committed.
- **A stopped agent's edits are UNVERIFIED — assess them, never assume them.**
  Read each against the brief and keep, or take a `git show HEAD:<path>` copy
  and redo. One of 8611's three was wrong against corpus precedent.
- **Never recover with `restore`, `checkout`, `reset` or `clean`.** The tree is
  shared: it may hold another agent's uncommitted work. Recover file by file.
  (`git stash` is already forbidden, for the same reason.)
- **When the harness starts refusing tool calls, stop calling gated ones.**
  Reading and searching need no verdict and keep working. Every retry of a
  blocked call spends one of the attempts before the hard stop, so a retry loop
  guarantees the stop it is trying to avoid.
- **Prefer one script over forty small commands.** Each call is an opportunity
  to be stopped, and a sub-agent that greps forty times has forty of them.

**AND AN ACCOUNT SESSION LIMIT STOPS EVERY RUNNING AGENT AT ONCE.** This is the
case the rest of this section does not cover: not one agent halted, but all of
them, simultaneously, mid-step, with the orchestrator still waiting on
completion notifications that will never arrive. MEASURED on SH8608: an HTTP
429 took out the 006 agent and all three 280 agents together at 00:18, and the
notifications only surfaced on the next turn, hours later.

So after any reset, **before anything else, list every agent that was running
and re-assess its step from the ARTEFACTS** — `git status`, `<tmp>` mtimes, the
step's own outputs — and never from the log's last line. SH8608's 006 agent had
written the by-product `scratch.pdf` at 00:18 and its log read like a finished
step; what it was actually doing when it died was gathering inputs for step 4.
Of the three 280 agents, only one had edited anything (7 files), and that had to
be established by looking, not by asking.

The owner's standing position is *"do not worry about session limits … i am in
charge of the limit, i'll handle it"* — so this is not about avoiding the stop.
It is about the state the stop leaves behind.

## End-of-issue gates (run before declaring an issue done)

The per-rule verifications catch per-rule failures; these catch what
falls between rules:

1. **No stray TODO.** `grep -rn 'TODO' issues/<YYMM>/*.html` must be
   empty, OR every hit must be an entry in `LOG.md` explicitly
   dispositioned (transcribed, or user-acknowledged permanent). Ad-hoc
   markers (`TODO VERIFY LISTINGS ABOVE!`) are invisible to the
   per-rule greps (which each match only their own marker vocabulary),
   so only this generic sweep catches them.
2. **Article-set completeness.** Compare the split article set against
   the printed TOC page entries AND the previous issue's recurring
   rubrics (Editorial, Aktuelles, Leserforum, Fehlerteufelchen, Bücher,
   **Impressum**, Vorschau). Every printed-TOC entry must have a
   matching start-page file. On 8608 the Impressum (printed p.163) was
   dropped before rule 080 and nothing noticed — the next issue's rule 180
   then has no Impressum to expand editor initials from.
3. **LOG.md is the audit trail — every rule contributes.** Any rule
   that finds a body-text gap, an un-transcribable region, a print
   oddity, or a deferred decision writes it to `LOG.md`.

   **A finding belongs to the step that FOUND it, not the step that will
   use it, and it is written down the moment it is found.** The steps that
   read a page — 080 with the scans and the annual index, 130, 170 — see
   things that only matter at 210, 220 or 280, when the page is no longer
   in front of anyone. On 8611: step 080 found that the p65 banner prints
   two lines and that the second, "Tips und Tricks zu Vizawrite (11)",
   makes this article part 11 of a series running since 8601 — a fact 220
   needs and cannot rediscover, because by then the evidence is a crop
   nobody is looking at. It also found the printed index gives "ProDisc im
   neuen Kleid" as p69 where the article is on p89, which only 220 can act
   on. Both went into `LOG.md` with the page and the evidence, at 080.

   A finding carried in someone's head, or in a message, is a finding lost.

   **And `LOG.md` is git-ignored, so it does not reach the next issue.** It
   is the audit trail for THIS build: what was found, what was decided, what
   is still owed. A decision that will recur — the same judgement call the
   next issue and the one after will face — belongs in the RULE, with the
   issues that made it. 8609, 8610 and 8611 each resolved the
   Wettbewerbe-versus-Listings category of a merged "Listing des Monats"
   independently, from evidence, identically, because the answer lived only
   in three ignored files. It is in `r100` now. At issue end,
   **every `LOG.md` "known gap" must be explicitly dispositioned**
   (fixed, or user-acknowledged as permanent) — a scope note like
   "out of table scope, not repaired" must not be the final word on a
   reader-visible defect (e.g. 8608's truncated `84` intro).
4. **No unfilled placeholder comments.** Commented-out
   `<!-- <meta name="…" content="XXX"> -->` templates left by rule 080
   are either filled by their owning rule or deleted — they must not
   ship as litter (8608 shipped 44 stale `toc_title` placeholders).

## Lessons / things to watch

- A sub-agent without a verification gate is just a different opaque
  black box. The verification is the point.
- Sub-agents are happiest with concrete pre-flight decisions: if the
  rule allows judgment (e.g. picking categories, picking a section
  for an orphan listing), make those calls in the orchestrator first
  and pass them in. The sub-agent then has only mechanical work left.
- When a sub-agent says "I couldn't decide X", that's a signal to the
  orchestrator to make the call (or ask the user) and re-dispatch —
  not to accept the half-finished state.

## Per-rule constraints the orchestrator must enforce

- **Rule 080 (split): paired articles never get split.** Two h1-style
  banners on non-adjacent pages can belong to one editorial unit (same
  product/topic, same author, overview + deep-dive). The merged file
  carries two `<p class="intro">`, two `<address class="author">`, and
  a comma-joined `<meta name="64er.pages">`. See the *Paired articles
  — never split* section in `tools/img/scan2ocr/rules/r080_split.md` for the
  signals, the merged-HTML shape, canonical examples in
  `issues/8607/`, and the verification one-liner. Before dispatching
  rule 080 (or any earlier rule that produces the consolidated `.md`),
  brief the sub-agent on this constraint so it doesn't re-introduce a
  second `<h1>` based on the printed banner alone.

## Cross-cutting rule: CHECK THE TOOLCHAIN BEFORE THE FIRST LONG SWEEP

`requirements.txt` at the repo root is the **site generator's** list, not the
chain's. A fresh clone whose venv was built from it runs no step of this chain.
The chain needs, in the repo venv:

```
numpy scipy pillow beautifulsoup4 soupsieve      # 005, 010, 020 and the HTML steps
opencv-python-headless                            # r005_a4_window only (binding "sheet")
pikepdf lxml PyPDF2 lunr python-dateutil pytz     # 006 issue_pdf, and generate.py
```

**And what it does NOT have, because a measuring snippet will reach for them:**
`skimage` and `tifffile` are not installed and are not going to be. Read a TIFF
through PIL or `magick`; `scipy.ndimage` and `cv2` cover what `skimage` is
usually wanted for. MEASURED on SH10: `import tifffile`, in a one-off snippet
reading `cmyk2400`, raised `ModuleNotFoundError` -- harmless, and one failed
call that the list above could have saved.

and on `PATH`: **tesseract 5.x with `deu`** (010), **imagemagick**, **poppler**
(`pdftoppm`), **ghostscript**, **qpdf**, **vice** (`petcat`, step 120), and a
**rust toolchain** to build `tools/img/cmyk_reconstruction` (005).

One command answers the whole question, and it belongs in the hour before a
sweep starts, not in the step that needs the import:

```bash
.venv/bin/python -c "import numpy,scipy,PIL,bs4,cv2,pikepdf,lxml,PyPDF2,lunr,dateutil,pytz; print('venv OK')"
for t in tesseract magick pdftoppm gs qpdf petcat cargo; do printf '%-9s %s\n' $t "$(command -v $t || echo MISSING)"; done
tesseract --list-langs | grep -qx deu && echo 'deu OK' || echo 'deu MISSING'
```

**Why before, and not when it fails.** The missing import is usually not at the
step that stops. MEASURED 2026-10-01, importing 8612 on a second machine: that
venv had five of the twelve packages, and because `cv2` is needed only by
`r005_a4_window` — which a `spread` issue skips — nothing would have noticed
until step 006, about **15 h** into the 005 sweep. The check above took seconds.

**A toolchain can also look absent when it is present.** A non-interactive
`ssh host 'cmd'` does not source `.zprofile`, so Homebrew is not on `PATH` and
every `command -v` says MISSING. Export `PATH=/opt/homebrew/bin:$PATH` in the
command, or run it through a login shell, before concluding anything is missing.

## Cross-cutting rule: THE SCAN IS THE ONLY INPUT — everything else is DERIVED

### Where the scans are

```
/Volumes/S/png/<ID>/NNN.png      the scan masters       -> the descriptor's scan_dir
/Volumes/S/png/<ID>/thumb/       150 dpi thumbnails     -> NOT an input. See below.
```

The masters are the input. A `thumb/` directory may or may not be sitting next to
them; it is derived data and the chain re-makes its own -- the descriptor's
`thumb_150` points into `<tmp>`, never here.

VERIFIED 2026-10-01: 47 issue directories, 8405 through 8612 plus the Sonderhefte.
**A master is an A3 sheet at 2400 dpi OR at 600 dpi, and ONE ISSUE CAN BE
BOTH.** Read each page's own resolution from its PNG `pHYs` chunk
(`magick identify -format '%x'`, px/cm x 2.54); never assume. MEASURED on
SH8602: pages 003-162 at 600 dpi (~5029x7188, ~63 MB), the wrapper and the
bound-in card -- 001, 002, 163-168 -- at 2400 (~20300x28751, ~850 MB). The raw
TIFFs are the same, so there is no higher-resolution original to go back to.
`r005_masters.scan_dpi()` reads it and cross-checks the frame height in mm,
because a wrong `pHYs` would rescale every millimetre constant in silence.

A 2400 dpi master runs to about 900 MB, so an issue is
~180 GB and nothing about it is cheap to re-make.

**AND THE RULE IS THE SCANNER'S, NOT AN ACCIDENT.** Owner, 2026-11-16, asked
directly: *"main magazine is scanned at 2400. Sonderhefte are scanned at
600/2400 depending on bw/color."* So a monthly is 2400 dpi throughout, and a
Sonderheft is 600 on its black-and-white pages and 2400 on its colour ones —
which is why SH09 shows 20 pages at 2400 of 168 and SH10 shows 25, exactly the
colour section and the wrapper. **Nothing has ever been reduced to save space,
and a 600 dpi page has no 2400 dpi original anywhere.** Still read each page's
`pHYs`: the policy says what to expect, the chunk says what is there.

**`/Volumes/S` IS READ-ONLY: READING NEEDS NO PERMISSION, WRITING IS NEVER
PERMITTED.** Owner, 2026-11-19, narrowing the older absolute: *"you may READ
not WRITE"*. Nothing on that volume is created, changed, moved or deleted --
not the raws, not a `thumb/`, not a `tmp/` on that volume, not to free space,
not even a file the step itself just made. It holds the only copy of the
scans, it has no snapshots and it is excluded from Time Machine. A working set
goes under `~/DNB/<ID>/tmp`.

**AND A READ GRANT IS NOT A LICENCE TO INVENTORY THE VOLUME.** Read what the
question needs and stop. On 2026-11-19 the owner asked whether more issues
were available; the answer lives in `/Volumes/S/png/`, and control listed
`scan/`, `other/`, `tmp/`, `Stefan/` and `pdf/` as well -- and was pulled back
with *"just png/"*. The volume holds material that is none of this project's
business. Widen only when the owner names the directory.

MEASURED, and the reason this paragraph exists: on 2026-11-16 control read the
file sizes of SH09's and SH10's raws against 8701's, saw 24 and 27 GB against
154, and inferred that published issues' raws had been *reduced* after
publication — then recommended doing the same to 8701 to free 125 GB. The
inference was wrong in every part. **The two paragraphs above it already said
one issue can be both resolutions, and named SH8602's and SH10's colour
sections page by page.** A measurement of sizes is not a measurement of cause,
and a corpus-wide practice is the owner's to state, never control's to deduce.


### AND THE OPERATOR'S NOTE BESIDE THE SCANS IS A HINT, NOT A MEASUREMENT

Some scan directories carry a note from whoever made them —
`/Volumes/S/png/<ID>/000MISSING.txt`. It is worth reading first: it says what
the operator believes is complete, which spurious files were parked and why
(SH10's names a corrupt 87 MB page and two duplicate re-scan pairs, all moved
to `scan/<ID>/_dupes/`), and that is knowledge the scan itself does not carry.

**But it is prose, and the per-page `pHYs` read is the measurement.**
MEASURED on SH10, 2026-11-15 (quoting the note as it then stood — the six
tail pages were renumbered later that day, see the next rule): the note says
"001,002,167,168 from 2 uncut A3
wrapper sheets, 2400 dpi" plus "19 pages single pages, 2400 dpi (colour section
+ the 4 cards)" — 23 in all. `pHYs` reports **25**: 001-004, 008, 010, 011,
013, 014, 016, 019, 020, 022-024, 027, 028, 031, 034, 163-168. The note is off
by two, which on its own arithmetic moves the colour section from 15 pages to
17.

So: read the note, record what it claims, and then **derive the set and let the
derivation win.** Where they disagree, the measurement is the input and the
discrepancy goes in `LOG.md` — it is not a question for the owner and not
something to reconcile with the operator.

**AND A BRIEF THAT QUOTES THE NOTE IS QUOTING THE NOTE.** Control's SH10 brief
listed the note's figures under the heading "the inputs, already verified on
disk — do not re-derive them". They were not verified; they were read. The
builder derived them anyway, per the `pHYs` instruction above, and that is how
the two-page difference surfaced. **Nothing is "already verified" unless the
brief says which command produced the number.**

### THE OWNER CAN REORDER THE RAWS, AND THE RENAME IS THE WHOLE FIX

The scan order is the order the sheets went through the scanner, and it is not
always the order the issue reads in. Loose inserts are the usual case: SH10's
four blue reply cards were scanned in the middle of the wrapper, so they came
off as 163-166 with two real wrapper pages, a PC-Magazin ad and the Anco back
cover, sitting behind them at 167-168.

**When the owner rules on the order, fix it in the raws, once.** Not at PDF
assembly time, not with a reorder table some later step consults — those put a
second source of truth beside the scans, and every step that reads the raws
directly keeps the old order. The raws are the only input, so the raws are
where the order lives.

OWNER, 2026-11-15, on SH10: *"the 4 blue smaller pages should go to the very
end. fix in original pngs once, tell sibling then"*, and when asked who should
run it, *"you do it"*. Control ran it. **The division still holds** — this is a
rename on the input volume, not a build step; the propagation into
`<tmp>/` was handed to the builder.

**Five things the rename needs, all of them cheap:**

1. **Copy off `/Volumes/S` first — and NOT into the scratchpad.** That
   volume has no snapshots and is excluded from Time Machine. A rename
   cannot lose a pixel, but the script that does it can, and p111's
   pre-edit raw is already gone from there. 4.4 GB and ninety seconds.
   Control put SH10's copy in its scratchpad, which is wiped between
   sessions; **the builder caught it and asked for it to be moved**, and it
   now lives at `<tmp>/recovery/raw-reorder/`, with a README, because it has
   to outlive today — it is not safe to delete until the rebuilt PDF is
   accepted. Name the copies with the **old** numbers and say so in the
   README, or a later restore puts them back in the new order.
2. **Look at the pages.** The operator's note said which were cards and
   which were cover; a montage of the six thumbs confirmed it before
   anything moved. The note is a hint — the rule above this one says so,
   and SH10's note was already wrong about the 2400 dpi count.
3. **Two phases through temp names.** SH10's mapping — 163→165, 164→166,
   165→167, 166→168, 167→163, 168→164 — overlaps itself in both
   directions, so any single sequence of `mv` clobbers. Move all six to
   `T<n>.png`, assert no target survived, then move them down. `mv -n` on
   every move, and a pre-flight that refuses if a temp name already exists.
4. **Verify the rename by INODE, and the copy by SHA256.** Two different
   checks, and both are needed. The *rename* must land the same inode on the
   new name: record `stat -f %i` for every file before, check every one
   after — sizes can coincide, an inode cannot, and the check is instant.
   The *recovery copy* is what you may one day restore from, so before
   anything is deleted it is verified by content hash against the renamed
   original, old number against new. Byte count is not that check; control
   first verified SH10's copy by size alone and **the builder refused it**.
   The full sha256 of all twelve files took 23 seconds. Do the `thumb/`
   directory in the same breath, with the same mapping.
5. **Rewrite `000MISSING.txt` immediately.** It describes the scan order and
   is wrong the moment the order changes. Keep the old numbering in it as an
   explicit old→new table, so the scan order is still recoverable.

**AND THE DERIVED TREE DOES NOT FOLLOW BY ITSELF.** After SH10's rename,
eleven directories under `<tmp>/` plus `a4600/.ocrcache/pageclass.tsv` still
held the old order. Most derived files are a pure per-page function of the raw,
so permuting them is exactly equivalent to re-deriving and costs nothing, where
re-deriving six 2400 dpi pages costs 30-50 minutes at 20 GB peaks. **But permute
only where the page number is not baked into the file's content** — debug
overlays, per-page logs and anything keyed by page, `pageclass.tsv` above all,
must be rewritten or re-derived instead of shuffled. And a class that an
earlier, weaker gate assigned is not carried across a reorder: SH10's four
cards are a flat blue halftone, exactly what the three-column colour gate
cannot see, so all six were re-gated rather than moved.

### AND A RENUMBER MUST REACH EVERY PER-PAGE INPUT, NOT JUST THE RAWS

A page-number permutation has to reach **every `NNN`-keyed store, whether or
not the descriptor names it** — and the descriptor plainly does not name them
all:

| store | what it holds | named in descriptor? |
|---|---|---|
| `scan_dir` | the raw 2400/600 dpi scans — THE input | yes |
| `thumb_150` | 150 dpi thumbs the chain derived from them, under `tmp` | yes |
| `<tmp>/a4win/measured.json` + `NNN.npz` | r005b's own cache of per-page window measurements | **no** |

The third was found the same night as the first two, by the same silent
failure: r005b kept the pre-rename entries and the cards unified to **3518 px
instead of 3500**, with nothing missing and nothing raising. So do not work
from the descriptor's key list — work from "what on disk is named by page
number", and expect to find stores no key mentions.

MEASURED, SH10, 2026-11-16. The rename reached `scan_dir` and
`/Volumes/S/png/SH10/thumb/`. It did not reach `thumb_150`
(`~/DNB/SH10/tmp/thumb150`) — and **r005 measures skew AND chooses the edge
finder on the 150 dpi thumb**, not on the raw. So four of the six moved pages
traced differently from the same raw: new 163 lost 254 px of width (box x0 7 →
265) and the edge finder flipped, 163/164 going to paper/bed and 167/168 to
ink/bed.

**Control's own stale list named `thumb150`** — as one of eleven derived
directories to permute. That was the wrong category and is why neither side
caught it: it is derived from `scan_dir`, and then it **feeds back in as an
input to the trace**. Derived does not mean inert. Anything the chain made and
then reads again is an input from the moment it is read.

**AN INPUT KEYED BY NUMBER FAILS SILENTLY.** This is the whole danger. A stale
thumb at the right number exists, opens, and yields a perfectly good trace — of
the wrong page. Nothing is missing, nothing raises, no gate fires. Compare the
raws, where a permutation that misses a file gives you an immediate error.

**THE CHECK THAT FINDS IT: a moved page's measurements must follow its PIXELS,
not its NUMBER.** The builder caught this because each page's paper fraction
tracked its new number — new 163 read 0.147, which is old 163's value, a card's.
After any renumber, assert for every moved page that its stamp geometry equals
**its old mapped page's**, and that re-derived thumbs equal their old mapped
counterparts pixel for pixel (SH10: mean |d| 0.0 on all six, which proved both
the permutation and the cause at once).

Re-derive the thumbs from the renamed raws rather than permute them — the
generator is read-only on the scan volume and the equality check above then
doubles as proof that the raw rename itself was right.

### A `thumb/` you FIND beside the scans is NOT an input — re-derive it

`/Volumes/S/png/<ID>/thumb/` is **derived data sitting in the input directory**,
and it is not trusted. It may not exist, and when it does you cannot tell what
made it. The evidence, on the scan volume itself:

- **Two generator scripts, and they disagree.** `create_thumbnails.sh` uses
  `convert -resize 6.25%` (Lanczos) and branches by page range because that
  issue's scans were *mixed resolution* -- 25% for its 600 dpi pages, 6.25% for
  its 2400 dpi ones. `create-thumbs.sh` uses `magick -scale 25%`: a different
  scale AND a different filter (`-scale` averages, `-resize` does not).
- **One of them skips files that already exist** ("Thumbnail exists, skipping"),
  so a `thumb/` directory can be a *mixture* of two methods.
- **Neither records which ran.** Nothing in the directory says.
- **They are not always there.** VERIFIED 2026-10-01: 8608, 8610, 8611 and 8612
  have a full set at 16:1; **8505 has 188 masters and no thumbs at all.**

**Why this is not pedantry.** Step 005 measures *skew* on the thumb and applies
that angle to the 2400 dpi master, and the `sheet` variant measures the paper
mask, the parity gate and the **colour pool** on it too. A thumb at the wrong
scale, or made with the wrong filter, does not fail -- it silently levels every
page by a wrong angle and grades it against the wrong paper, and nothing
downstream can see it. Worse, r005's thresholds (`lum > 170`, `max - min < 40`,
the "2-6 levels" validation) were measured on **8610's** thumbs, i.e. on one
particular filter at one particular scale. They do not transfer to a set made
the other way.

**So: if a step needs thumbs, the chain makes its own**, into `<tmp>/thumb150/`,
and the descriptor's `thumb_150` points THERE and never at the scan directory.

```bash
# Derive the thumbs this build will use. -scale, NOT -resize: see below.
mkdir -p "<tmp>/thumb150"
for m in <scan_dir>/[0-9][0-9][0-9].png; do
  # SCALE BY THE PAGE'S OWN dpi, never a fixed 6.25%. A MASTER IS 2400 dpi OR
  # 600 dpi, and an issue can be both: SH8602's interior (003-162) is 600 and
  # only its wrapper is 2400. Run verbatim with 6.25%, 160 of its 168 thumbs
  # came out 317x449 px -- 37.5 dpi, not 150 -- and step 005 could not run.
  d=$(magick identify -format '%x' "$m" | awk '{printf "%d", $1*2.54+0.5}')
  magick "$m" -scale $(awk "BEGIN{printf \"%.6f\", 150/$d*100}")% \
    "<tmp>/thumb150/$(basename "$m")"
done
```

**`-scale`, and the choice is measured, not stylistic.** The ratio is
`150 / the page's own dpi` -- 6.25% at 2400, 25% at 600 -- but the *filter*
decides the pixel values, and r005's thresholds
(`lum > 170`, `max - min < 40`) are pixel values. Compared against the thumbs
actually sitting beside the scans, on 8612 p050:

| derivation | mean abs diff | max |
|---|---|---|
| **`-scale 6.25%`** (16x16 box average) | **0.00** | **0** |
| `-filter Box -resize 6.25%` | 0.49 | 9 |
| `-filter Triangle -resize 6.25%` | 2.58 | 41 |
| `-resize 6.25%` (default Lanczos) | 2.77 | 39 |
| `-sample` / `-filter Point` | 7.54 | 101 |

`-scale` is byte-identical -- VERIFIED on 8612 p002, p050, p150 and on **8610
p050, the issue r005's numbers were measured on**. So this derivation reproduces
exactly the set every constant in r005 came from, and the constants transfer
unchanged. Plain `-resize` would have moved a third of the pixels by more than
two levels and up to 39, against a threshold whose window is 40 wide.

**THE NAME VARIES, THE RULE DOES NOT.** This is written about `thumb/`, but
what is actually beside the scans differs per issue: `thumb/` on 8612 and
SH8601, **`thumbs/` on SH8602**, plus `widths.txt`, `widths_debug.txt`,
`widths_preview/`, `rotate.log`, `thumbs.log`, `colors.txt`. **Every derived
artefact you find in the scan directory is untrusted, whatever it is called.**
Do not match on the name `thumb`; treat anything that is not a `NNN.png`
master as something a previous tool left behind. Re-derive what you need.

**EXCEPT A NOTE A HUMAN LEFT** — a `README`, a `.txt` in prose. It is not an
input, and it is not a leftover either: it is a CLAIM ABOUT THE INPUT, and the
chain cannot see what it claims. Read it, then check the claim against the
masters it names — the date, the md5 against its neighbours, the folio in the
footer — before the sweep. SH8605's `00README.txt` said "160 missing from scan,
still have to be done!"; p160 had been scanned four weeks after every other
master, under different conditions, and the note was never removed. Applied as
written, the rule said ignore it; applied as written, the rule would also have
been right to ignore it only after somebody looked.

A thumb a build DERIVED is reproducible; a thumb it FOUND is an artefact of
whichever script ran last. The point is not that the found ones are wrong today
-- for 8612 they are identical to what this command makes. The point is that
you cannot know that without checking, and the check is the derivation.

**Then verify:** one thumb per master, no orphans either way, and every thumb's
width and height within **1 px** of its master's / 16 -- per page, because page
widths vary within an issue (8612 runs 20485 to 20862 px) and a set made from
different scans will not track them. Do NOT test for equality: masters are not
multiples of 16 and `-scale 6.25%` rounds to nearest, so a 20485 px master gives
a 1280 px thumb, not 1281. `ceil(w/16)` reports 9 false mismatches in 8612's
first ten pages; the 1 px test reports 0 of 200.

**NEVER WRITE INTO `/Volumes/S/png/`. Nothing stops you** -- the volume is
writable and the files are not mode-locked; the only thing protecting the only
irreplaceable input this project has is that you do not do it. Derived data goes
under the descriptor's `tmp`. If a step seems to want an output beside its input,
the step is wrong.

### Everything else, the chain made

**The chain has ONE input: the scan masters** (2400 dpi or 600 dpi; see above). Every other file it
reads, it made -- `masters600`, `sheets600`, `cmyk2400`, `geometry`, the OCR
blocks, the article HTML, the issue PDF -- or it is already in the repo, put
there by an earlier issue's run of this same chain.

There is no second input and no exception. A step that appears to need one is
either reading something derived (it is under `<tmp>`), something a previous
build published (it is under `issues/`), or a reference whose location that
step's own rule gives you -- r120's disk archive, the README's release table.
None of those is an input to the chain; they are places the rules already name.

**So a path in these rules that points outside the scan directory, the issue's
`<tmp>`, and the repo is a FOSSIL.** Earlier versions of this chain put derived
data in other places, and when the chain changed the data moved and the sentence
did not. Found 2026-10-01, all dead:

| rule | pointed at | what it is now |
|---|---|---|
| r150, r160 | `/tmp/64er_<YYMM>_pages/`, `/tmp/64er_<YYMM>_full.txt` | `<tmp>/masters600/NNN.png` and this issue's own OCR |
| r160 | `~/DNB/<YYMM>/<YYMM>-cmyk/600_cropped/<NNN>.tiff` | `<tmp>/masters600/NNN.png` — same page, already deskewed and cut |
| r130 | `issues/<YYMM>/64er_*.pdf`, `issues/<YYMM>/png/` | `<tmp>/masters600/NNN.png` and `<OUT_DIR>/blocks/pNNN.txt` / `NNN.labels.json`. Neither input exists during a build: the PDF is made at 006, late in the build, and there is no `png/` at all |
| r300, r330 | `~/DNB/64er_OCR/OCR-YYYY_MM_64er[_HIRES].pdf` | ~~gone~~ **WRONG — THE ROW WAS THE DEAD ONE.** MEASURED 2026-11-17: 275 PDFs, 17 GB, 1984_04 to SH97, every 1987 monthly among them. Prefer the repo's own `issues/<YYMM>/64er_19XX-XX.pdf` or the scans; use this set for an issue that has NEITHER. Limits and commands: r300, *THE `64er_OCR` SET IS NOT GONE* |

**AND A ROW IN THIS TABLE IS A CLAIM THAT CAN ROT TOO.** The `64er_OCR` row
said "gone" from 2026-10-01 until 8702's builder listed the directory on
2026-11-17 and found 275 files. For six weeks no build looked, because this
table told them not to -- and a declared-dead input cannot surface its own
error: nobody goes looking for what the rule says is not there. It cost 8702's
INBOUND pass six applicable errata, deferred to builds years away on correct
reasoning from a false premise. **When a rule says an input is gone, that
sentence needs a date and a one-command re-check, not a tombstone** -- `ls`
costs nothing and the claim is one `ls` wide. Re-check every "gone" here
before you rely on it, and put the date you looked beside what you found.

**What to do when a path in a rule does not exist.** Do not hunt for it and do
not invent a replacement. Ask which of these it is:

- derived by this chain -> it is under the issue's `<tmp>`, and the rule naming
  anywhere else is stale. `masters600` is the page image (see the rule below);
- a *previous* issue's work -> it is in the repo, under `issues/<YYMM>/`;
- the scan -> the descriptor's `scan_dir`.

Then **record it in `WORKFLOW_ERRATA.md` and carry on** -- do not edit the rule
yourself mid-build. Editing a rule while running it means a later step reads
something different from what an earlier step did, and the record of what
actually went wrong is gone. The orchestrator harvests the errata into these
files **when the build is finished and `WORKFLOW_ERRATA.md` is complete**, never
during -- the same reason, and it does not care who holds the pen. The one
exception is a defect that BLOCKS the build: that is fixed at once, pushed, and
pointed out to the runner, and it is recorded in the errata as having moved
under the build. See r340. (If you are running without an orchestrator, fix it in the same
change as the work; a fossil path costs every future agent the same half hour.)

## Cross-cutting rule: the working directory must be DURABLE

`<tmp>` is the issue descriptor's `tmp`, and everything under it is derived --
masters, separations, OCR, geometry, overlays. Derived is not the same as
disposable:

- **Never under `/tmp` or `/private/tmp`.** Two independent reasons. (a)
  Leptonica rewrites a path beginning `/tmp/` to `$TMPDIR` and tesseract then
  cannot open step 010's work files at all (`FINDINGS.md` section 12);
  `r000_issue.py` refuses such a descriptor. (b) macOS deletes files under
  `/private/tmp` that have not been accessed for three days -- on 8610 that ran
  mid-chain and took `sheets600` 200 -> 11, `masters2400` 200 -> 10,
  `cmyk2400`, `geometry` and the assembled `<ID>.md` with it.
- **What losing it costs.** On 8611 (192 pages, lanes sized by the rule
  below): step 005 **1 h 46 on 11 lanes**, step 010 **78 s on 28**. On 8610
  (200 pages, a hardcoded 6 lanes everywhere): step 005 ~4.3 h, step 010
  ~30 min. Step 020 is ~15 min and one model call a page either way, since it
  is not sized by this machine. Nothing shippable is lost -- the repo holds
  every deliverable -- but a sweep you did not plan is still hours.

  **A timing figure in these files states its page count, its lane count and
  its date, or it is worse than nothing.** r010 carried "~15 minutes for 176
  pages" from the 6-lane era into a run that took 78 seconds, and a reader
  budgeting from it would have been out by a factor of ten.
- Put it beside the scans on a volume nobody cleans, e.g.
  `/Volumes/<disk>/tmp/<ID>` or `~/DNB/<ID>/tmp`, and say so in the descriptor.
  8610 stays at `/private/tmp/64er_8610` by the user's decision, knowing the
  cleaner: that is a choice to re-run, not a default to copy.

**`$TMPDIR_ISSUE` is the shell spelling of `<tmp>`. Export it once, at the top
of the run, and every `<tmp>` in these files is that variable:**

```bash
export TMPDIR_ISSUE=$(.venv/bin/python -c \
  'import json,sys; print(json.load(open("issues/'"$ISSUE"'/issue.json"))["tmp"])')
[ -d "$TMPDIR_ISSUE" ] || { echo "no <tmp> for $ISSUE"; exit 1; }
```

r190's Verification and r060's keep-a-copy both referred to `$TMPDIR_ISSUE`
with **nothing anywhere defining it** (SH8603: both 190 sub-agents substituted
their own scratch dirs, and two parallel parts would have collided on one
path had they not). A variable two rules read and no rule writes is a path
that silently resolves to the filesystem root. Export it, or run the steps
that use it from an environment that has.

## Cross-cutting rule: PARALLELISE TO HALF OF WHAT IS FREE

Every tool that fans out locally sizes itself the same way, and none of them
may hardcode a number:

> **As many lanes as fit in HALF the free RAM, and at most HALF the free
> CORES — where free cores are `cores − load − 4`.**

**ALWAYS, AND FOR EVERY TOOL WE RUN — not only the lane steps.** There is no
step, no machine state and no deadline that exempts a fan-out from this. The
owner's rule, stated 2026-10-24: *use half of the free resources.*

FREE means free *at the moment the step starts*, read then, never carried over
from an earlier step in the same build — this box regularly carries a
**170–290 GiB model server** for another user, which appears and disappears
between steps. "Free cores" therefore subtracts the **current load**, not just
a constant: a step started beside a running build asks for less than the same
step started on an idle box.

**HALF THE CORES IS NEW, AND IT IS HALF OF WHAT IS FREE, NOT OF WHAT EXISTS.**
For a long time only the RAM half was written here and the core cap was
`cores − 4` — which on a 32-core box is 28, not half of anything, and no
smaller at all when the machine was already busy. That cap is what let three
separate incidents through (below).

**A JOB COUNT ALONE DOES NOT BOUND THE LOAD.** Every tool we run threads on
its own, so N jobs × M threads is N×M runnable threads and the two multiply
silently. One thread per lane is part of the rule, not a detail:
`OMP_THREAD_LIMIT`, `OMP_NUM_THREADS` and `MAGICK_THREAD_LIMIT` all = 1.
A shell tool gets both halves by sourcing
`tools/img/issue_pdf/load_clamp.sh`, which exports the thread limits and
clamps `JOBS` DOWN to the ceiling (never up, so a deliberately small run stays
small).

**THE TOOL CLAMPS ITSELF. THE CALLER IS NOT THE GUARD.** Each of the three
incidents was written up afterwards as "pass the right JOBS", and that lesson
is wrong: it puts a machine-wide outage behind a number every caller has to
remember. `make_issue_pdf.sh` carried that advice in a comment for two issues
and still went down, because the one caller that mattered forgot it.

Ask for it, never write it down -- and **let an inherited `LANES` win**:

```sh
LANES="${LANES:-$("$PY" -c 'import r000_issue; print(r000_issue.lanes(19))')}"
```

### `LANES` IN THE ENVIRONMENT IS HOW AN OWNER INSTRUCTION REACHES A STEP

Owner, 2026-11-15, during SH10: *"dont parallelize image work at all THIS
TIME. we need to conserve RAM"*. There was no way to say that to a step which
computes its own width, so the builder monkey-patched the function from the
command line — `import r000_issue; r000_issue.lanes = lambda *a, **k: 1` —
which worked, and which nothing in the chain had told it to do or would have
recorded anywhere.

`r000_issue.lanes()` now returns `int(os.environ["LANES"])` when that is set,
so **`LANES=1 <step>` is serial** and the instruction is visible in the shell
history and in `LOG.md`. A malformed value is ignored rather than treated as 1.

**AND THE `${LANES:-...}` FORM IS NOT COSMETIC.** The three shell steps that
ask for a width wrote `LANES=$(...)` — a bare assignment, which **overwrites
an inherited `LANES=1`**. So `LANES=1 ./r010_ocr_blocks.sh` would have gone
wide anyway, inside the script that had just been told to run serially, with
nothing printed to say so. Fixed 2026-11-15 in `r010_ocr_blocks.sh`,
`r005_masters_spread.sh` and `r145_extract_figures.sh`; verified both ways
(unset -> the computed value, `LANES=1` -> 1).

**A knob the owner cannot reach is not a knob.** When an instruction can only
be obeyed by editing or patching code, that is a defect in these files.

The one argument is **that step's measured peak for one lane**, in GB. It is
the only number worth arguing about and the only one a caller supplies.

**Half, and not all.** The other half is the margin that keeps a long run off
the swap when something else on the machine wants memory part-way through, and
a run that starts swapping is slower than one that never grew. The owner's
rule, stated 2026-09-27.

**Why it is asked and not written.** This box ran both ways inside one
afternoon: with a 350 GB model server resident — 116 GB free, memory-bound,
6 lanes was right — and then without it, 386 GB free, core-bound, 10. Any
constant in a `.sh` would have been wrong in half the day. The hardcoded
`-P 6` that all three steps carried was written when it was true and left
**26 of 32 cores idle** for two hours once it was not.

**The neighbour on this box is not just memory.** `~/DNB/llm/CLAUDE.md`
records that 32 concurrent `magick` processes drove the load to ~975 and the
inference watchdog killed the server; on 2026-08-05 a comparable load panicked
the machine outright, because the compositor missed its kernel check-ins while
the GPU was held. The lane count from this rule is what keeps that from
happening — a step that sizes itself by RAM also sizes itself by cores.

**THE SAME SHAPE HAS NOW COST ANOTHER USER'S SERVER THREE TIMES.** Read these
as one defect, not three:

| when | what ran | what it cost |
|---|---|---|
| 8612 | `make_issue_pdf_mixed.sh`, NCPU jobs, each `magick` taking every core | load ~900, stalled 25+ min; fixed by `MAGICK_THREAD_LIMIT=1` **in that one file** |
| SH8605 | 32 `tesseract` jobs where the lane rule gave 28 | survived only because it ran alone; the same over-subscription had already killed step 030 earlier in that build |
| SH8607 | `make_issue_pdf.sh`, `JOBS=22`, **no thread limits at all** | 1-min load **386**; the memory watchdog emergency-killed another user's **231 GB** model server at 14:11 and again on every restart until the load fell. **It stayed down.** |

The third one is the indictment: 8612's fix was written into the *mixed*
script only, so the plain script never got even the `magick` half, and neither
script ever set tesseract's. One shared file now holds both halves, so a tool
cannot be missing one.

**What this costs us, honestly.** Halving the free cores makes our own builds
slower — on an idle 32-core box the step-005 ceiling drops from 28 to 14, and
on a busy one to single digits. That is the trade the owner asked for, and it
is the right way round: a build that takes longer is a build; a build that
takes the machine down takes someone else's work with it.

**`OMP_NUM_THREADS=1` stays.** It is what makes a lane exactly one core:
numpy and ImageMagick both thread by default, and two layers of parallelism on
one box contend instead of adding. Lanes are the only parallelism.

### Measuring a lane's peak

Run the step, and while it runs:

```sh
ps -axo rss,pcpu,comm | sort -rn | head
```

Take the largest steady RSS **per lane**, counting every process a lane owns at
once. MEASURED for 005 on 8611: **~19 GB** — python holding the 2400 dpi sheet
(~14 GB), or, while it waits on the separator, python idle (~9 GB) *plus*
`magick`'s own copy (~9 GB). ImageMagick at Q16 HDRI holds a 590 Mpx
4-channel page at 8 bytes a channel, which is where its share comes from.

**010 and 145 are still guessing at 3 GB.** That is a placeholder, not a
measurement; take the real number off the next run and put it in.

### NOT for model-call steps

**THE ACCOUNT LIMIT CHANGES NOTHING ABOUT HOW YOU WORK.** Owner, 2026-10-08:
*"do not worry about session limits … i am in charge of the limit, i'll handle
it"*, and *"if it happens, it happens. you'll get the chance to continue. and it
MUST not change anything about your behavior."*

So it is not a consideration at any level. **Do not serialise, throttle, delay,
stagger, batch or re-order work because of it; do not ask about it; do not
mention it; do not treat being cut off as an event that needs handling.** If a
step is interrupted, you will be given the chance to continue — continue, the
same way you would after any interruption, by r000's ordinary re-entry
procedure. Two issues building in parallel both run their model steps when they
reach them.

This paragraph used to say NEVER RUN TWO MODEL-CALLING STEPS AT ONCE, harvested
from SH8605 where 020's evaluation ran alongside 030, met the limit 148 times
and ended 030 in `dehyphenate`. **That was a symptom generalised into a
standing constraint, and the constraint was never the owner's.** The
observation is kept only because it is a plain fact about the chain: these
steps share one credential, so an interruption can land on any of them, and
step 030 is one that has to be re-run from its start rather than resumed. That
is worth knowing about 030. It is not a reason to schedule anything.

020 classify, 020 evaluate and 145 judge fan out over **model calls**, and they
are bound by rate limits and by the credential race in `r000_llm.py` — four
concurrent processes sharing one OAuth file once took out pages 84-176 of an
overnight run. Their `LANES = 4` is a different constant answering a different
question. Leave it alone.

## Cross-cutting rule: AN AGENT'S PICTURES RUN OUT, AND GOING BACK TO ONE IS WHAT RUNS THEM OUT

**There is a cap on the images one agent's request may carry. Past it, every
further image comes back as `[media removed: request limit]`: the tool call
SUCCEEDS, the picture is not there, and nothing the agent does afterwards
brings it back.** The cap is on the REQUEST, and a request only ever grows, so
from the moment it bites, that agent's vision work is over.

**IT IS NOT A COUNT, AND DO NOT PLAN AGAINST ONE.** MEASURED on two builds with
the same model: SH8608's step-325 reader D made **1,159 image reads over 193
crops -- 6.0 looks per crop -- and was never stripped once**, peaking at 417 K
of context. SH09's reader A made 2,991 reads over 127 crops -- **23.5 looks per
crop** -- and was stripped from its ~50th read on, at 598 K. What is budgeted
is the image payload still ALIVE in the request, so the number of pictures you
may look at depends entirely on how many you are still carrying. **Going back
to a picture you have already seen is what exhausts it**, and it is the one
habit that is free to drop.

MEASURED on SH09, 2026-11-06, where this cost a week of credits in one night.
Six step-325 readers hit the cap independently after **43, 55, 56, 57, 63 and
65** image reads:

| | |
|---|---|
| crop reads by the eight sub-agents | **17,107** over **762 distinct crops** — 22.5 each, worst 33.8 |
| of those that could have carried a picture | **about 440** (8 agents x ~55); the other **98 %** returned a blank |
| context per reader | 400-600 K, never reset, mean **228 K of cache WRITTEN per call** |
| spend | **445 M input-token equivalents in 107 minutes** -- 6.3x the most expensive step 325 ever run before it (SH8608, 71 M), and 2.5x a WHOLE normal build (median 175 M) |
| edits produced | **56** |

The readers were killed by the weekly usage limit at 06:47 with the step
unfinished. Nothing was wrong with the machine, the model or the issue: the
agents spent the night asking for pictures that could not be delivered.

### Why the instruction they were following could not terminate

r325 said, harvested from SH8607 where two readers had believed in pages they
never saw: *"for every crop you rely on, confirm the image actually loaded"* —
and the brief made that *"Re-read later, or list the page as not seen."*

**Re-reading is the one action that cannot work.** Each retry appends another
image to a request that is already over the cap, which evicts another image the
agent still needs, which it then re-reads in turn. There is no exit, and every
pass round the loop re-caches a 400 K context. A correct diagnosis — *you have
not seen this page* — was given a remedy that makes the condition worse.

### What any step that LOOKS at a page must do

1. **Look at a crop ONCE.** This is the whole rule; the rest is bookkeeping. A
   reader that looks once and moves on got 1,159 pictures on SH8608. A reader
   that goes back got 50 on SH09. **Forty crops is the default budget for
   planning a wave** -- it is under the lowest point the cap has ever bitten
   (43), so a wave planned at forty is safe whatever the payload -- but the
   budget is a floor you can exceed by reading once, never a licence to re-read
   up to it.
2. **`[media removed]` is a STOP.** The agent finishes the readings it already
   has, writes down every crop it has NOT seen, and hands back. A short honest
   not-seen list is a worklist for the next agent. A retry loop is a bill.
3. **Read a crop once, and write down what it says BEFORE opening the next.**
   The picture is a witness, not storage. A reading that exists only inside an
   image is lost the moment that image is stripped — which is why SH09's reader
   G rewrote its own ledger five times, each version headed *"authoritative"*,
   *"supersedes every earlier reader G line"*, *"only this heading counts"*.
4. **Size the work to the budget, not the budget to the work.** Step 325 needed
   ~762 crops: that is nineteen agent-lives at forty each, not seven agents
   told to look at everything. Split by CROPS NEEDED first, by words second.
5. **A fresh agent gets a fresh cap** — measured six times over. So the shape
   that works is **short waves of small readers, with the orchestrator
   committing between waves**, never a few long-lived ones.
6. **The orchestrator checks for the thrash, because the agent cannot see its
   own bill.** Every sub-agent that looks at pictures reports `crops read /
   crops actually seen`. Any gap means the cap bit, and the rest of its crops go
   to a NEW agent. A report without those two numbers is not a finished report.
7. **Ask whether the question needs a picture at all.** A question about WHERE
   something sits -- how many spaces, which column, how many characters wide --
   is arithmetic over glyph positions, and arithmetic costs no image budget.
   MEASURED on SH09's r325 triage: six monospace spacing sites decided from
   pitch and anchors, **never opened as images**, including twenty lines of a
   reference table (r325, *A SPACING QUESTION IS ARITHMETIC*). Vision is for
   what a glyph IS, never for where it sits.
8. **Its yield lands somewhere DURABLE as it goes** — `issues/<ID>/reviewed/`,
   committed per article. SH09's 723 KB of reader output went to `LOG.md`,
   which git does not track, so an agent killed mid-run lost everything instead
   of one article.

**AND THIS IS NOT A STEP-325 RULE.** The same night, the step 190 sub-agent
read 131 crops **2,226 times** with 1,183 of them stripped, following a rule
that never mentions images at all. Any step that crops a page and looks at it
is subject to this, whether or not its own rule says so — so this is the place
it is written down, and every brief that sends an agent to look at a page
carries points 1, 2, 3 and 6 verbatim.

## Cross-cutting rule: EVERY BASH FENCE IN EVERY RULE MUST PARSE

A `## Verification` block ships as TEXT, so nothing compiles it and a broken one
fails at the shell, mid-build, on somebody else's time. **Two were broken for
exactly that reason**, both found by a builder rather than by the author:

- r005_a4_window's checks 3 and 4 had **no closing `PY`**, so check 3 swallowed
  check 4's text and both died with a SyntaxError. Neither could ever have run
  to completion. They were written during the SH8605 harvest -- by the session
  whose whole subject was checks that cannot run.
- r145's long fence was **never closed**, so 105 lines of prose, headings and
  two tables from *Known limits* onward rendered as code.

**And then the census itself could not see a fifth of them.** Its detector was
`line.startswith('```bash')`, which is false for a fence INDENTED inside a
numbered step -- so it read 142 fences and skipped 20, and the skipped set is
where the next two defects were living:

- r090's step 1 had a column-0 ```` ```bash ```` recipe pasted INSIDE its
  indented `for p in 6 7; do` fence, cutting the loop in two so it could not be
  copied as written. SH8608's builder reported it by hand, because the census
  could not reach it.
- r000's own `OUT_DIR` fence ended `` ``` There is nothing to schedule `` --
  prose on the closing line. In CommonMark that is **not** a closing fence, so
  eleven lines of prose rendered as code in the contract file.

That is this rule's own failure mode, *A CLAIM ABOUT A SET MUST STATE WHICH
MEMBERS IT COUNTED*, committed by the check written to enforce it. The census
below now matches `^\s*```(bash|sh)` and dedents, closes only on a BARE
```` ``` ````, and **prints how many fences it read** -- so "0 failing" can be
read against a number that would drop if the detector silently stopped matching.

Run this after touching any `.md` in this directory. It takes seconds and it is
the cheapest check in the chain:

```bash
cd tools/img/scan2ocr/rules
PY=${PYTHON:-../../../../.venv/bin/python}
"$PY" - <<'FENCECHECK'
import glob, re, subprocess, sys, textwrap
PH = re.compile(r'<([A-Za-z0-9_][^<>\n]{0,40})>')      # <YYMM>, <ID>, <A4> ...
# A fence INDENTED inside a numbered step is still a fence.  Anchoring this at
# column 0 is what hid r090's broken loop and r000's own unclosed fence.
OPEN = re.compile(r'^(\s*)```(bash|sh)\b')
# A closing fence is BARE.  '``` and then prose' is not one -- that is the
# r000 defect above, and the one shape `bash -n` alone can never report.
SHUT = re.compile(r'^\s*```\s*$')
bad = tot = 0
for p in sorted(glob.glob('r[0-9]*.md')):
    lines = open(p, encoding='utf-8').read().split('\n')
    i = 0
    while i < len(lines):
        m = OPEN.match(lines[i])
        if not m:
            i += 1
            continue
        j = i + 1
        while j < len(lines) and not SHUT.match(lines[j]):
            j += 1
        if j >= len(lines):
            print(f"  {p}:{i+1}: fence never closed by a bare ```")
            bad += 1
            break
        tot += 1
        body = '\n'.join(lines[i + 1:j])
        if m.group(1):                      # nested in a list item
            body = textwrap.dedent(body)
        # A PLACEHOLDER IS A VALUE HERE, NOT A REDIRECT.  Substitute it, or
        # every fence carrying one is a false positive: 38 of 141 "fail"
        # without this, every one of them spurious, and a check with a 27 %
        # false-positive rate is one nobody runs twice.
        body = PH.sub(lambda m: 'PH_' + re.sub(r'[^A-Za-z0-9]', '_',
                                               m.group(1))[:20], body)
        r = subprocess.run(['bash', '-n'], input=body, text=True,
                           capture_output=True)
        if r.returncode:
            bad += 1
            print(f"  {p}:{i+1}: {r.stderr.strip().splitlines()[0]}")
        i = j + 1
print(f"{bad} of {tot} fence(s) do not parse")
sys.exit(1 if bad else 0)
FENCECHECK
```

MEASURED: **162 fences** across the rules -- 142 at column 0 and 20 indented
inside a step -- and **0 failing** once the four above were fixed. If that total
ever falls while the rules keep growing, the detector has stopped matching
something; fix the detector, not the number.

## Cross-cutting rule: PREFLIGHT the free space, before step 005

Step 005 is the only step that writes at the scan's full resolution, and the
footprint depends on that resolution. For a **2400 dpi** page it is ~**0.9 GB**
all-in — `masters2400/NNN.png` ~0.33 and `cmyk2400/NNN.tif` ~0.51, plus the
600 dpi derivatives — so a 200-page monthly is **~180 GB**, arriving over four
hours with no check of its own. Running out at hour three loses the sweep, not
just the page.

> **ERRATUM, 2026-11-02.** This said **2.25 GB** a page and **~450 GB** an
> issue, which is 2.5x the truth, and it nearly stopped a build: 8701 read
> 192 x 2.25 = 432 GB, concluded it fitted on neither volume, and was about to
> stream the archive off or skip it. MEASURED on the finished working sets —
> 8701 (192 pp, spread, 2400 dpi): **172 GB total**, masters2400 63 + cmyk2400
> 97 + sheets600 6 + masters600 5 + debug600 1 + geometry 1, i.e. **0.90
> GB/page**; 8612 (200 pp): 174 GB, 0.87 GB/page. A budget that over-books by
> 2.5x does not fail safe — it buys a needless and lossy decision.

For a **600 dpi** page it is roughly **1/16 of that**: there is no
`masters2400/NNN.png` at all (at 600 dpi the full-resolution render IS
`sheets600`), and `cmyk2400/NNN.tif` is written at the scan's own resolution.
So budget per page, not per issue — SH8602's 160 interior pages at 600 dpi and
8 wrapper pages at 2400 cost a fraction of what the formula below assumes.

So before dispatching 005:

```bash
# READ THE TWO FIELDS SEPARATELY.  `set -- $ISS` does not word-split under
# zsh, so $1 became the whole "tmp pages" string and `dirname` was handed a
# path with a page count glued to it (see THE VERIFICATION BLOCKS ARE BASH).
ISS_TMP=$($PY -c 'import r000_issue; from r000_issue import ISSUE
print(r000_issue.load(ISSUE).tmp)')
ISS_PAGES=$($PY -c 'import r000_issue; from r000_issue import ISSUE
print(r000_issue.load(ISSUE).pages)')
df -g "$(dirname "$ISS_TMP")" | tail -1   # free GB on the volume holding <tmp>
# Per page, at that page's OWN resolution: a 600 dpi page costs ~1/16 of a
# 2400 dpi one, so a fixed per-page figure over-books a mixed issue badly.
$PY - <<'BUDGET'
import glob, os
from PIL import Image
import r000_issue
Image.MAX_IMAGE_PIXELS = None
iss = r000_issue.load(r000_issue.ISSUE)
per = {2400: 0.9, 600: 0.06}                # GB per page, MEASURED on 8701/8612
tot = {}
for f in sorted(glob.glob(os.path.join(iss.scan_dir, "[0-9][0-9][0-9].png"))):
    with Image.open(f) as im:
        d = round(im.info.get("dpi", (0, 0))[0])
    d = min(per, key=lambda k: abs(k - d))
    tot[d] = tot.get(d, 0) + 1
print("budget: " + " + ".join("%d pages @%d dpi = %.0f GB" % (n, d, n * per[d])
                              for d, n in sorted(tot.items())) +
      "  ->  %.0f GB total" % sum(n * per[d] for d, n in tot.items()))
BUDGET
```

**Then make it a measurement, not a constant.** The profile gate already
renders three real pages before the four hours (`r005_masters_spread.md`,
*The gate*). Read the footprint off those three instead of trusting the
number above — different page count, different ink coverage, different
compression:

```bash
du -sm <tmp>/masters2400 <tmp>/cmyk2400   # after the 3 gate pages
```

### When it does not fit

**The 2400 dpi artefacts are ARCHIVE. Nothing after step 005 reads them.**
Verified by grep over every rule: 010 OCRs `masters600`, 145 cuts figures
from `masters600`, `sheets600` is the uncut 600 dpi sheet `cut` re-reads,
and `masters2400` / `cmyk2400` appear nowhere outside `r005_masters_*.py`.
Everything the rest of the chain needs is the 600 dpi tier, which is
roughly **1/40th** of the total.

So a volume that cannot hold the archive is not a blocker on the issue:

1. **Stream it off** — after each page, move `masters2400/NNN.png` and
   `cmyk2400/NNN.tif` to wherever the archive lives, or
2. **Do not write it** — the sweep still produces every deliverable.

Either way **say which in `LOG.md`**, because the archive is the only copy
of the separation and "we skipped it" must not be discovered years later by
its absence. What is NOT an option is starting the sweep and finding out.

### The other volume is not the answer

Check the free space on the volume holding the SCANS too before proposing
to move `<tmp>` there. 8610's 200 pages of 2400 dpi source are **159 GB**;
a disk that holds several issues' scans has no room for a working set on
top of them.

## Cross-cutting recipe: page block index (blocks/pNNN.txt)

Several steps (130 place_figures, 160 fill_tables,
170 transcribe_todo_listings, 210 head_meta, 240 rubric_banners) need the bbox of a
specific region on a page -- a caption, a listing block, a header strip, a
banner illustration. The common primitive is a per-page **block index**: one
line per layout block giving its bbox, its label and a short text preview.

**It is an output of step 010**, written by `r010_blocks_index.py` to
`<OUT_DIR>/blocks/pNNN.txt`.

`<OUT_DIR>` throughout the rules means the issue's working directory, which is a
constant at the top of `r010_ocr_blocks.py` and is **not** inside the repo. Ask
the module rather than assuming a path:

```bash
# The repo venv, not bare python3 (CLAUDE.md): the step modules import
# numpy, scipy and PIL, which the system python here does not have, so as
# `python3` this check failed at the import rather than checking anything.
PY=${PYTHON:-.venv/bin/python}
OUT_DIR=$("$PY" -c 'import sys; sys.path.insert(0, "tools/img/scan2ocr/rules")
import r010_ocr_blocks as OB; print(OB.OUT_DIR)')
ls "$OUT_DIR/blocks/" | head
```

There is nothing to schedule and nothing to wait for:
step 010 has already OCR'd every page and already knows every bbox, so the index
is a projection of data we have rather than a second OCR pass. It costs no OCR
and cannot disagree with the corpus.

(This replaces the old rule `9b`, which re-ran tesseract over the delivered PDF
and reduced the TSV with awk. Two OCR passes over the same paper could and did
disagree.)

Lines look like:

```
block=16 label=body bbox=2136x574+390+3736 frac=0.0786,0.5325,0.5093,0.6143 text= 8910 Landsberg 2300 Kiel ...
block=1001 label=header bbox=564x116+2298+240 frac=0.4633,0.0342,0.577,0.0507 text= Aktuelles
```

Grep for the caption / heading / header text you need, then crop:

```bash
grep -iE "listing|tabelle|bild" <OUT_DIR>/blocks/p145.txt
magick <SRC_DIR>/145.png -crop 2136x574+390+3736 +repage <scratch>/crop.png
```

> ### `text=` IS A 200-CHARACTER PREVIEW. A GREP MISS HERE IS NOT AN ABSENCE.
>
> `r010_blocks_index.py` writes `PREVIEW_CHARS = 200` of each block; `nw=` is
> the block's REAL word count. MEASURED on 8611: **1923 of 6834 blocks are
> truncated, and 104,726 words are in the OCR but not in this file** — a
> quarter of the blocks and most of the text on any page with a long one.
>
> This bit on 8611 p097. The 1541 schematic's explanatory paragraph was OCR'd
> into the diagram as one 331-word block; the index shows its first 200
> characters, which are all component labels, so `grep Reparaturkurs` came
> back empty and the paragraph was reported as never having been read. It had
> been. It was 250 characters in.
>
> **The full text is `<OUT_DIR>/NNN.labels.json`.** Grep that when the answer
> "it is not in the OCR" would change what you do:
>
> ```bash
> $PY - <<'PYEOF'
> import glob, json, sys
> NEEDLE = "Reparaturkurs"
> for f in sorted(glob.glob("<OUT_DIR>/*.labels.json")):
>     for b in json.load(open(f, encoding="utf-8")).get("blocks", []):
>         if NEEDLE.lower() in (b.get("text") or "").lower():
>             print(f.split("/")[-1], b.get("id"), b.get("label"))
> PYEOF
> ```
>
> Rules that grep the index for CONTENT rather than for a bbox — r130's
> caption search, r160's Pass 1 and Pass 3, r170's listing search, and this
> recipe — are all subject to this. Use the index to find *where* something
> is; use the JSON to decide whether it *exists*.

**COORDINATE SPACE -- read before cropping.** The bboxes are in pixels of the
graded **600 dpi master** (`SRC_DIR`), which is deskewed and cut to the
sheet's own traced edges on the issue canvas -- NOT exact A4; that is the
delivered PDF's geometry. They are
**not** in the delivered PDF's page space: the PDF page is neither deskewed nor
cropped, so the two differ by a rotation and an offset. Crop from the master,
never from a `pdftoppm` render. `frac=` is the same box as a fraction of the
page, for cropping a render at any other resolution.

For listings and tables, the caption block tells you the column (X, width W);
the code or table region usually sits **above** it in the same column -- walk
preceding blocks whose x-range overlaps to find its top edge.

Everything under `out/` is scratch -- never commit it.

## Cross-cutting rule: THE PAGE IMAGE IS `masters600` -- the PDF comes last

Every rule that needs to look at a page says so in its own words, and several
still say `pdftoppm -r 300 issues/<YYMM>/64er_19XX-XX.pdf ...`. **While the
issue is being built that file does not exist yet**: the PDF is assembled at
the END, by `tools/img/issue_pdf/`. A rule that renders from it cannot run at
all -- 8610 hit this in nine rules, and every sub-agent had to be corrected in
its dispatch. (Once the PDF exists its text layer is a candidate source, per
the section below; the page IMAGE is still this file.)

**THE BAN IS SCOPED TO THE ISSUE BEING BUILT.** Another, already published
issue has no `<tmp>` and its page images are `/Volumes/S/png/<ID>/NNN.png`, the
scans themselves — which is what r330 compares against, and what r150's reprint
checks mean by *look at the other printings*. Only where there is no scan at
all (8404) does r330's `pdftoppm` of a published PDF apply. A sub-agent on SH09
read this ban as global, had no file left for SH8608, and rendered its PDF: see
r150, *WHERE THE OTHER PRINTING'S PAGE IMAGE LIVES*.

The render already exists, and it is better than a `pdftoppm` of the PDF would
be: **`<tmp>/masters600/NNN.png`**, 600 dpi, A4, deskewed, cut and graded by
step 005 -- the same file `r010` OCR'd and `r145` cuts figures from.

```bash
# The repo venv, not bare "$PY": r010_ocr_blocks imports numpy and scipy,
# which the system python does not have, so `"$PY"` makes SRC silently EMPTY
# and every crop below then fails on "/NNN.png". MEASURED on 8611.
PY=${PYTHON:-.venv/bin/python}
SRC=$("$PY" -c 'import sys; sys.path.insert(0, "tools/img/scan2ocr/rules")
import r010_ocr_blocks as OB; print(OB.SRC_DIR)')     # <tmp>/masters600
magick "$SRC/145.png" -crop 2136x574+390+3736 +repage <scratch>/crop.png
```

- The bboxes in `<OUT_DIR>/blocks/pNNN.txt` are **in this file's pixels**
  (600 dpi), so a crop is the bbox verbatim -- no scaling, no offset. `frac=`
  is the same box for a render at any other resolution.
- **`NNN.labels.json` IS NOT IN MASTER PIXELS, and it says so itself.** The
  sentence above is true of `blocks/pNNN.txt` only. This recipe then sends you
  to the JSON for full text (see *the block index is a PREVIEW*, below), and
  that file's `bbox` is at **300 dpi** -- it carries `"ocr_dpi": 300` and
  `"ocr_size": [2728, 3594]` at the top, against a 600 dpi master of
  5457x7181. Cropping a `labels.json` bbox verbatim from `masters600` lands on
  the wrong region; SH8603 got p164's intro instead of the line it wanted, and
  x2 gave the line.
  MEASURED on SH8603 p001, block 2051, which appears in both files: the JSON
  has `bbox [1089, 920, 1643, 1323]`, and `blocks/p001.txt` has
  `bbox=1108x806+2178+1840` — the same box at exactly twice the coordinates
  (3286−2178 = 1108, 2646−1840 = 806). The factor is 2 for a 600 dpi master
  and **4 for a 2400 dpi one**, which is the reason not to hardcode it.
  So: **read `ocr_dpi` from the file rather than assuming either number**, or
  better, use the `bbox_frac` each block already carries, which is
  resolution-independent and needs no factor at all:

  ```bash
  magick <tmp>/masters600/164.png -crop "$($PY - <<'PYEOF'
  import json
  d = json.load(open('<OUT_DIR>/164.labels.json', encoding='utf-8'))
  W, H = 5457, 7181                      # the master, from `magick identify`
  b = next(b for b in d['blocks'] if b['id'] == 2051)
  x0, y0, x1, y1 = b['bbox_frac']        # not b['bbox']
  print('%dx%d+%d+%d' % ((x1-x0)*W, (y1-y0)*H, x0*W, y0*H))
  PYEOF
  )" +repage /tmp/block.png
  ```
- A lower-resolution look is `-resize 12%` of the same file, never a second
  render of something else.
- **No rule says `pdftoppm` any more.** This paragraph used to end "where a
  rule below says `pdftoppm`, read it as crop `masters600/NNN.png`" — a
  standing override that every sub-agent dispatch had to repeat, which is a
  note about a debt rather than a fix. 8611 hit it again at 090, so the six
  rules that still carried the instruction were changed instead: 090, 190,
  200, 210, 240 now name `masters600` at the resolution each asked for
  (`-resize 25%` for 150 dpi, `-resize 50%` for 300, the file itself for
  600). 170's mention survives because it WARNS against `pdftoppm`, which is
  the point.

## Cross-cutting rule: the PDF's text layer is a CANDIDATE SOURCE, not authority

**Since step 006 the delivered PDF does carry a text layer**, and it is not
the same OCR this chain runs: `issue_pdf` renders at **402 dpi** where step
010 reads **300**, and its README records why -- at 300 dpi tesseract
truncates words at the image edges.

So it is worth consulting and worth distrusting in equal measure. MEASURED on
SH8601 over 38 column-edge truncation candidates, anchored on the preceding
word so a longer form elsewhere on the page could not count: **10 recovered,
7 unchanged, 21 undecidable**. And on p090 it is actively worse -- `--psm 3`
interleaved a tinted box with the surrounding body columns and scrambled the
reading order, so a truncation there would be traded for an unknown
reordering.

Use it to GENERATE a candidate for a damaged word, then confirm that
candidate against the master crop. Never quote it as what the print says.

There are exactly two authoritative sources for what the print says:

1. **step 010's block index** -- `<OUT_DIR>/blocks/pNNN.txt`, one line per block
   with its bbox and text, produced by the pipeline's own OCR of the graded
   master;
2. **a 600 dpi crop of the master** at that bbox, read with your own eyes.

Every rule that asks a sub-agent to evidence a word-level claim must ask for one
of those two. Do not ask for a `pdftotext` cross-check: it is the thing being
checked wearing a different hat. This is stated once, here, because it was
previously restated per rule and the restatements disagreed -- two rules called
`pdftotext` void while two others demanded it as the mandatory evidence form,
each citing rule 280 as the authority.

## Cross-cutting rule: CONSISTENCY WITH THE PAGE BEATS CONSISTENCY WITH ITSELF

Where the magazine is inconsistent, **the transcription is inconsistent in the
same places.** Match the page, site by site; do not normalise.

**THE MACHINE NAMES ARE NO LONGER THIS RULE'S EXAMPLE — they are its one
standing exception.** Owner, 2026-10-04: **"space. C 64, C 128, C 16, C 116,
VC 20."** This supersedes the 2026-08 decision for these names only; the rule
itself is unchanged for everything else.

Why the earlier decision did not survive contact with the page: on SH8603 the
body type sets a thin gap that measures neither a closed pair nor a word
space, so "match the page site by site" has no answer to give. r325 part A
alone read the same issue 165 spaced against 99 closed, and 210 had set the
bands closed. An instruction that cannot be carried out consistently produces
inconsistency of our own, which is worse than a house style, because it
masquerades as the paper's.

MEASURED over the published corpus, prose only (`<pre>` and `<code>`
excluded): **spaced 10,312 against closed 393** — `C 64` 5,762/232, `VC 20`
1,897/94, `C 128` 1,739/46, `C 16` 802/16, `C 116` 112/5. The spaced form was
already the archive's overwhelming practice, so this ruling tidies a 4 %
residue rather than overturning anything.

**What it does NOT touch:**

- program text — anything inside `<pre>` or `<code>`, where the string is
  typed in by a reader;
- the index CSVs' titles, which are quoted verbatim and carry `C16/VC20`;
- a filename or an `id`, which are already settled;
- any other `C`-plus-number that is not a machine (`C 64` the note, a column
  label, a formula).

(For the record: this paragraph used to say SH8601 has 344 sites of the
closed-up form. Measured now it has **5**, and the old figure does not
reproduce by any counting I can construct. Do not carry a number forward
without re-measuring it — r000 asks that of timing figures and it holds here
too.)

It follows from the rule this chain already lives by — *typos in print remain
typos in the HTML* — and it costs something real: the published text stays
uneven, and a reader may think we were careless. That is the correct trade. The
archive's claim is that it reproduces what was printed; a house style applied
over the top quietly breaks that claim everywhere it touches, and leaves no
record that it did.

The same reasoning governs `gibt's`/`gibt’s`, `Graphic`/`Grafik`, and any other
pair the paper does not settle: read the page, set what it sets.

**This is not a licence to preserve OUR errors.** A glyph we mis-read is ours
and gets fixed; a form the magazine chose is the magazine's and stays. The test
is always the crop, never the corpus frequency.

## Cross-cutting rule: NO PROCESS NOTES IN ANYTHING THAT SHIPS

Owner, 2026-10-06: **"do not add log messages to shipping code/data."**

Everything under `issues/` is published — the articles, `style.css`, the `prg/`
listings, the PDFs. A comment in any of them is read by a visitor, not by us.
So a shipping file never carries **why we did something, which issue revealed
it, what a check found, or whose decision it was.** That belongs in `LOG.md`,
in the commit message, and in these rule files, none of which ship.

What a shipping comment MAY say is what the thing IS. Compare, in
`issues/style.css`:

```css
--table-shaded: #D6D2B0;   /* a printed grey ground inside a table */   /* fine */
```

against the five-line block I first wrote above the same rule, explaining
SH8604 p46's backtracking table and what typesetting it away would cost a
reader. That is a commit message in a stylesheet. Removed.

**The house style is already there to copy** and it is terse: `/* Colors */`,
`/* light cyan */`, `/* Link Styling */` — 52 comments in `style.css`, none of
them longer than a line, none about history.

This generalises the rule r290 states for HTML comments inside articles
(*the marker is German because the comment is* — say it to the reader, not to
the checker). Same principle, every shipping artefact: a `.txt` listing's `;`
header records the program's errata state, not our reasoning; a PDF's metadata
is the house standard, not a build note.

## Cross-cutting rule: THE ISSUE YOU ARE WORKING ON IS THE SCOPE

Work on the issue in hand. **Do not take on work in another issue unless THIS
issue touches it.**

"Touches it" is a real relationship, not a pretext:

- this issue REPRINTS an article from another one, so the two transcriptions of
  one printed text disagree and the comparison names the error (r330 — SH8601
  fixed 14 such errors in 8510, 8511, 8512 and 8601);
- an erratum in another issue corrects a page THIS issue reprints;
- a shared tool, rule or template that this issue's work has proven wrong.

What does NOT qualify, however tempting: a defect merely *noticed* while working
here, and a corpus-wide gate result. MEASURED: running r310 over the whole
archive reports **327 HARD findings across 33 published issues** — 143 of them
one missing `</html>`, 61 `<li>` wrapping `<p>`, 62 a Discount `<ol type=>` bug.
Most are markup that predates the gate: r310 was written 2026-08-21, and 8409
was published in the repo 2024-08-20. **That is a corpus cleanup project with
its own decision to make, not this issue's tail.**

Report what you noticed, with evidence, and move on. Fixing another issue's
published HTML on your own judgement is the same mistake as fixing the
magazine's typos — you are changing something whose owner did not ask you to.

## Cross-cutting rule: CHANGING A TOOL MEANS MEASURING BEFORE AND AFTER, AND RECONCILING THE DIFFERENCE

**Never change a checker, a detector or a converter without running it both ways
over the same real data and accounting for every finding that appeared or
disappeared.** The delta is the evidence that the change did what you claim; a
new version whose output you have not diffed against the old is an assertion.

Three things the reconciliation must produce, and all three are load-bearing:

1. **The counts, before and after**, on the whole corpus the tool covers — not
   on the example that motivated the change.
2. **An explanation for every difference.** A finding that VANISHED is either a
   false positive correctly removed, or a real defect you have just gone blind
   to. A finding that APPEARED is either a real defect newly visible, or a false
   positive you have just introduced. There is no third case, and "the number
   got better" is not an explanation.
3. **The delta applied.** Newly visible defects get fixed, or recorded with
   their evidence. A tool change that surfaces work and leaves it unrecorded is
   worse than no change.

MEASURED on SH8601, each of these actually happened:

| change | before | after | what the delta was |
|---|---|---|---|
| dump cross-check: hand table -> `da65` | 13 | 13 | *the same 13* — two independent disassemblers agreeing, which is why the swap was trustworthy |
| `da65` symbol lines not skipped | 13 | 63 | 50 phantom mismatches: `L795C := $795C` is a definition, not an instruction |
| indirect addressing added | 25 | 13 | 12 phantom address gaps — `fmt()` raised, the caller swallowed it, `prev` never advanced |
| absolute operands padded | 15 | 13 | 2 syntax-rendering differences, `sta $fb,y` against the monitor's `sta $00fb,y` |
| layout pass on article 125 | 13 | 16 | 2 magazine errors that had been INVISIBLE inside `<p>`, plus 1 real tool fault — holding the count at 13 would have meant re-hiding them |
| bold detector: threshold 1.35 -> 1.50 | 4 found | 3 found | **a false negative**: a genuine `Composite.` at exactly 1.50 was lost, so the change was reverted |
| bold detector: paragraph-initial filter | 10 | 4 | 6 mid-sentence short words; all 4 survivors are the real terms |

Note the sixth row. A change can make the number look better and be wrong:
raising a threshold removed noise AND a real find. **Prefer a false positive to
a false negative wherever a human confirms each hit** — the confirming crop is
cheap, and a defect the tool stops reporting is invisible forever.

## Cross-cutting rule: A CHECK YOU HAVE NOT SEEN FAIL IS NOT A CHECK

**Before trusting any check, prove it can fail.** Run it against data that
should trip it — the pre-edit tree (`git archive HEAD`), a copy with the defect
reintroduced, a deliberately wrong input — and confirm it reports. A check that
has only ever printed "clean" has not been shown to test anything.

This is not caution. It is the single most repeated failure in this chain:
**fourteen separate verification checks have been wrong on first contact with
real data**, each written by someone confident it was right.

| check | what it actually did |
|---|---|
| r180 | name regex excluded a hyphen — 43 false failures |
| r190 | piped through `sort`, which exits 0, so the gate was an unconditional FAIL |
| r150 | filename regex excluded an underscore |
| r160 | counted `<table` inside HTML comments |
| r210 | id list was monthly-only, so `vorwort` never matched |
| r250 | counted comments as tags, and missed `<aside>` entirely |
| r260 | tested the first *letter* against German model numbers (`C 128`) |
| r270 | matched its own explanatory comment |
| r280 | canary string hardcoded from a different issue — 0 hits by construction |
| r300 | `for f in $(grep -rl …)` word-split on filenames containing spaces |
| r310 | flagged an adjudicated printed period it could never clear, so HARD could not reach 0 |
| drop-cap | examined only the first non-intro paragraph, and tested `islower()` alone — found 15 of 17 |
| r330 `verify` | matched dispositions by NUMBER, not text, so a renumbering silently re-pointed 2047 of them |
| cover guard | `magick compare` exits non-zero when images differ, so under `set -euo pipefail` it killed the build with an empty log — plus a threshold on the raw metric (~0.005 of a grey level) and a parse that rejected scientific notation |

The pattern is always the same: the check encodes what its author expected the
data to look like. The data is a 40-year-old magazine.

**Corollary — a gate that always reports the same number stops being read.**
Where a finding is adjudicated and correct as printed, record the adjudication
where the CHECK can see it, not only in LOG.md. Otherwise the count never
reaches zero and nobody looks again.

**Three mechanisms, and this line used to name only the one that was
withdrawn.** It pointed at r290's `PRINTED` comment beside the heading — which
r290 itself retired, because a rule saying "put this English token in a
comment" is a rule saying "write the comment in English", and 8611 duly
commented 22 of 22 in English. Use:

| what is blessed | where | shape |
|---|---|---|
| a whole finding CLASS, with a count | `issues/<ID>/adjudicated.txt` | `key  n  reason`, read by r310's `adjudications()`; r260 reads the same file |
| ONE instance, where the page is the evidence | an HTML comment, **in German**, within 400 characters before it | states what the printed page has or lacks — to the reader, not to the checker |
| an open LIST a gate hands you to walk | `issues/<ID>/reviewed/<key>.txt` | one item per line, via `r000_reviewed.py`; later runs report only the delta. **Commit it** — `.gitignore` whitelists `!issues/*/reviewed/` for exactly this, and without the record the next build has no baseline and the gate reports everything again |

The third is new with the SH8603 harvest and exists for the checks that are
not pass/fail at all: a correct issue produces a non-empty list from them every
run. SH8603 shipped 14 such lines from two r160 checks alone, **all 14
correct.** A list that cannot be emptied gets skimmed, and the one new line in
it gets skimmed with it.

An adjudication clears exactly its count. If the pages now hold more of the
class than the file declares, the extra ones were never looked at, and that is
a HARD failure — not a note. r310 printed `MORE than adjudicated` and exited 0
until the same harvest.

## Cross-cutting rule: SAY WHAT TO READ SEPARATELY FROM WHAT TO EDIT

When briefing a sub-agent, scope of ATTENTION and scope of MODIFICATION are two
different things, and collapsing them silently shrinks the work.

MEASURED on SH8601: a glyph sweep was briefed "do NOT touch … headings",
meaning *do not restructure them*. It read that as *do not look there*, so 247
headings went unswept — and `<h2>Die Befehle zur $priteprogrammierung</h2>`
survived a pass that fixed 100 instances of exactly that defect elsewhere in the
same issue.

So write both, explicitly: **"read everything including headings and table
cells; edit only the words, never the structure."** The same applies to the
other axis — which FILES may be touched — when several agents work one issue at
once.

## Cross-cutting rule: OCR cleanup granularity

Every rule that touches article body text inherits the same
anti-memory granularity rule. Word-level OCR substitutions (e.g.
`darsteUen` → `darstellen`, `0PEN` → `OPEN`, lost-space fixes,
multi-hyphen artifacts) **are allowed** even when the agent recognises
them from context — they're word-by-word fixes the surrounding text
confirms. Re-typing a sentence or paragraph from memory because the
result reads better is **forbidden**, no matter how plausible each
individual change looks.

The granularity boundary is **one word at a time, nothing larger**.
If a passage seems to need broader cleanup, the answer is to OCR the
scan again (or hand the section back to the user), not to compose a
rewrite.

That is the whole rule; it is written out here rather than referenced, because a
sub-agent is briefed with a rule file and cannot resolve a link to anyone's
memory. Rules that need it link **here**.

Make this explicit in every sub-agent brief that involves body-text
editing — it's the difference between a faithful archive and a
modernised paraphrase.

## Cross-cutting rule: resolve editorial ambiguity from prior issues

Whenever a rule involves an **editorial judgment call** — category
assignment, TOC wording/granularity, article pairing, banner/heading
choices, byline handling, layout placement, and the like — and the
current issue's inputs don't settle it, **look at how prior issues in
`issues/*` handled the analogous case before deciding.** The already-
published issues are the canonical precedent; the repo *is* the style
guide.

Procedure:

1. **Grep the committed output of prior issues** for the analogous
   article/section (by filename pattern, `<meta>` value, `toc.txt`
   line, etc.). Prefer the most recent issues, but scan several — a
   single neighbour can be an outlier.
2. **Follow the dominant pattern**, not the first hit. If e.g. 8 of 9
   issues categorise a call-for-submissions page as bare `Wettbewerbe`
   and one uses a sub-line, the bare form wins; note the outlier but
   don't copy it.
3. **Only escalate to the user when precedent is absent or genuinely
   conflicting** (no clear majority). When you do, present the
   precedent you found and your recommendation — don't ask cold.
4. Record the precedent you relied on in the sub-agent brief and in the
   report, so the decision is auditable and the next issue inherits it.

This is the default for *every* rule with an editorial degree of
freedom. "Check the other issues" beats "ask the user" beats "guess" —
in that order.

## Cross-cutting rule: know which source is authoritative before "correcting"

Before you change a value because it "looks wrong," identify **which
source is the ground truth for that specific field**, and check *that*
source — not a different one that merely looks related. Several
near-misses and one real regression on 8608 all share this shape:
"correcting" a value against the wrong authority.

- `index_title` / `index_category` → the **Jahresinhaltsverzeichnis CSV**,
  not the in-issue headline/TOC (rule 220). 8608/142 `Drei C-Compiler`
  was wrongly "fixed" to `Der` from the headline.
- A `<figcaption>` / `Listing N.` caption → the **scan** of that page,
  not plausibility or `pdftotext` (rules 130/160/170). 8608/142's
  `Listing 1. Laufzeit-Testschleife in »C«` was almost deleted as
  "invented" — it is printed in bold on p145.
- Body text wording, incl. impossible-looking values → the **scan**;
  a genuine print typo (a backwards address range `49152-48165`, a
  dropped digit) stays verbatim (r000 "OCR cleanup granularity",
  r280 "it's not a German word, so it must be OCR").

The failure mode is always the same: reasoning from a *related but
non-authoritative* artifact (the headline, another OCR layer, "it reads
wrong"). When the authoritative source and a related one disagree, that
disagreement is usually *expected*, not an error — confirm against the
right source before touching anything, and when unsure, leave it.

- **Any sub-agent dispatched to apply a per-candidate rule must include
  verifier evidence inline in its report.** See the
  `## Evidence-in-report requirement` section of each rule for the
  rule-specific evidence form. A fix reported without evidence is
  treated as un-applied and re-dispatched — the orchestrator does NOT
  re-do the verification itself. This rule exists because of the
  `internsiv` regression: a sub-agent claimed verbal verification it
  never ran, and a print typo was "corrected" into something the print
  never said.

## End-of-issue gate: the coverage check

Before an issue is called finished, run the omission gate:

```bash
tools/img/scan2ocr/rules/r320_coverage_check.py issues/<YYMM> <ocr-out-dir>
```

Every block the classifier kept must appear in the article claiming its page.
Investigate each `UNACCOUNTED` hit and record the disposition — a hit is either
content that was dropped, or an explainable false positive (a restored drop-cap,
a deliberately deleted duplicate, a table whose cells now split the text).

This exists because **omission is the one defect class that reads as correct.**
Every other check in the chain — spell-checks, markup greps, beautify, tag
balance, the build — passes cleanly on an article that is missing a paragraph, a
table, a heading or its last line. 8609 shipped with all four before a
page-by-page read found them, and reading every page by hand does not scale.

Two cheaper companions worth running at the same time:

- **page coverage** — now the second half of the same script, and it needs
  only `issues/<YYMM>/` and the descriptor, so it still runs after `<tmp>` has
  been swept away. It lists every page 1..`pages` that no `64er.pages` claims.
  Ads and classifieds are the legitimate population and they are most of the
  list; read it anyway. The reason it cannot be skipped: the UNACCOUNTED half
  excludes listing blocks by design, so a page carrying NOTHING BUT one
  article's listing is claimed by nobody, enters the reconciliation nowhere,
  and its absence reads as silence. MEASURED on 8610: UNACCOUNTED 0.0% while
  **12 pages were unclaimed and editorial** — Super-Install's `(Schluß)` on
  p31, the Soundmonitor on 59/61/62/64, Speech-Basic's on p70, the MSE's on
  p78, the CP/M-Formatter on p91, Colorprint on 107-108, the Vizawrite
  converter on 183-184. The quickest way to read the list is a montage of the
  unclaimed pages' top 150 thumb rows: an ad has no rubric banner, a listing
  page has one.
  The annual `Jahresinhaltsverzeichnis` is **a hint to check on the masters**,
  not an authority: it caught two understated ranges in 8609 (71-74, 82-84),
  but on 8612 it was wrong in both directions — ads counted into a range, and
  the Centronics article given as 52—57 where it actually runs 52-67.

## READ `git status` FOR UNEXPECTED `D` LINES BEFORE EVERY COMMIT

Commit by pathspec while a sibling build shares the tree — a bare `git commit`
sweeps whatever the sibling has staged. That much was already practice. The
trap underneath it is newer:

**A pathspec commit of the issue directory records a DELETION you did not
make, inside a commit about something else.** The issue PDF has gone missing
from the working tree three times (r006 tables them, cause unestablished). On
SH8608 it was already committed, so `git status` showed
`D issues/SH8608/64er_Sonderheft_1986-08.pdf` — and `git commit -- issues/SH8608`
would have written that deletion into history under a message about step 330.

So, before every commit:

```bash
git status --porcelain | grep '^.D\|^D' || echo "(no D lines)"
```

Anything there that you did not delete yourself stops the commit. Restore it
first — r006, *AND THE `issues/<ID>/` COPY IS NOT DURABLE EITHER* has the
procedure — then commit. It costs one command and it is the difference between
a missing file and a missing file that git now believes was deleted on purpose.

And never `git add -A` an issue directory.

## THE VERIFICATION BLOCKS ARE BASH — AND THIS MACHINE'S SHELL IS ZSH

A `## Verification` block is "runnable as shell", and the shell it is written
for is **bash**. The default shell here is **zsh**, and the two differ on the
one thing these blocks lean on hardest:

> **zsh does not word-split an unquoted `$VAR`.**

```
V="a b c"                zsh                    bash
for x in $V              1 iteration: "a b c"   3 iterations: a, b, c
set -- $V                $# = 1                 $# = 3
```

So a loop over a space-separated list **runs once and reports nothing** — a
silent pass, in the safe direction, which is the hardest kind to notice. It
cost r140's check 4 exactly that: `for slug in $SLUGS` ran once, `prev` came
back empty, the test short-circuited and the check printed nothing. The agent
noticed only because `prev=NONE` looked wrong, and under `bash` the same block
reported all four slugs and caught a planted rename.

**Run them with `bash`** — `bash <<'EOF' … EOF`, or `bash -c`, or a script file
invoked as `bash file.sh` — never pasted into an interactive zsh. The fence
census (above) already runs every block through `bash -n` for syntax; this is
the runtime half, and `bash -n` cannot see it.

**And where the rule can, write the list literally**: `for slug in impressum
checksummer vorwort mse` needs no splitting and is immune to which shell reads
it. MEASURED over the rules: only two sites relied on splitting — r140's check
4 and r000's own `set -- $ISS` — and both are now literal or read field by
field. Keep it that way. The sweep has to look **inside the fences and skip comment
lines**, or it reports this very section and every comment that mentions the
trap -- a plain grep returns seven hits here and all seven are prose:

```bash
cd tools/img/scan2ocr/rules
PY=${PYTHON:-../../../../.venv/bin/python}
"$PY" - <<'SPLITCHECK'
import glob, re
OPEN, SHUT = re.compile(r'^(\s*)```(bash|sh)\b'), re.compile(r'^\s*```\s*$')
BAD = re.compile(r'\bfor\s+\w+\s+in\s+\$(?!\()[A-Za-z_]\w*\s*(;|$)'
                 r'|\bset\s+--\s+\$(?!\()[A-Za-z_]\w*')
n = 0
for p in sorted(glob.glob('r[0-9]*.md')):
    L = open(p, encoding='utf-8').read().split('\n')
    i = 0
    while i < len(L):
        if not OPEN.match(L[i]):
            i += 1
            continue
        j = i + 1
        while j < len(L) and not SHUT.match(L[j]):
            j += 1
        for k, ln in enumerate(L[i + 1:j]):
            if ln.lstrip().startswith('#'):      # a comment, not code
                continue
            if BAD.search(ln):
                print(f"  {p}:{i + 2 + k}  {ln.strip()[:70]}")
                n += 1
        i = j + 1
print(f"{n} site(s) rely on word-splitting")
SPLITCHECK
```

## AN OPEN QUESTION IS SCOPED BY WHAT MADE IT HARD, NEVER BY ITS SUBJECT

When a rule records a question it could not settle, the sentence that introduces
it decides which later issues will stop on it. Introduce it by **what made this
case difficult**, not by what it was about — a question scoped by subject
catches every later issue that shares the subject and none of the difficulty.

MEASURED on SH8608. r080 carried *Eingabehinweise beside the Checksummer — AN
OPEN QUESTION, NOT A PRECEDENT*, ending "a later issue meeting this shape goes
to the owner". SH8608 prints the Checksummer on p129 and *Wie unsere
Basic-Programme einzugeben sind* on p130: two Inhalt lines, two start pages,
nothing shared. The SUBJECT matched, so the build stopped and asked. The corpus
had shipped that exact shape fifteen or more times and never folded them. What
made SH8603 hard was its **geometry** — the piece shared a page with a third
article and its figures were printed on the Checksummer's page — and not its
subject at all. Cost: one round trip; the reversible default the builder built
meanwhile turned out to be right.

So an open question needs a **discriminator**, in the form "this is the hard
case when X, Y and Z hold", and the reader has to be able to check X, Y and Z
on the page. r080 has such a table now. The same applies to a note that says
"ask the owner": say what about this instance you could not resolve.

## A CLAIM ABOUT A SET MUST STATE WHICH MEMBERS IT COUNTED

**The commonest defect this process produces is a true number carried past the
set it was true of.** HARVEST.md keeps the running instance table and the
reasoning; this is the operating rule, because a builder reads r000 and not the
harvest record.

> **Name the set, then check the thing you are worried about is IN it.**

Each such claim is measured, honest and written down carefully. What is wrong is
the **quantifier**, and a quantifier is invisible in the sentence that carries
it: *"the dpi witness can be a hand marking"* and *"SH8605's markings happened
to be at 2400 dpi"* read identically to the person who just measured the second.
The instances now number about thirteen. They have cost a shipped PDF with three
hand marks in it (r006's chroma census was built against ONE green mark on a
light ground), a rule that escalated every later issue sharing a SUBJECT rather
than the difficulty (r080), and three separate censuses of mine in a single
build.

**Two mechanical habits, each one command:**

- **Print the denominator.** A census says `N of M`, never `N`. r006's fence
  census read 142 of 162 fences and reported only "0 failing", so a fifth of the
  set was invisible for as long as the number looked good. Every count in this
  chain should be readable as a fraction whose bottom half would move if the
  instrument stopped matching.
- **Scope to the pages or files the thing APPLIES to, and derive that scope
  rather than assuming it.** A bilevel threshold does not apply to a contone
  page; a paper-class fix does not apply to another class; a Verification over
  `issues/<ID>/*.html` does not apply to `prg/`. Every artefact here already
  carries its own membership and will answer in one grep — a master's stamp says
  `paper-class`, a field file names its class, an article says its `64er.pages`,
  and the built PDF says which pages are JBIG2
  (`pdfimages -list "$PDF" | awk 'NR>2{print $1, $9}'`).

The scope error alone has fired three times: a flood census that counted the
contone wrapper pages (24 of 176 presented as 32 of 181), a residual measured
over a band that included the colour wrapper (+1.88 DN against the interior's
+0.17), and a draft check whose 1529 "findings" were almost all pages the
setting never touches. **Two of those three were in censuses written to enforce
this very rule.**

## A CHECK SHIPS ONLY ONCE IT HAS BEEN SEEN TO FAIL

Write the check, then **plant the fault it is meant to catch** and watch it
fire. A check that has never failed is not a check; it is a sentence that looks
like one, and it is worse than nothing because it buys false confidence.

MEASURED on 8612 — five shipped checks could not fail at all:

| rule | why it could never fail |
|---|---|
| r260 | `PYEOF && \` is not a valid heredoc terminator, so bash swallowed check 2 and Python died. Repaired, `&& echo FAIL` keyed on exit status (always 0) and printed FAIL on clean output |
| r220 | the routing check filtered on `p[1].isdigit()`, dropping every range row (`172—173`): 26 of 55 rows checked, and a planted misroute passed |
| r280 | checks 1-2 piped into `head`, which hid a planted fault as entry 20 of 23 |
| r240 | the editorial grep was unanchored with an unescaped `.`, so a planted `src="18-0.png"` passed |
| r320 | exited 0 on findings AND on `CANNOT RUN`, so every exit-code consumer read a pass |

Four of the five were found by planting a fault. None had ever been seen to
fail. Test **output non-empty**, not exit status, unless the script sets the
status deliberately — and never pipe a check's findings into `head`.

## AND A CHECK THAT CANNOT PASS IS THE SAME DEFECT, WEARING THE OTHER FACE

A check that can never fail buys false confidence. A check that can never pass
spends attention on every build until the builder learns to skip it -- and a
skipped check is not a check, nor are the ones standing next to it. **A GATE
THAT ALWAYS REPORTS STOPS BEING READ.**

MEASURED on SH8608 — **nine shipped checks were permanently red on correct
output**, all found by one build:

| rule | red on correct output because |
|---|---|
| r005 check 4 | the bottom 6 mm band reads 2-9 % dark on most pages: the printed SONDERHEFT footer bar sits INSIDE the band (p032 8.7 %, p044 8.2 %, both 0 % prop) |
| r005b check 1 | asserts an off-size insert's stamp carries `UNIFIED`, which `unify_inserts()` wrote only when it PADDED, so a correct unpadded unification was red (165/166) |
| r090 check 2 | counts the commented-out `<!-- <meta name="64er.toc_category" content="XXX"> -->` that r080 writes, so it always prints `missing from toc.txt: 'XXX'` |
| r130 check 6 | FAILs a `Listing N` caption with nothing after it, claiming every printed caption carries a description — Basic-Kurs prints three BARE (p32, p34, p36) |
| r130 check 5 | carries a literal `<YYMM>` after the substitution the block documents: `line 80: YYMM: No such file` |
| r200 check 2 | requires a banner motif `<img src="<START>-0.png">` on every Q&A page; p8, like SH8605/155, prints only the plain LESERFORUM running-head bar |
| r210 check 1 | counts Leserforum by FILENAME and asserts "0 on every Sonderheft"; SH8608's article 8 is Leserforum-banded |
| r220 orphan check | reports every row whose typo the builder fixed at application — which step 4 instructs — as "matching no article" |
| r280 checks 1-2 | grep whole files, so `data-filename`, ids and `text-decoration` count as hyphen and space candidates; the counts never reach zero on a clean issue |

And the inverse, once: **r300's Verification reads the asides only**, so a
`prg/*.txt` missing its `;inkl. Fehlerteufelchen` header passed. Always-green
and always-red are the same defect — the check does not know what correct looks
like.

**So both halves are required: plant the fault and watch it fire, THEN run it
against an issue you believe is correct and require it to print nothing.**
Planting proves the check can speak; a clean run proves its speaking means
something. All nine above shipped with the first half done and the second
skipped.

A check that cannot be made quiet does not belong in Verification. If the thing
it asks about is a genuinely open question, or an artefact not made yet, put it
in the rule's prose or give it a documented exception — as r200's *A BANNER NOT
CUT YET IS NOT A FAILURE* tried to, and did not go far enough.

## End-of-issue gate: the issue must BUILD

```bash
.venv/bin/python generate.py --issues <ID> --future --build-only local
```

**`--build-only` BUILDS THE SITE AND EXITS.** Without it the gate serves
forever and the run never returns — unless port 8000 happens to be busy, which
is the only reason this gate ever appeared to terminate; `--join` instead calls
`open` on the URL, which pops a browser tab per run and fails the command where
`open` is not there. MEASURED 2026-11-17: a nine-issue gate run sat in
`serve_forever()` for twenty minutes before it was killed, with its output
buffered and empty, so it looked like a slow build.

**`port <N> busy — build complete, not serving` IS A PASS**, and still is for
anyone running the serving form by hand. The site is
written before the server is started, so a port held by something else says
nothing about the build. Before the fix this ended every rebuild in an
`OSError` traceback and a non-zero exit, and completion had to be proved by
counting regenerated files; SH8605 hit the same situation at its end gate and
it read as one clean line. Read the line, not the absence of a server.

Exit 0 and no traceback. This is the only check that sees the issue the way
the site does, and it catches what no per-rule verification can:

- a missing `issues/<ID>/title.png` -- the generator stops dead on it. Make it
  by reducing `<A4>/001.png` by **25 %**, where `<A4>` is the directory the PDF
  reads: **`a4600` on a `sheet` binding, `masters600` on a `spread` one** (r006
  tables this). Both are 4961 x 7016, so the result is 1240 x 1754 -- **as a
  consequence, not a constant**: `make_issue_pdf.sh` COMPUTES the size it will
  accept and exits 1 on a mismatch.
  This line used to say "crop `masters600/001.png` to the traced page box in
  its stamp, resize to 1240 x 1754 (what every other issue uses)". On a sheet
  binding `masters600` is the traced-trim canvas and NOT the A4 cut -- SH8604's
  is 5457 x 7181 -- so that recipe squeezes the page 0.8 % horizontally to
  reach the number, and the "what every other issue uses" reads as a constant
  to copy. Reduce the A4 page instead: no crop, no resample decision, and it is
  the same file every other page of the PDF comes from.
- a `toc_category` outside the issue's own `toc.txt`, a duplicate `64er.id`, a
  malformed `64er.pages`.
- An issue with no PDF yet builds (8610 fixed the two sites that assumed one);
  the load-time `Warning: Missing PDF` is expected and not a failure.

The generator serves `out/` on :8000 when a `local` build finishes -- kill it.

## EVERY HTML COMMENT IS GERMAN, AND IS FOR THE READER

An HTML comment ships. It is part of the published page, so it is written for
whoever reads the source, in the language of the magazine.

**The test is HARM, not truth.** A comment earns its place only if a reader
would otherwise be misled or come to harm. "Die Leserfragen sind ohne Namen
gedruckt" is true, is about the print, and fails the test — the page already
shows it. "Druckfehler: Busy liegt an Pin 11, nicht an Pin 16" stops someone
miswiring a board, and passes.

So: **German, naming a print error a reader would otherwise act on, and saying
what is correct. Nothing else.** Never crop geometry, never a `masters600`
path, never a step number, never a date, never who decided, never an ordinary
absence the page already shows, and never a gate adjudication — those live in
`adjudicated.txt`.

House style, from the hand-built issues: *"Die beschriebenen Programme sind
weder abgedruckt noch befinden sie sich in 84XX/8404.D64 auf der 64'er
CD-ROM."* It states what the printed magazine has or lacks, addressed to a
reader.

MEASURED 2026-10-02: 383 comments across 42 issues, 99 of them English — and
the English ones sit almost entirely in the chain-built issues (8612 26/26,
8611 22/22, SH8601 14/16) while 8404, 8602 and SH8501 have none. These rules
taught the drift; this section ends it. 8612 went from 26 comments to 2.

## Deliberate deviations from print must be marked in place

The standing rule is that the printed page wins, and every review pass is told
so. That makes an intentional departure fragile: the next pass verifies against
the page, sees a mismatch, and faithfully undoes it.

So when the editor decides to depart from the print — a typesetting error worth
correcting rather than preserving — record it **in the file, at the point of
the change**, as an HTML comment saying what the print has and that the
difference is intentional:

```html
<!-- Bewusste Abweichung vom Druck: Im Heft steht eine einzige Überschrift
     "Kleines Assembler-Lexikon: TurboAss- und ASSI/M-Besonderheiten" über dem
     Lexikon-Kasten; die zweite Hälfte gehört aber zu diesen beiden Tabellen.
     Hier getrennt. -->
```

Mark both ends when the change moves text between two places, so whichever end a
reviewer looks at first explains itself. Note it in the issue's `LOG.md` too.

This is the counterpart to preserving genuine print typos: `eröfffnet`,
`Machin Lightning` and `WOUTP x10,y10` stay because nobody decided otherwise —
a deviation only exists where someone deliberately made one, and then it needs
to be legible as such.

## Never declare an issue complete without the user signing off

An issue is finished when **the user says it is**, not when the checks pass.
The rule chain, r310, the coverage gate and a green build together establish
that nothing *detectable* is outstanding — they do not establish that the issue
is right. Every substantive defect class in 8609 was found by a human looking
at a page after the automated checks were already green.

**r325 exists to narrow that gap, and cannot close it.** Every automated pass
is pattern-driven or diff-driven: it confirms suspicions and cannot have
suspicions of its own. r325 reads the whole issue for sense precisely because
of that, but it is still a reading — SH8601's `$priteprogrammierung` sat in an
`<h2>` through r280, r310, r320, r330 and a green build, and was found by the
owner opening the article.

So: report status, list what is still open, and wait. Do not write "the issue is
complete" or upload on your own judgement.

## Changing a PROGRAM FILE always goes to the user first

**This is about `prg/*.txt` — the runnable programs — and nothing else.** A
`<pre>` block inside an article is transcription of the printed page like any
other text: when it disagrees with the master, read the 600 dpi crop and
correct it, exactly as for prose. Do not escalate that. (SH8601's chain
escalated four such lines and should not have; they were fixed from the page
in the end.)

`prg/*.txt` are the programs readers typed in. Editing one — applying an
erratum, correcting a line, renumbering — is not a markup fix and is never
routine:

- **Tell the user before doing it, and show the exact before/after lines.**
- Record it in the file's `;` header in the corpus vocabulary (see r300), so
  the change is legible to the next reader.
- Keep the superseded line as a `;` comment rather than deleting it, so the
  disk's original state is recoverable from the file itself.
- **Test the result.** There is no harness — this is the procedure, and the
  emulator is the one for the machine the program is FOR (`x64sc` for a C64,
  `x128` for a C128, `xplus4` for a Plus/4). All are installed:

  ```bash
  petcat -w2 -l 0801 -o /tmp/t.prg -- issues/<ID>/prg/<name>.txt   # tokenise
  petcat -2 -o /tmp/back.txt -- /tmp/t.prg                          # and back
  diff issues/<ID>/prg/<name>.txt /tmp/back.txt   # ONLY the patched lines
  x64sc -warp -autostart /tmp/t.prg -limitcycles 60M \
        -exitscreenshot /tmp/t.png                                  # it runs
  ```

  **Say what this does and does not show.** A clean round trip proves the
  patched lines tokenise; the autostart proves the program loads and reaches
  its first screen without a `?SYNTAX ERROR`. Neither exercises the patched
  lines unless they lie on the path the program takes to that screen. When they
  do not — SH8507's 9550 and 20100 are only reached from deeper menu actions —
  record that limit with the result rather than reporting "tested".

  **AND WHEN THE PATCHED LINE IS NOT ON THAT PATH, DRIVE IT DIRECTLY.** The
  autostart cannot reach a line like SH8604's 115. Direct mode can: boot the
  emulator with the file, let it stop, set by hand whatever the line reads, and
  `GOTO` it.

  ```bash
  # one keyboard script; -keybuf feeds it after the autoload completes
  x64sc -warp -autostart /tmp/t.prg -limitcycles 120M \
        -keybuf $'\nq=1:n$="x"\ngoto115\n' \
        -exitscreenshot /tmp/t.png
  ```

  Read the screenshot. This proves the patched line EXECUTES, which the
  autostart does not; it does not prove the program reaches that line on its
  own. Say which of the two you did.

- **A PROGRAM THAT WRITES A FILE NEEDS TRUE DRIVE EMULATION, AND THE SCREEN IS
  NOT THE RESULT.** With VICE's default fast-disk traps the VC 20 format loader
  on SH8608 printed `DATAS OK` and wrote **four wrong bytes** (+2 each at
  offsets 91, 273, 596 and 816). With `-drive8truedrive` the written file is
  byte-identical to the disk's. A passing screen message over a corrupted
  output file is the worst possible result, because it reads as a test that
  passed.

  ```bash
  x64sc -warp -autostart /tmp/t.prg -limitcycles 120M \
        -drive8truedrive -8 /tmp/work.d64 \
        -exitscreenshot /tmp/t.png
  c1541 -attach /tmp/work.d64 -read "<written-name>" /tmp/out.bin
  cmp /tmp/out.bin issues/<ID>/prg/<name>.prg     # THIS is the result
  ```

  So: true drive emulation, then read the written file back with `c1541` and
  compare it. The screen alone does not prove the write.

  **Three traps met while building such a test, all on SH8604:**

  - **`c1541 -write` into a copied D64 fails SILENTLY.** The masters are mode
    `r-x`, so the copy is too: `chmod u+w` the copy, and **read the file back
    out** before believing the write.
  - **A true-drive `LOAD` of a 100-block file exceeds 60M cycles.** Either
    raise `-limitcycles` or autostart the `.prg` directly, which is what the
    recipe above does.
  - A scratch D64 is a scratch file: it goes under `<tmp>`, never beside
    `issues/<ID>/prg/`.

The default remains: record the errata state, do not patch. Patch only when the
user asks for it.

## PAPER: THE LEAF PARTNER SETTLES A DISAGREEMENT BEFORE THE OWNER DOES

The paper section says "ask when the three witnesses disagree". On a build
that may not ask, that is not an answer — and usually it does not need to be
one, because r005_sheet witness 1 already says it: **one sheet of paper cannot
be two stocks.**

**When the witnesses disagree, settle each disputed page against its LEAF
PARTNER (n/n+1) and record the leaf in LOG.md. Only a disagreement the leaf
cannot settle — both sides of one sheet in doubt — goes to the owner.**

SH8607: p180 disagreed (2400 dpi, but the edge finder would not offer it and
its own white sat inside the interior band — a full-bleed printed back cover,
as SH8608's p163). It is the back of p179, whose own white is 93 off the
interior: high. Same for p001 via p002. Cost: three minutes of reading.

**And plot own white against page number before reading the furthest-8 list.**
On an issue that browns toward the back (SH8607: R-B 38 at p003 rising smoothly
to 68 at p178) that list fills entirely with the last interior pages, at the
same city-block distance as the bound-in cards. **A second stock is a STEP; a
smooth ramp to the back is one stock browning.**

## THE END GATE BEFORE `title.png` EXISTS — the scratch-copy recipe

The end gate and r325's Verification 4 run `generate.py` on the real tree,
which stops on `FileNotFoundError: issues/<ID>/title.png` until the owner
delivers the cover — and the stand-in must never enter `issues/`. Three
attempts on SH8607 found two traps; this is what worked, verbatim:

1. copy the repo **without `.git`** and without the other issue directories;
2. copy `issues/<ID>` **plus every shared asset under `issues/`** — the two
   directories `issues/fav` and `issues/fonts`, AND THE 13 LOOSE FILES AT THE
   TOP OF `issues/`. The generator copies them all and dies on the first one
   missing: `issues/fav/apple-touch-icon-dev.png` was the trap SH8607 found,
   and SH10 then died on `FileNotFoundError: 'issues/logo.svg'` because this
   step named only the directories. Copy by shape rather than by list, so the
   recipe cannot go stale:

   ```sh
   mkdir -p "$S/issues"
   cp -R issues/fav issues/fonts "$S/issues/"
   find issues -maxdepth 1 -type f -exec cp {} "$S/issues/" \;   # the loose assets
   cp -R "issues/$ID" "$S/issues/"
   ```

   As of 2026-11-15 the loose set is `favicon-dev.ico favicon.ico
   fehlerteufelchen.svg futureteufelchen.svg logo.png logo.svg lunr.js
   mastodon.svg mastodon_blue.svg pdf.svg rss.svg search.js style.css` — 13
   files. The `find` above does not need that list to be right;
3. put `<tmp>/title_source_150.png` in as `issues/<ID>/title.png`;
4. `git init` **and make an EMPTY COMMIT** — `generate.py` runs
   `git rev-parse --abbrev-ref HEAD` and dies on a repo with no HEAD;
5. run `generate.py --issues <ID> --future --join` there.

The stand-in stays in the scratch copy. Nothing is copied back.

## THE END GATE ALSO SCANS FOR A HYPHEN LEFT AT A COLUMN BREAK

```bash
grep -rnE '[a-zäöüß]-</p>' issues/<ID>/*.html        # must print nothing
```

A paragraph ending on a line-break hyphen is text lost where the print's
column ended. It reads as prose right up to the break, so no other check sees
it, and it reached readers twice. Five hits over the whole published corpus,
all real. See r320, *A PARAGRAPH THAT ENDS ON A LINE-BREAK HYPHEN*, for the
three shapes and for the companion check that does not work.


## A TIMESTAMP IN A RECORD COMES FROM `date`, NEVER FROM THE WRITER'S SENSE OF TIME

Every `HH:MM` in `LOG.md`, in `WORKFLOW_ERRATA`, in a `reviewed/` header or in
an errata "written" stamp is **read off the clock or taken from the commit it
belongs to**. A session does not know what time it is: it has no clock of its
own, only the last timestamp it happened to see, and an estimate from that
drifts in one direction and never corrects itself.

**SH11, 2026-12-02 — the third occurrence, after 2026-11-25.** The builder's
`LOG.md` headings from about 15:00 onward, and several errata stamps, were typed
by guess. They ran **up to two hours fast**: an entry headed `18:0x` was written
at 16:11. It was found while writing a handover, not by any check, and every
stamp was re-anchored to the commit it belongs to, with the two that have no
commit marked `~` and bracketed by what surrounds them.

So:

- **Take the time from `date`**, or from `git log` for the commit the entry
  records. One command, once per entry.
- **A time you cannot source gets a `~` and a bracket**, not a confident number:
  *"~16:30, between a1b2c3d and e4f5g6h"*. An honest interval beats a precise
  fiction, and the interval is what a later reader can actually use.
- **This is not cosmetic.** The log is how a cold session reconstructs the order
  of the day, and r330's whole stale-record failure was an ordering question:
  what was applied when, and which tree a check ran against. A log whose clock
  runs two hours fast answers that question wrongly while looking authoritative.

**AND IT IS A CLASS OF ERROR THAT ONLY THE WRITER CAN CATCH**, which is why it
needs a rule rather than a check: no gate reads these stamps, nothing
cross-references them, and they are plausible by construction. Both times it was
found, it was found by the session that wrote them, while writing something
else.
