# 8704 (4/1987) — workflow errata, RECONSTRUCTED AT SIGN-OFF

## FINDING 0: THIS FILE IS NOT THE ARTEFACT r340 ASKS FOR, AND THAT IS THE FIRST ERRATUM

`issues/8704/WORKFLOW_ERRATA.md` **was never opened.** r000 says it is started
the first time a rule does not say what the build needs (r000:1118); the
builder did not open one and recorded its confusions in `LOG.md`, `HARVEST.md`
and `CORPUS_QUEUE.md` instead. Searched at sign-off: `issues/8704`, `~/DNB/8704`
and `~/DNB` to depth 4 for `*errata*` — the only hits are
`reviewed/errata_status.txt` (the Fehlerteufelchen record, a different
artefact) and 8703's own file. There was no decision to fold it into LOG.md and
no date to point at. **It is a miss, and the build said so in those words.**

This file is therefore written by the harvester at sign-off, 2026-12-17, and
**no file was backdated to cover the gap.** r340's check 1 FAILS for 8704 and
the sign-off records it as failed.

What the miss cost: about half of this list was filed into HARVEST or
CORPUS_QUEUE within hours of the step that produced it, so it is first-hand;
the other half is reconstructed from LOG.md and the commits on 2026-12-17 and
is worth less. **The classes below say which is which, per entry, as r340
requires.** SH8608, 2026-10-17, is the precedent the rule already carries: a
day of a build ran with its own instrumentation switched off, and it was
recovered only because someone asked.

CLASSES: **LIVE** = written within minutes. **SAME SESSION** = hours later, the
same working session, first-hand. **LATER** = reconstructed on another day.

---

## FILED AT THE TIME (SAME SESSION) — first-hand, already landed

| step | what the rule got wrong or did not say | landed |
|---|---|---|
| r160, r000 | a step that spawns agents does not inherit `LANES=1`; an r160 agent spawned a child — the second breach of "dont parallelize any work" that day | HARVEST 1d2a649d, CORPUS_QUEUE 20 |
| r160 | line 82 contradicts BOX ANATOMY 1 for the same box (figcaption vs `<th colspan>`); the corpus does 8609/22 | CORPUS_QUEUE 21 |
| r310 | "`<figure>` splits the closing run" has no adjudication path; fires when a column's last tip is a table | CORPUS_QUEUE 22 (still the issue's one HARD) |
| r210 | says Vorschau is excluded, but 8703 carries head1+head2 on it | CORPUS_QUEUE 23 |
| r280, r320 | r280's Verification block cannot run as written; r320 has no Verification heading | CORPUS_QUEUE 24 |
| r190 vs r320 | "a heading printed mid-sentence stays" against "move the heading after the paragraph" | CORPUS_QUEUE 25 |
| r300 | the "(Berichtigung aus Ausgabe M/YYYY, Seite N)" suffix is on ten asides and named by no rule | CORPUS_QUEUE 26 |
| r220 | the sweep's KNOWN list has no 8703 entry | CORPUS_QUEUE 27 |
| r150 | the cutter's `is_paper` takes a whole-side fraction, so a glyph stroke on a tall crop counts as paper (175-xb lost the *h* of "weiblich") | CORPUS_QUEUE 28 |
| r325 | `dump_crosscheck.py` prints "findings: 0" without saying how many rows it parsed; it parsed none of 8704's dump forms | CORPUS_QUEUE 29 |
| r120 | no `;version=70` for C 128 BASIC 7.0; a C 16 program at $252B goes down the raw-binary path; an assembler source is decoded as BASIC | CORPUS_QUEUE 30, HARVEST 61d757ed |
| r100 | the script self-stages with `git add` while three sessions share one index | CORPUS_QUEUE 31, HARVEST 61d757ed |
| r120 / listing-vs-disk | "the disk wins" has an unwritten precondition: that print and disk are the SAME program (vizacalc 64 is not) | HARVEST 61d757ed |
| r150 | the seven trim passes lived only in a dead session's tmp, so 8704 re-derived them and reproduced the fault | CORPUS_QUEUE 32, HARVEST 2026-12-15 |

## FILED BY CONTROL AT THE TIME — the crop day, 2026-12-15/16

| step | what the rule did not say | landed |
|---|---|---|
| r150 | the owner's tie-breaker was nowhere in the rule: a line that cannot be classified is CUT, not kept — and it binds the cutter, not the predicate | r150 `281f952b` |
| r150 | the tie-breaker's bound: a photograph's own ground is content; the instrument that separates it from page paper is the HALFTONE SCREEN, measured at 2400 dpi | r150 `a185f36f` |
| r150 | a crop of TYPE must not go through the ink-share passes at all (175-xa/xb were cut into twice) | r150 `5c01bbe1` |
| r150 | a crop is a rigid turn of the plate; squaring a printed shape (projective resample) needs the owner's word, per figure, declared | r150 `e318ac8a` |
| r150 | an edge is fitted only on its straight regime — and a re-measurement that OVERTURNS a finding must be checked against a plant first (a sign error squared a corner that is not square) | r150 `ec012689` |
| r150 | the hand-over folder gets three subdirectories, one per version | r150 `b3a43193` |
| r006 | a crushed halftone can cost MORE as JBIG2 than as JPEG, so size is not an argument for bilevel on a photographic page | CORPUS_QUEUE 33 |

## RECONSTRUCTED AT SIGN-OFF (LATER) — not fixed anywhere

1. **r000/r060 — nothing runs the Verification blocks.** They carry nested
   code fences and `<tmp>`/`<ID>` placeholders; the builder's `runv.py`
   mis-extracted nested fences and had to be rewritten as a line scanner, and
   r060 refused without `TMPDIR_ISSUE`. It lives in `~/DNB/8704`. **No landing.**
2. **r150 phase B — `gen_docs.py` regenerates the derived docs from the
   cutter's log**, so it would undo every later trim; `trims_final.tsv` is not
   an input to it. The derived files were hand-edited after the re-cut.
   **No landing.**
3. **r150 — `crops.txt`'s `rot` column cannot express what 8704 produced**: a
   projective resample (50-0a PERSP), an affine one, an owner's own cut, a
   re-grown cut (25-4), a split panel, a cut that spans the gutter. The column
   was extended ad hoc and described in the file's header. **No landing** (the
   ruling is in r150, the column's value set is not).
4. **r150's briefing contradicts the owner's no-spawn rule**: it tells the main
   thread never to load page PNGs and to delegate every read to
   sub-sub-agents. Serial work forbids that. Each placement agent was given a
   40-image budget and told to read directly. **No landing.**
5. **r150 briefing step 5 still says to run js-beautify**, which the owner
   closed on 2026-12-04. **No landing.**
6. **r150's Verification checks 1–5 are issue-wide**, so they fail while any
   article is unplaced; batch work needs a per-batch check (`check_batch.py`,
   in the builder's tmp). **No landing.**
7. **r150 owner-crop-wins gives no check** that every typeset line deleted in
   favour of a crop is actually IN the crop. 8704 proved it by OCR of both
   questionnaire halves (tesseract deu, 21 units, 17 at ≥0.90, 4 explained by
   grep). The method is in declaration O, not in the rule. **No landing.**
8. **r150 vs r240 — two rules for one string**: r150 says no identity unless
   the caption names them, r240 says the editor portrait's alt is name + role.
   The placement agent followed r150 and it was fixed by hand (`b7cd18db`).
   **No landing.**
9. **r200 vs r280 — the Leserforum sign-off**: `<br>` lines against run-in with
   commas. Settled from the print (commas). **No landing.**
10. **r006 step 2 spends hours of guetzli on a by-product**; `ENCODER=fast`
    exists but the rule does not say to use it there. The rule says to check
    the cache, which is right, but not why (the script exits 1 with a complete
    cache, on 8703 as well). **No landing.**
11. **r006 — the quality search cannot be given a stopping rule.** After q94
    landed it began an 80-minute q96 probe on its own; the build had to be
    killed by hand and restarted pinned. A pinned probe over the ceiling
    prints "even q96 exceeds" and exits 1 — a successful measurement reading
    as a failure. **No landing.**
12. **r006's class-list scripts live only in 8703's tmp** (`classify_one`,
    `gates.py`, `holes.py`, the last hard-coding an 8703 path); they were
    copied and patched. The neutral-screen gate fires on every page with dense
    type, so it narrows nothing; `classAC.py` (the class A/C measurement) is
    new and also only in tmp. **No landing** — and it is the same defect class
    as CORPUS_QUEUE 32.
13. **`build.json` has no writer in the repo**: `rebuild_from_repo.py` reads it,
    nothing produces it; it was assembled by hand from the manifest and the two
    exiftool passes. **No landing.**
14. **Serial agents share one scratchpad**: a placement agent overwrote another
    batch's notes. Scratch only, but nothing isolates them. **No landing.**

---

## WHAT THIS LIST SAYS ABOUT THE BUILD

Thirteen of the fourteen unfixed items are **rules and tools, not the issue**:
the chain's instruments are spread between the repo, two sessions' tmp
directories and a dead session's, and three of them (the trim passes, the class
scripts, `build.json`'s writer) are the same defect — **an instrument that
lives outside the repo is re-derived by the next build, and a re-derivation is
a new instrument with new blind spots.** CORPUS_QUEUE 32 names it; items 1, 12
and 13 above are the rest of it.

Nothing in this list changes a published page of 4/87.
