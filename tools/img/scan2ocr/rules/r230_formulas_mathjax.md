# 230 — Render printed math formulas via MathJax (LaTeX) — when needed

**Applies to:** all — typeset formulas occur in both kinds.

**Goal:** every typeset math formula in the article HTML — every
`<p>TODO FORMULA</p>` / `TODO FORMULAS` placeholder and every
naturally-occurring inline formula — is rendered legibly. MathJax
(LaTeX) is the right tool for **complex** formulas; **simple ones can
stay as plain Unicode + `<sub>` / `<sup>`** when that already
reproduces the print correctly.

## When Unicode is enough vs when MathJax is needed

**Unicode + `<sub>` / `<sup>` is fine for:**
- Plain inline expressions that already render correctly with
  Unicode chars and the standard sub/sup tags: `V<sub>0</sub>`,
  `X<sup>2</sup>+Y<sup>2</sup>`, `2π`, `α·β`, `ω<sub>0</sub>²`,
  `dV/dt`, `≈`, `∑`, `√(a²+b²)` (rendered as `√(a<sup>2</sup>+b<sup>2</sup>)`).
- Anything that 8606 already ships verbatim (`<sup>2</sup>` for
  squared, etc.).

**MathJax (LaTeX) is needed for:**
- Stacked fractions printed with a real horizontal vinculum (not a
  slash) — `\frac{\mathrm{d}V}{\mathrm{d}t}`.
- Square roots with a vinculum spanning multiple terms.
- Summation / integral with limits below and above the symbol.
- Multi-line aligned equations or anything else where layout
  matters beyond "baseline glyph + superscript".

The boundary is what the print **shows**. If the print typeset a
fraction as a stacked numerator-over-denominator with a horizontal
bar, that's MathJax. If the print just wrote `dV/dt` inline on one
line, plain Unicode is enough — don't gold-plate it.

The generator preloads MathJax globally
(`generate.py` line ~1399 ships
`mathjax/es5/tex-mml-chtml.js` to every page). The standard
MathJax delimiters are:

- **Inline**: `\(…\)`  → `\(V = V_0 \cdot \cos(\omega t)\)`
- **Display**: `\[…\]` → `\[\frac{\mathrm{d}V}{\mathrm{d}t} = -\omega^2 X\]`

Use display when the formula is its own paragraph (the print
typically centres these), inline when it sits inside running prose.

## Why MathJax and not Unicode + `<sup>`

- 64'er's typeset formulas use real math notation (fractions,
  square roots, summation, vector arrows, Greek letters with
  diacritics). HTML's `<sup>`/`<sub>` can only fake the easy
  cases; everything else looks broken (`a/b` as a flat slash
  instead of a fraction, square roots without the vinculum).
- MathJax renders the same LaTeX source identically across the
  browsers we care about and degrades to readable plain text in
  RSS or print views.
- Existing 8606 prose still has the legacy `<sup>` patterns (e.g.
  `<sup>2</sup>` for squared); leave those alone — only **new**
  formulas inserted by this pipeline use MathJax.

## Briefing for the sub-agent

When resolving `<p>TODO FORMULA</p>` / `<p>TODO FORMULAS</p>` /
inline `TODO FORMULA` tokens:

1. Render the relevant scan page at 300 dpi for context and 600 dpi
   for the formula itself. Small superscripts and subscripts need
   the 600 dpi pixel budget.
2. Crop the formula region and dispatch a sub-sub-agent for the
   OCR/vision read. Sub-sub-agent returns:
   - For a complex formula → the LaTeX source.
   - For a simple formula that Unicode can reproduce → the Unicode +
     `<sub>` / `<sup>` HTML version.
3. **Make the per-formula Unicode-vs-MathJax decision** based on the
   print:
   - One-line expressions, no stacked fractions, no spanning roots
     → emit Unicode HTML (`V<sub>0</sub>`, `X<sup>2</sup>+Y<sup>2</sup>`,
     `dV/dt`, `2π`, `α·β`, `ω<sub>0</sub>²`, etc.).
   - Stacked fractions, multi-term square roots, summations / integrals
     with limits, multi-line aligned equations → emit LaTeX inside
     MathJax delimiters.
4. Wrap the returned content:
   - **MathJax** standalone formula → `<p>\[…\]</p>` (display).
   - **MathJax** inline token → `\(…\)` substituted into the existing
     `<p>`.
   - **Unicode** standalone → `<p>` containing the Unicode HTML.
   - **Unicode** inline token → the Unicode HTML inserted into the
     existing `<p>` directly.
5. For LaTeX: use standard macros (`\frac`, `\sqrt`, `\sum`, `\cdot`,
   `\omega`, `\mathrm` for upright differentials, `_{}` / `^{}` for
   subscripts/superscripts). Don't escape backslashes — raw LaTeX in
   HTML works once MathJax sees the delimiters.

Anti-memory: the LaTeX source comes from reading the scan, not
from physics knowledge or context. If the print shows a specific
notation (e.g. `V₀` vs `V_0`), match the print.

## Most issues need nothing here, and then the checks are untested

**8508/52 and 8602/71 ship MathJax too**, so 8607 is not the only precedent —
measure before citing it. 8607 is the fullest
fixture these checks have. Everywhere else they run over material that cannot
trigger them, and a clean run says nothing about them.

When the sweep finds nothing, say in the report that **the checks had nothing
to find**, and exercise them against 8607 or a fault-planted copy.

## A FORMULA LEFT "WITH ITS CROP" NEEDS A TOKEN, OR IT IS JUST GONE

Some printed formulas sit inside a figure's area and the honest call at this
step is to leave them to the crop that will arrive at 150. **Record that
decision as a marker in the HTML, not as a sentence in `LOG.md`:**

```html
<!-- PENDING CROP 72-4a -->
```

and close it at step 150 **by looking at the delivered crop** and either
deleting the marker, because the crop contains the formulas, or setting them
here, because it does not.

MEASURED on SH11, 2026-11-29. The r230 run of 2026-11-25 left article 72's
Bild 4 formulas *"with its crop"*, recorded in `LOG.md`. The crop arrived
graph-only — correctly, since that is how 8501 cut `136-4a/b` and typeset the
formulas around them. The placed page then had the OCR fragment `K=1` where
formula (1) belongs, no (2a), no (2b), no second *"Dabei ist"*, no rectangle
function and no coefficient lines. **It was found by re-reading `LOG.md` for
anything still open, five steps later, and nothing else would have found it.**

**Every check in the chain passed over the gap, and none of them was wrong
to.** r310 reads invariants, r320 coverage, r330 reprint pairs, r150's five
check the figures — **none of them knows what a figure is supposed to
contain**, and no check ever will. The defence is not another check. It is
that a deferral between two steps leaves a token a later step must find and
close, because a decision recorded only in prose is a decision no step
inherits.

Same shape as the bodyless-article drop in r030 and the `PENDING` disposition
in r320: **the chain can only carry what it can grep for.**

## Verification

```bash
# The repo venv, not bare python3 (CLAUDE.md): the step modules import
# numpy, scipy and PIL, which the system python here does not have, so as
# `python3` this check failed at the import rather than checking anything.
PY=${PYTHON:-.venv/bin/python}
dir=issues/<YYMM>
# THIS BLOCK USED TO EXIT 0 WHATEVER IT PRINTED.  All three checks only
# printed, so a planted TODO FORMULA, a bare \frac and an unclosed \(
# were each reported while the run still reported success -- r000's "a
# check that cannot fail the run is a comment".  Every check now raises rc.
rc=0

# 1. no TODO FORMULA / FORMULAS markers survive
grep -nE 'TODO FORMULA' "$dir"/*.html && { echo "  FAIL: TODO FORMULA left"; rc=1; }

# 2. any LaTeX outside MathJax delimiters is a bug — Unicode-only
#    formulas should not contain LaTeX macros at all.
#    (heuristic: any \frac / \sqrt / \cdot / \omega outside \( \) or
#    \[ \] is suspicious)
$PY - "$dir" <<'PYEOF' || rc=1
import os, re, sys
d = sys.argv[1]
MACROS = (r'\frac', r'\sqrt', r'\cdot', r'\omega', r'\mathrm')
# STRIP THE DELIMITED SPANS, THEN LOOK AT WHAT IS LEFT. Do not instead count
# delimiters near each macro: the previous formula's closing \] cancels this
# formula's opening \[, and every formula after the first reads as bare.
# AND IT HAS TO RAISE.  This check PRINTED and then exited 0, every time, so
# the `|| rc=1` above could never fire and the block's own promise that "every
# check raises rc" was false for it. A check that cannot FAIL is worse than one
# that cannot pass: it reports success for ever and nobody looks again. Found by
# the SH10 builder reading it, 2026-11-15; check 3 below had the right shape all
# along.
bad = False
for f in sorted(os.listdir(d)):
    if not f.endswith('.html'):
        continue
    s = open(os.path.join(d, f), encoding='utf-8').read()
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)      # comments first
    s = re.sub(r'\\\[.*?\\\]', '', s, flags=re.S)
    s = re.sub(r'\\\(.*?\\\)', '', s, flags=re.S)
    for kw in MACROS:
        for m in re.finditer(re.escape(kw), s):
            print(f"  bare LaTeX in {f}: {s[max(0, m.start()-20):m.start()+30]!r}")
            bad = True
sys.exit(1 if bad else 0)
PYEOF

# 3. balanced \( \) and \[ \] pairs per file
"$PY" -c "$(cat <<'PY'
import os, re, sys
d = sys.argv[1]
bad = False
for f in sorted(os.listdir(d)):
    if not f.endswith('.html'): continue
    s = open(os.path.join(d, f)).read()
    o_inline = s.count(r'\(');  c_inline = s.count(r'\)')
    o_disp   = s.count(r'\[');  c_disp   = s.count(r'\]')
    if o_inline != c_inline:
        print(f"  inline math mismatch in {f}: \\(={o_inline} \\)={c_inline}")
        bad = True
    if o_disp != c_disp:
        print(f"  display math mismatch in {f}: \\[={o_disp} \\]={c_disp}")
        bad = True
sys.exit(1 if bad else 0)
PY
)" "$dir" || rc=1

exit $rc
```

## Evidence-in-report requirement

A previous sub-agent on a different rule claimed verification it never
ran (the `internsiv` OCR regression). To make that failure mode
impossible here, every formula the sub-agent renders must be backed
by **runnable verifier evidence pasted verbatim into the report**:

- For each formula resolved, paste the 600 dpi crop path that the
  sub-sub-agent vision-read, e.g.
  ```
  133 Simulation.html formula #2 → crop
  /tmp/64er_<YYMM>_pages_600/p-133.png + bbox 820x180+520+1240
  → LaTeX: \frac{\mathrm{d}V}{\mathrm{d}t} = -\omega^2 X
  ```
- For each Unicode-vs-MathJax decision, paste the one-line
  classification ("print shows real horizontal vinculum → MathJax",
  "print shows inline `dV/dt` slash → Unicode").
- For each `[ILLEGIBLE]` marker, paste the crop path so the
  orchestrator can attempt a higher-resolution re-crop.

**No verifier output, no claimed formula.** A formula reported
without the crop-path evidence is treated as a guess; the orchestrator
will re-dispatch. "Trust me, the LaTeX matches the print" is never
acceptable — LaTeX from physics knowledge rather than from the scan
is the canonical anti-memory failure for this rule.

## Notes / lessons

- A single article often has both display and inline formulas (a
  derivation centres each step then references variables inline).
  Pick the delimiter per occurrence, not per article.
- 64'er reuses physics notation that maps cleanly to LaTeX:
  - `V₀` → `V_0`
  - `dV/dt` → `\frac{\mathrm{d}V}{\mathrm{d}t}`
  - `ω` → `\omega`
  - `2π` → `2\pi`
  - `√(x²+y²)` → `\sqrt{x^2 + y^2}`
- The existing `<sup>2</sup>` patterns in prior issues are
  acceptable for the simple inline-squared case and don't need
  to be retroactively migrated — only NEW formulas use MathJax.
- `[ILLEGIBLE]` is still the answer when the scan is too blurry,
  even at 600 dpi. Don't guess at LaTeX.
