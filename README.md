# Harry Potter's Invisible Cloak (OpenCV + Python)

A real-time "invisibility" effect: when the user wears a single-color cloak,
that color region of the live camera feed is replaced with a previously-
captured background image, making the wearer look like they've vanished.

Based on the DataFlair tutorial; restructured into a small multi-file
project so the image-processing math can be tested without a camera.

## Files

| File | Purpose |
|---|---|
| `app.py` | Main entry point. Opens the webcam, captures a background, runs the cloak loop, shows the preview window + HSV tuner. |
| `utils.py` | Pure image-processing functions (`build_cloak_mask`, `composite_frame`). No I/O, no state — easy to test. |
| `config.py` | All tunable constants in one place (HSV bounds, kernel sizes, camera index, exit keys, persistence path). |
| `requirements.txt` | pip-readable dependency list (`opencv-python`, `numpy`). |
| `test_smoke.py` | Quick sanity tests for `utils.py` that don't need a camera. |
| `tuned_hsv.txt` | Generated on first quit. Stores the last HSV slider values so the next launch starts where you left off. (Delete to reset.) |

## Install

```powershell
python -m pip install -r requirements.txt
```

Tested with Python 3.12 + `opencv-python` 5.x.

## Run

```powershell
python app.py
```

You'll see two windows:

- **"Invisible Cloak — ESC quit, R recapture"** — live preview.
- **"HSV Tuner"** — six sliders for live color tuning.

### Keys

| Key | Action |
|---|---|
| ESC | Quit. Saves current slider values to `tuned_hsv.txt`. |
| R | Re-capture the static background without restarting. |

### Workflow

1. On launch, **step out of frame** so the background captures cleanly.
2. Step back in wearing your cloak.
3. Drag sliders in **HSV Tuner** until the live preview shows the saved
   background through the cloth.
4. Press ESC. Next launch reuses these values.

## Switching cloak colors

The HSV bounds live in `config.py` (defaults) and the **HSV Tuner** sliders
(live override). Try these starting values, then nudge **H** until your
cloth becomes a clean hole in the preview.

| Color | H low | S low | V low | H high | S high | V high | Notes |
|---|---|---|---|---|---|---|---|
| Green | 50 | 80 | 50 | 90 | 255 | 255 | Default. |
| Blue | 100 | 150 | 50 | 130 | 255 | 255 | |
| Yellow | 20 | 100 | 100 | 35 | 255 | 255 | |
| Cyan | 80 | 100 | 80 | 100 | 255 | 255 | |
| Orange | 10 | 100 | 100 | 20 | 255 | 255 | |
| Magenta | 140 | 80 | 80 | 170 | 255 | 255 | |
| Red | **170** | 150 | 50 | **10** | 255 | 255 | `H low > H high` triggers hue wrap-around (red sits at both ends of the hue wheel). |

To make the change permanent across launches:
- either edit `LOWER_HSV` / `UPPER_HSV` in `config.py`, or
- delete `tuned_hsv.txt` after pressing ESC with the new values set.

## How it works (one paragraph)

Each frame is converted from BGR to HSV. HSV cleanly separates *hue* (the
actual color) from *brightness* and *saturation*, which is why the cloak
color is reliably isolatable even when the lighting shifts.

`cv2.inRange` produces a binary mask: white wherever the cloak color
appears, black everywhere else. Three morphological operations clean that
mask — close (fills black holes inside the cloak), open (removes white
specks in the background), dilate (grows the cloak region slightly so the
edges never reveal live color).

The final image is a composite of (a) the saved background *where the
mask is white* and (b) the live frame *where the mask is black*, glued
together with `cv2.add`. The wearer's body shows normally, but the cloth
region shows what the room looked like seconds ago — hence the
"invisible" effect.

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| Background areas get eaten | HSV range too permissive | Raise `S low` and `V low` in the slider (e.g. 130/80). |
| Cloak isn't detected | HSV range too narrow | Lower `S low` / `V low`; widen the gap between `H low` and `H high`. |
| Green/colored fringe around the wearer | Mask doesn't extend past the cloth edge | Increase `DILATION_KERNEL` in `config.py` (e.g. `(15, 15)`), restart. |
| Mask flickers in/out | Shadows move across the cloth | Improve room lighting, or increase `CLOSE_KERNEL` in `config.py`. |
| Window closes immediately | Wrong camera index | Try `CAMERA_INDEX = 1` (or 2) in `config.py`. |
| `ModuleNotFoundError: cv2` | Install didn't complete | `pip install -r requirements.txt`. |

## Test without a camera

```powershell
python test_smoke.py
```

Exits 0 on success, prints which check failed otherwise. Covers green/red
detection and the composite-swap math.

## Background subtraction — the underlying idea

This is a tiny, single-color special case of *background subtraction*,
the technique behind motion detection, surveillance cameras, and many
green-screen effects. The general problem is "what pixels belong to a
moving thing?"; here the answer is "the green ones" — much simpler than
training a model, which is why it's a classic beginner project.
