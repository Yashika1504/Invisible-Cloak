"""Image-processing helpers for the Invisible Cloak project."""
import cv2
import numpy as np

from config import (
    OPEN_KERNEL,
    CLOSE_KERNEL,
    DILATION_KERNEL,
    DILATION_ITERATIONS,
)


def build_cloak_mask(frame_bgr, lower_hsv, upper_hsv):
    """Return a binary mask of the cloak pixels in `frame_bgr`.

    Converts BGR -> HSV, thresholds to [lower_hsv, upper_hsv], then cleans
    the mask with morphological open/close + dilation.

    Hue is circular, so when lower_hsv[0] > upper_hsv[0] we treat the
    range as wrapping around 0/180 (used for red). This lets one slider
    set cover both ends of the red band without a second trackbar.
    """
    hsv = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2HSV)
    lower = np.array(lower_hsv, dtype=np.uint8)
    upper = np.array(upper_hsv, dtype=np.uint8)

    raw_mask = (
        cv2.inRange(hsv, lower, np.array([179, upper[1], upper[2]], dtype=np.uint8))
        | cv2.inRange(hsv, np.array([0, lower[1], lower[2]], dtype=np.uint8), upper)
        if lower[0] > upper[0]
        else cv2.inRange(hsv, lower, upper)
    )

    open_k = np.ones(OPEN_KERNEL, dtype=np.uint8)
    close_k = np.ones(CLOSE_KERNEL, dtype=np.uint8)
    dilate_k = np.ones(DILATION_KERNEL, dtype=np.uint8)

    closed = cv2.morphologyEx(raw_mask, cv2.MORPH_CLOSE, close_k)
    opened = cv2.morphologyEx(closed, cv2.MORPH_OPEN, open_k)
    return cv2.dilate(opened, dilate_k, iterations=DILATION_ITERATIONS)


def composite_frame(background, frame, mask):
    """Replace cloak pixels of `frame` with the matching pixels of `background`.

    Returns a single BGR image that looks like the person has vanished.
    """
    # Where the cloak is -> take background.
    cloak_region = cv2.bitwise_and(background, background, mask=mask)
    # Everywhere else -> keep the current frame.
    inverse_mask = cv2.bitwise_not(mask)
    current_region = cv2.bitwise_and(frame, frame, mask=inverse_mask)
    return cv2.add(cloak_region, current_region)
