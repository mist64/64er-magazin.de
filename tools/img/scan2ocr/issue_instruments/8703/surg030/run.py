"""In-process 030 on a redirected out dir.  030's functions are imported and called UNMODIFIED.
Module attributes redirected (the only differences from a 030 run, named): OUT_DIR, ISSUE_MD,
ARTICLES_JSON (-> its .boundaries sidecar), HYPHEN_CACHE.  llm.call is replaced by a function
that RAISES, so no model is asked: a cache miss stops the run instead of re-asking."""
import os, sys, json
os.environ.setdefault("ISSUE", "8703")
R = "/Users/mist/Documents/git/64er-magazin.de/tools/img/scan2ocr/rules"
sys.path.insert(0, R); os.chdir(R)
import r030_assemble as A
S = "/Users/mist/DNB/8703/tmp/surg030"
def no_model(*a, **k): raise SystemExit("REFUSED: a model call was attempted (cache miss)")
ORIG_CALL = A.llm.call
A.llm.call = no_model
A.ARTICLES_JSON = f"{S}/articles.json"
A.HYPHEN_CACHE = f"{S}/hyphens.json"
mode = sys.argv[1]
if mode == "full_old":                      # validation A: the whole pipeline, pre-rot180 p076
    A.OUT_DIR = f"{S}/out_old"; A.ISSUE_MD = f"{S}/full_old.md"
    A.main()

def surgical(out_dir, page, start_pred, title, pages, skip=0):
    """THE SURGICAL PATH: one page's stream paragraphs from the first one matching start_pred to the
    end of the page, as ONE article -- no boundary call, no split_articles/merge_continuations.
    Then 030's own join_across_pages, split_bylines, dehyphenate([a]) and render_article, unmodified."""
    A.OUT_DIR = out_dir
    stream, _ = A.page_stream()
    pg = [p for p in stream if p["page"] == page]
    i0 = next(i for i, p in enumerate(pg) if start_pred(p))
    a = {"title": title, "pages": pages, "paras": [dict(p) for p in pg[i0 + skip:]]}
    A.join_across_pages(a); A.split_bylines(a); A.dehyphenate([a])
    return A.render_article(a)

if mode == "validate_B":
    import re
    hand = open("/Users/mist/DNB/8703/tmp/ocr/8703.md", encoding="utf-8").read()
    secs = {s.split("\n", 1)[0]: s for s in hand.split("\n\n# ")}
    for page, title, skip in ((56, "Floppy-Speeder", 1), (152, "Der Speicherriese", 1), (142, "Bücher", 0), (91, "Nachhall zum Soundmonitor", 1)):
        head = next(h for h in secs if h.lstrip("# ").startswith(title))
        want = secs[head] if secs[head].startswith("# ") else "# " + secs[head]
        got = surgical(f"{S}/out_old", page, lambda p: p["role"] == "title", title, [page], skip)
        print(f"p{page:03d} {title!r}: {'BYTE-IDENTICAL' if got == want else 'DIFFERS'} ({len(got)} vs {len(want)} chars)")
        if got != want:
            import difflib
            for l in list(difflib.unified_diff(want.split("\n"), got.split("\n"), lineterm=""))[:12]: print("   ", l[:150])

if mode == "p076":
    A.OUT_DIR = "/Users/mist/DNB/8703/tmp/ocr/out"          # READ only: page_stream reads labels.json
    stream, _ = A.page_stream()
    pg = [p for p in stream if p["page"] == 76]
    for i, p in enumerate(pg): print(i, p["role"], repr(p["text"][:70]))
    if len(sys.argv) > 2:
        start = int(sys.argv[2])
        a = {"title": "X", "pages": [76], "paras": [dict(p) for p in pg[start:]]}
        A.join_across_pages(a); A.split_bylines(a)
        import re as _re
        words = {w for p in a["paras"] for w in _re.findall(r"\S*¬\S*", p["text"])}
        cache = json.load(open(A.HYPHEN_CACHE, encoding="utf-8"))
        print("broken words:", len(words), "not in cache:", sorted(w for w in words if w not in cache))
        if len(sys.argv) > 3 and sys.argv[3] == "render":
            if len(sys.argv) > 4 and sys.argv[4] == "allow-model":
                A.llm.call = ORIG_CALL; print('MODEL ALLOWED for hyphens:', A.llm.MODEL, flush=True)
            A.dehyphenate([a]); out = A.render_article(a)
            open(f"{S}/p076_tips.md", "w", encoding="utf-8").write(out); print(out)
