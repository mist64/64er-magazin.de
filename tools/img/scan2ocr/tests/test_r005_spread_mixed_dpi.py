"""r005 SPREAD variant on a MIXED-RESOLUTION issue (8704: pp 001-052 and 133-184 at 2400 dpi, 053-132 at 600).

The cut used to reduce every scan by a fixed 4:1.  A 5385 x 7203 px page at 600 dpi became 1346 x 1801 px and
nothing raised.  These tests pin: the per-page reduce, the mm guard that makes that failure an error (and fires
when the reduce is deliberately wrong), the no-source mask at 1:1, and the mm-derived overlap constant.
Synthetic pages only; no scan is read."""
import numpy as np
import pytest
from PIL import Image

import r005_masters_spread as S
from r005_masters import MM, MASTER_DPI, PageFailed

W600, H600 = 5385, 7203          # an even 8704 page at 600 dpi (227.9 x 305.0 mm)


def make_scan(tmp_path, stem="100", w=W600, h=H600, dpi=600):
    scan_dir, thumb_dir = tmp_path / "scan", tmp_path / "thumb"
    scan_dir.mkdir(exist_ok=True); thumb_dir.mkdir(exist_ok=True)
    Image.new("RGB", (w, h), (230, 225, 215)).save(scan_dir / f"{stem}.png", dpi=(dpi, dpi))
    Image.new("RGB", (w // 4, h // 4), (230, 225, 215)).save(thumb_dir / f"{stem}.png")
    return scan_dir, thumb_dir


def test_scan_reduce_follows_the_pHYs(tmp_path):
    scan_dir, _ = make_scan(tmp_path)
    assert S.scan_reduce(scan_dir / "100.png") == 1
    Image.new("RGB", (400, 7203 * 4 // 100), (0, 0, 0)).save(tmp_path / "x.png", dpi=(2400, 2400))
    # a 2400 dpi header on a frame this short is not 250-350 mm: scan_dpi refuses rather than guess
    with pytest.raises(PageFailed):
        S.scan_reduce(tmp_path / "x.png")


def test_600_dpi_page_levels_to_its_own_size(tmp_path, monkeypatch):
    scan_dir, thumb_dir = make_scan(tmp_path)
    monkeypatch.setattr(S, "SCAN_DIR", scan_dir); monkeypatch.setattr(S, "THUMB_DIR", thumb_dir)
    monkeypatch.setattr(S, "RELEVEL", {})
    angle, residual, full, img, notes = S.level_page(100)
    assert full.size == img.size == (W600, H600)          # reduce 1: the master-resolution sheet IS the scan
    assert abs(img.size[0] / MM - W600 / 600 * 25.4) < 0.05    # 227.9 mm, not 56.9 mm


def test_guard_fires_when_the_reduce_is_deliberately_wrong(tmp_path, monkeypatch):
    scan_dir, thumb_dir = make_scan(tmp_path)
    monkeypatch.setattr(S, "SCAN_DIR", scan_dir); monkeypatch.setattr(S, "THUMB_DIR", thumb_dir)
    monkeypatch.setattr(S, "RELEVEL", {})
    # the old behaviour: a fixed 4:1 on a 600 dpi page.  The reduce is derived as dpi // MASTER_DPI, so a MASTER_DPI of
    # 150 makes it 4 while the page is honestly 600 dpi: the quarter-size sheet the old code produced.
    monkeypatch.setattr(S, "MASTER_DPI", 150)
    with pytest.raises(PageFailed, match="reduce is wrong"):
        S.level_page(100)


def test_check_sheet_mm_directly():
    S.check_sheet_mm(1, (W600, H600), (W600, H600), 600)                         # 1:1 at 600
    S.check_sheet_mm(1, (5625, 7205), (22500, 28818), 2400)                      # 4:1 at 2400 (reduce rounds up)
    with pytest.raises(PageFailed):
        S.check_sheet_mm(1, (W600 // 4, H600 // 4), (W600, H600), 600)           # the 1346 px page
    with pytest.raises(PageFailed):
        S.check_sheet_mm(1, (W600, H600), (22500, 28818), 2400)                  # a 600 dpi sheet from a 2400 scan


def test_check_master_mm():
    S.check_master_mm(1, (S.MASTER_H_PX, S.MASTER_W_PX, 3))
    with pytest.raises(PageFailed):
        S.check_master_mm(1, (S.MASTER_H_PX // 4, S.MASTER_W_PX // 4, 3))


def test_no_source_mask_at_1_to_1_and_4_to_1():
    # a level page: sheet == scan / reduce, nothing rotated.  A window wholly inside the scan has no unsourced pixel;
    # a window hanging 100 master px off the right edge has exactly those columns unsourced -- at BOTH reduces.
    for reduce in (1, 4):
        sw, sh = S.MASTER_W_PX * reduce + 800 * reduce, S.MASTER_H_PX * reduce + 800 * reduce
        geom = {"sheet_px": (sw // reduce, sh // reduce), "skew": {"angle": 0.0}}
        inside = S.no_source_mask(geom, 100, 100, (sw, sh), reduce)
        assert not inside.any()
        off = S.no_source_mask(geom, sw // reduce - S.MASTER_W_PX + 100, 100, (sw, sh), reduce)
        assert off[:, :S.MASTER_W_PX - 100].sum() == 0
        assert off[:, S.MASTER_W_PX - 100:].all()


def test_stale_masters2400_for_a_600_dpi_page_stops_it(tmp_path, monkeypatch):
    monkeypatch.setattr(S, "OUT_SHEET", tmp_path)
    (tmp_path / "100.png").write_bytes(b"")
    with pytest.raises(PageFailed, match="no 2400 dpi sheet"):
        S.grade_page("100", Image.new("RGB", (8, 8)), "stamp", 1)


def test_overlap_is_computed_from_mm():
    assert S.OVERLAP_PX_600 == 1000
    assert abs(S.OVERLAP_MM - 42.333) < 0.001
    assert abs(S.PAIR_SUM_MM - 999 / MM) < 1e-9


# --- the flat field and the floor follow the separator's dpi (8704) ---------------------------------------------------------
import r005_masters as RM


def _page(paper=200, patch_ratio=0.80):
    a = np.full((600, 600, 3), paper, np.uint8)
    a[200:400, 200:400] = int(round(paper * patch_ratio))        # a light tint: patch_ratio of the local paper
    return a


def test_flatfield_default_is_the_2400_behaviour_unchanged():
    out = RM.flatfield(_page(), None)
    assert np.array_equal(out, RM.flatfield(_page(), 2400))
    # ratio 0.80 >= FLOOR_K 0.78: the tint is floored onto W
    assert (out[300, 300] == np.round(RM.PAPER_RGB).astype(np.uint8)).all()


def test_flatfield_at_600_uses_the_600_margin_and_the_pages_own_dpi(monkeypatch):
    seen = []
    real = RM.paper_field
    monkeypatch.setattr(RM, "paper_field", lambda rgb, dpi=None: (seen.append(dpi), real(rgb, dpi))[1])
    out = RM.flatfield(_page(), 600)
    assert seen == [600]                                           # the dpi reaches paper_field: no step-8 field on a 600 dpi page
    assert RM.floor_k_for(600) == RM.FLOOR_K_600 == 0.82 and RM.floor_k_for(None) == RM.FLOOR_K == 0.78
    # ratio 0.80 < 0.82: NOT floored at 600; it keeps about 0.80 of W
    assert abs(float(out[300, 300].mean()) / float(RM.PAPER_RGB.mean()) - 0.80) < 0.03
    # and the 2400 default WOULD have floored it (the difference the choice makes)
    assert (RM.flatfield(_page(), None)[300, 300] == np.round(RM.PAPER_RGB).astype(np.uint8)).all()


def test_the_grade_fingerprint_is_unchanged_at_2400_and_differs_at_600():
    sha24, text24 = RM.grade_for(None)
    assert sha24 == RM.GRADE_SHA == RM.grade_for(2400)[0]
    sha6, text6 = RM.grade_for(600)
    assert sha6 != sha24 and "FLOOR_K_600 0.82" in text6 and "FLOOR_K_600" not in text24
    assert RM.stamp_text("v", grade_dpi=600, page="1").splitlines()[1].endswith(sha6)
    assert RM.stamp_text("v", page="1").splitlines()[1].endswith(sha24)
