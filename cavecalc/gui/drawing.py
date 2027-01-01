"""The cave picture beside the inputs. The numbers match the cards."""

import tkinter as tk

from cavecalc.gui import theme as th
from cavecalc.gui.layout import CARDS


class CavePicture(tk.Canvas):
    """A slice through the soil, bedrock and cave, drawn to fit its space."""

    def __init__(self, master, theme):
        super().__init__(master, bg=th.BG, highlightthickness=0,
                         width=theme.px(190), height=theme.px(470))
        self.theme = theme
        self.bind('<Configure>', lambda e: self.draw())

    def draw(self):
        """Draw the picture at its current size."""

        self.delete('all')
        px = self.theme.px
        w = self.winfo_width() - px(4)
        h = min(self.winfo_height(), px(620)) - px(4)
        if w < 40 or h < 120:
            return
        X = lambda f: 2 + f * w
        Y = lambda f: 2 + f * h
        line = max(1, px(1))
        soil, rock, cave, lime = [c['colour'] for c in CARDS]

        # sky, soil, rock and cave
        self.create_rectangle(X(0), Y(0), X(1), Y(.14), fill='#d9ebf5', width=0)
        self.create_rectangle(X(0), Y(.13), X(1), Y(.30), fill='#9b6a48',
                              width=0)
        self.create_rectangle(X(0), Y(.30), X(1), Y(1), fill='#c5c9cd', width=0)
        for i, y in enumerate([.30, .39, .48, .57, .66, .75, .84, .93]):
            self.create_line(X(0), Y(y), X(1), Y(y), fill='#aab0b6', width=line)
            for x in ((.3, .75) if i % 2 else (.12, .52, .9)):
                self.create_line(X(x), Y(y), X(x), Y(min(y + .09, 1)),
                                 fill='#aab0b6', width=line)
        grass = [(X(i / 24), Y(.13) - (px(5) if i % 2 else 0))
                 for i in range(25)]
        self.create_polygon(*grass, X(1), Y(.14), X(0), Y(.14), fill='#5b9a4a')
        floor = (X(.90), Y(.95), X(.90), Y(.95), X(.10), Y(.95), X(.10), Y(.95))
        self.create_polygon(
            X(.10), Y(.68), X(.18), Y(.57), X(.34), Y(.52), X(.5), Y(.515),
            X(.66), Y(.52), X(.82), Y(.57), X(.90), Y(.68), *floor,
            smooth=True, splinesteps=24, fill='#f7f8f6', outline='#9aa1a8',
            width=line)

        # rain, and the path of the water
        for x, y in [(.12, .03), (.3, .06), (.66, .025), (.86, .06)]:
            self.create_line(X(x), Y(y), X(x) - px(3), Y(y) + px(11),
                             fill='#2c78b8', width=px(2), capstyle='round')
        self.create_line(X(.5), Y(.03), X(.5), Y(.31), X(.44), Y(.38), X(.55),
                         Y(.45), X(.5), Y(.53), fill='#1f6fb5', width=px(3),
                         capstyle='round', joinstyle='round')

        # stalactite, drips and stalagmite
        self.create_polygon(X(.42), Y(.517), X(.58), Y(.517), X(.505), Y(.65),
                            X(.495), Y(.65), fill='#dfb877', outline=lime,
                            width=line)
        for y in (.685, .725):
            r = px(3)
            self.create_polygon(X(.5), Y(y) - 2 * r, X(.5) + r, Y(y),
                                X(.5), Y(y) + r, X(.5) - r, Y(y), smooth=True,
                                fill='#1f6fb5')
        for k, fill in ((1, '#dfb877'), (.66, ''), (.33, '')):
            d = .17 * k         # the stalagmite, and its layers inside
            top = .95 - .19 * (.35 + .65 * k)
            left, right = (X(.5 - d), Y(.95)) * 2, (X(.5 + d), Y(.95)) * 2
            self.create_polygon(
                *left, X(.5 - d * .7), Y(top + (.95 - top) * .4),
                X(.5 - d * .35), Y(top + .005), X(.5), Y(top),
                X(.5 + d * .35), Y(top + .005),
                X(.5 + d * .7), Y(top + (.95 - top) * .4), *right,
                smooth=True, fill=fill, outline=lime, width=line)
        for y in (.64, .69):
            self.create_line(X(.62), Y(y), X(.66), Y(y - .012), X(.71),
                             Y(y + .008), X(.77), Y(y - .004), smooth=True,
                             arrow='last', fill='#b4501c', width=px(2))
        self.create_text(X(.72), Y(.735), text='CO₂', fill='#9a3f10',
                         font='cc.bold')

        # labels, with the numbers of the cards
        for n, (x, y, colour) in enumerate([(.13, .215, soil), (.13, .395, rock),
                (.21, .70, cave), (.22, .885, lime)], 1):
            r = px(12)
            self.create_oval(X(x) - r, Y(y) - r, X(x) + r, Y(y) + r,
                             fill=colour, outline='white', width=px(2))
            self.create_text(X(x), Y(y), text=str(n), fill='white',
                             font='cc.bold')
        self.create_text(X(.72), Y(.215), text='Soil', fill='white',
                         font='cc.bold')
        self.create_text(X(.76), Y(.435), text='Bedrock', fill='#36414b',
                         font='cc.bold')
