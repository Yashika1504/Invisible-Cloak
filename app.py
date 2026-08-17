"""Harry Potter's Invisible Cloak — main entry point.

Run:
    python app.py

Keys (in the preview window):
    ESC   quit (and persist tuned HSV bounds to TUNED_STATE_PATH)
    r     re-capture the static background without restarting
"""
import time
import cv2

from config import (
    CAMERA_INDEX,
    BACKGROUND_SETTLE_SECONDS,
    EXIT_KEY,
    RECAPTURE_KEY,
    SAVE_OUTPUT,
    OUTPUT_PATH,
    TUNED_STATE_PATH,
    LOWER_HSV,
    UPPER_HSV,
)
from utils import build_cloak_mask, composite_frame


WINDOW_NAME = "Invisible Cloak — ESC quit, R recapture"
CONTROL_WINDOW = "HSV Tuner"

# OpenCV trackbars can only represent ints in [0, max]. HSV for OpenCV is
# H in [0, 179], S and V in [0, 255].
_H_MAX, _SV_MAX = 179, 255


def _read_initial_bounds():
    """Load tuned bounds from disk if present, else fall back to config."""
    try:
        with open(TUNED_STATE_PATH, "r", encoding="utf-8") as f:
            vals = [int(line.strip()) for line in f if line.strip()]
        if len(vals) != 6:
            raise ValueError("expected 6 ints")
        lo, hi = vals[:3], vals[3:]
        # S and V must satisfy lower <= upper. Hue is allowed to wrap
        # (lower > upper means red-cloak mode).
        for i in (1, 2):
            if not (0 <= lo[i] <= hi[i] <= _SV_MAX):
                raise ValueError("S or V out of order/range")
        if not (0 <= lo[0] <= _H_MAX and 0 <= hi[0] <= _H_MAX):
            raise ValueError("hue out of range")
        return lo, hi
    except (OSError, ValueError):
        return list(LOWER_HSV), list(UPPER_HSV)


def _write_bounds(lower, upper):
    """Persist the current slider values so the next launch reuses them."""
    try:
        with open(TUNED_STATE_PATH, "w", encoding="utf-8") as f:
            for v in list(lower) + list(upper):
                f.write(f"{int(v)}\n")
    except OSError as exc:
        print(f"Could not save tuned HSV state: {exc}")


def _nothing(_):
    """No-op callback for cv2.createTrackbar (the side effect is the read)."""


def _install_trackbars(initial_lower, initial_upper):
    """Create the 6-trackbar panel. Returns (lower, upper) starting values."""
    cv2.namedWindow(CONTROL_WINDOW, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(CONTROL_WINDOW, 480, 240)

    cv2.createTrackbar("H low",  CONTROL_WINDOW, initial_lower[0], _H_MAX, _nothing)
    cv2.createTrackbar("S low",  CONTROL_WINDOW, initial_lower[1], _SV_MAX, _nothing)
    cv2.createTrackbar("V low",  CONTROL_WINDOW, initial_lower[2], _SV_MAX, _nothing)
    cv2.createTrackbar("H high", CONTROL_WINDOW, initial_upper[0], _H_MAX, _nothing)
    cv2.createTrackbar("S high", CONTROL_WINDOW, initial_upper[1], _SV_MAX, _nothing)
    cv2.createTrackbar("V high", CONTROL_WINDOW, initial_upper[2], _SV_MAX, _nothing)

    cv2.setTrackbarMin("H low",  CONTROL_WINDOW, 0)
    cv2.setTrackbarMax("H low",  CONTROL_WINDOW, _H_MAX)
    cv2.setTrackbarMin("H high", CONTROL_WINDOW, 0)
    cv2.setTrackbarMax("H high", CONTROL_WINDOW, _H_MAX)
    return list(initial_lower), list(initial_upper)


def _read_trackbars(lower, upper):
    """Pull current slider positions into lower/upper lists in place."""
    lower[0] = cv2.getTrackbarPos("H low",  CONTROL_WINDOW)
    lower[1] = cv2.getTrackbarPos("S low",  CONTROL_WINDOW)
    lower[2] = cv2.getTrackbarPos("V low",  CONTROL_WINDOW)
    upper[0] = cv2.getTrackbarPos("H high", CONTROL_WINDOW)
    upper[1] = cv2.getTrackbarPos("S high", CONTROL_WINDOW)
    upper[2] = cv2.getTrackbarPos("V high", CONTROL_WINDOW)
    # If the user dragged a saturation/value slider past the matching
    # upper, nudge the upper so the mask stays non-empty. Hue is left
    # alone: crossing H low past H high is how red-cloak support signals
    # the wrap-around, so the nudge would fight it.
    for i in (1, 2):
        if lower[i] > upper[i]:
            upper[i] = lower[i]
            cv2.setTrackbarPos(["S high", "V high"][i - 1], CONTROL_WINDOW, upper[i])


def capture_background(cap, settle_seconds):
    """Grab a stable background frame, discarding warm-up frames first."""
    for _ in range(5):
        cap.read()
    time.sleep(settle_seconds)
    ok, frame = cap.read()
    if not ok:
        raise RuntimeError("Could not read background frame from camera.")
    return frame


def main():
    cap = cv2.VideoCapture(CAMERA_INDEX)
    if not cap.isOpened():
        raise RuntimeError(
            f"Could not open camera at index {CAMERA_INDEX}. "
            "Try a different CAMERA_INDEX in config.py."
        )

    initial_lower, initial_upper = _read_initial_bounds()
    lower, upper = _install_trackbars(initial_lower, initial_upper)

    print("Capturing background… step out of the frame.")
    background = capture_background(cap, BACKGROUND_SETTLE_SECONDS)
    print(
        "Background locked. Wear the cloak and step in.\n"
        "  Move the HSV sliders in the 'HSV Tuner' window to find your color.\n"
        "  Press 'r' to re-capture the background, ESC to quit."
    )

    while True:
        ok, frame = cap.read()
        if not ok:
            print("Frame read failed, exiting.")
            break

        # Mirror so the preview feels natural (like a selfie cam).
        frame = cv2.flip(frame, 1)
        background_flipped = cv2.flip(background, 1)

        try:
            _read_trackbars(lower, upper)
            mask = build_cloak_mask(frame, lower, upper)
            output = composite_frame(background_flipped, frame, mask)
        except cv2.error:
            # Window was closed via the X button — the trackbar/HSV Tuner
            # window no longer exists, so OpenCV raises a Null pointer
            # error on getTrackbarPos. Treat this as a clean exit.
            print("Window closed, exiting.")
            break

        cv2.imshow(WINDOW_NAME, output)
        if SAVE_OUTPUT:
            cv2.imwrite(OUTPUT_PATH, output)

        key = cv2.waitKey(1) & 0xFF
        if key == EXIT_KEY:
            _write_bounds(lower, upper)
            print(f"Saved tuned HSV to {TUNED_STATE_PATH}.")
            break
        if key == RECAPTURE_KEY:
            print("Re-capturing background… step out of the frame.")
            background = capture_background(cap, BACKGROUND_SETTLE_SECONDS)
            print("Background re-locked.")

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
