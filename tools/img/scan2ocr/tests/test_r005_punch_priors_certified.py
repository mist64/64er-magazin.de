"""punch_priors over CERTIFIED hole folds only (8704): an uncertified out-of-band hole fold must not set the priors that place the fallback folds."""
import numpy as np
import r005_masters_spread as S
from r005_masters import MM

W, H = 5000, 7300


def geom(d_mm, par="even", template=5):
    x = W - 1 - d_mm * MM if par == "even" else d_mm * MM
    rows = (np.asarray(S.HOLE_TEMPLATE_MM) + S.HOLE_TEMPLATE_Y0_MM)[:template] * MM
    return {"page": 1, "parity": par, "sheet_px": [W, H],
            "fold": {"source": "holes", "poly": [0.0, float(x)], "n": template, "template": template,
                     "holes": [[float(x), float(y), 1.0] for y in rows]}}


def test_an_uncertified_out_of_band_fold_does_not_pull_the_priors():
    lo, hi = S.FOLD_CERT_MM                                           # the test issue's band (6.0, 14.0)
    good = [geom(10.0 + 0.2 * k) for k in range(-3, 4)]               # 7 certified folds, d 9.4 .. 10.6
    bad = [geom(2.0), geom(2.5), geom(3.0)]                           # uncertified: below the band
    assert all(S.fold_certified(g) for g in good) and not any(S.fold_certified(g) for g in bad)
    with_all = S.punch_priors(good + bad)
    certified_only = S.punch_priors(good)
    assert abs(S.punch_priors(good + bad)[0] - certified_only[0]) < 1e-9        # the median ignores the uncertified ones
    assert abs(certified_only[0] - 10.0) < 0.05 and certified_only[2] > 9.0       # p5 stays with the certified population
    assert with_all == certified_only


def test_a_fold_with_too_few_template_rows_is_excluded_too():
    good = [geom(10.0 + 0.1 * k) for k in range(-2, 3)]
    few = [geom(7.0, template=3)]                                     # in band but 3 rows: uncertified
    assert not S.fold_certified(few[0])
    assert S.punch_priors(good + few) == S.punch_priors(good)


def test_parity_priors_are_per_parity_and_certified_only():
    even = [geom(11.0 + 0.1 * k, "even") for k in range(-12, 13)]     # 25 certified, d ~ 11 (in the test band 6-14)
    odd = [geom(9.0 + 0.1 * k, "odd") for k in range(-12, 13)]        # 25 certified, d ~ 9
    bad = [geom(2.0, "even"), geom(2.5, "odd")]
    glob = S.punch_priors(even + odd)
    par = S.punch_priors_by_parity(even + odd + bad, glob)
    assert abs(par["even"][0] - 11.0) < 0.1 and abs(par["odd"][0] - 9.0) < 0.1           # two populations, two medians
    assert par["even"][0] > glob[0] > par["odd"][0]                                       # the global median sits between them
    assert par["even"][2] > 9.5 and par["odd"][2] > 7.5                                   # the uncertified d 2.0 / 2.5 did not reach the p5


def test_a_parity_with_too_few_certified_folds_takes_the_global_priors():
    even = [geom(11.0 + 0.1 * k, "even") for k in range(-12, 13)]
    odd = [geom(9.0, "odd") for _ in range(3)]                                            # 3 < PARITY_PRIORS_MIN
    glob = S.punch_priors(even + odd)
    par = S.punch_priors_by_parity(even + odd, glob)
    assert par["odd"] == glob and abs(par["even"][0] - 11.0) < 0.1
