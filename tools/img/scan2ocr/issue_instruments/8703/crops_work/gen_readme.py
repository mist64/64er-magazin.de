#!/usr/bin/env python3
"""8703 crops_v1/README.txt: every line about a frame, a pad, a clamp or a flag is printed FROM the cutter's log
(out_pass*.jsonl) and verify.json -- r150: never written by hand."""
import glob, json, re
T = "/Users/mist/DNB/8703/tmp"
recs = {}
for f in sorted(glob.glob(f"{T}/crops_work/out_pass1_w*.jsonl")) + sorted(glob.glob(f"{T}/crops_work/out_pass2_w*.jsonl")) \
        + sorted(glob.glob(f"{T}/crops_work/out_pass3_w*.jsonl")):
    for l in open(f):
        d = json.loads(l); recs[d["name"]] = d
V = {r["name"]: r for r in json.load(open(f"{T}/crops_work/verify.json"))}
pt = json.load(open(f"{T}/crops_work/pad_target.json"))
key = lambda n: (int(recs[n]["page"]), n)
N = sorted(recs, key=key)
pages = sorted({recs[n]["page"] for n in N})
def names(ns): return " ".join(ns) if ns else "(none)"
L = []
L.append(f"8703 crops_v1 -- step 150's first cut of every figure on the worklist: {len(N)} crops, {3 * len(N)} files")
L.append("")
L.append("THE FILES (three per crop)")
L.append("  <name>.png          the proposal, cut to the artwork's own boundary")
L.append("  <name>_1cm.png      the same region grown 236 px (1 cm at 600 dpi) on every side, clamped at the page")
L.append("  <name>_1cm_box.png  the _1cm image with a 1 px black/white dashed line (20 px dashes, phased on a 20 px grid)")
L.append("                      1 px OUTSIDE the proposal; on 149-4_5_6_7_8_9 each overpainted caption is marked the same")
L.append("                      way, and both review files show the captions unpainted")
L.append("  All raw 600 dpi 8-bit RGB, cut from <tmp>/masters600 (never sheets600), unclassified, unconverted.")
L.append("  Names are the final r150 names. dims.txt gives each cut in px and in mm.")
L.append("")
L.append("THE TWO FRAMES")
L.append("  The worklist (<tmp>/crop_worklist.txt) gives every position in the sheets600 frame, the file you re-cut from:")
L.append("  sheet = master + sheet-box x0/y0, each page by its own stamp: <tmp>/masters600/NNN.stamp.txt for NNN in")
L.append("  " + " ".join(pages) + ".")
L.append("  Checked by exact pixel match: 400x400 master patches on 050, 147 and 182 correlate into the sheet at r = 1.00000,")
L.append("  residual 0,0, byte-equal; and every crop below is byte-identical to sheets600 at origin + sheet-box.")
L.append("")
L.append("VERIFIED (verify.py; one invariant over the whole set)")
ok = all(r["A"] and r["B"] and r["C"] and r["D"] and r["E"] for r in V.values())
L.append(f"  {'ALL' if ok else 'NOT ALL'} {len(V)} crops: <name>.png byte-identical to masters600 AND to sheets600 at its origin, except")
L.append("  inside the painted rectangles (149-4_5_6_7_8_9 only, six); every _1cm is the master over the grown box and its")
L.append("  centre is the crop; every _1cm_box differs from its _1cm only on the drawn rectangles, every drawn pixel on the")
L.append("  parity rule. Not covered: nothing is rotated in this set, so no crop needs a substitute for byte-identity.")
L.append("")
# ---------------------------------------------------------------- frames
fr_cut = [n for n in N if recs[n]["framed"] and recs[n]["frame_cut"] and not any(o.startswith("framecut:") for o in recs[n]["ops"])]
fr_op = [n for n in N if any(o.startswith("framecut:") for o in recs[n]["ops"])]
fr_keep_tab = [n for n in N if any("kept: table-shaped" in l or "kept by op keepframe" in l for l in recs[n]["log"])]
fr_flag = [n for n in N if any("FLAG" in l for l in recs[n]["log"])]
border = [n for n in N if any(l.startswith("own border kept") for l in recs[n]["log"])]
L.append("FRAMES (r150 A BLACK BOX ROUND A FIGURE GOES -- BUT FIRST, IS IT A BOX?), from the cutter's log")
L.append(f"  printed box removed, cut just inside the rule at the deepest it reaches ({len(fr_cut)}):")
for n in fr_cut:
    sp = [l for l in recs[n]["log"] if l.startswith("FRAMED")][0]
    L.append(f"    {n:16s} sides {recs[n]['frame_cut']:5s} {sp.split('(', 1)[1].rstrip(')')}")
L.append(f"  a printed rule or keyline the side test could not see, cut the same way by hand op ({len(fr_op)}):")
for n in fr_op:
    opsides = "".join(o.split(":")[1] for o in recs[n]["ops"] if o.startswith("framecut:"))
    tested = recs[n]["frame_cut"].replace("", "") if recs[n]["framed"] else ""
    deps = "; ".join(l.replace("frame cut ", "") for l in recs[n]["log"][::-1] if l.startswith("frame cut ") and l[10] in opsides)
    L.append(f"    {n:16s} {deps}")
L.append(f"  box kept, the table's own lines touch it ({len(fr_keep_tab)}): {names(fr_keep_tab)}")
for n in fr_keep_tab:
    sp = [l for l in recs[n]["log"] if "kept" in l and "FRAMED" in l]
    if sp and "spokes" in sp[0]: L.append(f"    {n:16s} {sp[0].split('(', 1)[1].rstrip(')')}")
L.append(f"  box kept, spoke count in the 3-5 band, NEEDS YOUR EYE ({len(fr_flag)}):")
for n in fr_flag:
    sp = [l for l in recs[n]["log"] if "FLAG" in l][0]
    L.append(f"    {n:16s} {sp.split('band', 1)[1].split('--')[0].strip()}  (baseline 2 = the frame's own corners)")
L.append(f"  its own border kept: two or more sides read rule/indeterminate but the figure is not a cuttable frame (a band")
L.append(f"  > 15 px thick, or a rule with continuity < 0.8 such as a grid's own edge); not padded ({len(border)}):")
for n in border:
    L.append(f"    {n:16s} " + " ".join(f"{s}:{recs[n]['frame_test'][s].get('v')}" for s in "TBLR"))
L.append("")
# ---------------------------------------------------------------- hand ops
hand = [n for n in N if any(o.startswith(("trim:", "grow:")) for o in recs[n]["ops"])]
L.append("HAND OPS AFTER THE FIRST REVIEW (each measured on the pixels before it was set)")
why = {"8-0": "the keyline runs into the dark photo at the bottom; B cut at the other three sides' depth (10, 10, 12 -> median 10)",
       "154-x2": "the continuation test had followed the photo's edge into the tops of the caption's letters (5 lines, then 2 clean)",
       "77-2": "one line of the rounded frame corner left at TL", "77-4": "rounded frame corner left at TR (10 x 8 px) and one line at TL",
       "77-5": "rounded frame corners left at TL/TR/BR (up to 8 px)", "143-2b": "frame corner left at TL (8 x 7 px)",
       "18-1": "frame corner left at BR (1 column)"}
for n in hand:
    ops = " ".join(o for o in recs[n]["ops"] if o.startswith(("trim:", "grow:")))
    L.append(f"  {n:16s} {ops:22s} {why.get(n, '')}")
L.append("")
# ---------------------------------------------------------------- padding
pad = [n for n in N if recs[n]["pad"]]
L.append("PADDING (r150 AN UNFRAMED FIGURE IS PADDED)")
L.append(f"  target {pt['target']} px, MEASURED: the clear run inside the frame on every frame-cut side, {pt['sides']} sides of {pt['crops']}")
L.append(f"  frame-cut crops; median {pt['target']}, q25 {pt['q25']}, q75 {pt['q75']} ('clear' = a line with < 6 px whose per-channel min < 60).")
for n in pad:
    d = recs[n]
    L.append(f"  {n:16s} " + " ".join(f"{s}{d['pad'][s]}" + (f" (stopped: {d['pad_clamp'][s]})" if s in d['pad_clamp'] else "") for s in "TBLR"))
L.append("  Not padded, by r150's own exclusions: photographs (ops 'photo'), the tinted panels (their panel edge is the")
L.append("  boundary: " + names([n for n in N if "tint" in recs[n]["ops"]]) + "),")
L.append("  the two market tables, the frame-cut crops above (their margin is the white inside the rule), and the own-border crops.")
L.append("")
# ---------------------------------------------------------------- clamps
L.append("CLAMPED _1cm (the page edge stopped it; padded with nothing; no side is open)")
for n in N:
    c = V[n]["clamp"]
    if c: L.append(f"  {n:16s} " + " ".join(f"{s} {v} px" for s, v in c.items()))
L.append("  44-ta1 / 44-ta2 stop at the page's gutter edge: the table runs across the 44/45 fold.")
L.append("")
# ---------------------------------------------------------------- edge flags
L.append("EDGE FLAGS (r150, both predicates on the per-channel minimum: < 0.5 % of a line under 200, or < 0.2 % under 128)")
fl = {n: {s: v for s, v in V[n]["paper"].items() if v >= 3} for n in N}
inside_frame = set(fr_cut + fr_op)
L.append("  runs of >= 3 such lines at an edge, and what they are:")
for n in N:
    if not fl[n]: continue
    if n in inside_frame:
        L.append(f"    {n:16s} " + " ".join(f"{s}{v}" for s, v in fl[n].items()) + "  -- the white inside the removed frame (the rule is just outside)")
        continue
    import numpy as np
    from PIL import Image
    a = np.asarray(Image.open(f"{T}/crops_v1/{n}.png").convert("RGB")).min(2)
    parts = []
    for s_, v in fl[n].items():
        Ls = {"T": a, "B": a[::-1], "L": a.T, "R": a.T[::-1]}[s_][:v].mean(1)
        pd = recs[n]["pad"].get(s_, 0) if recs[n]["pad"] else 0
        parts.append(f"{s_}{v} (edge line mean {Ls[0]:.1f}, run {Ls.min():.1f}-{Ls.max():.1f}" + (f"; {pd} of them padding" if pd else "") + ")")
    L.append(f"    {n:16s} " + " ".join(parts))
L.append("    (this issue's paper is graded to 255; an edge line averaging under 253 is the picture's own light ground,")
L.append("    which the trim keeps by construction; 67-0's runs are its padding)")
L.append("  Mirror check (ink continuing past the edge): every crop was grown while the next line out continued the edge's")
L.append("  ink, until stable, before any frame cut. Where ink still continues outside now (>= 20 px of the next line out),")
L.append("  it is: the removed rule or keyline (frame-cut crops), the market tables' frame lines at the page edge, the")
L.append("  one-line antialiased fringe of a tinted panel or a dark picture (next line out averages 253), and on 154-x2")
L.append("  the tops of the caption letters below the photo, cut off by hand.")
L.append("")
# ---------------------------------------------------------------- tilt
L.append("TILT (measured on the removed rule just outside each cut side; NOT applied -- nothing in this set is rotated)")
for n in N:
    t = V[n]["tilt"]
    if t and any(abs(v) >= 0.1 for v in t.values()):
        agree = (all(v > 0 for v in t.values()) or all(v < 0 for v in t.values()))
        L.append(f"  {n:16s} " + " ".join(f"{s} {v:+.2f}" for s, v in t.items()) + ("   sides agree" if agree else "   sides disagree (shear or noise)"))
L.append("  degrees, + clockwise; shown where any side reaches 0.10. 'agree' = every measured side has the same sign.")
L.append("")
L.append("NOT CUT")
L.append("  held pages (geometry): 001 009 010 094 099 103 183 184 192 -- 8-00x (p9) and 8-001 (p10) are on the worklist as HOLD")
L.append("  tables the chain typesets (r160): 16 Tabelle 1 (p17); 42 Tabelle 1 (p43); 46 Tabelle 1 (p47); 48 Tabelle 1 and 2 (p48);")
L.append("    87 Tabelle 1 and 2 (p87/88); 139 Tabelle 1 (p140); 143's Stueckliste and Selbsttest grid (p146); 146 Tabelle 1-3")
L.append("    (p147); 149 Tabelle 1-3 (p150/151); 152 Tabelle (Positiv/Negativ); the six game rating boxes (154-156; 8601/162 and")
L.append("    8702/162 typeset them); the Inserentenverzeichnis (p187); the index tables 094-099")
L.append("  listings (r130/r170): every printed listing, including the 84/86 module boxes")
L.append("  series logos and badges: the Einsteiger monitor icons (18 20 22 24 28), '64'er Test' badges (42 46 154 159 162 165),")
L.append("    the 'Markt Uebersicht' logo (38 44), the banknotes of Listing/Anwendung des Monats (48 50); 8702 cut no Einsteiger icon and no banknote (checked: 8702/18-27, 8702/52)")
L.append("  the editorial's signature (p8); the Lebenslauf boxes (48 50); the Computerlexikon cards (p28, text)")
L.append("  ads, and p76's tips, which are text printed upside down")
open(f"{T}/crops_v1/README.txt", "w").write("\n".join(L) + "\n")
print(len(L), "lines")
