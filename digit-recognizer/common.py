"""Shared helpers: MNIST loading, the CNN model, and image preprocessing."""

import gzip
import os
import urllib.request

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image

# Public mirror of the original MNIST files (Google Cloud Storage).
MNIST_URL = "https://storage.googleapis.com/cvdf-datasets/mnist/"
MNIST_FILES = {
    "train_images": "train-images-idx3-ubyte.gz",
    "train_labels": "train-labels-idx1-ubyte.gz",
    "test_images": "t10k-images-idx3-ubyte.gz",
    "test_labels": "t10k-labels-idx1-ubyte.gz",
}


def download_mnist(data_dir="data"):
    """Download the four MNIST files if they are not already present."""
    os.makedirs(data_dir, exist_ok=True)
    for name in MNIST_FILES.values():
        path = os.path.join(data_dir, name)
        if not os.path.exists(path):
            print(f"Downloading {name} ...")
            urllib.request.urlretrieve(MNIST_URL + name, path)


def _read_idx(path):
    """Read an IDX file (the MNIST binary format) into a numpy array."""
    with gzip.open(path, "rb") as f:
        data = f.read()
    magic = int.from_bytes(data[0:4], "big")
    ndim = magic & 0xFF
    shape = [int.from_bytes(data[4 + 4 * i: 8 + 4 * i], "big") for i in range(ndim)]
    offset = 4 + 4 * ndim
    return np.frombuffer(data, dtype=np.uint8, offset=offset).reshape(shape)


def load_mnist(data_dir="data"):
    """Return (x_train, y_train, x_test, y_test) as uint8 numpy arrays."""
    download_mnist(data_dir)
    p = lambda key: os.path.join(data_dir, MNIST_FILES[key])
    return (_read_idx(p("train_images")), _read_idx(p("train_labels")),
            _read_idx(p("test_images")), _read_idx(p("test_labels")))


class DigitCNN(nn.Module):
    """Small CNN: two conv blocks followed by two fully connected layers.

    Input: (N, 1, 28, 28) float tensor in [0, 1], white digit on black.
    Output: (N, 10) logits.
    """

    def __init__(self):
        super().__init__()
        self.conv1 = nn.Conv2d(1, 16, kernel_size=3, padding=1)   # -> 16x28x28
        self.conv2 = nn.Conv2d(16, 32, kernel_size=3, padding=1)  # -> 32x14x14
        self.fc1 = nn.Linear(32 * 7 * 7, 64)
        self.fc2 = nn.Linear(64, 10)
        self.dropout = nn.Dropout(0.3)

    def forward(self, x):
        x = F.max_pool2d(F.relu(self.conv1(x)), 2)  # -> 16x14x14
        x = F.max_pool2d(F.relu(self.conv2(x)), 2)  # -> 32x7x7
        x = torch.flatten(x, 1)
        x = self.dropout(F.relu(self.fc1(x)))
        return self.fc2(x)


def preprocess_image(img):
    """Convert any digit image into a 28x28 MNIST-style float array.

    Steps (the same as in the web page's JavaScript):
      1. Convert to grayscale; invert if the background is light,
         so the digit becomes white ink on a black background.
      2. Crop to the bounding box of the ink.
      3. Resize so the longer side is 20 pixels (keeping aspect ratio).
      4. Paste into a 28x28 canvas so the center of mass is in the middle.
    """
    a = np.asarray(img.convert("L"), dtype=np.float32) / 255.0
    # Light background (e.g. black pen on white paper) -> invert.
    if np.median(a) > 0.5:
        a = 1.0 - a

    mask = a > 0.2
    if not mask.any():
        return np.zeros((28, 28), dtype=np.float32)
    rows, cols = np.where(mask)
    a = a[rows.min(): rows.max() + 1, cols.min(): cols.max() + 1]

    h, w = a.shape
    scale = 20.0 / max(h, w)
    new_w, new_h = max(1, round(w * scale)), max(1, round(h * scale))
    small = Image.fromarray((a * 255).astype(np.uint8)).resize(
        (new_w, new_h), Image.LANCZOS)
    small = np.asarray(small, dtype=np.float32) / 255.0

    # Place the digit so that its center of mass lands at (14, 14).
    ys, xs = np.mgrid[0:new_h, 0:new_w]
    total = small.sum() or 1.0
    cy, cx = (ys * small).sum() / total, (xs * small).sum() / total
    top = int(round(14 - cy))
    left = int(round(14 - cx))
    top = min(max(top, 0), 28 - new_h)
    left = min(max(left, 0), 28 - new_w)

    out = np.zeros((28, 28), dtype=np.float32)
    out[top: top + new_h, left: left + new_w] = small
    return out
