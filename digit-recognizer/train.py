"""Train the DigitCNN on MNIST and save the model.

Usage:
    python train.py --epochs 15

Output:
    model.pt   trained weights (used by predict.py, draw_app.py and build_web.py)
"""

import argparse
import math
import time

import numpy as np
import torch
import torch.nn.functional as F

from common import DigitCNN, load_mnist


def random_affine(x, max_rot=12, max_shift=0.12, scale_range=(0.85, 1.15)):
    """Randomly rotate, shift and scale a batch of images (data augmentation).

    Hand-drawn digits are rarely as neatly centered as MNIST, so this
    makes the model more robust to real drawings.
    """
    n = x.shape[0]
    angle = (torch.rand(n) * 2 - 1) * math.radians(max_rot)
    scale = torch.empty(n).uniform_(*scale_range)
    tx = (torch.rand(n) * 2 - 1) * max_shift * 2
    ty = (torch.rand(n) * 2 - 1) * max_shift * 2
    cos, sin = torch.cos(angle) / scale, torch.sin(angle) / scale
    theta = torch.stack([
        torch.stack([cos, -sin, tx], dim=1),
        torch.stack([sin, cos, ty], dim=1),
    ], dim=1)
    grid = F.affine_grid(theta, x.shape, align_corners=False)
    return F.grid_sample(x, grid, align_corners=False, padding_mode="zeros")


def evaluate(model, x, y, batch_size=1000):
    """Return accuracy (0..1) of the model on tensors x, y."""
    model.eval()
    correct = 0
    with torch.no_grad():
        for i in range(0, len(x), batch_size):
            pred = model(x[i:i + batch_size]).argmax(dim=1)
            correct += (pred == y[i:i + batch_size]).sum().item()
    return correct / len(x)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--epochs", type=int, default=15)
    parser.add_argument("--batch-size", type=int, default=128)
    parser.add_argument("--lr", type=float, default=2e-3)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()

    torch.manual_seed(args.seed)
    x_train, y_train, x_test, y_test = load_mnist()
    to_tensor = lambda a: torch.from_numpy(a.astype(np.float32) / 255.0).unsqueeze(1)
    x_train, x_test = to_tensor(x_train), to_tensor(x_test)
    y_train, y_test = torch.from_numpy(y_train.astype(np.int64)), torch.from_numpy(y_test.astype(np.int64))
    print(f"Train: {len(x_train)} images, Test: {len(x_test)} images")

    model = DigitCNN()
    print(f"Parameters: {sum(p.numel() for p in model.parameters()):,}")
    optimizer = torch.optim.Adam(model.parameters(), lr=args.lr)
    steps = args.epochs * math.ceil(len(x_train) / args.batch_size)
    scheduler = torch.optim.lr_scheduler.OneCycleLR(optimizer, max_lr=args.lr, total_steps=steps)

    for epoch in range(1, args.epochs + 1):
        model.train()
        start, total_loss = time.time(), 0.0
        perm = torch.randperm(len(x_train))
        for i in range(0, len(x_train), args.batch_size):
            idx = perm[i:i + args.batch_size]
            xb, yb = random_affine(x_train[idx]), y_train[idx]
            loss = F.cross_entropy(model(xb), yb)
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            scheduler.step()
            total_loss += loss.item() * len(idx)
        acc = evaluate(model, x_test, y_test)
        print(f"Epoch {epoch}/{args.epochs}  loss={total_loss / len(x_train):.4f}  "
              f"test_acc={acc * 100:.2f}%  ({time.time() - start:.1f}s)")

    torch.save(model.state_dict(), "model.pt")
    print("Saved model.pt")


if __name__ == "__main__":
    main()
