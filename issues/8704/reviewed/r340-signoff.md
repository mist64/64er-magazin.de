# r340 sign-off, 8704 (4/1987) — SIGNED by control, 2026-12-17

## 1. r340's own Verification, run on the finished issue

| check | result |
|---|---|
| 1. the errata file exists and is not a stub | **FAIL.** `issues/8704/WORKFLOW_ERRATA.md` was never opened. See §6. |
| 2 / 2a / 2b. written during the build | **NOT EVIDENCE HERE** — there is no file to date. The per-entry LIVE / SAME SESSION / LATER classification in `reviewed/workflow-errata.md` is the answer instead, as 2b prescribes. |
| 3. every entry names a step and the step exists | green on the reconstruction: r005, r006, r020, r100, r120, r145, r150, r160, r190, r200, r210, r220, r240, r280, r300, r310, r320, r325 — all exist as `.md`, `.py` or `.sh`. |
| 4. entries propose a fix | 21 of 35 entries name where the fix landed (rule commit, HARVEST or CORPUS_QUEUE). The other 14 are recorded with **no landing** and are listed as such. |

**Check 1 is a real failure and is signed as one.** Nothing was backdated to make it green.

## 2. The four owner inputs, satisfied FROM THE FILES

1. **The cover** — `issues/8704/title.png` is his retouched file with the alpha channel dropped, not composited: its RGB is bit-identical to `~/DNB/8704/tmp/title_source_150.png` (sha `6140bcf9…`), verified in numpy, provenance in `reviewed/title-provenance.txt`. Page 1 of the PDF against it: MAE 1.45/255, JPEG error.
2. **The crops** — *"crops are accepted"* (2026-12-16), after four rounds he drove himself: the inward re-cut, the photograph's own ground restored, 14-0's frame, the 40-* panels split, 134-6's frame cut, 50-0a straightened and squared on his *"C"*. Two of his own decisions are in the issue: `16-0` is **his cut**, replacing our 16-0a/16-0b (`reviewed/owner-crop-16-0.txt`), and `175-0` is **left out** on *"lets skip 175-0"*.
3. **The marks census** — *"keep all"* (2026-12-16). No hand anywhere in 184 pages; the eight brown flecks, the eight plate marks and the two paper holes all stay; **no repaint of ours anywhere**. The ruling covers the class, so the seven specks found while reading the text are covered by it too (`reviewed/marks.txt`).
4. **The Futureteufelchen** — **0**, `reviewed/r300-futureteufelchen.txt`, 14 places considered. Control ruled the one borderline case: `flb` → `f1b` is a READING of a glyph this face sets identically and the page cannot settle, not a divergence from the plate, so it is not a candidate.

## 3. The PDF

**89,825,216 bytes stamped**, 184 pages, A4, **98 bilevel + 86 contone**, guetzli **q94**, `FORCE_CONTONE="018 139 120"`.

The search is on the record whole: q90 = 76,892,777 · q94 = 90,162,851 · q96 = 100,274,138 (over the 100 MB ceiling) · q96 re-measured after both gutter cuts = 100,019,848 assembled, **still over**. q95, q97 and q91–93 were not run, and why is written down. **p120 moved to contone** on a looked-at comparison (its halftone is a picture; its contone stream is 200,110 bytes *smaller* than its JBIG2); **p095 stayed bilevel** on the same comparison (its type is what a reader goes there for).

`issues/8704/pdf/` reproduces the shipped file **byte for byte** with the committed tool (`rebuild_from_repo.py`, stamped sha `863b5118…`, `cmp` identical), and both tamper plants exit 1.

## 4. WHAT THIS ISSUE KEEPS — known, accepted costs

- **Two advert pages ship with crushed halftones**: 095 (34 % of the page) and 120's companion class, r006 class C. 073 and 114 are named below the measuring bar. 8703's page 065 is the precedent the owner accepted in writing.
- **50-0a's geometry is squared, not the plate's.** The printed photograph is 0.8° out of parallel (corner 89.0°); the owner chose the four-corner resample over two rigid alternatives that each cost 3.7–4.3 % of the picture (*"C"*, 2026-12-15). Up to ~33 px of stretch, declared with the fitted edges in `reviewed/r150-tight-declaration.txt`. **This is the first altered geometry in the corpus** and the rule now requires his word, per figure, for the next one.
- **The spine.** 16 pages were pulled after he found the defect by eye: 14 carrying their conjugate's content (0.5–2.1 mm, which do NOT cluster — fourteen separate overruns, no licence for a uniform pull) and 016/017 carrying the printer's colour bar (1.1 mm and 0.7 mm, costing under 0.3 mm and ~0.1 mm of the Earth photograph). **The honest bound, quoted from `reviewed/r005-conjugate.txt`: 130 of 184 pages are untestable, because the conjugate's edge is blank there, so a strip of its BLANK PAPER would be invisible to every instrument we have.** "Clean" is claimed for 9 pages only.
- **017 keeps a 0.4 mm dotted fringe at its gutter**, unattributed — possibly the leaf's edge, possibly the rim of 168's tint. A precautionary pull was REFUSED because that page is the Earth photograph and the trim would have cost picture to tidy an edge we cannot name.
- **Print oddities, as printed**: the text points at a "Bild 1" (the Scart pinout) that was never printed on any of pp40–44, and at "(Bild 3)" where no panel carries a number; the eight television panels ship uncaptioned; `vizacalc 64`'s print and disk are not the same program (declared, article typesets the print, download is the disk); plus the swapped Akustikkoppler headings, "C14PROOF", the doubled R1, and some forty typos.
- **175-0 is not in the issue** — his word. The cut and the trade we put to him are recorded.

## 5. THREE TIMES THE CHAIN SAW IT, WROTE IT DOWN, AND NOTHING ACTED

This is the finding of this build, and it is ours, not his:

1. **`cut()` stamped 042 and 043** with *"FACING PAGE in the window … pull the gutter edge in … LOOK AT"* — the only two such notes in 184 pages. Nobody read them.
2. **The marks census classed the colour bar as edge debris** — *"the colour bar at the cut edge of pp 016/017"* — and never asked whether it belonged in the master.
3. **CORPUS_QUEUE 19, written after 8703** ("a gutter-edge check after the cut"), was never built, so nothing swept for either.

And the gate that exists to force 1 to be read — r005 step 5c, *"a flag nobody reads is not a flag"*, written after **8702 shipped the same defect on pp 078/079** — **was never run before 006 on this issue, and as printed could not have caught it anyway**: it read `fit.json` alone, which does not carry `cut()`'s notes; it died on a path that does not exist; and an "OPEN" row counted as disposed. All three are fixed (`3ae75008`), and 5c now exits 0 on this issue with 69 flagged pages all disposed.

**The owner found what three mechanisms missed, twice (the spine, then the colour bar).**

## 6. THE BUILD'S OWN GAP

`WORKFLOW_ERRATA.md` was never opened, against r000's instruction to start it at the first confusion. The builder recorded its confusions in LOG.md, HARVEST and CORPUS_QUEUE instead and says plainly that this was a miss, not a decision. `reviewed/workflow-errata.md` reconstructs it at sign-off with r340's own classification: **21 entries filed at the time** (first-hand, landed) and **14 reconstructed on 2026-12-17** (none fixed). Thirteen of the fourteen are rules and tools rather than the issue, and three are one defect: **an instrument that lives outside the repo is re-derived by the next build, and a re-derivation is a new instrument with new blind spots** (CORPUS_QUEUE 32).

## 7. SIGNED

**8704 (4/1987) is complete as a build.** Every check in §1 was run on the finished issue rather than recalled, the four owner inputs are satisfied from the files, and everything this issue keeps is written down above rather than left to be discovered.

**Not signed here, because they are not mine:** the push, and the grouping of the commits. Both are the owner's, and he has ruled the grouping — one commit for the issue, one for the tooling and rules.

— control, 2026-12-17
