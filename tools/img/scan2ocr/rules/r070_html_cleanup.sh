#!/bin/bash
# Cleanup the post-Discount HTML for a 64'er issue:
#   <blockquote><p> -> <p class="intro">
#   </blockquote>   -> (removed)
#   <br/>           -> <br>
#   curly single/double quotes (Unicode + entities) -> straight ASCII
#   ''              -> "
# German guillemets «» are intentionally kept.
# In-place rewrite, idempotent.
set -e
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="${PYTHON:-$DIR/../../../../.venv/bin/python}"
if [ -z "$1" ]; then
  echo "usage: $0 <html-file>" >&2
  exit 1
fi
"$PY" - "$1" <<'PY'
import sys
fp = sys.argv[1]
s = open(fp, encoding='utf-8').read()
REPL = [
    ('<blockquote><p>',  '<p class="intro">'),
    ('</blockquote>',    ''),
    ('<br/>',            '<br>'),
    # Unicode curly quotes -> straight.  THESE RUN FIRST.  With "''" -> '"'
    # ahead of them the script was NOT idempotent, though its rule claims it
    # is: TEDMON'’s folded to TEDMON''s on the first run and would become
    # TEDMON"s on a second.  Folding first makes one run final.
    ('‘', "'"), ('’', "'"),
    ('“', '"'), ('”', '"'), ('„', '"'),
    # ...and only then two straight apostrophes -> one double quote.
    # NOTE a double PRIME in a formula (P'') is legitimate and this eats it;
    # it survived on 8612 only by the ordering accident above.  If an issue
    # sets primes, exclude them before this step runs.
    ("''",               '"'),
    # HTML entities Discount could emit (defensive)
    ('&lsquo;', "'"), ('&rsquo;', "'"),
    ('&ldquo;', '"'), ('&rdquo;', '"'), ('&bdquo;', '"'),
]
for a, b in REPL:
    s = s.replace(a, b)

# ---- A SPACED DASH IN BODY TEXT IS AN EN DASH (owner, 2026-10-04) ----------
# The rule has required this since the SH8602 harvest and THIS SCRIPT NEVER DID
# IT, nor did the Verification check for it, so a run of the script alone passed
# 070 with 0 en dashes.  Both SH8603 and SH8604 had to write the pass by hand in
# a sub-agent (119 and 283 conversions), which also means the self-`git add`
# below staged half a step.
#
# NOT inside <pre> or <code>: a listing is typed in by a reader, and " - " there
# is a minus sign.  Blanked by length so every offset below stays valid.
import re as _re

# AN EMPTY PARAGRAPH IS THE RENDERER'S, NOT THE MAGAZINE'S.  Discount emits a
# bare <p></p> after a block-level HTML paragraph: 030's
# `<p class="source">...</p>` is one, so every source note in the corpus is
# followed by an empty paragraph that no step removed.  REPRODUCED on Discount
# 3.0.2 with r060's own flags on a three-line probe.  3 in SH11, and it already
# ships in 8412, 8601 and 8608 -- harmless to a reader, but it is markup this
# chain emitted and never accounted for, and whether the published three are
# swept is the owner's call.  Removed with the blank line it sits in.
_empty_p = len(_re.findall(r'<p>\s*</p>', s))
s = _re.sub(r'\n*<p>\s*</p>\n*', '\n\n', s)
PRE = _re.compile(r'<(pre|code)\b.*?</\1>', _re.S)
holes = [(m.start(), m.end()) for m in PRE.finditer(s)]
def in_hole(i):
    return any(a <= i < b for a, b in holes)

# WHAT STAYS A HYPHEN IS DECIDED BY THE FLANKS, NOT BY A WORD LIST.  Three
# shapes keep it, and they are measured against a 20-case fixture built from the
# published corpus plus the seven sites where SH8604's hand pass disagreed with
# an earlier version of this test (which scored 11/20; this scores 18/20, and
# the report below surfaces both remaining cases).
#
#   1. A RANGE OR ARITHMETIC: an operand on BOTH sides -- a number, a $ hex
#      address, a closing paren, or a BASIC numeric FUNCTION about to open one.
#      Keeps "$C0D6 - $C115", "(290 - 300)", "$7A00 - 7F20",
#      "(PEEK(45) + 256 * PEEK(46)) - 2)", "($CB00 - 1)", "1111 - 1024 > 80",
#      "POKE I,255 - PEEK(I)".
#      The function list is BASIC's, not a guess at what looks technical: with
#      the old [A-Z]{2,}\s*\( this also kept "C 64 - ACM (e.V.)", because an
#      acronym before a bracket is indistinguishable from PEEK(.
#   2. AN INDEXED ITEM ON BOTH SIDES -- "<Word> <number-or-letter>".  Keeps
#      SH8604's "gleich Satz 1 - Satz 3", "Mitte Satz 3 - Satz 3" and
#      "vom Raum O - MZ 1": record and index ranges whose flanks are words.
#   3. PROGRAM TEXT: an ALL-CAPS token on both sides.  Keeps SH8604's
#      "mit ON - GOTO" (a BASIC keyword pair), "1 REM * INDEX-MAKER - ERSTELLT"
#      (REM text in an unfenced listing) and "»WE WERE DISCUSSING YOU - NOT ME«"
#      (a program's printed output; PETSCII has one hyphen and no en dash).
#
# It converts "C 64 - Programmieren in Maschinensprache", "Vizawrite Classic
# 128 - Gutes noch besser?", "nicht vom ROM - das eventuell benötigt wird",
# "C 64 - ACM (e.V.)" and "S. 77 - View BAM" -- right in both directions.
#
# NOT skipping <p class="source">, which SH8604 proposed: measured, it holds
# bibliography and credits, and one of its 4 spaced hyphens corpus-wide is
# "F. Kassera: C 64 - Programmieren in Maschinensprache", which must convert.
# Shape 3 catches the INDEX-MAKER case that prompted the proposal.
_FN = (r'PEEK|ABS|INT|VAL|LEN|ASC|SIN|COS|TAN|ATN|EXP|LOG|SQR|RND|SGN|USR|'
       r'FRE|POS|TAB|SPC|CHR\$|LEFT\$|RIGHT\$|MID\$|STR\$')
OPERAND_L = _re.compile(r'(?:\$[0-9A-Fa-f]+|\d+|\))\s*$')
OPERAND_R = _re.compile(r'^\s*(?:\$[0-9A-Fa-f]+|\d+'
                        r'|(?:' + _FN + r')\s*\('
                        r'|[A-Z\xc4\xd6\xdc][\w.]*\s+\d)')
INDEXED_L = _re.compile(r'[A-Z\xc4\xd6\xdc][\w.]*\s+[A-Z0-9]+\s*$')
CAPS_L    = _re.compile(r'[A-Z\xc4\xd6\xdc][A-Z\xc4\xd6\xdc0-9$.\-]+\s*$')
CAPS_R    = _re.compile(r'^\s*[A-Z\xc4\xd6\xdc][A-Z\xc4\xd6\xdc0-9$.\-]+')

def keep_hyphen(L, R):
    if OPERAND_L.search(L) and OPERAND_R.match(R):   return True
    if INDEXED_L.search(L) and OPERAND_R.match(R):   return True
    if CAPS_L.search(L) and CAPS_R.match(R):         return True
    return False

# A CONVERSION THE FLANK TEST CANNOT SETTLE IS STILL PRINTED.  Two shapes, both
# measured: a bare number on the right -- which is a minus in
# "Es soll die Zahl - 12" but a prose dash in "25 Zeilen - 121 Farbtöne",
# "zu bleiben - 1000, 1024 oder 997 Durchläufe" and
# "Audio-/Video-Buchse - 6poliger AV-Stecker", so it cannot be decided here --
# and a dash inside a »...« quotation, which catches a program's printed output
# in mixed case (SH8604's "»We were discussing you - not me«").
def is_suspect(L, R):
    return bool(_re.match(r'\s*\d', R)) or ('\xbb' in L[-40:] and '\xab' in R[:40])

# WHICH DASH THIS ISSUE SETS IS MEASURED ON THE FILE, NOT ASSUMED.
# The rule's "en dash is house style" was measured as "4,864 en/em against 755
# hyphen" -- the two dashes added together.  Counted apart, 2026-11-17, over
# every published issue (spaced forms only): the MONTHLIES are em (8610 0 en /
# 171 em, 8701 0/90, 8702 0/120, 5,099 em corpus-wide) and the recent
# SONDERHEFTE are en (SH8604 296/0, SH8606 220/0, SH09 131/0, SH10 298/1).
# Writing en into a monthly therefore puts a SECOND dash character into a file
# that already has one -- 8702 would have shipped 5 en among 120 em.
# Whether the corpus should be one or the other is the owner's ruling and is
# open; until it comes, this pass follows the issue it is editing and says so.
#
# ...AND IT IS MEASURED ON PROSE, BECAUSE THE DASHES THIS PASS IS DECIDING FOR
# ARE NOT IN THE FILE AS DASHES.  The sites being converted reached the file as
# SPACED HYPHENS -- that is the whole reason for this pass -- so counting dash
# characters counts only the few the OCR happened to get right, plus every
# artefact that looks like one.  MEASURED on SH11, 2026-11-25: the file held 0
# en and 7 em, and all 7 were artefacts -- 4 PETSCII arrows opening the
# Sprite-Basic command list on p6, read as em dashes, and 3 headings.  The pass
# wrote 92 em dashes into an issue whose print sets en (verified on p039's
# caption "Methode - als" and p065's intro "Programmen - mit").  Seven misread
# glyphs outvoted 131 conversions, and on an issue with no real dash in its
# OCR the choice was made entirely by noise.
#
# So: count only unambiguous prose -- outside <pre>, outside <code>, outside
# headings, with a lowercase letter on BOTH sides.  German capitalises nouns,
# so the right-hand test drops real dashes too; a measurement needs an unbiased
# sample, not a complete one.  MEASURED over all 54 published issues: the prose
# count agrees with the whole-file count everywhere except 8404, which is
# genuinely mixed in its prose (59 en, 68 em) and not a filter artefact.
#
# AND IT REFUSES RATHER THAN DEFAULTING.  A tie falls to EN in any "em if
# n_em > n_en" test, which is a silent ruling, and the first run's choice is
# sticky: once written, a re-run measures its own output and agrees with
# itself.  The one moment this is decided is the moment the evidence is
# thinnest.  Over the published corpus the gate below refuses on 2 of 54
# (SH8505 2 en/6 em, SH8507 3 en/9 em -- both small and genuinely mixed).
DASH_MIN_SAMPLE = 20       # below this a mixed sample cannot settle it
DASH_MIXED_FRAC = 0.25     # minority share that makes a small sample "mixed"
LOWER = 'a-z\u00e4\u00f6\u00fc\u00df\u00e0\u00e2\u00e7\u00e9\u00e8\u00ea\u00eb\u00ee\u00ef\u00f4\u00fb\u00f9\u00ff\u00f1\u00e6\u0153'
EN, EM = '\u2013', '\u2014'

def prose_only(t):
    t = _re.sub(r'<pre\b.*?</pre>', ' ', t, flags=_re.S | _re.I)
    t = _re.sub(r'<code\b.*?</code>', ' ', t, flags=_re.S | _re.I)
    return _re.sub(r'<h[1-6]\b.*?</h[1-6]>', ' ', t, flags=_re.S | _re.I)

_prose = prose_only(s)
n_en = len(_re.findall(f'[{LOWER}] {EN} [{LOWER}]', _prose))
n_em = len(_re.findall(f'[{LOWER}] {EM} [{LOWER}]', _prose))
_n = n_en + n_em
_minority = min(n_en, n_em) / _n if _n else 0.0
_ruled = __import__('os').environ.get('DASH', '').strip().lower()
if _ruled in ('en', 'em'):
    DASH = EN if _ruled == 'en' else EM
    _dash_why = f'DASH={_ruled} from the environment'
elif _n == 0 or (_minority >= DASH_MIXED_FRAC and _n < DASH_MIN_SAMPLE):
    _other = s.count(' ' + EN + ' ') + s.count(' ' + EM + ' ') - _n
    sys.exit(
        f"r070: this file cannot say which dash {fp} sets.\n"
        f"  prose dashes: {n_en} en, {n_em} em "
        f"(outside <pre>, <code> and headings, lowercase both sides)\n"
        f"  {_other} further spaced dash(es) elsewhere in the file: headings,\n"
        f"    bullets and OCR artefacts, which are not evidence of body style\n"
        f"  {s.count(' - ')} spaced hyphen(s) are waiting, and this choice "
        f"settles every one of them\n"
        f"  READ THE PRINT: find two spaced dashes in body text on the pages "
        f"(a caption\n"
        f"    or an intro will do), see which length they are, and re-run with "
        f"DASH=en or DASH=em.\n"
        f"  Nothing has been written; the file is untouched.")
else:
    DASH = EM if n_em > n_en else EN
    _dash_why = f'measured on prose: {n_en} en, {n_em} em'
out, conv, skipped, suspects = [], 0, [], []
for m in _re.finditer(r' - ', s):
    if in_hole(m.start()):
        continue
    L, R = s[max(0, m.start() - 40):m.start()], s[m.end():m.end() + 40]
    if keep_hyphen(L, R):
        skipped.append((L[-26:] + ' - ' + R[:26]).replace('\n', ' '))
        continue
    if is_suspect(L, R):
        suspects.append((L[-30:] + ' - ' + R[:30]).replace('\n', ' '))
    out.append((m.start(), m.end()))
    conv += 1
for a, b in reversed(out):
    s = s[:a] + ' ' + DASH + ' ' + s[b:]

open(fp, 'w', encoding='utf-8').write(s)
# report (the hole offsets were computed before the substitution; recompute
# them against the text as written, which is what the residue count reads)
holes = [(m.start(), m.end()) for m in PRE.finditer(s)]
import subprocess
counts = {
    '<blockquote':       s.count('<blockquote'),
    'class="intro"':     s.count('class="intro"'),
    '<br/>':             s.count('<br/>'),
    '<br>':              s.count('<br>'),
    'curly remaining':   sum(s.count(c) for c in '‘’“”„'),
    'dashes written':     conv,
    'dash used':          ('em' if DASH == EM else 'en') + f" ({_dash_why})",
    'empty <p> removed':  _empty_p,
    'hyphens kept':       len(skipped),
    # THE INVARIANT IS THE RESIDUE, NOT THE COUNT OF CONVERSIONS.  "zero en
    # dashes is a failure" cannot distinguish a pass that did not run from an
    # issue that needed no conversion, and it read 0 on 8702, which is correct.
    # What must be zero is a SPACED HYPHEN still standing in prose.
    'spaced hyphens left': sum(1 for m in _re.finditer(r' - ', s)
                               if not in_hole(m.start())
                               and not keep_hyphen(s[max(0, m.start() - 40):m.start()],
                                                   s[m.end():m.end() + 40])),
}
print(f"{fp}: " + ', '.join(f"{k}={v}" for k,v in counts.items()))
# EVERY KEPT HYPHEN IS PRINTED, because the flank test is a good default and not
# a verdict.  Two residue shapes it gets wrong, both seen in the corpus: a bare
# minus after a word ("Es soll die Zahl - 12"), and an OCR-spaced compound
# ("FOR..NEXT - Schleife"), which wants its hyphen CLOSED, not widened.
for x in skipped:
    print(f"    kept: {x}")
if suspects:
    print(f"  converted but NOT settled by the flank test: {len(suspects)}"
          " -- check each against the page")
    for x in suspects:
        print(f"    suspect: {x}")

# U+201A IS NEVER CORRECT IN THIS CORPUS AND IS NEVER FOLDED SILENTLY.
# U+201E, the German low DOUBLE, is a real quotation mark and folds above; this
# is the low SINGLE, and it is always an OCR error -- but of three different
# kinds, so no single replacement is right.  MEASURED over 1,825 articles: 38
# sites in 14 files, of which a COMMA ("ausnutzen ‚kann", "LOAD \"??Name*\" ‚8",
# "str(‚dv)", and "VOLDEF (n(‚n(‚n(,n))))" where the last comma survived as a real
# one), an OPENING QUOTE ("‚Computer Music'", "die ‚Reihe Taschenbuch"), and pure
# NOISE ("Dollar-‚Zeichen", "Joystick-‚Modus").  Resolve each against the page.
# finditer over the character itself, not a fixed-width pattern: two sites
# within 26 characters of each other overlap, and findall would report one.
low9 = [s[max(0, m.start() - 26):m.end() + 26].replace('\n', ' ')
        for m in _re.finditer('\u201a', s)]
if low9:
    print(f"  U+201A (low-9 single quote): {len(low9)} -- resolve each against the page")
    for x in low9:
        print(f"    {x}")
PY
# Staging what this step rewrote is the chain's convention -- r060, r080 and
# r100 do the same, and r100 spells out why it stages its own files and never
# `git add -u <dir>`.  What made it wrong here was not the staging: it was that
# the rule required a dash pass the script did not perform, so the file went
# into the index with half the step done (SH8603 and SH8604 both wrote that
# pass by hand afterwards).  The pass is in the script now.
git add "$1" 2>/dev/null || true
