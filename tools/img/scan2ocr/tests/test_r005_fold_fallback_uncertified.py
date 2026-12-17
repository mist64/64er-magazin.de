"""fold_fallback: a fold from the holes holds only if it is CERTIFIED (8704: pp 120 and 154 were cut on a false hole fold, each master carrying
~17 mm of its neighbour in the gutter).  Synthetic geometry only; the band is the test issue's (conftest pins 8610: FOLD_CERT_MM (6.0, 14.0))."""
import numpy as np
import r005_masters_spread as S
from r005_masters import MM

W, H = 5000, 7300
PRIORS = (10.26, 59.0, 8.2)                      # (median d, template shift, p5 d) in mm


def geom(d_mm, source="holes", template=5, anchor=None, par="even"):
    x = W - 1 - d_mm * MM if par == "even" else d_mm * MM
    return {"page": 120, "parity": par, "sheet_px": [W, H], "edges": {"source": "paper"}, "anchor": anchor,
            "fold": {"source": source, "poly": [0.0, float(x)], "n": 6, "template": template, "holes": [[x, 600.0, 1.0]]}}


def d_of(g):
    x = g["fold"]["poly"][1]
    return (W - 1 - x) / MM if g["parity"] == "even" else x / MM


def test_an_uncertified_out_of_band_hole_fold_is_replaced_by_the_median_without_a_wordmark():
    g = geom(2.0)                                                     # d 2 mm: below the band's 6 mm; certification fails
    note = S.fold_fallback(g, None, PRIORS)
    assert note is not None and "holes -> median" in note and g["fold"]["source"] == "median"
    assert abs(d_of(g) - PRIORS[0]) < 0.01


def test_with_a_wordmark_it_is_placed_at_the_p5():
    g = geom(2.0, anchor={"source": "logo"})
    S.fold_fallback(g, None, PRIORS)
    assert g["fold"]["source"] == "p5" and abs(d_of(g) - PRIORS[2]) < 0.01


def test_an_in_band_hole_fold_with_too_few_rows_is_uncertified_too():
    g = geom(6.5, template=3)                                         # in band, 3.76 mm from the median (> FOLD_BAND_MM 3.0)
    assert not S.fold_certified(g)
    assert S.fold_fallback(g, None, PRIORS) is not None and g["fold"]["source"] == "median"


def test_an_uncertified_line_that_agrees_with_the_issue_median_is_kept_as_a_colour_fold_that_agrees_is():
    g = geom(10.0, template=3)                                        # uncertified, but within FOLD_BAND_MM of the median: not moved
    assert not S.fold_certified(g)
    assert S.fold_fallback(g, None, PRIORS) is None and abs(d_of(g) - 10.0) < 0.01


def test_a_certified_hole_fold_is_left_alone():
    g = geom(10.0, template=5)
    before = list(g["fold"]["poly"])
    assert S.fold_certified(g) and S.fold_fallback(g, None, PRIORS) is None
    assert g["fold"]["poly"] == before and g["fold"]["source"] == "holes"


def test_a_taken_fold_and_a_fold_placed_by_a_previous_cut_are_left_alone():
    for src in ("taken", "p5", "median", "inkstop"):
        g = geom(2.0, source=src)
        assert S.fold_fallback(g, None, PRIORS) is None and g["fold"]["source"] == src


# --- the pair derivation (8704, step 3): a page with no wordmark takes PAIR_SUM_MM - its wordmark conjugate's window gutter edge -----------
def test_a_page_without_a_wordmark_takes_the_pair_derived_fold_when_its_conjugate_has_one():
    g = geom(2.0)                                                     # uncertified, no wordmark
    note = S.fold_fallback(g, None, PRIORS, pair_d=9.5)
    assert g["fold"]["source"] == "pair" and abs(d_of(g) - 9.5) < 0.01 and "conjugate has its wordmark" in note
    assert abs(S.PAIR_SUM_MM - 9.5 - float(note.split("gutter edge ")[1].split(" mm")[0])) < 0.01


def test_a_page_with_a_wordmark_ignores_the_pair_derivation():
    g = geom(2.0, anchor={"source": "logo"})
    S.fold_fallback(g, None, PRIORS, pair_d=9.5)
    assert g["fold"]["source"] == "p5"


def test_without_pair_d_nothing_changes_and_a_pair_fold_is_not_replaced_again():
    g = geom(2.0)
    S.fold_fallback(g, None, PRIORS)
    assert g["fold"]["source"] == "median"
    h = geom(2.0)
    S.fold_fallback(h, None, PRIORS, pair_d=9.5)
    assert S.fold_fallback(h, None, PRIORS, pair_d=7.0) is None and abs(d_of(h) - 9.5) < 0.01     # placed by a previous cut: stays


def test_logo_window_gutter_d_mirrors_cut_page_for_an_uncertified_wordmark_page():
    fit = {"even": (500, 6900), "odd": (4400, 6900)}
    g = geom(2.0, anchor={"x": 3000.0, "y": 7000.0})                  # even page, wordmark, uncertified fold
    g["fold"]["holes"] = []
    d = S.logo_window_gutter_d(g, fit, {}, 184)
    x0 = int(round(3000.0 - 500))
    assert abs(d - (W - 1 - (x0 + S.MASTER_W_PX)) / MM) < 1e-9
    assert S.logo_window_gutter_d(geom(2.0), fit, {}, 184) is None   # no wordmark: None
    c = geom(10.0, template=5, anchor={"x": 3000.0, "y": 7000.0})
    assert S.fold_certified(c) and S.logo_window_gutter_d(c, fit, {}, 184) is None     # certified: the fold places it, not the wordmark
