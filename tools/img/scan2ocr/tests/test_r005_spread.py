import numpy as np

import r005_masters_spread as S
from r005_masters import MM, PAPER_RGB

PAPER = tuple(int(v) for v in PAPER_RGB)     # the built-in W
BED = (135, 128, 124)                          # 8610's grey bed strip
PROP = (250, 218, 113)                         # the yellow prop


def synthetic_frame(par="even", w=5500, h=7300, top_bed_mm=1.0, prop_mm=7.0,
                    fold_from_edge_mm=20.0, neighbour_rgb=(90, 120, 200)):
    """A levelled 600 dpi spread frame: bed on top, prop below, paper to the
    outer frame edge, a neighbour strip beyond the fold on the inner side."""
    a = np.empty((h, w, 3), np.uint8)
    a[:] = PAPER
    a[:int(top_bed_mm * MM)] = BED
    a[h - int(prop_mm * MM):] = PROP
    fold = int(fold_from_edge_mm * MM)
    if par == "even":
        a[:, w - fold:] = neighbour_rgb
    else:
        a[:, :fold] = neighbour_rgb
    return a


def test_outer_edges_even():
    a = synthetic_frame("even")
    e = S.outer_edges(a, "even")
    h, w = a.shape[:2]
    assert abs(np.polyval(e["top"], w / 2) - 1.0 * MM) < 2 * MM * 0.1 + 3
    assert abs(np.polyval(e["bot"], w / 2) - (h - 7.0 * MM)) < 3
    assert abs(np.polyval(e["outer"], h / 2) - 0) < 3          # paper to the frame
    assert abs(S.tilt(e["top"])) < 0.05
    assert e["source"] == "paper" and e["body"] > S.FULLBLEED_BODY_FRAC


def test_outer_edges_odd_is_mirrored():
    a = synthetic_frame("odd")
    e = S.outer_edges(a, "odd")
    h, w = a.shape[:2]
    assert abs(np.polyval(e["outer"], h / 2) - (w - 1)) < 3
    assert e["source"] == "paper"


def test_outer_edges_fullbleed_uses_frame_and_prop():
    # a cover: dark art to the trim, so the paper mask sees nothing but the bed
    # strip's neighbours -- top and outer are the frame, the bottom is the prop
    a = synthetic_frame("odd")
    h, w = a.shape[:2]
    a[int(1.0 * MM):h - int(7.0 * MM)] = (50, 50, 36)      # p200's median colour
    # p001's orange banner: prop-coloured art inside the foot, above the prop,
    # on the left third -- the bottom line is the prop's, not the banner's
    a[h - int(12.0 * MM):h - int(9.0 * MM), :w // 3] = PROP
    e = S.outer_edges(a, "odd")
    assert e["source"] == "fullbleed" and e["body"] < S.FULLBLEED_BODY_FRAC
    assert list(e["top"]) == [0.0, 0.0]
    assert abs(np.polyval(e["outer"], h / 2) - (w - 1)) < 1e-9
    assert abs(np.polyval(e["bot"], w / 2) - (h - 7.0 * MM)) < 3
    assert abs(S.tilt(e["bot"])) < 0.05
    assert list(S.outer_edges(a, "even")["outer"]) == [0.0, 0.0]


def test_outer_edges_ink_band_at_the_top_takes_the_frame_for_the_top_only():
    """p092 on the sweep: a 0.80-paper page with a red band across its top
    15 mm; the trace put the top 15 mm down and the master lost the band.
    The band is ink, not bed: the top comes from the frame, the other two
    edges stay traced, and the page is not full-bleed."""
    a = synthetic_frame("even")
    h, w = a.shape[:2]
    a[int(1.0 * MM):int(16.0 * MM)] = (200, 30, 40)
    e = S.outer_edges(a, "even")
    assert e["source"] == "paper" and e["body"] > S.FULLBLEED_BODY_FRAC
    assert [r[0] for r in e["replaced"]] == ["top"]
    assert 14 < e["replaced"][0][1] < 17                        # the trace's depth, mm
    assert list(e["top"]) == [0.0, 0.0]
    assert abs(np.polyval(e["bot"], w / 2) - (h - 7.0 * MM)) < 3
    assert abs(np.polyval(e["outer"], h / 2) - 0) < 3


def test_outer_edges_ink_column_outside_takes_the_frame_for_the_outer_only():
    """p149: a black column 14 mm wide on the outer side -- the trace ran
    13.5 mm in; the outer edge is the frame, top and bottom stay traced."""
    a = synthetic_frame("odd")
    h, w = a.shape[:2]
    a[:, w - int(14.0 * MM):] = (20, 20, 20)
    e = S.outer_edges(a, "odd")
    assert e["source"] == "paper"
    assert [r[0] for r in e["replaced"]] == ["outer"]
    assert 13 < e["replaced"][0][1] < 15
    assert abs(np.polyval(e["outer"], h / 2) - (w - 1)) < 1e-9
    assert abs(np.polyval(e["top"], w / 2) - 1.0 * MM) < 2 * MM * 0.1 + 3
    assert abs(np.polyval(e["bot"], w / 2) - (h - 7.0 * MM)) < 3


def test_outer_edges_tilted_trace_takes_the_frame():
    """p057: the outer trace ran into a photo at -1.49 deg, only 3.9 mm in
    -- within EDGE_OUTER_MAX_MM, but a levelled page's trim is level, so
    the tilt alone gives the edge to the frame."""
    a = synthetic_frame("odd")
    h, w = a.shape[:2]
    yy, xx = np.mgrid[:h, :w]
    edge = w - 1.0 * MM - (7.0 * MM) * yy / h                # 1 mm in at the top, 8 at the foot: 1.35 deg
    a[(xx > edge) & (yy > 1.0 * MM) & (yy < h - 7.0 * MM)] = (20, 20, 20)
    e = S.outer_edges(a, "odd")
    assert [r[0] for r in e["replaced"]] == ["outer"]
    assert e["replaced"][0][1] < S.EDGE_OUTER_MAX_MM           # not the depth...
    assert abs(e["replaced"][0][2]) > S.EDGE_TILT_MAX           # ...the tilt
    assert abs(np.polyval(e["outer"], h / 2) - (w - 1)) < 1e-9


CLIP_YS_MM = tuple(59.0 + t for t in S.HOLE_TEMPLATE_MM)   # the clip, where 8610's pages have it


def with_holes(a, par, fold_from_edge_mm=10.0, ys_mm=CLIP_YS_MM,
               d_mm=0.7, x_jitter_mm=0.1):
    """Six 0.7 mm holes on a line fold_from_edge_mm in from the inner frame
    edge -- 10 mm, where 8610's sheets600 have them (MEASURED 8.3-12.2 on
    p100/p101), inside S.HOLE_BAND_MM, at the clip template's spacing."""
    h, w = a.shape[:2]
    x = (w - fold_from_edge_mm * MM) if par == "even" else fold_from_edge_mm * MM
    r = d_mm * MM / 2
    yy, xx = np.mgrid[:h, :w]
    for i, y_mm in enumerate(ys_mm):
        cx = x + (x_jitter_mm * MM if i % 2 else -x_jitter_mm * MM)
        disc = (yy - y_mm * MM) ** 2 + (xx - cx) ** 2 <= r * r
        a[disc] = (20, 18, 18)
    return a, x


def test_find_holes_finds_six():
    a, x = with_holes(synthetic_frame("even", neighbour_rgb=PAPER), "even")
    gray = a.mean(2).astype(np.uint8)
    holes = S.find_holes(gray, "even")
    assert len(holes) == 6
    assert all(abs(cx - x) < 0.3 * MM for cx, cy, d in holes)
    assert all(0.5 < d < 1.0 for _, _, d in holes)


def test_find_holes_ignores_type_and_rules():
    a, x = with_holes(synthetic_frame("even", neighbour_rgb=PAPER), "even")
    h, w = a.shape[:2]
    a[int(100 * MM):int(100 * MM) + 4, w - int(14 * MM):w - int(6 * MM)] = 0    # a rule
    a[int(150 * MM):int(153 * MM), w - int(11 * MM):w - int(9 * MM)] = 0      # a 3 mm blob
    gray = a.mean(2).astype(np.uint8)
    assert len(S.find_holes(gray, "even")) == 6


def test_fit_fold_line():
    a, x = with_holes(synthetic_frame("even", neighbour_rgb=PAPER), "even")
    h = a.shape[0]
    fold = S.fit_fold(S.find_holes(a.mean(2).astype(np.uint8), "even"))
    assert fold is not None and fold["n"] == 6
    assert abs(np.polyval(fold["poly"], h / 2) - x) < 0.2 * MM
    assert abs(S.tilt(fold["poly"])) < 0.1


def test_fit_fold_refuses_three_holes():
    a, x = with_holes(synthetic_frame("even", neighbour_rgb=PAPER), "even",
                      ys_mm=CLIP_YS_MM[:3])
    assert S.fit_fold(S.find_holes(a.mean(2).astype(np.uint8), "even")) is None


def test_fit_fold_accepts_two_pairs_of_the_clip():
    """Pairs 1+2 span 103 mm, under half the height: the template, not a
    span rule, is what admits them (p092, p109, p124 on the sweep)."""
    a, x = with_holes(synthetic_frame("even", neighbour_rgb=PAPER), "even",
                      ys_mm=CLIP_YS_MM[:4])
    h = a.shape[0]
    fold = S.fit_fold(S.find_holes(a.mean(2).astype(np.uint8), "even"))
    assert fold is not None and fold["n"] == 4 and fold["template"] == 4
    assert abs(np.polyval(fold["poly"], h / 2) - x) < 0.2 * MM


def test_fit_fold_refuses_six_holes_off_the_template():
    a, x = with_holes(synthetic_frame("even", neighbour_rgb=PAPER), "even",
                      ys_mm=(30, 43, 130, 143, 230, 243))
    assert S.fit_fold(S.find_holes(a.mean(2).astype(np.uint8), "even")) is None


def test_fit_fold_prefers_the_clip_to_a_neighbour_column():
    """The sweep's false lock: the neighbour's justified column edge, clipped
    by the frame, leaves 20+ line-end fragments collinear to 0.1 mm at 1-2 mm
    from the frame edge -- more 'holes' than the clip has.  The template
    must win, not the count."""
    a, x = with_holes(synthetic_frame("even", neighbour_rgb=PAPER), "even")
    h, w = a.shape[:2]
    for k in range(24):                                   # a 1 mm 'comma' every 11.7 mm
        y = int((25 + 11.7 * k) * MM)
        cx = w - int(1.5 * MM)
        a[y:y + int(1.0 * MM), cx - int(0.4 * MM):cx + int(0.4 * MM)] = (20, 18, 18)
    holes = S.find_holes(a.mean(2).astype(np.uint8), "even")
    assert len(holes) == 30
    fold = S.fit_fold(holes)
    assert fold is not None and fold["template"] == 6 and fold["n"] == 6
    assert abs(np.polyval(fold["poly"], h / 2) - x) < 0.2 * MM


def test_fit_fold_holes_are_the_punches_not_the_crease():
    """p005: the picture's first dot column lies ON the fold line (its edge
    is the crease) -- 205 inliers, 19 at the template's positions.  Only
    the latter are `holes`, the ones `cut` fills; the line uses them all."""
    a, x = with_holes(synthetic_frame("even", neighbour_rgb=PAPER), "even")
    h, w = a.shape[:2]
    for k in range(40):                                   # a dot every 6.3 mm on the line, between the pairs
        y = int((30.0 + 6.3 * k) * MM)
        if min(abs(y / MM - c) for c in CLIP_YS_MM) < 3.0:
            continue
        a[y:y + int(0.7 * MM), int(x - 0.35 * MM):int(x + 0.35 * MM)] = (20, 18, 18)
    holes = S.find_holes(a.mean(2).astype(np.uint8), "even")
    fold = S.fit_fold(holes)
    assert fold["n"] > 30 and fold["template"] == 6
    assert len(fold["holes"]) == 6
    assert all(min(abs(cy / MM - c) for c in CLIP_YS_MM) < 1.0 for cx, cy, _ in fold["holes"])


def test_fit_fold_accepts_a_regular_column_alone_KNOWN_LIMITATION():
    """What the template does NOT tell apart: a perfectly REGULAR column of
    fragments at a body-text pitch that divides the template's gaps.  At
    4.7 mm pitch it scores 6 matches (at 4.5 mm, 4); 8 of the 26 pitches
    from 3.5 to 6.0 mm pass HOLE_TEMPLATE_MIN, and the absolute-y prior
    does not help -- a fitting shift recurs every pitch.  With the holes on
    the page it loses to them on matches or RMS (the previous test); ALONE,
    as here, it is reported as the fold.  No page of 8610 was this; the
    refusal would be a regularity test on the inliers' spacing."""
    a = synthetic_frame("even", neighbour_rgb=PAPER)
    h, w = a.shape[:2]
    for y_mm in np.arange(20.0, 280.0, 4.7):
        y = int(y_mm * MM)
        cx = w - int(1.5 * MM)
        a[y:y + int(1.0 * MM), cx - int(0.4 * MM):cx + int(0.4 * MM)] = (20, 18, 18)
    holes = S.find_holes(a.mean(2).astype(np.uint8), "even")
    fold = S.fit_fold(holes)
    assert fold is not None and fold["template"] >= S.HOLE_TEMPLATE_MIN     # accepted -- the limitation
    assert abs(np.polyval(fold["poly"], h / 2) - (w - 1.5 * MM)) < 0.3 * MM


def test_fit_fold_prior_rejects_the_clip_at_the_wrong_height():
    """The absolute prior: six holes at the clip's spacing but 20 mm below
    where 8610's clip sits are not this issue's clip (and an issue whose
    clip sits elsewhere reports fold none on every page -- the safe way)."""
    a, x = with_holes(synthetic_frame("even", neighbour_rgb=PAPER), "even",
                      ys_mm=tuple(y + 20.0 for y in CLIP_YS_MM))
    assert S.fit_fold(S.find_holes(a.mean(2).astype(np.uint8), "even")) is None


def test_neighbour_boundary_finds_colour_step():
    a = synthetic_frame("even", fold_from_edge_mm=18.0, neighbour_rgb=(90, 120, 200))
    h, w = a.shape[:2]
    nb = S.neighbour_boundary(a, "even")
    assert nb is not None
    assert abs(np.polyval(nb["poly"], h / 2) - (w - 18.0 * MM)) < 2


def test_neighbour_boundary_finds_colour_step_odd():
    # mirrors the even-parity test above: same fold depth, opposite side.  The
    # even path indexes its strip border-first (`inward = cols[::-1]`) and
    # maps back with `to_x(strip_w - edge)`; the odd path uses the strip
    # order directly and `to_x(edge)`.  A mirror bug in either mapping would
    # only show up on the parity it belongs to, so both are exercised here.
    a = synthetic_frame("odd", fold_from_edge_mm=18.0, neighbour_rgb=(90, 120, 200))
    h, w = a.shape[:2]
    nb = S.neighbour_boundary(a, "odd")
    assert nb is not None
    assert abs(np.polyval(nb["poly"], h / 2) - 18.0 * MM) < 2


def test_neighbour_boundary_none_on_blank_margin():
    a = synthetic_frame("even", neighbour_rgb=PAPER)
    assert S.neighbour_boundary(a, "even") is None


def test_neighbour_boundary_rejects_far_from_prior():
    a = synthetic_frame("even", fold_from_edge_mm=18.0, neighbour_rgb=(90, 120, 200))
    h, w = a.shape[:2]
    assert S.neighbour_boundary(a, "even", prior_x=w - 40.0 * MM) is None


def test_ncc_peaks_at_the_paste():
    rng = np.random.default_rng(0)
    tmpl = S.load_template()
    th, tw = tmpl.shape
    region = 200 + 10 * rng.standard_normal((th + 400, tw + 600)).astype(np.float32)
    region[150:150 + th, 300:300 + tw] = tmpl
    m = S.ncc(region, tmpl)
    y, x = np.unravel_index(m.argmax(), m.shape)
    assert (y, x) == (150, 300) and m.max() > 0.95


def test_find_logo_even_page_bottom_left():
    tmpl = S.load_template()
    th, tw = tmpl.shape
    a = synthetic_frame("even", neighbour_rgb=PAPER)
    g = a.mean(2).astype(np.uint8)
    h, w = g.shape
    y0, x0 = h - int(16 * MM) - th, int(24 * MM)
    g[y0:y0 + th, x0:x0 + tw] = tmpl.astype(np.uint8)
    r = S.find_logo(g, "even", tmpl)
    assert r is not None and r["score"] > 0.9
    assert (r["x"], r["y"]) == (x0, y0 + th)          # outer-bottom corner: bottom-LEFT


def test_find_logo_odd_page_bottom_right():
    tmpl = S.load_template()
    th, tw = tmpl.shape
    a = synthetic_frame("odd", neighbour_rgb=PAPER)
    g = a.mean(2).astype(np.uint8)
    h, w = g.shape
    y0, x0 = h - int(16 * MM) - th, w - int(24 * MM) - tw
    g[y0:y0 + th, x0:x0 + tw] = tmpl.astype(np.uint8)
    r = S.find_logo(g, "odd", tmpl)
    assert r is not None and (r["x"], r["y"]) == (x0 + tw, y0 + th)


def test_find_logo_none_on_blank():
    a = synthetic_frame("even", neighbour_rgb=PAPER)
    assert S.find_logo(a.mean(2).astype(np.uint8), "even", S.load_template()) is None


# --- cut: the window ---------------------------------------------------------

def synthetic_geom(page, w=5500, h=7300, fold_from_edge_mm=20.0, logo=True,
                   anchor_dx_mm=24.0, anchor_dy_mm=16.0):
    par = "even" if page % 2 == 0 else "odd"
    fold_x = w - fold_from_edge_mm * MM if par == "even" else fold_from_edge_mm * MM
    ax = anchor_dx_mm * MM if par == "even" else w - anchor_dx_mm * MM
    return {"page": page, "parity": par, "sheet_px": [w, h],
            "skew": {"angle": 0.0, "residual": 0.0},
            "edges": {"top": [0.0, 1.0 * MM], "bot": [0.0, h - 7.0 * MM],
                      "outer": [0.0, 0.0 if par == "even" else w - 1.0],
                      "source": "paper", "body": 0.9, "replaced": []},
            "fold": {"source": "holes", "poly": [0.0, fold_x], "n": 6,
                     "residual_mm": 0.1, "template": 6, "template_rms_mm": 0.1,
                     "tilt_deg": 0.0, "holes": [[fold_x, 40 * MM, 0.7]]},
            "holes": [[fold_x, 40 * MM, 0.7]],
            "anchor": ({"source": "logo", "x": int(ax), "y": int(h - anchor_dy_mm * MM),
                        "score": 0.9, "bbox": [0, 0, 0, 0]} if logo else None),
            "notes": []}


def test_unknown_mask_fills_the_clip_holes_and_not_the_other_candidates():
    """p005 on the sweep: a coarse-screened picture at the crease gave 643
    hole-shaped candidates and the fill painted 518 of them -- the picture
    -- white.  Only the fold's inliers, the clip's punches, are filled."""
    g = synthetic_geom(100)
    w, h = g["sheet_px"]
    fold_x = g["fold"]["poly"][1]
    clip = [[fold_x, (59.0 + t) * MM, 0.7] for t in S.HOLE_TEMPLATE_MM]
    rng = np.random.default_rng(5)
    scatter = [[fold_x - (2.0 + 6.0 * rng.random()) * MM, (20.0 + 8.5 * k) * MM, 0.9]
               for k in range(30)]                             # on the page, off the line
    g["fold"]["holes"] = clip
    g["fold"]["n"] = 6
    g["holes"] = clip + scatter
    u = S.unknown_mask(g)
    for cx, cy, _ in clip:
        assert u[int(cy), int(cx - 0.5 * MM)]                  # inside the disc (r = 0.35 + 0.4 mm), on the page
    for cx, cy, _ in scatter:
        assert not u[int(cy), int(cx)]                          # the picture stays
    g["fold"]["holes"] = []                                     # a colour / none fold fills no disc
    u = S.unknown_mask(g)
    assert not u[int(clip[0][1]), int(fold_x - 0.5 * MM)]


def test_unknown_mask_marks_bed_prop_neighbour_and_hole():
    g = synthetic_geom(100)
    u = S.unknown_mask(g)
    w, h = g["sheet_px"]
    assert u[2, w // 2] and not u[int(2 * MM), w // 2]          # bed strip / paper
    assert u[h - 3, w // 2]                                        # prop
    assert u[h // 2, w - 5] and not u[h // 2, w - int(25 * MM)]  # beyond fold / inside
    assert u[int(40 * MM), int(w - 20 * MM)]                      # the hole disc


def test_fit_window_recovers_the_layout():
    # The synthetic frame is 233 x 309 mm with 1 mm bed, 7 mm prop and the fold
    # 20 mm in from the inner edge, so the KNOWN region (212.7 x 300.7 mm) holds
    # a 210 x 297 window with a little slack: the objective is flat over that
    # slack and argmin takes the first minimum, i.e. the smallest S and B --
    # the window at its LARGEST x0 and y0: against the foot, and against
    # whichever side edge is on the RIGHT -- the fold on an even page, the
    # outer edge on an odd one.  The expected offsets follow from that, to
    # within the 0.3 mm inset, the 0.75 mm the filled hole on the fold pushes
    # the even window off it, and one grid step.
    geoms = [synthetic_geom(p) for p in range(10, 30)]
    fit = S.fit_window(geoms)
    assert fit["stats"]["even"]["pages"] == fit["stats"]["odd"]["pages"] == 10
    tol = 1.0 * MM
    for par, page in (("even", 10), ("odd", 11)):
        g = synthetic_geom(page)
        w, h = g["sheet_px"]
        fold_x = g["fold"]["poly"][1]
        outer_x = g["edges"]["outer"][1]
        bot_y = g["edges"]["bot"][1]
        ax, ay = g["anchor"]["x"], g["anchor"]["y"]
        x0 = (fold_x if par == "even" else outer_x) - S.MASTER_W_PX
        y0 = bot_y - S.MASTER_H_PX
        S_, B_ = fit[par]
        assert abs(S_ - (ax - x0)) < tol, (par, S_, ax - x0)
        assert abs(B_ - (ay - y0)) < tol, (par, B_, ay - y0)


def test_anchor_of_without_logo_places_window_on_fold_and_foot():
    g = synthetic_geom(100, logo=False)
    source, x0, y0 = S.anchor_of(g)
    assert source == "edges"
    assert abs(x0 - (g["fold"]["poly"][1] - S.MASTER_W_PX)) < 1
    assert abs(y0 - (g["edges"]["bot"][1] - S.MASTER_H_PX)) < 1
    g = synthetic_geom(101, logo=False)
    source, x0, y0 = S.anchor_of(g)
    assert abs(x0 - g["fold"]["poly"][1]) < 1


def test_cut_page_is_a4_and_white_where_unknown():
    # The fit puts the window's foot on the bottom inset; this page's wordmark
    # sits 6 mm LOWER than the fitted pages', so its window runs 6 mm into the
    # prop, and that band must come out white.
    g = synthetic_geom(100, anchor_dy_mm=10.0)
    fit = S.fit_window([synthetic_geom(p) for p in range(10, 30)])
    sheet = synthetic_frame("even")
    master, unknown_frac, notes = S.cut_page(g, fit, sheet)
    assert master.shape == (S.MASTER_H_PX, S.MASTER_W_PX, 3)
    assert (master[-5:] == 255).all()             # the prop band is white
    assert (master[-int(6 * MM):] == 255).all()
    assert tuple(master[S.MASTER_H_PX // 2, S.MASTER_W_PX // 2]) == PAPER
    assert 0.015 < unknown_frac < 0.05
    # The fold gate measures its own arithmetic on a certified page (x0 is set
    # from the fold, so gutter-vs-fold is zero by construction) and says only
    # whether anything vouches for the gutter.  This synthetic page's fold is
    # not certified, so the gate reports that -- deliberately, since the gate
    # changed (r005, control 2026-11-03).  The old `notes == []` was stale.
    assert len(notes) == 1
    assert notes[0].startswith("FOLD GATE: LOOK AT -- the fold is not certified")
