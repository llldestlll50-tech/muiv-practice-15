"""Общий интерфейс для выбора осей и сохранения диаграмм."""
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib import colormaps
from PIL import Image, ImageTk
import dataset

LABEL = dict(zip(dataset.df.columns[1:], [
    "Интервал обращений, с", "Уникальность обращений", "Длина последовательности",
    "Длительность сеанса, мин", "Тип IP-адреса", "Число сеансов",
    "Число пользователей", "Число уникальных API", "Источник", "Класс записи"
]))
VALUE = {"normal":"Обычные", "outlier":"Выбросы", "default":"Стандартный",
         "datacenter":"Центр обработки данных", "E":"Источник E", "F":"Источник F"}

MARKER = "h"  # сумма цифр 24 -> 6, шестиугольник с вершиной вверх


def scatter(ax, x, y, cmap):
    a, b = dataset.df[x], dataset.df[y]
    valid = a.notna() & b.notna()
    ax.scatter(a[valid], b[valid], marker=MARKER, c=b[valid], cmap=cmap,
               s=38, alpha=.77, edgecolors="#432043", linewidths=.45)
    ax.set(xlabel=LABEL[x], ylabel=LABEL[y], title=f"Точечная диаграмма   •   {valid.sum()} пар")
    ax.grid(alpha=.2)
    ax.set_axisbelow(True)


def render(x, y, palette="RdPu", plot=scatter, size=(840, 460)):
    w, h = size
    fig = Figure(figsize=(w/100, h/100), dpi=100, layout="constrained")
    engine = FigureCanvasAgg(fig)
    ax = fig.subplots()
    plot(ax, x, y, colormaps[palette])
    engine.draw()
    return Image.fromarray(np.asarray(engine.buffer_rgba())).convert("RGB")


class ScatterApp:
    fields = dataset.NUMBERS
    title = "Точечная диаграмма"
    plot = staticmethod(scatter)

    def __init__(self, root):
        self.root = root
        root.title(self.title + "  |  Вариант 15")
        self.x, self.y = dataset.NUMBERS[:2]
        self.palette = tk.StringVar(value="RdPu")
        self.status = tk.StringVar()
        self.top = ttk.Frame(root, padding=5)
        self.top.grid(row=0, columnspan=2, sticky="ew")
        ttk.Button(self.top, text="Сохранить PNG", command=self.save).pack(side="right")
        self.controls()
        self.size = (min(880, max(460, root.winfo_screenwidth()-305)),
                     min(500, max(360, root.winfo_screenheight()-310)))
        self.canvas = tk.Canvas(root, width=self.size[0], height=self.size[1],
                                highlightthickness=0, bg="white")
        self.canvas.grid(row=1, column=1)
        self.item = self.canvas.create_image(0, 0, anchor="nw")
        self.buttons = {}
        for axis, pos in (("y", (1, 0)), ("x", (2, 1))):
            panel = ttk.LabelFrame(root, text="Ось " + axis.upper())
            panel.grid(row=pos[0], column=pos[1], sticky="nsew", padx=4)
            for i, name in enumerate(self.fields):
                row, col = (i, 0) if axis == "y" else divmod(i, 3)
                btn = tk.Button(panel, text=LABEL[name], font=("Arial", 9), padx=2, pady=2,
                                command=lambda a=axis, n=name: self.choose(a, n))
                btn.grid(row=row, column=col, sticky="nsew")
                panel.columnconfigure(col, weight=1)
                panel.rowconfigure(row, weight=1)
                self.buttons[axis, name] = btn
        ttk.Label(root, textvariable=self.status, padding=5).grid(row=3, columnspan=2)
        self.refresh()

    def controls(self):
        pass

    def choose(self, axis, name):
        setattr(self, axis, name)
        self.refresh()

    def refresh(self):
        for (axis, name), btn in self.buttons.items():
            active = getattr(self, axis) == name
            btn.configure(bg="#77225b" if active else "#f2edf1",
                          fg="white" if active else "#24202a", relief="sunken" if active else "raised")
        self.image = render(self.x, self.y, self.palette.get(), self.plot, self.size)
        self.status.set(f"X = {LABEL[self.x]}     Y = {LABEL[self.y]}")
        self.show()

    def show(self):
        self.photo = ImageTk.PhotoImage(self.image)
        self.canvas.itemconfigure(self.item, image=self.photo)

    def save(self):
        path = dataset.ROOT / datetime.now().strftime("graph%H_%M_%S.png")
        try:
            self.image.save(path)
            self.status.set("Сохранено в папке проекта • " + path.name)
        except OSError as exc:
            messagebox.showerror("Ошибка записи", str(exc))


def run(app):
    root = tk.Tk()
    window = app(root)
    root.mainloop()


if __name__ == "__main__":
    run(ScatterApp)
