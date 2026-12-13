"""Desktop drawing app: draw a digit with the mouse and see the prediction.

Usage:
    python draw_app.py

Requires model.pt (run train.py first). Uses tkinter, which ships with Python.
"""

import tkinter as tk

from PIL import Image, ImageDraw

from predict import load_model, predict

SIZE = 280      # drawing area in pixels
PEN = 18        # pen width in pixels


class DrawApp:
    def __init__(self, root):
        self.model = load_model()
        root.title("Handwritten digit recognizer")
        self.canvas = tk.Canvas(root, width=SIZE, height=SIZE, bg="white", cursor="crosshair")
        self.canvas.grid(row=0, column=0, rowspan=3, padx=10, pady=10)
        self.result = tk.Label(root, text="?", font=("Arial", 72, "bold"), fg="#1240e0", width=2)
        self.result.grid(row=0, column=1, padx=10)
        self.detail = tk.Label(root, text="Draw a digit", font=("Arial", 11), justify="left")
        self.detail.grid(row=1, column=1, padx=10, sticky="n")
        tk.Button(root, text="Clear", width=10, command=self.clear).grid(row=2, column=1)

        # Off-screen PIL image that mirrors what is drawn on the canvas.
        self.image = Image.new("L", (SIZE, SIZE), 255)
        self.draw = ImageDraw.Draw(self.image)
        self.last = None
        self.canvas.bind("<ButtonPress-1>", self.on_down)
        self.canvas.bind("<B1-Motion>", self.on_move)
        self.canvas.bind("<ButtonRelease-1>", self.on_up)

    def on_down(self, event):
        self.last = (event.x, event.y)
        self.on_move(event)

    def on_move(self, event):
        x, y = event.x, event.y
        r = PEN / 2
        self.canvas.create_line(*self.last, x, y, width=PEN, capstyle=tk.ROUND, smooth=True)
        self.canvas.create_oval(x - r, y - r, x + r, y + r, fill="black", outline="")
        self.draw.line([self.last, (x, y)], fill=0, width=PEN)
        self.draw.ellipse([x - r, y - r, x + r, y + r], fill=0)
        self.last = (x, y)

    def on_up(self, _event):
        digit, conf, probs = predict(self.model, self.image)
        self.result.config(text=str(digit))
        top3 = sorted(range(10), key=lambda d: -probs[d])[:3]
        self.detail.config(text="\n".join(f"{d}: {probs[d] * 100:5.1f}%" for d in top3))

    def clear(self):
        self.canvas.delete("all")
        self.draw.rectangle([0, 0, SIZE, SIZE], fill=255)
        self.result.config(text="?")
        self.detail.config(text="Draw a digit")


if __name__ == "__main__":
    root = tk.Tk()
    DrawApp(root)
    root.mainloop()
