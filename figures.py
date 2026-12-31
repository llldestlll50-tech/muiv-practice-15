"""Построение иллюстраций для отчёта без графического рабочего стола."""
from data_draw import Pencil, COLOR, WIDTH
from data_scatter import render, scatter
from data_visual import visualize
from dataset import NUMBERS as n, ROOT

if __name__ == "__main__":
    out = ROOT / "figures"
    out.mkdir(exist_ok=True)
    for i, (x,y) in enumerate([(n[0],n[1]),('num_sessions','num_users'),
                              ('num_users','num_users'),('num_unique_apis','num_unique_apis'),
                              ('classification','classification'),('source','num_users'),
                              ('num_users','classification'),('num_users','classification'),
                              ('source','num_users')]):
        im = render(x,y,'winter' if i == 7 else 'RdPu',scatter if i < 3 else visualize)
        if i == 8:
            p = Pencil(im)
            p.start(520,260,COLOR,WIDTH)
            p.move(770,260)
            p.finish()
        im.save(out/f'{i}.png')
