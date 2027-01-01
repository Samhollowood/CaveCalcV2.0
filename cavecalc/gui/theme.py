"""Colours, fonts and styles for the CaveCalc window."""

import os
import subprocess
import sys
import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk

BG = '#eef2f5'          # page
CARD = '#ffffff'
LINE = '#cfd7de'
TEXT = '#1c2733'
MUTED = '#53606d'
BLUE = '#14608a'        # buttons and links
BLUE_DARK = '#0d4767'
BLUE_PALE = '#e3eff6'
RED = '#b3261e'
AMBER = '#855000'
AMBER_PALE = '#fff4dc'
GREEN = '#1b6e3c'

SIZES = [1.0, 1.15, 1.3, 1.5, 1.75]     # text sizes, as a share of normal


def sharp_text():
    """Stop Windows from blurring the window on high-resolution screens. This
    only works before the first window opens."""

    if sys.platform == 'win32':
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
            # show CaveCalc's own icon in the taskbar
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
                'CaveCalc')
        except Exception:
            pass    # older Windows: still works, but looks less sharp


class Theme(object):
    """Sets the look of a window, and changes the size of its text."""

    def __init__(self, root):
        self.root = root
        self.level = 0
        self.listeners = []     # called when the text size changes

        default = tkfont.nametofont('TkDefaultFont', root=root).actual()
        self.family = default['family']
        size = abs(default['size']) or 10
        self.base = max(size, 10) if sys.platform != 'darwin' else max(size, 13)
        mono = tkfont.nametofont('TkFixedFont', root=root).actual()['family']

        make = lambda name, **k: tkfont.Font(root=root, name=name, exists=False,
                                             **k)
        try:
            self.fonts = {
                'cc.body': (make('cc.body', family=self.family), 1.0),
                'cc.bold': (make('cc.bold', family=self.family,
                                 weight='bold'), 1.0),
                'cc.small': (make('cc.small', family=self.family), 0.9),
                'cc.h2': (make('cc.h2', family=self.family,
                               weight='bold'), 1.2),
                'cc.h1': (make('cc.h1', family=self.family,
                               weight='bold'), 1.7),
                'cc.mono': (make('cc.mono', family=mono), 0.95),
            }
        except Exception:   # a second window in the same program
            self.fonts = {n: (tkfont.Font(root=root, name=n, exists=True), s)
                for n, s in [('cc.body', 1.0), ('cc.bold', 1.0),
                             ('cc.small', 0.9), ('cc.h2', 1.2),
                             ('cc.h1', 1.7), ('cc.mono', 0.95)]}
        self.pixel = max(1.0, root.winfo_fpixels('1i') / 96.0) \
            if sys.platform != 'darwin' else 1.0
        self._set_sizes()
        self._styles()
        try:
            self.icon = tk.PhotoImage(master=root, file=os.path.join(
                os.path.dirname(__file__), 'icon.png'))
            root.iconphoto(True, self.icon)
        except tk.TclError:
            pass    # only the icon is missing

    def px(self, n):
        """Scale a distance to suit the screen and the size of the text."""

        return int(round(n * self.pixel * SIZES[self.level]))

    def resize(self, step):
        """Make the text larger (1), smaller (-1) or normal (0)."""

        level = 0 if step == 0 else self.level + step
        self.level = min(max(level, 0), len(SIZES) - 1)
        self._set_sizes()
        self._styles()
        for f in self.listeners:
            f()

    def _set_sizes(self):
        for f, share in self.fonts.values():
            f.configure(size=int(round(self.base * share * SIZES[self.level])))

    def _styles(self):
        s = ttk.Style(self.root)
        if s.theme_use() != 'clam':
            s.theme_use('clam')     # the same look on every computer
        px = self.px
        self.root.configure(bg=BG)

        s.configure('.', background=CARD, foreground=TEXT, font='cc.body',
                    bordercolor=LINE, lightcolor=CARD, darkcolor=CARD,
                    troughcolor='#e3e8ec', focuscolor=BLUE, selectbackground=BLUE,
                    selectforeground='white', insertcolor=TEXT)
        s.configure('TLabel', padding=(0, 0, px(3), 0))     # room for the last letter
        for name, bg in [('Page', BG), ('Card', CARD), ('Pale', BLUE_PALE),
                         ('Warn', AMBER_PALE)]:
            s.configure(name + '.TFrame', background=bg)
            s.configure(name + '.TLabel', background=bg, font='cc.body')
            s.configure(name + 'Bold.TLabel', background=bg, font='cc.bold')
            s.configure(name + 'Muted.TLabel', background=bg, foreground=MUTED,
                        font='cc.small')
            s.configure(name + 'H1.TLabel', background=bg, font='cc.h1')
            s.configure(name + 'H2.TLabel', background=bg, font='cc.h2')
        s.configure('Error.TLabel', background=CARD, foreground=RED,
                    font='cc.small')
        s.configure('PageError.TLabel', background=BG, foreground=RED,
                    font='cc.bold')
        s.configure('Good.TLabel', background=CARD, foreground=GREEN,
                    font='cc.bold')
        s.configure('WarnText.TLabel', background=AMBER_PALE, foreground=AMBER,
                    font='cc.body')

        # buttons
        pad = (px(12), px(6))
        s.configure('TButton', background=CARD, foreground=TEXT, padding=pad,
                    bordercolor='#98a5b1', lightcolor=CARD, darkcolor=CARD,
                    relief='raised', borderwidth=1, focusthickness=px(2))
        s.map('TButton', background=[('disabled', '#eceff2'),
              ('pressed', '#d8e2ea'), ('active', BLUE_PALE)],
              foreground=[('disabled', '#7a8691')],
              bordercolor=[('focus', BLUE), ('active', BLUE)])
        s.configure('Main.TButton', background=BLUE, foreground='white',
                    font='cc.bold', padding=(px(20), px(9)), bordercolor=BLUE,
                    lightcolor=BLUE, darkcolor=BLUE, focuscolor='white')
        s.map('Main.TButton', background=[('disabled', '#b9c5ce'),
              ('pressed', BLUE_DARK), ('active', BLUE_DARK)],
              foreground=[('disabled', '#45525e')],
              lightcolor=[('disabled', '#b9c5ce'), ('active', BLUE_DARK)],
              darkcolor=[('disabled', '#b9c5ce'), ('active', BLUE_DARK)],
              bordercolor=[('disabled', '#b9c5ce'), ('focus', TEXT),
                           ('active', BLUE_DARK)])
        for name, bg in [('Link', CARD), ('PageLink', BG)]:
            s.configure(name + '.TButton', background=bg, foreground=BLUE,
                        borderwidth=1, padding=(px(4), px(2)), bordercolor=bg,
                        lightcolor=bg, darkcolor=bg, anchor='w')
            s.map(name + '.TButton', background=[('active', BLUE_PALE)],
                  foreground=[('disabled', '#7a8691'), ('active', BLUE_DARK)],
                  bordercolor=[('focus', BLUE)])
        s.configure('Small.TButton', background=CARD, foreground=BLUE,
                    font='cc.small', padding=(px(6), px(2)), borderwidth=1,
                    bordercolor=LINE, width=-5)
        s.configure('TMenubutton', background=CARD, foreground=TEXT,
                    padding=pad, bordercolor='#98a5b1', relief='raised',
                    lightcolor=CARD, darkcolor=CARD,
                    arrowcolor=MUTED, borderwidth=1)
        s.map('TMenubutton', background=[('active', BLUE_PALE)],
              bordercolor=[('focus', BLUE), ('active', BLUE)])

        # boxes
        box = dict(fieldbackground=CARD, bordercolor='#8a97a3', lightcolor=CARD,
                   darkcolor=CARD, padding=(px(6), px(4)), foreground=TEXT,
                   insertwidth=px(2))
        s.configure('TEntry', **box)
        s.map('TEntry', bordercolor=[('focus', BLUE)],
              lightcolor=[('focus', BLUE)], darkcolor=[('focus', BLUE)],
              fieldbackground=[('readonly', '#f3f5f7')])
        s.configure('Bad.TEntry', **dict(box, bordercolor=RED, lightcolor=RED,
                                         darkcolor=RED))
        s.map('Bad.TEntry', bordercolor=[('focus', RED)],
              lightcolor=[('focus', RED)], darkcolor=[('focus', RED)])
        s.configure('Changed.TEntry', **dict(box, fieldbackground=BLUE_PALE))
        s.map('Changed.TEntry', bordercolor=[('focus', BLUE)],
              lightcolor=[('focus', BLUE)], darkcolor=[('focus', BLUE)])
        s.configure('TCombobox', arrowsize=px(13), arrowcolor=TEXT,
                    background=CARD, **box)
        s.map('TCombobox', fieldbackground=[('readonly', CARD)],
              selectbackground=[('readonly', CARD)],
              selectforeground=[('readonly', TEXT)],
              foreground=[('disabled', '#7a8691')],
              bordercolor=[('focus', BLUE)], lightcolor=[('focus', BLUE)],
              darkcolor=[('focus', BLUE)])
        self.root.option_add('*TCombobox*Listbox.font', 'cc.body')
        self.root.option_add('*TCombobox*Listbox.background', CARD)
        self.root.option_add('*TCombobox*Listbox.foreground', TEXT)
        self.root.option_add('*TCombobox*Listbox.selectBackground', BLUE)
        self.root.option_add('*TCombobox*Listbox.selectForeground', 'white')
        s.configure('TCheckbutton', background=CARD, indicatorsize=px(14),
                    indicatormargin=(0, 0, px(8), 0), padding=(px(2), px(3)),
                    indicatorforeground='white', indicatorbackground=CARD,
                    upperbordercolor='#8a97a3', lowerbordercolor='#8a97a3')
        s.map('TCheckbutton', background=[('active', CARD)],
              indicatorbackground=[('selected', BLUE)],
              foreground=[('disabled', '#7a8691')])

        # tabs
        s.configure('TNotebook', background=BG, borderwidth=0,
                    tabmargins=(px(16), px(4), px(16), 0), bordercolor=LINE,
                    lightcolor=BG, darkcolor=BG)
        s.configure('TNotebook.Tab', background='#dfe6eb', foreground=MUTED,
                    font='cc.bold', padding=(px(20), px(8)), bordercolor=LINE,
                    lightcolor='#dfe6eb')
        s.map('TNotebook.Tab', background=[('selected', CARD),
              ('active', BLUE_PALE)], foreground=[('selected', BLUE),
              ('active', TEXT)], lightcolor=[('selected', CARD)],
              padding=[('selected', (px(20), px(8)))],
              expand=[('selected', (0, 0, 0, 0))])

        s.configure('TProgressbar', background=BLUE, troughcolor='#dbe2e8',
                    bordercolor='#dbe2e8', lightcolor=BLUE, darkcolor=BLUE,
                    thickness=px(12))
        for d in ('Vertical', 'Horizontal'):
            s.configure(d + '.TScrollbar', background='#b9c4cd',
                        troughcolor=BG, bordercolor=BG, lightcolor='#b9c4cd',
                        darkcolor='#b9c4cd', arrowcolor=TEXT,
                        arrowsize=px(13))
            s.map(d + '.TScrollbar', background=[('active', '#8f9da9'),
                  ('disabled', BG)], lightcolor=[('disabled', BG)],
                  darkcolor=[('disabled', BG)], arrowcolor=[('disabled', BG)])
        line = self.fonts['cc.body'][0].metrics('linespace')
        s.configure('Treeview', background=CARD, fieldbackground=CARD,
                    foreground=TEXT, rowheight=line + px(8), bordercolor=LINE)
        s.configure('Treeview.Heading', font='cc.bold', background='#e6ecf0',
                    foreground=TEXT, padding=(px(6), px(5)), relief='flat')
        s.map('Treeview', background=[('selected', BLUE)],
              foreground=[('selected', 'white')])
        s.configure('TSeparator', background=LINE)


def open_path(path):
    """Open a file, folder or web page in the usual program for it. Returns
    False if that did not work."""

    try:
        if path.startswith('http'):
            import webbrowser
            return webbrowser.open(path)
        if sys.platform == 'win32':
            os.startfile(path)
        elif sys.platform == 'darwin':
            subprocess.Popen(['open', path])
        else:
            subprocess.Popen(['xdg-open', path], stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL)
        return True
    except OSError:
        return False
