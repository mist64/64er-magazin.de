"""fit_fold: IN-BAND candidates rank above out-of-band ones, and the best out-of-band is never discarded (8704, 2026-12-10).

A synthetic even page: a STRONG false column outside the certification band (all six template rows, 2 mm in) and a WEAKER true
column inside it (four template rows, 10 mm in).  The old ranking (matches first) picks the false one; with `d_of` the in-band
one wins and the false one is still recorded.  The band is the test issue's (conftest pins 8610: FOLD_CERT_MM (6.0, 14.0), no pair band)."""
import numpy as np
import r005_masters_spread as S
from r005_masters import MM

W, H = 5000, 7300
TPL = np.asarray(S.HOLE_TEMPLATE_MM) + S.HOLE_TEMPLATE_Y0_MM          # the template's y rows, mm from the frame top


def column(d_mm, rows):
    x = W - 1 - d_mm * MM                                              # even page: d is measured from the right (inner) edge
    return [(x, TPL[k] * MM, 1.0) for k in rows]


def d_of(a, b):
    return (W - 1 - (a * H / 2.0 + b)) / MM


def d_line(fold):
    return d_of(fold["poly"][0], fold["poly"][1])


FALSE = column(2.0, range(6))            # strong: 6 rows, d 2 mm: below the band's 6 mm
TRUE = column(10.0, range(4))            # weaker: 4 rows, d 10 mm: inside (6, 14)


def test_the_old_ranking_picks_the_strong_false_column():
    fold = S.fit_fold(FALSE + TRUE)                                    # no d_of: exactly the old ranking
    assert abs(d_line(fold) - 2.0) < 0.2 and fold["template"] == 6
    assert fold["in_band"] is None and fold["out_of_band_best"] is None


def test_in_band_first_picks_the_weaker_true_column_and_records_the_false_one():
    fold = S.fit_fold(FALSE + TRUE, d_of)
    assert abs(d_line(fold) - 10.0) < 0.2 and fold["template"] == 4 and fold["in_band"] is True
    oob = fold["out_of_band_best"]                                     # NEVER discarded
    assert oob is not None and abs(oob["d_mm"] - 2.0) < 0.2 and oob["template"] == 6


def test_with_no_in_band_candidate_the_out_of_band_line_is_still_returned_and_recorded():
    fold = S.fit_fold(FALSE, d_of)
    assert abs(d_line(fold) - 2.0) < 0.2 and fold["in_band"] is False
    assert fold["out_of_band_best"] is not None and abs(fold["out_of_band_best"]["d_mm"] - 2.0) < 0.2


def test_a_single_true_column_is_unchanged_by_the_ranking():
    a, b = S.fit_fold(TRUE), S.fit_fold(TRUE, d_of)
    assert np.allclose(a["poly"], b["poly"]) and a["template"] == b["template"] and a["n"] == b["n"]
    assert b["in_band"] is True and b["out_of_band_best"] is None


def test_without_d_of_nothing_in_the_result_changes_but_the_two_new_keys():
    fold = S.fit_fold(FALSE)
    assert set(fold) == {"poly", "n", "template", "template_rms_mm", "residual_mm", "in_band", "out_of_band_best", "holes"}
