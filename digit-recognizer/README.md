# Handwritten digit recognizer (MNIST CNN)

Draw a digit from 0 to 9 and a small convolutional neural network recognizes it.

## Results (from the run that produced the included model)

- MNIST test accuracy: **99.14%** (15 epochs, about 75 seconds on a 4-core CPU)
- Sample images in `samples/`: 40/40 correct (10 real MNIST digits + 30 stroke-drawn digits)
- Web page: JavaScript inference matches PyTorch on 300/300 test images; 30/30 digits drawn with the mouse were recognized

## Files

| File | Purpose |
|---|---|
| `common.py` | MNIST download/loading, the `DigitCNN` model, image preprocessing |
| `train.py` | Trains the model, saves `model.pt` and `weights.json` |
| `predict.py` | Recognizes digits in image files |
| `make_samples.py` | Creates test images in `samples/` |
| `draw_app.py` | Desktop drawing app (tkinter) |
| `run_draw_app.bat` | Double-click launcher for `draw_app.py` on Windows |
| `build_web.py` | Builds `index.html`, a self-contained web page with the weights embedded |
| `web_template.html` | Template used by `build_web.py` |

## Run on Windows (double-click)

Double-click `run_draw_app.bat` in Windows Explorer. The first run creates a
virtual environment and installs the packages (a few minutes); after that the
drawing app opens right away. `index.html` can also be double-clicked to use the
browser version.

## Run on Windows (command line)

```bat
cd "D:\Study\혼자 공부하는 바이브 코딩\practice\Study-01\digit-recognizer"
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

python train.py              :: optional: model.pt is already included
python make_samples.py
python predict.py samples\*.png
python draw_app.py           :: draw with the mouse
python build_web.py          :: then double-click index.html
```

`index.html` also works on its own: just open it in a browser.
