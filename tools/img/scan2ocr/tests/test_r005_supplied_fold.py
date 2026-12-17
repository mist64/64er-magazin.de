"""A fold TAKEN from the conjugate page (r005_masters_spread: supply_folds and
its helpers).  Synthetic geometry only, like the rest of this suite: no issue
data, so it runs anywhere (ISSUE is pinned to 8610 by conftest).

NOT COVERED HERE, AND DELIBERATELY NOT SKIPPED (a test that skips silently is a
check that cannot fail): the checks that need real sheets --
  T2  pixel truth: does the transform land the SAME PICTURE (NCC peak within 1 px
      of (0,0))?  On 8703: 86 of 96 pairs pass; 2 failures are cross-copy, 8 are
      ambiguous halftone patches at 3-4 px, unresolved;
  T2b the pairs with a deskew difference >= 0.1 deg: 24 pass, 9 fail, which
      supports DESKEW_SIGN = +1 -- the POINT-MAPPING sign only.  The
      TILT-CORRECTION sign is tested by nothing here;
  T3  leave-one-out on both-certified pairs.
The numbers, with their sources, are in issues/8703/reviewed/r005-supplied-fold.txt.

Carried over from the 8703 build's issue-data harness
(<tmp>/conjfold/test_supplied_fold.py, T1-T7).  What is tested here is the
mechanism: the transform, the pair constant, the gating and the refusals.
"""
import copy
import inspect
import math

import pytest

import r005_masters_spread as S
from r005_masters import MM

W, H = 5400, 7016          # a levelled 600 dpi sheet, about 8703's size
N_PAGES = 192


def geom(page, *, angle=0.0, d_mm=20.0, source="holes", template=6, tilt=0.0, w=W, h=H):
    """A page geometry whose fold sits d_mm from the gutter-side edge at mid-height."""
    parity = "even" if page % 2 == 0 else "odd"
    x_mid = (w - 1 - d_mm * MM) if parity == "even" else d_mm * MM
    a = math.tan(math.radians(tilt))
    poly = [a, x_mid - a * h / 2.0]
    holes = [[float(x_mid + a * (y - h / 2.0)), float(y), 2.0] for y in (1500, 1820, 3440, 3760, 5320, 5630)]
    return {"page": page, "parity": parity, "sheet_px": [w, h], "skew": {"angle": angle},
            "fold": {"source": source, "poly": poly, "n": 6, "holes": holes, "template": template,
                     "residual_mm": 0.05, "template_rms_mm": 0.1}, "notes": []}


@pytest.fixture
def cert_band(monkeypatch):
    """8703's certification band; the suite's pinned issue (8610) has another."""
    monkeypatch.setattr(S, "FOLD_CERT_MM", (14.0, 27.0))


# --- the transform ----------------------------------------------------------

def test_round_trip_is_identity():
    p, q = geom(96, angle=+0.30), geom(97, angle=+0.36)
    err = 0.0
    for x, y in [(4500, 300), (5300, 3600), (4410, 7000), (5000, 1)]:
        X, Y = S.conjugate_point(x, y, p, q)
        x2, y2 = S.conjugate_point(X, Y, q, p)
        err = max(err, math.hypot(x2 - x, y2 - y))
    assert err < 1e-6


def test_unrotated_shift_is_the_split():
    """At skew 0 the map is a pure shift by sheet width minus the 1000 px overlap."""
    p, q = geom(96), geom(97)
    X, Y = S.conjugate_point(5000.0, 2000.0, p, q)
    assert X == pytest.approx(5000.0 - (W - S.OVERLAP_PX_600))
    assert Y == pytest.approx(2000.0)
    X2, _ = S.conjugate_point(X, Y, q, p)
    assert X2 == pytest.approx(5000.0)


def test_pair_constant():
    """A fold d from one page's gutter edge lands 999 px / MM - d from the other's: the
    pair sums to (OVERLAP_PX_600 - 1) / MM = 42.29 mm, DERIVED from the d convention."""
    p, q = geom(96, d_mm=24.06), geom(97, source="colour", template=0)
    f = S.take_fold(q, p)
    assert S.fold_d_mm(p) + S.fold_d_mm(q, f) == pytest.approx((S.OVERLAP_PX_600 - 1) / MM, abs=1e-6)


def test_take_fold_keeps_the_holes_and_records_its_source():
    p, q = geom(96, angle=+0.30), geom(97, angle=+0.36, source="colour", template=0)
    f = S.take_fold(q, p)
    assert f["source"] == "taken" and len(f["holes"]) == len(p["fold"]["holes"])
    assert f["taken_from"]["page"] == 96 and f["taken_from"]["file"] == "096.png"
    assert f["taken_from"]["overlap_px_600"] == S.OVERLAP_PX_600
    assert f["taken_from"]["deskew_sign"] == S.DESKEW_SIGN


# --- gating -------------------------------------------------------------------

def test_uncertified_page_takes_the_certified_conjugate(cert_band):
    p, q = geom(96, d_mm=24.06), geom(97, d_mm=2.33, source="holes", template=6)   # 097: out of band
    gs = [p, q]
    taken, refused = S.supply_folds(gs, N_PAGES)
    assert [t[0] for t in taken] == [97] and not refused
    assert p["fold"]["source"] == "holes" and "fold_fitted" not in p          # the source is untouched
    assert q["fold"]["source"] == "taken" and q["fold_fitted"]["source"] == "holes"
    assert S.fold_certified(q)                                                  # a taken fold certifies
    assert any("FOLD TAKEN, NOT FITTED" in n for n in q["notes"])


def test_supply_is_idempotent(cert_band):
    gs = [geom(96, d_mm=24.06), geom(97, d_mm=2.33)]
    first = S.supply_folds(gs, N_PAGES)
    snap = copy.deepcopy([g["fold"] for g in gs])
    second = S.supply_folds(gs, N_PAGES)
    assert first == second and [g["fold"] for g in gs] == snap


def test_both_certified_takes_nothing(cert_band):
    assert S.supply_folds([geom(25, d_mm=20.0), geom(168, d_mm=22.29)], N_PAGES) == ([], [])


def test_neither_certified_takes_nothing(cert_band):
    gs = [geom(96, source="colour", template=0), geom(97, source="colour", template=0)]
    assert S.supply_folds(gs, N_PAGES) == ([], [])


def test_a_taken_fold_is_never_a_source(cert_band):
    q = geom(97, d_mm=18.3, source="taken")                  # persisted taken fold, certified-looking
    p = geom(96, source="colour", template=0)
    assert S.supply_folds([q, p], N_PAGES) == ([], [])


def test_a_taken_fold_out_of_band_is_refused_loudly(monkeypatch):
    monkeypatch.setattr(S, "FOLD_CERT_MM", (19.0, 27.0))     # 096 at 24.06 certified; 097's taken d ~18.2 is not
    p, q = geom(96, d_mm=24.06), geom(97, d_mm=2.33)
    taken, refused = S.supply_folds([p, q], N_PAGES)
    assert not taken and [r[0] for r in refused] == [97]
    assert q["fold"]["source"] == "holes" and "fold_fitted" not in q          # keeps its own fold
    assert any("REFUSED -- LOUD" in n for n in q["notes"])


def test_refusal_goes_red_when_the_guard_is_removed(monkeypatch):
    """The failing direction: with a band wide enough to admit the taken d, the same pair is TAKEN.
    If this ever stops differing from the test above, the band check is not what decides."""
    monkeypatch.setattr(S, "FOLD_CERT_MM", (14.0, 27.0))
    p, q = geom(96, d_mm=24.06), geom(97, d_mm=2.33)
    taken, refused = S.supply_folds([p, q], N_PAGES)
    assert [t[0] for t in taken] == [97] and not refused


# --- downstream consumers -------------------------------------------------------

def test_fold_fallback_leaves_a_taken_fold_alone():
    g = geom(97, source="taken")
    assert S.fold_fallback(g, None, (20.0, 62.6)) is None


def test_fill_punches_treats_a_taken_fold_as_a_hole_line():
    assert 'in ("holes", "taken")' in inspect.getsource(S.fill_punches)
