<div align="center">

# 🧙‍♂️ Harry Potter's Invisible Cloak

### Real-time "invisibility" effect with Python + OpenCV

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![OpenCV](https://img.shields.io/badge/OpenCV-5.x-green?logo=opencv&logoColor=white)](https://opencv.org/)
[![NumPy](https://img.shields.io/badge/NumPy-latest-orange?logo=numpy&logoColor=white)](https://numpy.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-5%2F5%20passing-brightgreen)]()

Wear a single-color cloak, and the live camera feed replaces that color with a
previously-captured background — making the wearer look like they've vanished.
Inspired by the DataFlair tutorial, restructured into a small, testable
multi-file project.

[Features](#-features) •
[Demo](#-demo) •
[Installation](#-installation) •
[Usage](#-usage) •
[How It Works](#-how-it-works) •
[Tests](#-tests) •
[Troubleshooting](#-troubleshooting)

</div>

---

## ✨ Features

- 🎥 **Real-time webcam processing** at full framerate
- 🎨 **Live HSV tuner** with 6 sliders — find your cloak color without restarting
- 💾 **Persistent settings** — tuned values are saved and restored on next launch
- 🔄 **Background re-capture** on the fly — press `R` to re-snap the background
- 🌈 **All colors supported** — green, blue, red (with hue-wrap-around), yellow, cyan, magenta, orange
- 🧪 **Camera-free smoke tests** — verify the image-processing math in isolation
- 📦 **Clean architecture** — pure image-processing logic separated from I/O

---

## 🎬 Demo

```
┌──────────────────────────────────────────────┐
│  ┌─────────────────┐   ┌──────────────────┐  │
│  │                 │   │  HSV Tuner       │  │
│  │   Live Preview  │   │  H low   ━━━━●━  │  │
│  │                 │   │  S low   ━●━━━━  │  │
│  │   (you appear   │   │  V low   ━●━━━━  │  │
│  │    invisible!)  │   │  H high  ━━━━●━  │  │
│  │                 │   │  S high  ━━━━━●  │  │
│  └─────────────────┘   │  V high  ━━━━━●  │  │
│                        └──────────────────┘  │
│  ESC = quit   R = recapture background       │
└──────────────────────────────────────────────┘
```

> Add a real demo GIF or screenshot to your repo and link it here for extra polish.

---

## 📦 Installation

### Prerequisites
- Python **3.8 or higher** (tested on 3.12)
- A working webcam

### Steps

```powershell
# 1. Clone the repository
git clone https://github.com/Yashika1504/Invisible-Cloak.git
cd Invisible-Cloak

# 2. (Optional) Create a virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3. Install dependencies
pip install -r requirements.txt
```

---

## 🚀 Usage

```powershell
python app.py
```

You'll see two windows:

| Window | Purpose |
|---|---|
| **Invisible Cloak** | Live preview — your cloak region shows the saved background |
| **HSV Tuner** | 6 sliders to dial in the cloak color in real time |

### ⌨️ Keys

| Key | Action |
|---|---|
| `ESC` | Quit (saves current HSV slider values for next launch) |
| `R` | Re-capture the static background without restarting |

### 🎯 Workflow

1. **Launch** — `python app.py`
2. **Step out of frame** when prompted (the app captures a clean background)
3. **Step back in** wearing your cloak
4. **Drag sliders** in the HSV Tuner window until the live preview shows the saved background through the cloth
5. **Press ESC** to quit — your tuned values are saved automatically
6. **Next launch** reuses your tuned values

---

## 🎨 Switching Cloak Colors

The HSV bounds live in `config.py` (defaults) and the HSV Tuner sliders (live override).
Try these starting values, then nudge **H** until your cloth becomes a clean hole in the preview:

| Color | H low | S low | V low | H high | S high | V high | Notes |
|---|---|---|---|---|---|---|---|
| 🟢 Green | 50 | 80 | 50 | 90 | 255 | 255 | **Default** |
| 🔵 Blue | 100 | 150 | 50 | 130 | 255 | 255 | |
| 🟡 Yellow | 20 | 100 | 100 | 35 | 255 | 255 | |
| 🔵 Cyan | 80 | 100 | 80 | 100 | 255 | 255 | |
| 🟠 Orange | 10 | 100 | 100 | 20 | 255 | 255 | |
| 🟣 Magenta | 140 | 80 | 80 | 170 | 255 | 255 | |
| 🔴 Red | **170** | 150 | 50 | **10** | 255 | 255 | `H low > H high` triggers hue wrap-around |

To make the change **permanent across launches**:
- Edit `LOWER_HSV` / `UPPER_HSV` in `config.py`, **or**
- Press ESC to save current slider values, or delete `tuned_hsv.txt` to reset

---

## 🧠 How It Works

### The concept

This is a tiny, single-color special case of **background subtraction** — the
technique behind motion detection, surveillance cameras, and many green-screen
effects. The general problem is *"what pixels belong to a moving thing?"*; here
the answer is *"the green ones"* — much simpler than training a model.

### The pipeline

```
Webcam Frame (BGR)
       │
       ▼
┌──────────────────┐
│  Convert BGR → HSV │  ← Separates hue from brightness/saturation,
└──────────────────┘     so the cloak color is isolatable under
       │                 varying lighting
       ▼
┌──────────────────┐
│  cv2.inRange      │  ← Binary mask: white where cloak color
└──────────────────┘     appears, black everywhere else
       │
       ▼
┌──────────────────┐
│  Morphological    │  ← Close: fills black holes inside the cloak
│  operations       │  ← Open:  removes white specks in background
└──────────────────┘  ← Dilate: grows cloak region slightly
       │                 so edges never reveal live color
       ▼
┌──────────────────────────────────┐
│  Composite                       │
│  • Mask=white → background pixel  │  ← Glued together with cv2.add
│  • Mask=black → current pixel     │
└──────────────────────────────────┘
       │
       ▼
   Final Output
```

### Why HSV and not RGB?

HSV cleanly separates **hue** (the actual color) from **brightness** and
**saturation**. This means the cloak color is reliably isolatable even when
the lighting shifts, shadows move, or the cloth folds.

### Why hue wrap-around for red?

In OpenCV, hue is `H ∈ [0, 179]`. Red sits at *both* ends of the hue wheel
(near 0 and near 179), so a single range `[H_low, H_high]` can't capture it
unless we let the range **wrap around** — implemented by setting `H_low > H_high`
(170 > 10). The mask builder splits this into two `cv2.inRange` calls and ORs
the results.

---

## 🧪 Tests

The project ships with camera-free smoke tests that exercise the pure
image-processing math in `utils.py`.

```powershell
python test_smoke.py
```

Expected output:

```
  PASS  check_green_detected_by_green_range
  PASS  check_red_rejected_by_green_range
  PASS  check_red_detected_via_hue_wrap
  PASS  check_blue_detected_by_blue_range
  PASS  check_composite_swaps_cloak_for_background

All 5 checks passed.
```

| Test | What it verifies |
|---|---|
| `green-in-green` | Solid green image produces a near-white mask under green HSV range |
| `red-in-green` | Solid red image produces a near-black mask under green HSV range |
| `red-in-red-wrap` | Solid red image is correctly detected when hue wraps around |
| `blue-in-blue` | Solid blue image is detected under blue HSV range |
| `composite` | Where the mask is white, the output carries the background color |

---

## 📁 Project Structure

```
Invisible-Cloak/
├── app.py              # Main entry point: webcam, HSV tuner, recapture loop
├── utils.py            # Pure image-processing functions (testable, no I/O)
├── config.py           # All tunable constants in one place
├── test_smoke.py       # Camera-free smoke tests for utils.py
├── requirements.txt    # pip-readable dependency list
├── requirements.py     # Helper that prints the install command
├── README.md           # You are here
├── LICENSE             # MIT license (add this file!)
└── tuned_hsv.txt       # Generated on first quit (stores tuned slider values)
```

---

## 🔧 Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| Background areas get "eaten" | HSV range too permissive | Raise `S low` and `V low` in the slider (e.g. 130/80) |
| Cloak isn't detected | HSV range too narrow | Lower `S low` / `V low`; widen the gap between `H low` and `H high` |
| Green/colored fringe around the wearer | Mask doesn't extend past the cloth edge | Increase `DILATION_KERNEL` in `config.py` (e.g. `(15, 15)`), restart |
| Mask flickers in/out | Shadows move across the cloth | Improve room lighting, or increase `CLOSE_KERNEL` in `config.py` |
| Window closes immediately | Wrong camera index | Try `CAMERA_INDEX = 1` (or 2) in `config.py` |
| `ModuleNotFoundError: cv2` | Install didn't complete | `pip install -r requirements.txt` |
| Frame is laggy / choppy | Low light forces long exposure | Improve lighting; lower resolution if needed |

---

## 🛠️ Configuration Reference

All tunables live in [`config.py`](config.py):

| Constant | Default | Description |
|---|---|---|
| `CAMERA_INDEX` | `0` | Webcam index. Change if you have multiple cameras |
| `BACKGROUND_SETTLE_SECONDS` | `2` | Wait time before capturing background (lets auto-exposure stabilize) |
| `LOWER_HSV` / `UPPER_HSV` | `(50,80,50)` / `(90,255,255)` | Default HSV range for the cloak color |
| `OPEN_KERNEL` | `(5, 5)` | Morphological open kernel (removes small white specks) |
| `CLOSE_KERNEL` | `(7, 7)` | Morphological close kernel (fills small holes) |
| `DILATION_KERNEL` | `(10, 10)` | Dilation kernel (grows cloak region) |
| `DILATION_ITERATIONS` | `1` | Number of dilation passes |
| `EXIT_KEY` | `27` | ESC key code |
| `RECAPTURE_KEY` | `ord("r")` | Re-capture key |
| `SAVE_OUTPUT` | `False` | Save the final processed frame to `OUTPUT_PATH` |
| `TUNED_STATE_PATH` | `"tuned_hsv.txt"` | Where tuned HSV values are persisted |

---

## 🗺️ Roadmap

- [ ] Add a web UI version (Flask + browser webcam)
- [ ] Multi-color cloak support (combine several HSV ranges)
- [ ] Record output to MP4 / GIF
- [ ] Auto-detect dominant cloak color from a one-time calibration frame
- [ ] Linux/macOS install instructions in README

---

## 🤝 Contributing

Contributions are welcome! Feel free to:

1. 🍴 Fork the repository
2. 🔧 Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. 💾 Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. 📤 Push to the branch (`git push origin feature/AmazingFeature`)
5. 🎉 Open a Pull Request

---

## 📄 License

Distributed under the **MIT License**. See [`LICENSE`](LICENSE) for the full text.

> 💡 **Tip:** If you don't have a `LICENSE` file yet, add one before pushing — GitHub
> won't show the license badge otherwise. MIT is a safe permissive default.

---

## 🙏 Acknowledgments

- Inspired by the classic [DataFlair Invisible Cloak tutorial](https://data-flair.training/blogs/python-invisible-cloak-opencv/)
- Built with [OpenCV](https://opencv.org/) and [NumPy](https://numpy.org/)
- Harry Potter and the concept of the Cloak of Invisibility belong to **J.K. Rowling / Warner Bros.** — this is an educational fan project, not affiliated with or endorsed by them.

---

<div align="center">

Made with ❤️ and Python

⭐ **Star this repo** if you found it useful!

</div>
