#!/usr/bin/env python3
"""8703 step 150: write the worklist (<tmp>/crop_worklist.txt), the placement plan (<tmp>/r150/placement_plan.txt),
the geometry file (<tmp>/crops_work/crops_v1.txt) and dims.txt (<tmp>/crops_v1/dims.txt), all FROM THE CUTTER'S
LOG (r150: every line about a frame is generated from the log, never written by hand)."""
import glob, json, re, os, html
T = "/Users/mist/DNB/8703/tmp"
REPO = "/Users/mist/Documents/git/64er-magazin.de"
recs = {}
for f in sorted(glob.glob(f"{T}/crops_work/out_pass1_w*.jsonl")) + sorted(glob.glob(f"{T}/crops_work/out_pass2_w*.jsonl")) \
        + sorted(glob.glob(f"{T}/crops_work/out_pass3_w*.jsonl")):
    for l in open(f):
        d = json.loads(l); recs[d["name"]] = d
# survey lines keyed by (page, box)
surv = {}
for f in sorted(glob.glob(f"{T}/r150/survey_out/*.txt")):
    for l in open(f):
        if l.startswith("FIG"):
            p = [x.strip() for x in l.split("|")]
            surv[(p[0].split()[1], p[1])] = dict(kind=p[2], caption=p[3], framed=p[4], lead=p[5], notes=p[6] if len(p) > 6 else "")
order, sbox = [], {}
for l in open(f"{T}/crops_work/rows_survey.txt"):
    if not l.strip() or l.startswith("#"): continue
    n, pg, bx = l.split()[:3]
    order.append(n); sbox[n] = (pg, bx)
# HOLD rows: figures printed on held pages (decision 1); geometry from the survey, translated to the sheet
HOLD = [("8-00x", "009", "336,132,872,632", "the photo of a car boot full of computer boxes, the second page-8 article's unnumbered picture"),
        ("8-001", "010", "87,132,906,652", "the mock advertisement (torn paper on black) of the second page-8 article")]
def sheetbox(p):
    st = open(f"{T}/masters600/{p}.stamp.txt").read()
    return tuple(map(int, re.search(r"^sheet-box\s+(-?\d+)\s+(-?\d+)", st, re.M).groups()))
def cap(n):
    s = surv.get(sbox[n]) if n in sbox else None
    c = s["caption"] if s else "?"
    return "ohne Unterschrift" if c == "none" else c
# what each crop is (one clause, from the survey) and how it was cut (from the log)
def what(n, d):
    s = surv.get(sbox[n], {})
    kind = s.get("kind", "?")
    bits = [kind]
    if n.startswith(("38-ta", "44-ta")):
        part = {"38-ta1": "1 of 4", "38-ta2": "2 of 4", "38-ta3": "3 of 4", "38-ta4": "4 of 4", "44-ta1": "1 of 2", "44-ta2": "2 of 2"}[n]
        bits = [f"market table, page part {part}: one table printed across {'pages 38-41' if n[0:2]=='38' else 'the 44/45 spread'}, one cut per page"]
    if d.get("frame_cut") and d.get("framed"):
        bits.append(f"printed box removed on {d['frame_cut']}")
    for l in d["log"]:
        if "kept: table-shaped" in l or "kept by op keepframe" in l: bits.append("printed box kept (table)")
        if "FLAG" in l: bits.append("printed box kept: lines inside touch it (" + l.split("{", 1)[1].split("}")[0] + ") -- needs your eye")
        if l.startswith("own border kept"): bits.append("its own heavy border kept")
        if l.startswith("pad "): bits.append("padded with the page's own paper: " + l.split(" to target")[0][4:])
        if l.startswith("paint"): pass
    if "tint" in d["ops"]: bits.append("whole tinted panel")
    for o in d["ops"]:
        if o.startswith("trim:"): bits.append(f"{o.split(':')[2]} more lines off {o.split(':')[1]} by hand (rule corner or caption residue)")
        if o.startswith("framecut:"): bits.append(f"printed keyline/rule the side test missed cut on {o.split(':')[1]}")
    if d["paints"]: bits.append(f"{len(d['paints'])} printed captions inside the frame overpainted")
    if s.get("lead") == "yes": bits.append("lead position")
    return "; ".join(bits)
# ---------------------------------------------------------------- worklist
W = []
W.append("Crop worklist for 64'er 3/1987 (8703): each row is one figure, in page order. "
         f"{len(recs) + len(HOLD)} rows: {len(recs)} cut, {len(HOLD)} HOLD.")
W.append("Columns: file name | page | where: WxH+X+Y | caption as printed (read at survey size; re-read from the page at placement) | what it is, and how it was cut.")
W.append("GEOMETRY IS IN THE sheets600 FRAME (<tmp>/sheets600/NNN.png, the file you open). Each row's position is the cut's "
         "masters600 origin translated by that page's own sheet-box (sheet = master + sheet-box x0/y0, from "
         "<tmp>/masters600/NNN.stamp.txt); the translation was checked by exact pixel match. For a cut row the "
         "geometry is the build's cut exactly, not a rough box; HOLD rows give the rough box.")
W.append("Every cut row is already cut: <tmp>/crops_v1/<name>.png, _1cm.png, _1cm_box.png. Raw 600 dpi RGB, unclassified.")
W.append("Cut without the printed caption. Cartoons and ads are left out, except a drawing in the lead slot, which is listed for you to rule on.")
W.append("Not listed because we build them: every program listing (from the disk, or transcribed), and every printed table "
         "set as a table (typeset at step 160), except the two market tables on 38-41 and 44-45, which are on this list as crops.")
W.append("")
for n in sorted(order + [h[0] for h in HOLD], key=lambda x: (int((sbox.get(x) or [h for h in HOLD if h[0] == x][0][1:2])[0]), x)):
    h = [x for x in HOLD if x[0] == n]
    if h:
        _, p, bx, desc = h[0]
        x0, y0, x1, y1 = [4 * int(v) for v in bx.split(",")]
        sx, sy = sheetbox(p)
        s = surv.get((p, bx), {})
        c = s.get("caption", "?"); c = "ohne Unterschrift" if c == "none" else c
        W.append(f"{n}.png | {int(p)} | ~{x1 - x0}x{y1 - y0}+{x0 + sx}+{y0 + sy} | {c} | HOLD — page held (geometry). {desc}; not cut")
        continue
    d = recs[n]
    w, hh = d["size"]; X, Y = d["sheet"]
    W.append(f"{n}.png | {int(d['page'])} | {w}x{hh}+{X}+{Y} | {cap(n)} | {what(n, d)}")
open(f"{T}/crop_worklist.txt", "w").write("\n".join(W) + "\n")
# ---------------------------------------------------------------- geometry file (crops_v1.txt)
G = ["# 8703 -- crops_v1.txt: the build's FIRST CUT of every figure, step 150 / input 2. Generated from the cutter's log.",
     "#   file    the PNG, named as it will ship; in <tmp>/crops_v1/ with _1cm and _1cm_box",
     "#   type    resolution bucket -- NOT YET CLASSIFIED ('-'): nothing is classified before the owner's GO",
     "#   origin  page and position of the cut in masters600: NNN +X+Y (cut from masters600)",
     "#   sheet   the same position in the sheets600 frame: sheet = master + sheet-box (masters600/NNN.stamp.txt)",
     "#   size    the cut, in 600 dpi pixels",
     "#   rot     rotation applied to this cut, degrees, + clockwise (none in this set)",
     "#   paint   rectangles overpainted inside the cut, WxH+X+Y in the cut's frame; - none",
     "#"]
rows = [("file", "type", "origin", "sheet", "size", "rot", "paint")]
for n in sorted(recs, key=lambda x: (int(recs[x]["page"]), x)):
    d = recs[n]
    paint = ",".join(f"{q[2]}x{q[3]}+{q[0]}+{q[1]}" for q in d["paints"]) or "-"
    rows.append((f"{n}.png", "-", f"{d['page']} +{d['origin'][0]}+{d['origin'][1]}", f"+{d['sheet'][0]}+{d['sheet'][1]}",
                 f"{d['size'][0]}x{d['size'][1]}", "+0.00", paint))
wid = [max(len(r[i]) for r in rows) for i in range(7)]
G += ["  ".join(r[i].ljust(wid[i]) for i in range(7)).rstrip() for r in rows]
open(f"{T}/crops_work/crops_v1.txt", "w").write("\n".join(G) + "\n")
# ---------------------------------------------------------------- dims.txt
D = []
for n in sorted(recs, key=lambda x: (int(recs[x]["page"]), x)):
    w, h = recs[n]["size"]
    D.append(f"{n:16s} {w:5d} x {h:5d} px   ({w / 600 * 25.4:6.1f} x {h / 600 * 25.4:6.1f} mm)")
open(f"{T}/crops_v1/dims.txt", "w").write("\n".join(D) + "\n")
# ---------------------------------------------------------------- placement plan
arts = {}
for f in glob.glob(f"{REPO}/issues/8703/*.html"):
    s = open(f, encoding="utf-8").read()
    m = re.search(r'name="64er.pages" content="([^"]*)"', s)
    if m: arts[os.path.basename(f)] = (m.group(1), s)
def article_for(n, page):
    major = n.split("-")[0]
    cands = [a for a, (pg, _) in arts.items() if re.match(rf"^{major}[ab]?(?:[-,]|$)", pg)]
    if len(cands) > 1:   # page 8 / 185 / 146 share: pick by the page the figure is on
        pnum = int(page)
        def covers(pg):
            for part in pg.split(","):
                a, _, b = part.partition("-"); a = int(re.sub(r"\D", "", a)); b = int(re.sub(r"\D", "", b)) if b else a
                if a <= pnum <= b: return True
            return False
        c2 = [a for a in cands if covers(arts[a][0])]
        cands = c2 or cands
        if major == "8": cands = [a for a in cands if ("Dunkle" in a) == ("-00" in n)]
    return cands[0] if len(cands) == 1 else " / ".join(sorted(cands)) + " (AMBIGUOUS)"
P = ["# 8703 placement plan (r150): one line per worklist row -- the article, where the figure goes, the caption.",
     "# Nothing is placed before the owner's GO. -0/-00: lead, after the intro, no figcaption. Numbered: after the </p>",
     "# of the paragraph that first names it. -x: unnumbered, captioned. Vorschau: at the end of its teaser section.",
     "#"]
for n in sorted(order + [h[0] for h in HOLD], key=lambda x: (int((sbox.get(x) or [h for h in HOLD if h[0] == x][0][1:2])[0]), x)):
    page = sbox[n][0] if n in sbox else [h for h in HOLD if h[0] == n][0][1]
    art = article_for(n, page)
    suf = n.split("-", 1)[1]
    m = re.match(r"^0*(\d+)", suf) if not suf.startswith(("0", "x", "t")) else None
    if n.startswith("8-00"): m = re.match(r"^00(\d+)", suf)
    if n.startswith("48-00"): m = re.match(r"^00(\d+)", suf)
    anchor = "lead: after the intro" if re.match(r"^0+$", suf) or suf == "00x" and False else None
    if anchor is None:
        if suf.startswith("t"):
            k = re.sub(r"\D", "", suf)
            anchor = f"first paragraph naming 'Tabelle {k}'" if not suf.startswith("ta") else "where the print sets it (after the paragraph before the table)"
        elif suf.startswith("x") or suf.endswith("x"):
            anchor = "unnumbered: at its print position in the text" + (" (end of its teaser section)" if n.startswith("188") else "")
        else:
            num = re.match(r"^(?:00)?(\d+)", suf).group(1)
            body = arts.get(art, ("", ""))[1]
            txt = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<figure.*?</figure>", "", body[body.find("<article"):], flags=re.S)))
            txt = re.sub(r"\s+", " ", txt)
            npat = num.replace("1", "[1lI\\]|]")       # the OCR prints Bild 1 as "Bild ]" / "Bild l" here (r280's)
            hit = re.search(rf".{{0,60}}\b(?:Bild(?:er)?|Bildern)\s*(?:\d+\s*(?:,|und|bis|-)\s*)*{npat}(?![0-9]).{{0,30}}", txt)
            anchor = f"after the </p> naming 'Bild {num}': \"…{html.unescape(hit.group(0)).strip()}…\"" if hit else f"Bild {num}: no text reference found -- print position"
    c = cap(n) if n in sbox else (surv.get((page, [h for h in HOLD if h[0] == n][0][2]), {}).get("caption", "?"))
    P.append(f"{n}.png | {art} | {anchor} | {c}")
open(f"{T}/r150/placement_plan.txt", "w").write("\n".join(P) + "\n")
print(len(W) - 8, "worklist rows;", len(rows) - 1, "geometry rows;", len(D), "dims;", len(P) - 4, "plan rows")
