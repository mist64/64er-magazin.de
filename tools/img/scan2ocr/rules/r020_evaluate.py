#!/usr/bin/env python3
"""
Ground-truth evaluation for the scan2ocr corpus.

A vision model reads the page image and transcribes the article text under the
SAME rules the pipeline follows.  Its transcription is not truth in an absolute
sense -- it misreads characters too -- but it fails in completely different ways
from tesseract-plus-geometry, so where the two disagree is where our bugs are.

    truth/NNN.txt     what vision read off the page
    out/NNN.article.txt   what the pipeline produced
    report.jsonl      per-page scores
    WORST.txt         pages ranked by how badly they disagree

Three numbers, each answering a different question.  They are deliberately NOT
combined into one score, because the fixes they imply are different:

  recall    of the paragraphs vision found, how many did we produce?
            LOW  => we are LOSING article text (a dropped panel, a skipped
                    column, a region tesseract never read).  The worst failure.
  precision of the paragraphs we produced, how many did vision also see?
            LOW  => we are KEEPING text that is not article -- ad copy, OCR
                    gibberish off a photo, a running head.
  order     of the paragraphs both agree on, are they in the same sequence?
            LOW  => the flow is wrong: columns interleaved, a panel woven into
                    the text beside it, a headline stranded at the foot.

Matching is fuzzy at the token level, because the two sides will never agree
character for character -- one says "Zeichensatz" where the other says
"Zeichensotz".  Chasing character identity would just measure tesseract's
error rate, which is not what this harness is for.
"""

import hashlib
import io
import json
import os
import re
import statistics
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from difflib import SequenceMatcher

import r000_issue
from r000_issue import ISSUE
import r000_llm as llm

# ---------------------------------------------------------------------------
# CONSTANTS  (no CLI knobs, no env knobs -- see CLAUDE.md)
# ---------------------------------------------------------------------------

# `ISSUE` is imported from r000_issue, not declared here.  It names the issue
# whose corpus is being scored, and getting that wrong does not crash: it would
# score one issue's article text against another issue's vision reading and
# report a number for it.  With one constant for the chain there is no second
# value for this one to drift away from -- see r000_issue.py.
ISS = r000_issue.load(ISSUE)

# Vision reads the page off the SAME master the pipeline OCR'd, so that a
# disagreement is about reading and never about which pixels each side saw.
SRC_DIR = ISS.masters600
OUT_DIR = ISS.out_dir
TRUTH_DIR = ISS.truth_dir
REPORT = ISS.report
WORST = ISS.worst

CLAUDE = "claude"
# Replies that mean "the service did not answer", never "the page says this".
# Auth expiry was added after an overnight run lost pages 84-176 to "Failed to
# authenticate: OAuth session expired", which was counted as a per-page error and
# still let the evaluation run and report a number.
SERVICE_ERRORS = ("session limit", "usage limit", "rate limit",
                  "Please run /login", "Invalid API key",
                  "Failed to authenticate", "OAuth session expired",
                  "credit balance", "Overloaded")
# ...of which these SELF-HEAL and are worth waiting out.  Four concurrent
# `claude -p` processes share one credential file, and when the OAuth token comes
# up for refresh they race: the losers get an expired token.  MEASURED once --
# pages 84-176 of a run died that way at 23:17 and a plain test call succeeded
# again by 23:45 with nothing done to fix it.  A usage limit is the opposite case
# and must NOT be retried, since it resets on a clock, not on a wait.
TRANSIENT_ERRORS = ("Failed to authenticate", "OAuth session expired", "Overloaded")
# A CONTENT REFUSAL is not a transcription either, and it is the one that got
# through.  SERVICE_ERRORS catches the service saying no; this catches the model
# saying no -- "I can't provide a full verbatim transcription of this page. It's
# copyrighted article text ... I can offer a summary instead."  MEASURED on
# 8611: 43 of 192 truth files, nearly all of them ARTICLE pages, so only 53 of
# the pages that have article text had usable truth at all.  Because build_truth
# skips files that already exist, every one of those summaries would have been
# ground truth for every future run of this issue.
#
# The damage is not the files, it is the number: the run printed recall 0.733,
# and on the pages that actually had truth it was 0.930.  A reader budgeting
# from the printed figure would have gone looking for a regression that was
# never there.
#
# Checked against the OPENING of the reply, because a transcription of a 1986
# magazine page does not begin in the first person.
REFUSAL_OPENERS = ("i can't", "i cannot", "i'm not able", "i am not able",
                   "i won't", "i will not", "i'm unable", "i am unable")


def is_refusal(text):
    """True when the model declined instead of transcribing."""
    head = (text or "")[:200].lower().lstrip("# *\n")
    return any(head.startswith(m) or ("\n" + m) in head for m in REFUSAL_OPENERS)
RETRIES = 3
RETRY_WAIT = 45   # seconds
CLAUDE_TIMEOUT = 600
# `LANES` IN THE ENVIRONMENT OVERRIDES IT, as in r020_classify (8704, 2026-12-10).  This was a bare constant that ignored the environment, so a
# build run under the owner's "dont parallelize any work" with LANES=1 exported would STILL have made four model calls at once -- it was
# caught on 8704 only because the first lines of its log were read: fourteen truth files had been written four at a time.
try:                                  # unset, empty or malformed -> the default
    LANES = max(1, int(os.environ["LANES"]))
except (KeyError, ValueError):
    LANES = 4

# Two paragraphs are "the same paragraph" above this token-sequence similarity.
# Set from what the two sides actually look like: a genuine match between a
# tesseract reading and a vision reading of the same paragraph lands well above
# it even with a dozen misread words, while unrelated paragraphs sit far below.
MATCH_MIN = 0.55
# Paragraphs shorter than this are ignored on both sides: a stray "(aw)" or a
# folio fragment is noise in the comparison, not evidence about the pipeline.
MIN_TOKENS = 4

TRUTH_PROMPT = f"""Transcribe the ARTICLE TEXT from the page image.

This is a page of the German computer magazine "64'er", {ISS.self_phrase}.

INCLUDE, in the order a person reads them:
- article headlines, standfirsts and subheads
- article body text
- short code fragments quoted inside the prose

EXCLUDE completely:
- advertising of any kind, including the publisher's own subscription, club or
  order promotions, coupons and small classified ads
- the running head at the top (section name, machine tag like "C 64")
- {ISS.folio_hint}
- figure and table captions ("Bild 3. ...", "Tabelle 1. ...")
- standalone type-in listings: BASIC listings and hex dumps printed for the
  reader to key in, usually boxed and captioned "Listing 1. ..."
- the table of contents ("Inhalt") and the cover. A page whose whole job is to
  point at other pages is not an article.

The MASTHEAD/IMPRESSUM is NOT in that list: transcribe it like any other page.
It is the magazine stating who made it, not a page pointing at other pages, and
this corpus publishes it as an article in every issue. Excluding it here made
the evaluation blind to the classifier dropping it, so the same defect passed
unnoticed for three issues.

Write the result as MARKDOWN, using exactly these conventions:
- "# "   the headline of an article starting on this page. A page may carry two
         articles and so two of these; a continuation page carries none.
- "> "   the standfirst: the bold or larger paragraph between the headline and
         the body, before the article proper begins.
- "## "  a standalone heading inside the article: set on its own line in display
         type, introducing a section of the piece.
- "### " a heading one level below that: typically a short bold run-in subhead
         opening a paragraph of body text and naming what the next paragraphs
         describe. On this magazine's pages these are common -- a word or short
         phrase in bold at the start of a paragraph, such as a parameter or
         command name. Mark them "### ", not "## ".
- ```    fence a short code fragment quoted inside the prose.
- plain  ordinary running prose.
Judge the levels from the printed TYPE SIZE and prominence on the page.

RULES:
- ONE LINE PER PARAGRAPH. Undo the printed line breaks inside a paragraph.
- Separate every paragraph from the next with a BLANK LINE.
- Where a word is hyphenated across a line break, join it back together.
- A boxed panel or sidebar is its own run of paragraphs; keep it whole and place
  it where a reader would take it, rather than interleaving it with the text
  beside it.
- Transcribe what is printed, including 1986 spelling. Do not correct or
  modernise anything, and do not summarise.
- If the page carries no article text at all -- a full-page advertisement, for
  instance -- output the single line NO_ARTICLE_TEXT and nothing else.

Output ONLY the transcription. No commentary of any kind, no explanation of what
the page contains, no headings of your own, no code fences. Never describe the
page; either transcribe it or output NO_ARTICLE_TEXT.
"""


HTML_TAG_RE = re.compile(r"<[^>]+>")


def norm_tokens(line):
    line = HTML_TAG_RE.sub(" ", line)     # <p class="source"> is markup, not text
    line = line.replace("¬", "")          # the line-break hyphen marker
    line = re.sub(r"[^\w\s]", " ", line.lower())
    return [t for t in line.split() if t]


def paragraphs(text):
    out = []
    for ln in text.splitlines():
        toks = norm_tokens(ln)
        if len(toks) >= MIN_TOKENS:
            out.append(toks)
    return out


HEADING_RE = re.compile(r"^(#{1,3})\s+(.*)$")


def headings(text):
    """[(level, tokens), ...] for the markdown headings in a document."""
    out = []
    for ln in text.splitlines():
        m = HEADING_RE.match(ln.strip())
        if m:
            toks = norm_tokens(m.group(2))
            if toks:
                out.append((len(m.group(1)), toks))
    return out


def similarity(a, b):
    return SequenceMatcher(None, a, b, autojunk=False).ratio()


# THE TRUTH IS KEYED ON THE PROMPT THAT PRODUCED IT, for the same reason
# labels.json carries PROMPT_KEY: a cached answer to a question nobody is
# asking any more is not an answer.  MEASURED on 8611 -- the truth prompt used
# to exclude the masthead, so p187's truth read "NO_ARTICLE_TEXT"; when the
# prompt was fixed the classifier re-asked (its cache IS keyed) and the truth
# did not, so the page scored against a stale exclusion until the file was
# moved aside BY HAND.  Here it was one page. A wider change to this prompt
# would have left every truth file stale and nothing would have said so.
TRUTH_KEY = hashlib.sha256(TRUTH_PROMPT.encode("utf-8")).hexdigest()[:16]
TRUTH_KEY_MARK = "<!-- truth-key: %s -->"


def truth_is_current(path):
    """False when this truth answers an older truth prompt."""
    try:
        head = io.open(path, encoding="utf-8").read(200)
    except OSError:
        return False
    return (TRUTH_KEY_MARK % TRUTH_KEY) in head


def build_truth(page):
    stem = f"{page:03d}"
    dest = os.path.join(TRUTH_DIR, stem + ".txt")
    if os.path.exists(dest) and truth_is_current(dest):
        return
    # Run FROM the image directory and name the file bare: a nested `claude -p`
    # refuses to read paths outside its working directory, and silently wrote the
    # refusal into the truth file instead of a transcription.
    out = llm.call(TRUTH_PROMPT, "Transcribe this page.",
                   image_path=os.path.join(SRC_DIR, stem + ".png"), cwd=SRC_DIR)
    # A service message is not a transcription.  Hitting the account session
    # limit wrote "You've hit your session limit" into 165 truth files, and
    # because build_truth skips files that already exist, those would have been
    # treated as ground truth for every future run.  Refuse to write anything
    # that is not plausibly a page of text.
    if not out or any(m in out for m in SERVICE_ERRORS):
        raise RuntimeError(f"p{page}: not a transcription: {out[:120]}")
    if is_refusal(out):
        raise RuntimeError(f"p{page}: REFUSAL, not a transcription: {out[:120]}")
    open(dest, "w", encoding="utf-8").write(
        (TRUTH_KEY_MARK % TRUTH_KEY) + "\n" + out + "\n")


def score(page):
    stem = f"{page:03d}"
    tp = os.path.join(TRUTH_DIR, stem + ".txt")
    pp = os.path.join(OUT_DIR, stem + ".article.txt")
    if not os.path.exists(tp) or not os.path.exists(pp):
        return None
    raw = open(tp, encoding="utf-8").read()
    # A refusal already on disk from an earlier run is not truth either.  Caught
    # here as well as in build_truth so an issue that was evaluated before this
    # check existed reports an honest denominator without anyone deleting files
    # by hand.
    if is_refusal(raw):
        return None
    if "NO_ARTICLE_TEXT" in raw:
        raw = ""
    truth = paragraphs(raw)
    ours = paragraphs(open(pp, encoding="utf-8").read())

    # Greedy best-match each truth paragraph against ours.  Greedy is adequate
    # because a paragraph that matches two candidates well is the same text
    # duplicated, which is itself a defect worth surfacing.
    used, pairs = set(), []
    for ti, t in enumerate(truth):
        best, bi = 0.0, None
        for oi, o in enumerate(ours):
            if oi in used:
                continue
            s = similarity(t, o)
            if s > best:
                best, bi = s, oi
        if bi is not None and best >= MATCH_MIN:
            used.add(bi)
            pairs.append((ti, bi, best))

    recall = len(pairs) / len(truth) if truth else (1.0 if not ours else 0.0)
    precision = len(pairs) / len(ours) if ours else (1.0 if not truth else 0.0)

    # Order: of the matched pairs, how often does our sequence agree with the
    # truth sequence?  Measured as concordant pairs (Kendall tau, rescaled to
    # 0..1) so that a single displaced paragraph costs a little and a wholly
    # scrambled page costs everything.
    order = 1.0
    if len(pairs) > 1:
        con = dis = 0
        for i in range(len(pairs)):
            for j in range(i + 1, len(pairs)):
                a = pairs[i][1] - pairs[j][1]
                if a < 0:
                    con += 1
                elif a > 0:
                    dis += 1
        order = con / (con + dis) if (con + dis) else 1.0

    # Structure: of the headings vision found, how many did we produce AT THE
    # SAME LEVEL?  Scored separately from the text metrics because a wrong level
    # is a different defect from missing text, and implies a different fix.
    th, oh = headings(raw), headings(open(pp, encoding="utf-8").read())
    used_h, same_level, matched_h = set(), 0, 0
    for lvl, t in th:
        best, bi = 0.0, None
        for i, (olvl, o) in enumerate(oh):
            if i in used_h:
                continue
            sc = similarity(t, o)
            if sc > best:
                best, bi = sc, i
        if bi is not None and best >= MATCH_MIN:
            used_h.add(bi)
            matched_h += 1
            if oh[bi][0] == lvl:
                same_level += 1
    head_score = (same_level / len(th)) if th else (1.0 if not oh else 0.0)

    return {
        "page": page,
        "truth_headings": len(th), "our_headings": len(oh),
        "headings_matched": matched_h, "headings": round(head_score, 3),
        "truth_paras": len(truth), "our_paras": len(ours), "matched": len(pairs),
        "recall": round(recall, 3), "precision": round(precision, 3),
        "order": round(order, 3),
        "mean_match": round(statistics.mean([p[2] for p in pairs]), 3) if pairs else 0.0,
        "missing": [" ".join(truth[ti][:12]) for ti in range(len(truth))
                    if ti not in {p[0] for p in pairs}][:4],
        "extra": [" ".join(ours[oi][:12]) for oi in range(len(ours))
                  if oi not in used][:4],
    }


def main(pages):
    os.makedirs(TRUTH_DIR, exist_ok=True)
    with ThreadPoolExecutor(max_workers=LANES) as ex:
        list(ex.map(lambda p: _safe(build_truth, p), pages))

    rows = [r for r in (score(p) for p in pages) if r]

    # THE DENOMINATOR IS PART OF THE SCORE.  Pages whose truth is a refusal are
    # not scored, and saying so is the difference between "recall 0.733, this
    # chain has got worse" and "recall 0.930 over the 149 pages that had truth".
    refused = [p for p in pages
               if os.path.exists(os.path.join(TRUTH_DIR, f"{p:03d}.txt"))
               and is_refusal(open(os.path.join(TRUTH_DIR, f"{p:03d}.txt"),
                                   encoding="utf-8").read())]
    if refused:
        print(f"NO TRUTH on {len(refused)} of {len(pages)} pages: the model "
              f"declined to transcribe them (copyright), so they are excluded "
              f"from every figure below.")
        print(f"  {refused[:12]}{'...' if len(refused) > 12 else ''}")
        print(f"  Delete those truth files to re-ask; a refusal is not "
              f"deterministic and a second pass usually gets most of them.")

    # A page whose article.txt exists but whose labels.json does not was never
    # classified -- its text is stage A's provisional guess, not the pipeline's
    # output.  Scoring those and printing a mean reports a number for work that
    # did not happen: MEASURED once, a stage B killed by a session limit left
    # 174 unclassified pages and the evaluation still printed recall=0.505 as if
    # it meant something.  Refuse to report instead.
    unclassified = [p for p in pages
                    if os.path.exists(os.path.join(OUT_DIR, f"{p:03d}.article.txt"))
                    and not os.path.exists(os.path.join(OUT_DIR, f"{p:03d}.labels.json"))]
    if unclassified:
        print(f"REFUSING TO SCORE: {len(unclassified)} of {len(pages)} pages were "
              f"never classified (stage B did not run or failed): "
              f"{unclassified[:8]}{'...' if len(unclassified) > 8 else ''}")
        print("Their .article.txt is stage A's provisional guess, so any mean "
              "over them is meaningless. Re-run stage B, then score.")
        return
    with open(REPORT, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    if not rows:
        print("no pages scored")
        return
    print(f"{'page':>5}{'recall':>8}{'prec':>7}{'order':>7}{'head':>7}{'match':>7}  {'truth/ours':>10}")
    for r in sorted(rows, key=lambda r: (r["recall"], r["order"], r["precision"])):
        print(f"p{r['page']:03d}{r['recall']:>8.2f}{r['precision']:>7.2f}"
              f"{r['order']:>7.2f}{r['headings']:>7.2f}{r['mean_match']:>7.2f}  "
              f"{r['truth_paras']:>4}/{r['our_paras']:<4}")
    print(f"\nMEAN  recall={statistics.mean(r['recall'] for r in rows):.3f}  "
          f"precision={statistics.mean(r['precision'] for r in rows):.3f}  "
          f"order={statistics.mean(r['order'] for r in rows):.3f}  "
          f"headings={statistics.mean(r['headings'] for r in rows):.3f}   ({len(rows)} pages)")

    with open(WORST, "w", encoding="utf-8") as f:
        for r in sorted(rows, key=lambda r: (r["recall"], r["order"])):
            if r["recall"] >= 0.98 and r["precision"] >= 0.98 and r["order"] >= 0.99:
                continue
            f.write(f"p{r['page']:03d}  recall={r['recall']} precision={r['precision']} "
                    f"order={r['order']}\n")
            for m in r["missing"]:
                f.write(f"    MISSING (vision saw, we did not): {m}\n")
            for e in r["extra"]:
                f.write(f"    EXTRA   (we produced, vision did not): {e}\n")
    print(f"worst pages: {WORST}")


def _safe(fn, p):
    try:
        fn(p)
    except Exception as e:
        print(f"p{p:03d}: {type(e).__name__}: {e}", flush=True)


if __name__ == "__main__":
    main([int(a) for a in sys.argv[1:]])
