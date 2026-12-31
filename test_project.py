import io
import subprocess
import sys
import unittest
from pathlib import Path
from PIL import Image
from matplotlib import colormaps
from matplotlib.figure import Figure
import dataset as d
from data_scatter import render, scatter
from data_visual import visualize, PALETTES
from data_draw import Pencil, WIDTH, COLOR


class Practice(unittest.TestCase):
    def test_import(self):
        p = subprocess.check_output([sys.executable, "-c", "import dataset, datatest; assert dataset.df is datatest.df"], cwd=d.ROOT)
        self.assertEqual(p, b"")

    def test_output(self):
        for name in ("dataset.py", "datatest.py"):
            out = subprocess.check_output([sys.executable, "-X", "utf8", name], cwd=d.ROOT)
            self.assertEqual(out.decode().splitlines(), (d.ROOT/"report.txt").read_text(encoding="utf-8").splitlines())

    def test_source(self):
        self.assertEqual(d.df.shape, (849, 11))
        self.assertEqual(d.df.isna().sum().sum(), 2)
        self.assertEqual(d.df.classification.value_counts().to_dict(), {"normal":551,"outlier":298})

    def test_axes(self):
        fig = Figure()
        ax = fig.subplots()
        for x in d.df.columns[1:]:
            for y in d.df.columns[1:]:
                ax.clear()
                visualize(ax, x, y, colormaps["RdPu"])
                if x == y and x in d.NUMBERS:
                    self.assertEqual(len(ax.patches), 10)
                    self.assertEqual(sum(p.get_height() for p in ax.patches), d.df[x].count())
                elif x in d.CATEGORIES and x != y:
                    self.assertEqual(sum(p.get_height() for p in ax.patches), 849)
                elif x == y or y in d.CATEGORIES:
                    self.assertEqual(len(ax.patches), 2)
                else:
                    self.assertEqual(len(ax.collections[0].get_offsets()), len(d.df[[x,y]].dropna()))
        ax.clear()
        scatter(ax, "num_users", "num_users", colormaps["RdPu"])
        pairs = ax.collections[0].get_offsets()
        self.assertTrue((pairs[:,0] == pairs[:,1]).all())

    def test_palettes(self):
        self.assertEqual(len(set(PALETTES)), 29)
        for name in PALETTES:
            self.assertIn(name, colormaps)

    def test_pen(self):
        image = Image.new("RGB", (100,100), "white")
        p = Pencil(image)
        p.start(20,20,COLOR,WIDTH)
        self.assertEqual(image.getpixel((20,20)), (22,60,52))
        self.assertIn((64,(22,60,52)), image.getcolors())
        p.finish()
        saved = image.tobytes()
        p.start(40,40,"red",3)
        p.move(60,60)
        p.undo()
        self.assertEqual(image.getpixel((50,50)), (255,0,0))
        file = io.BytesIO()
        image.save(file, "PNG")
        self.assertEqual(Image.open(file).tobytes(), image.tobytes())
        p.finish()
        p.undo()
        p.undo()
        self.assertEqual(image.tobytes(), saved)


if __name__ == "__main__":
    unittest.main(verbosity=2)
