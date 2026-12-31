"""Рисование на растровой копии диаграммы."""
import tkinter as tk
from tkinter import colorchooser, ttk
from PIL import ImageDraw
from data_visual import VisualApp, run

WIDTH = 6 // 2 + 5
COLOR = "#163c34"  # RGB(22, 60, 52)


class Pencil:
    def __init__(self, image):
        self.image = image
        self.previous = self.last = None

    def start(self, x, y, color, width):
        self.previous = self.image.copy()
        self.color, self.width = color, width
        self.last = (x, y)
        self.move(x, y)

    def move(self, x, y):
        if self.last is None:
            return
        draw = ImageDraw.Draw(self.image)
        a, b = self.last
        steps = max(1, abs(x-a), abs(y-b))
        # Непрерывная цепочка квадратов при быстром движении мыши.
        for i in range(1, steps+1):
            u = round(a + (x-a)*i/steps) - self.width//2
            v = round(b + (y-b)*i/steps) - self.width//2
            draw.rectangle((u, v, u+self.width-1, v+self.width-1), fill=self.color)
        self.last = (x, y)

    def finish(self):
        self.last = None

    def undo(self):
        if self.last is None and self.previous is not None:
            self.image.paste(self.previous)
            self.previous = None


class DrawApp(VisualApp):
    title = "Редактор диаграмм"

    def __init__(self, root):
        super().__init__(root)
        self.canvas.bind("<Button-1>", self.press)
        self.canvas.bind("<B1-Motion>", self.drag)
        self.canvas.bind("<ButtonRelease-1>", lambda e: self.pen.finish())
        root.bind_all("<Button-3>", lambda e: self.mode(False))
        root.bind_all("<Control-z>", self.undo)
        root.bind_all("<Control-Z>", self.undo)
        try:
            root.bind_all("<Control-Cyrillic_ya>", self.undo)
        except tk.TclError:
            pass  # В этой сборке Tk нет кириллических имён клавиш.

    def controls(self):
        super().controls()
        self.active = False
        self.color = COLOR
        self.toggle = tk.Button(self.top, text="Карандаш", command=lambda: self.mode(not self.active))
        self.toggle.pack(side="left", padx=8)
        self.swatch = tk.Button(self.top, width=2, bg=self.color, command=self.pick)
        self.swatch.pack(side="left")
        ttk.Label(self.top, text="  Толщина ").pack(side="left")
        self.width = tk.StringVar(value=str(WIDTH))
        ttk.Spinbox(self.top, from_=1, to=60, width=4, textvariable=self.width,
                    state="readonly").pack(side="left")
        ttk.Button(self.top, text="Отменить • Ctrl+Z", command=self.undo).pack(side="left", padx=6)

    def pick(self):
        color = colorchooser.askcolor(self.color, parent=self.root)[1]
        if color:
            self.color = color
            self.swatch.configure(bg=color)

    def mode(self, active):
        self.active = active
        self.toggle.configure(relief="sunken" if active else "raised")
        self.canvas.configure(cursor="pencil" if active else "")
        if not active:
            self.pen.finish()

    def refresh(self):
        super().refresh()
        self.pen = Pencil(self.image)
        self.mode(False)

    def press(self, event):
        if self.active:
            self.pen.start(event.x, event.y, self.color, int(self.width.get()))
            self.show()

    def drag(self, event):
        if self.active and self.pen.last is not None:
            self.pen.move(event.x, event.y)
            self.show()

    def undo(self, event=None):
        self.pen.undo()
        self.show()
        return "break"


if __name__ == "__main__":
    run(DrawApp)
