# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

A repository of study projects, one self-contained directory per project. Currently it holds only `digit-recognizer/`: a PyTorch CNN trained on MNIST, used by a command-line tool, a tkinter desktop app, and a standalone web page.

Code and comments are written in English; reply to the user in Korean.

## Commands

Run everything from inside `digit-recognizer/`. The scripts use paths relative to the current directory (`model.pt`, `data/`, `samples/`, `web_template.html`).

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python predict.py "samples/*.png"      # recognize all samples
python predict.py samples/drawn_7_2.png  # recognize one image
python build_web.py                    # model.pt + web_template.html -> index.html
python draw_app.py                     # desktop app; needs tkinter and a display
python make_samples.py                 # regenerate samples/ (fixed seed)
python train.py --epochs 15            # retrain; overwrites model.pt
```

There is no test suite, linter, or build system. The end-to-end check is `predict.py` on the samples: the true label is the first digit after the filename prefix (`drawn_7_2.png` is a 7), and the included model gets 40/40.

`train.py` and `make_samples.py` download MNIST into `data/` (gitignored) from `storage.googleapis.com` on first use. `predict.py`, `draw_app.py` and `build_web.py` need only the committed `model.pt`.

## Architecture

`common.py` holds the MNIST loader, the `DigitCNN` model and `preprocess_image()`. `predict.py` wraps them in `load_model()` / `predict()`, which `draw_app.py` imports.

**The inference path exists twice.** `web_template.html` reimplements in plain JavaScript both the forward pass (`predict28()`) and the preprocessing (`preprocess()`). Keep these in sync with `common.py`:

- Changing `DigitCNN` (layers, sizes, parameter names) requires the same change in `predict28()`, which hardcodes the shapes and looks weights up by `state_dict` name, and then retraining.
- Changing `preprocess_image()` requires the same change in `preprocess()`. The steps are: white ink on black, crop to the ink's bounding box, scale the longer side to 20 px, place the center of mass at (14, 14) in a 28x28 image. The JavaScript version always inverts because the pad is white; the Python version inverts only light backgrounds.

**`index.html` is generated** and committed with the weights embedded as base64. Edit `web_template.html` instead, and rerun `build_web.py` after changing the template or `model.pt`.

`run_draw_app.bat` is the Windows double-click launcher. It creates `.venv` on first run and installs its own package list (CPU-only torch, numpy, pillow) rather than reading `requirements.txt`, so update both when dependencies change. Keep its CRLF line endings.
