"""Create test images in samples/ to check recognition end to end.

Two kinds of samples:
  * mnist_*  : real handwritten digits from the MNIST test set, saved as
               large black-on-white PNGs (like a scanned page).
  * drawn_*  : digits drawn with thick strokes on a 280x280 white canvas
               at random positions and sizes (like the drawing pad).
The true label is the first digit after the prefix, e.g. drawn_7_2.png is a 7.
"""

import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from common import load_mnist

# Stroke paths for each digit on a 0..1 grid, roughly how a person draws them.
STROKES = {
    0: [[(0.5, 0.1), (0.25, 0.25), (0.22, 0.6), (0.4, 0.9), (0.65, 0.85), (0.78, 0.5), (0.7, 0.18), (0.5, 0.1)]],
    1: [[(0.4, 0.25), (0.55, 0.1), (0.55, 0.9)]],
    2: [[(0.25, 0.3), (0.4, 0.12), (0.65, 0.12), (0.75, 0.32), (0.6, 0.55), (0.25, 0.88), (0.8, 0.88)]],
    3: [[(0.25, 0.15), (0.7, 0.15), (0.45, 0.45), (0.72, 0.6), (0.68, 0.85), (0.4, 0.9), (0.25, 0.8)]],
    4: [[(0.6, 0.9), (0.6, 0.1), (0.2, 0.65), (0.8, 0.65)]],
    5: [[(0.75, 0.12), (0.32, 0.12), (0.28, 0.45), (0.6, 0.42), (0.75, 0.65), (0.6, 0.88), (0.25, 0.85)]],
    6: [[(0.7, 0.12), (0.4, 0.3), (0.27, 0.65), (0.42, 0.9), (0.68, 0.82), (0.7, 0.6), (0.5, 0.5), (0.3, 0.62)]],
    7: [[(0.2, 0.12), (0.8, 0.12), (0.45, 0.9)]],
    8: [[(0.5, 0.5), (0.28, 0.3), (0.5, 0.1), (0.72, 0.3), (0.5, 0.5), (0.25, 0.7), (0.5, 0.9), (0.75, 0.7), (0.5, 0.5)]],
    9: [[(0.72, 0.35), (0.5, 0.15), (0.3, 0.3), (0.4, 0.5), (0.72, 0.38), (0.68, 0.9)]],
}


def draw_digit(digit, rng):
    """Draw one digit with random size, position, slant and pen width."""
    img = Image.new("L", (280, 280), 255)
    d = ImageDraw.Draw(img)
    size = rng.uniform(120, 220)
    ox, oy = rng.uniform(10, 270 - size), rng.uniform(10, 270 - size)
    slant = rng.uniform(-0.15, 0.15)
    width = int(rng.uniform(14, 24))
    for stroke in STROKES[digit]:
        pts = []
        for x, y in stroke:
            jx, jy = x + rng.gauss(0, 0.02), y + rng.gauss(0, 0.02)
            pts.append((ox + (jx + slant * (0.5 - jy)) * size, oy + jy * size))
        d.line(pts, fill=0, width=width, joint="curve")
        for p in pts:  # round pen tips
            d.ellipse([p[0] - width / 2, p[1] - width / 2, p[0] + width / 2, p[1] + width / 2], fill=0)
    return img


def main():
    os.makedirs("samples", exist_ok=True)
    rng = random.Random(42)

    _, _, x_test, y_test = load_mnist()
    for i in range(10):
        img = Image.fromarray(255 - x_test[i]).resize((280, 280), Image.NEAREST)
        img.save(f"samples/mnist_{y_test[i]}_{i}.png")

    for digit in range(10):
        for k in range(3):
            draw_digit(digit, rng).save(f"samples/drawn_{digit}_{k}.png")
    print("Saved", len(os.listdir("samples")), "images to samples/")


if __name__ == "__main__":
    main()
