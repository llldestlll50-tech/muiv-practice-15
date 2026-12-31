"""Автоматический выбор графика и палитры."""
from tkinter import ttk
import numpy as np
import dataset
from data_scatter import LABEL, VALUE, ScatterApp, scatter, run

PALETTES = ("viridis plasma inferno magma cividis Greys Purples Blues Greens Oranges "
            "Reds YlOrBr YlOrRd OrRd winter PuRd RdPu BuPu GnBu PuBu YlGnBu PuBuGn "
            "BuGn YlGn binary gist_yarg spring summer autumn").split()


def visualize(ax, x, y, cmap):
    a, b = dataset.df[x], dataset.df[y]
    if x == y and x in dataset.NUMBERS:
        _, _, bars = ax.hist(a.dropna(), bins=10, edgecolor="#542147")
        for bar, color in zip(bars, cmap(np.linspace(.22, .94, 10))):
            bar.set_facecolor(color)
        ax.set(title="Распределение по 10 интервалам", xlabel=LABEL[x], ylabel="Число записей")
    elif x in dataset.CATEGORIES:
        counts = a.value_counts()
        colors = cmap(np.linspace(.32, .83, len(counts)))
        if x == y:
            labels = [f"{VALUE.get(k,k)}  ({v})" for k, v in counts.items()]
            ax.pie(counts, labels=labels, colors=colors, startangle=90,
                   wedgeprops=dict(edgecolor="white", linewidth=2))
            ax.set_title("Состав выборки • " + LABEL[x])
        else:
            bars = ax.bar([VALUE.get(k,k) for k in counts.index], counts, color=colors, width=.57)
            ax.bar_label(bars, padding=3)
            ax.margins(y=.13)
            ax.set(title="Частота категорий", xlabel=LABEL[x], ylabel="Число записей")
    elif y in dataset.CATEGORIES:
        groups = {k: g.dropna() for k, g in a.groupby(b)}
        boxes = ax.boxplot(list(groups.values()), tick_labels=[VALUE.get(k,k) for k in groups],
                           orientation="horizontal", patch_artist=True, medianprops={"color": "black"})
        for box, color in zip(boxes["boxes"], cmap(np.linspace(.26, .76, len(groups)))):
            box.set_facecolor(color)
        ax.set(title="Распределение по группам", xlabel=LABEL[x], ylabel=LABEL[y])
    else:
        scatter(ax, x, y, cmap)


class VisualApp(ScatterApp):
    fields = list(dataset.df.columns[1:])
    title = "Визуализация данных"
    plot = staticmethod(visualize)

    def controls(self):
        ttk.Label(self.top, text="Палитра  ").pack(side="left")
        menu = ttk.Combobox(self.top, textvariable=self.palette, values=PALETTES,
                            width=12, state="readonly")
        menu.pack(side="left")
        menu.bind("<<ComboboxSelected>>", lambda event: self.refresh())


if __name__ == "__main__":
    run(VisualApp)
