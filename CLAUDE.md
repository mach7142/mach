# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

A repository of practice projects, one per top-level directory. Currently there is one: `digit-recognizer/`, a PyTorch CNN trained on MNIST with a tkinter drawing app and a self-contained web page.

Code and comments are written in English; reply to the user in Korean.

## Commands

Run everything from inside `digit-recognizer/`: the scripts use relative paths (`model.pt`, `samples/`, `data/`) and import each other as top-level modules.

```bash
python -m venv .venv                # then activate it
pip install -r requirements.txt     # torch, numpy, pillow

python predict.py                   # recognize samples/*.png (the default)
python predict.py path/to/one.png   # recognize a single image
python train.py --epochs 15         # retrain; overwrites model.pt
python make_samples.py              # regenerate samples/ (fixed seed)
python build_web.py                 # regenerate index.html
python draw_app.py                  # desktop app; needs tkinter and a display
```

`train.py` and `make_samples.py` download MNIST into `data/` (gitignored) on first use.

There is no test suite or linter. The end-to-end check is `python predict.py`: the true label is the first number in each sample's filename (`drawn_7_2.png` is a 7), and the committed model gets all 40 right.

## Architecture

`common.py` holds the MNIST loader, the `DigitCNN` model and `preprocess_image()`. `predict.py` wraps them in `load_model()` / `predict()`, which `draw_app.py` reuses.

The web page does not run Python. `web_template.html` reimplements both the CNN forward pass (`predict28`) and the preprocessing (`preprocess`) in plain JavaScript, and `build_web.py` replaces its `__WEIGHTS__` placeholder with the base64-encoded contents of `model.pt`. As a result:

- `index.html` is generated. Edit `web_template.html` and rerun `build_web.py`.
- Changing `DigitCNN` or `preprocess_image()` in `common.py` requires the matching change in `web_template.html`.
- After retraining, rerun `build_web.py`, or the web page keeps the old weights. `model.pt` and `index.html` are both committed.

Preprocessing mimics MNIST: white ink on black, cropped to the ink, longer side scaled to 20 px, center of mass placed at (14, 14) in a 28x28 image. The Python version inverts light backgrounds automatically; the JavaScript version always inverts, because the pad is always white.

`run_draw_app.bat` is the double-click launcher for Windows, where the user runs the project. It creates `.venv` on first run and installs CPU-only torch and the other packages by name instead of reading `requirements.txt`, so add new dependencies in both places. Keep its CRLF line endings.
