"""Configuration constants for the Invisible Cloak project."""

# Camera index (0 = default webcam). Change if you have multiple cameras.
CAMERA_INDEX = 0

# Seconds to wait for the camera's auto-exposure to stabilize before
# capturing the static background.
BACKGROUND_SETTLE_SECONDS = 2

# HSV range for the cloak color. Green: H ~ 35-85, S & V high.
# If you switch to a red cloth, use two HSV ranges (red wraps around 0/180)
# and combine them. For blue cloth try H in [100, 130].
LOWER_HSV = (50, 80, 50)
UPPER_HSV = (90, 255, 255)

# Morphological kernels. Bigger = more aggressive smoothing of the cloak mask.
OPEN_KERNEL = (5, 5)      # removes small white specks in the background
CLOSE_KERNEL = (7, 7)    # fills small holes inside the cloak region
DILATION_KERNEL = (10, 10)

# How many dilation iterations to run after the open/close filtering.
DILATION_ITERATIONS = 1

# Key that exits the preview window. 27 = ESC.
EXIT_KEY = 27

# Optional: save the final processed frame to disk for debugging.
SAVE_OUTPUT = False
OUTPUT_PATH = "output.png"

# Where the last-tuned HSV bounds get saved (so the next launch starts
# where you left off). Format: six ints, one per line (h_lo s_lo v_lo h_hi
# s_hi v_hi). Missing or unreadable -> defaults from LOWER_HSV / UPPER_HSV.
TUNED_STATE_PATH = "tuned_hsv.txt"

# Key that re-captures the background while running, so you don't have to
# restart to step out and back in. 114 = 'r'.
RECAPTURE_KEY = ord("r")
