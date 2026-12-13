"""Recognize digits in image files.

Usage:
    python predict.py samples/*.png

Works with both dark-on-light (pen on paper) and light-on-dark images.
"""

import glob
import sys

import torch
from PIL import Image

from common import DigitCNN, preprocess_image


def load_model(path="model.pt"):
    model = DigitCNN()
    model.load_state_dict(torch.load(path, map_location="cpu"))
    model.eval()
    return model


def predict(model, img):
    """Return (digit, confidence, all 10 probabilities) for a PIL image."""
    x = torch.from_numpy(preprocess_image(img)).view(1, 1, 28, 28)
    with torch.no_grad():
        probs = torch.softmax(model(x), dim=1)[0]
    digit = int(probs.argmax())
    return digit, float(probs[digit]), probs.tolist()


def main():
    paths = []
    for pattern in sys.argv[1:] or ["samples/*.png"]:
        paths.extend(sorted(glob.glob(pattern)))
    if not paths:
        print("No images found.")
        return
    model = load_model()
    for path in paths:
        digit, conf, _ = predict(model, Image.open(path))
        print(f"{path}: {digit}  ({conf * 100:.1f}%)")


if __name__ == "__main__":
    main()
