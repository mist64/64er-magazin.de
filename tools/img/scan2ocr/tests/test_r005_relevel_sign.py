"""A declared re-level must REMOVE the tilt, not double it.

NOT COVERED HERE, AND DELIBERATELY NOT SKIPPED: whether `relevel_record()`
parses, which its own plants cover.  THIS file covers only the DIRECTION of the
rotation, because that is what the parser test could not see -- control's
both-directions check on r005-relevel.txt exercised the reader and passed while
the sign was inverted.

The declared branch SUPPRESSES r005's blind residual pass, so a wrong sign is
invisible inside the step: it reaches the master, the crops cut from it, and
the PDF.  These tests are the only mechanical guard.
"""
import math
import numpy as np
import pytest
from PIL import Image


def page_at(deg, w=1200, h=400):
    """A synthetic page: one black rule, descending to the right at `deg`."""
    a = np.full((h, w), 255, np.uint8)
    for x in range(w):
        y = int(round(h / 2 + math.tan(math.radians(deg)) * (x - w / 2)))
        a[y - 2:y + 3, x] = 0
    return Image.fromarray(a).convert("RGB")


def angle_of(im):
    a = np.asarray(im.convert("L"), float)
    xs, ys = [], []
    for x in range(a.shape[1]):
        d = np.where(a[:, x] < 128)[0]
        if len(d):
            xs.append(x)
            ys.append(d.mean())
    m, _ = np.polyfit(np.array(xs, float), np.array(ys, float), 1)
    return math.degrees(math.atan(m))


def level(im, a):
    return im.rotate(a, resample=Image.BICUBIC, fillcolor=(255, 255, 255))


def test_pil_rotate_is_counter_clockwise_and_levels_with_the_measured_angle():
    """The fact both conventions are pinned to. MEASURED, not recalled."""
    src = page_at(+0.30)
    assert angle_of(src) == pytest.approx(0.30, abs=0.02)
    assert angle_of(level(src, +0.30)) == pytest.approx(0.0, abs=0.02)


def test_the_wrong_sign_doubles_the_tilt():
    """Why this file exists: the failure is not a no-op, it is twice as bad."""
    src = page_at(+0.30)
    assert angle_of(level(src, -0.30)) == pytest.approx(0.60, abs=0.03)


@pytest.mark.parametrize("measured", [+0.275, -0.222, +0.49, -0.11])
def test_declared_correction_is_subtracted_and_leaves_the_page_level(measured):
    """`corr` is r150's rot convention, -(measured). r005 must do angle - corr."""
    src = page_at(measured)
    corr = -measured                      # what the declaration file carries
    assert angle_of(level(src, 0.0 - corr)) == pytest.approx(0.0, abs=0.02)
    # and the inverted form is wrong by exactly twice the tilt
    assert abs(angle_of(level(src, 0.0 + corr))) == pytest.approx(
        abs(2 * measured), abs=0.03)


def test_r005_source_subtracts_the_correction():
    """Guards the line itself: `angle = angle + corr` must not come back."""
    import pathlib
    src = (pathlib.Path(__file__).resolve().parents[1] / "rules"
           / "r005_masters_spread.py").read_text(encoding="utf-8")
    assert "angle = angle - corr" in src
    assert "angle = angle + corr" not in src
