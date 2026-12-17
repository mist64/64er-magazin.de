"""r145 rotate_crop: the DIRECTION of a crop's straightening, tested, not just its running.

r150's `rot` is degrees, + clockwise; PIL's rotate() is counter-clockwise, so a
crop is turned with rotate(-rot).  r005's declared re-level got this sign wrong
once (bcbb4ff5, fixed a67249a2) and its test exercised only the parser.  These
tests build a synthetic figure whose frame descends to the right by a known
angle, straighten it with rot = -angle, and require the re-measured edge to be
level -- and they show the wrong sign DOUBLING the tilt, so a flipped sign
cannot pass.
"""
import math

import numpy as np
from PIL import Image, ImageDraw

import r145_extract_figures as F

ANGLE = 0.30   # deg, + = descending to the right (clockwise)


def page_with_tilted_frame(angle=ANGLE, W=3000, H=2400, box=(600, 500, 2400, 1900)):
    """White page, a dark filled rectangle rotated by `angle` (+ clockwise) about its centre."""
    im = Image.new('RGB', (W, H), (245, 245, 245))
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    t = math.radians(angle)
    pts = []
    for x, y in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]:
        dx, dy = x - cx, y - cy
        # clockwise in image coords (y down): x' = dx cos - dy sin, y' = dx sin + dy cos
        pts.append((cx + dx * math.cos(t) - dy * math.sin(t), cy + dx * math.sin(t) + dy * math.cos(t)))
    ImageDraw.Draw(im).polygon(pts, fill=(30, 30, 30))
    return im, box


def test_edge_instrument_reads_the_planted_angle():
    im, (x0, y0, x1, y1) = page_with_tilted_frame()
    reg = im.crop((x0 - 60, y0 - 60, x1 + 60, y1 + 60)).convert('L')
    a = F.edge_angle(reg, 'top')
    assert a is not None and abs(a[0] - ANGLE) < 0.03


def test_rot_minus_angle_levels_it():
    im, (x0, y0, x1, y1) = page_with_tilted_frame()
    crop, turned = F.rotate_crop(im, x0, y0, x1 - x0, y1 - y0, rot=-ANGLE)
    after = F.verify_turn(turned, 'top', x1 - x0, y1 - y0)
    assert after is not None and abs(after) <= F.ROT_VERIFY_MAX


def test_wrong_sign_doubles_it():
    im, (x0, y0, x1, y1) = page_with_tilted_frame()
    crop, turned = F.rotate_crop(im, x0, y0, x1 - x0, y1 - y0, rot=+ANGLE)
    after = F.verify_turn(turned, 'top', x1 - x0, y1 - y0)
    assert after is not None and abs(after - 2 * ANGLE) < 0.05
    assert abs(after) > F.ROT_VERIFY_MAX


def test_crop_keeps_the_cut_size():
    im, (x0, y0, x1, y1) = page_with_tilted_frame()
    crop, _ = F.rotate_crop(im, x0, y0, x1 - x0, y1 - y0, rot=-ANGLE)
    assert crop.size == (x1 - x0, y1 - y0)
