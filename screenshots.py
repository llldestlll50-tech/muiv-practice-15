"""Запускать на рабочем столе с открытым доступом к захвату экрана."""
from pathlib import Path
import tkinter as tk
from PIL import ImageGrab
from data_scatter import ScatterApp
from data_visual import VisualApp
from data_draw import DrawApp
from dataset import ROOT, NUMBERS

out = ROOT / "screenshots"
out.mkdir(exist_ok=True)


def capture(name):
    root.lift()
    root.update()
    root.after(400)
    root.update()
    x, y = root.winfo_rootx(), root.winfo_rooty()
    w, h = root.winfo_width(), root.winfo_height()
    if x < 0 or y < 0 or x+w > root.winfo_screenwidth() or y+h > root.winfo_screenheight():
        raise RuntimeError("Увеличьте разрешение экрана или уменьшите масштаб.")
    ImageGrab.grab(bbox=(x,y,x+w,y+h)).save(out/(name+".png"))


if __name__ == "__main__":
    for cls in [ScatterApp, VisualApp, DrawApp]:
        root = tk.Tk()
        root.geometry("+10+40")
        try:
            app = cls(root)
            if cls is ScatterApp:
                capture("01_start")
                app.buttons["x","num_sessions"].invoke()
                app.buttons["y","num_users"].invoke()
                capture("02_pair")
                app.buttons["x","num_users"].invoke()
                capture("03_same")
            elif cls is VisualApp:
                for n, (x,y) in enumerate([("num_unique_apis","num_unique_apis"),
                                          ("classification","classification"),
                                          ("source","num_users"),
                                          ("num_users","classification")],4):
                    app.choose("x",x)
                    app.choose("y",y)
                    capture(f"{n:02}")
                app.palette.set("winter")
                app.refresh()
                capture("08_winter")
            else:
                app.choose("x","source")
                app.choose("y","num_users")
                app.toggle.invoke()
                capture("09_pencil")
                w,h = app.size
                for event, x in [("<Button-1>",.61),("<B1-Motion>",.91),("<ButtonRelease-1>",.91)]:
                    app.canvas.event_generate(event,x=int(w*x),y=int(.6*h))
                capture("10_line")
                app.undo()
                capture("11_undo")
        finally:
            root.destroy()
    print(out)
