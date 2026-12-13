"""Build a self-contained web page (index.html) with the trained weights embedded.

Usage:
    python build_web.py

Open index.html in any browser: no server or internet connection needed
(except for the optional web fonts).
"""

import base64
import json

import numpy as np
import torch


def main():
    state = torch.load("model.pt", map_location="cpu")
    weights = {}
    for name, tensor in state.items():
        arr = tensor.numpy().astype("<f4")  # little-endian float32, as JS expects
        weights[name] = {"shape": list(arr.shape),
                         "b64": base64.b64encode(arr.tobytes()).decode("ascii")}
    with open("web_template.html", encoding="utf-8") as f:
        html = f.read()
    html = html.replace("__WEIGHTS__", json.dumps(weights))
    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Wrote index.html ({len(html) / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
