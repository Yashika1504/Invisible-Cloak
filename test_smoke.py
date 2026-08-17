"""Smoke tests for utils.py — no camera required.

Run:
    python test_smoke.py

Exits 0 on success, prints which check failed otherwise.
"""
import sys
import numpy as np
import cv2

import utils


def _solid_bgr(color):
    """Return a 60x60 BGR image filled with the given (B, G, R) color."""
    img = np.zeros((60, 60, 3), dtype=np.uint8)
    img[:] = color
    return img


def check_green_detected_by_green_range():
    """A solid green image under the green HSV range should yield a near-white mask."""
    mask = utils.build_cloak_mask(_solid_bgr((0, 255, 0)), (50, 80, 50), (90, 255, 255))
    assert mask.shape == (60, 60), f"unexpected mask shape {mask.shape}"
    mean = mask.mean()
    print(f"  green-in-green:  mask mean = {mean:.1f}")
    assert mean > 200, f"expected >200, got {mean}"


def check_red_rejected_by_green_range():
    """A solid red image under the green HSV range should yield a near-black mask."""
    mask = utils.build_cloak_mask(_solid_bgr((0, 0, 255)), (50, 80, 50), (90, 255, 255))
    mean = mask.mean()
    print(f"  red-in-green:    mask mean = {mean:.1f}")
    assert mean < 50, f"expected <50, got {mean}"


def check_red_detected_via_hue_wrap():
    """A solid red image should be detected under the wrapped red range (170 > 10)."""
    # OpenCV HSV is H in [0, 179], so pure red (H=0 or 179 depending on rounding)
    # is captured by setting H low=170, H high=10 -> union of [170..179] and [0..10].
    mask = utils.build_cloak_mask(_solid_bgr((0, 0, 255)), (170, 150, 50), (10, 255, 255))
    mean = mask.mean()
    print(f"  red-in-red-wrap: mask mean = {mean:.1f}")
    assert mean > 150, f"expected >150 (wrap should hit red), got {mean}"


def check_blue_detected_by_blue_range():
    """A solid blue image should be detected under the blue HSV range."""
    mask = utils.build_cloak_mask(_solid_bgr((255, 0, 0)), (100, 150, 50), (130, 255, 255))
    mean = mask.mean()
    print(f"  blue-in-blue:    mask mean = {mean:.1f}")
    assert mean > 200, f"expected >200, got {mean}"


def check_composite_swaps_cloak_for_background():
    """Where the mask is white, the output should carry the background color."""
    bg = _solid_bgr((255, 255, 255))  # white background
    cur = _solid_bgr((0, 0, 255))    # blue current frame
    mask = np.zeros((60, 60), dtype=np.uint8)
    mask[10:20, 10:20] = 255          # a white "cloak" square
    out = utils.composite_frame(bg, cur, mask)
    # Inside the cloak square -> should be white (from bg).
    inside = out[14, 14]
    # Outside -> should be blue (from current frame).
    outside = out[0, 0]
    print(f"  composite:       inside={tuple(int(v) for v in inside)}, outside={tuple(int(v) for v in outside)}")
    assert tuple(int(v) for v in inside) == (255, 255, 255), "cloak region should be white"
    assert tuple(int(v) for v in outside) == (0, 0, 255), "non-cloak region should be blue"


def main():
    checks = [
        check_green_detected_by_green_range,
        check_red_rejected_by_green_range,
        check_red_detected_via_hue_wrap,
        check_blue_detected_by_blue_range,
        check_composite_swaps_cloak_for_background,
    ]
    failures = []
    for check in checks:
        name = check.__name__
        try:
            check()
            print(f"  PASS  {name}")
        except AssertionError as e:
            print(f"  FAIL  {name}: {e}")
            failures.append(name)
    print()
    if failures:
        print(f"{len(failures)} of {len(checks)} checks failed:")
        for name in failures:
            print(f"  - {name}")
        sys.exit(1)
    print(f"All {len(checks)} checks passed.")


if __name__ == "__main__":
    main()
