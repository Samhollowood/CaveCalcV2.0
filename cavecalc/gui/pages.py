"""The three pages of the CaveCalc window: Inputs, Your data and Results."""

import contextlib
import io
import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import matplotlib
import numpy as np
import pandas as pd
from matplotlib.backends.backend_tkagg import (FigureCanvasTkAgg,
                                               NavigationToolbar2Tk)
from matplotlib.figure import Figure

import cavecalc.cda as cda
from cavecalc.analyse import Evaluate
from cavecalc.gui import theme as th
from cavecalc.gui.drawing import CavePicture
from cavecalc.gui.layout import CARDS, HIDDEN, INPUTS, TOLERANCES
from cavecalc.gui.tooltips import TOOLTIPS
from cavecalc.gui.widgets import (AutoScrollbar, Card, Help, More, Row,
                                  ScrollArea, plain, wrap)
from cavecalc.setter import NameSwitcher

EXAMPLE_DATA = "Age,d13C,d18O,MgCa\n500,-10,-7.5,0.3\n1000,-5,-7.5,1.2\n" \
               "1500,-7.5,-8,0.7\n"
TEMPLATE = "Age,d13C,d18O,d44Ca,DCP,MgCa,SrCa,BaCa,UCa\n"

ns = NameSwitcher()


def title_of(name):
    """The label of an input."""

    return INPUTS[name][0] if name in INPUTS else ns(name)


def units_of(name):
    """The units of an input."""

    return INPUTS[name][1] if name in INPUTS else ''


class InputsPage(ttk.Frame):
    """The inputs, in the order that the water meets them."""

    def __init__(self, master, app):
        super().__init__(master, style='Page.TFrame')
        self.app, self.theme = app, app.theme
        px = self.theme.px
        self.rows = {}
        self.columns_now = None

        bar = ttk.Frame(self, style='Page.TFrame')
        bar.pack(fill='x', padx=px(20), pady=(px(14), px(4)))
        buttons = ttk.Frame(bar, style='Page.TFrame')
        buttons.pack(side='right', anchor='n')
        self.example = ttk.Menubutton(buttons, text='Try an example')
        self.example.pack(side='left', padx=(px(12), px(8)))
        self.example['menu'] = app.example_menu(self.example)
        ttk.Button(buttons, text='Start again', command=app.reset).pack(
            side='left')
        intro = ttk.Label(bar, style='Page.TLabel', text="Fill in what you "
            "know about your cave, and leave the rest as it is. To compare "
            "conditions, type several values with spaces between them, such as "
            "5000 10000 20000. Rest the mouse on a name for help.")
        intro.pack(side='left', fill='x', expand=True)
        wrap(intro)

        self.scroll = ScrollArea(self, self.theme)
        self.scroll.pack(fill='both', expand=True)
        page = self.scroll.inner
        self.picture = CavePicture(page, self.theme)
        self.area = ttk.Frame(page, style='Page.TFrame')
        self.cards, self.groups = [], []
        listed = set(HIDDEN) | set(TOLERANCES)
        for c in CARDS:
            listed.update(c['main'], *[g[2] for g in c['more']])
        for n, c in enumerate(CARDS, 1):
            more = [list(g) for g in c['more']]
            if c is CARDS[-1]:      # inputs that are not in layout.py yet
                more[-1][2] = more[-1][2] + [k for k in app.usual
                                             if k not in listed]
            self._add_card(n, c, more)
        page.bind('<Configure>', self._arrange, add='+')
        self.theme.listeners.append(self._resized)

    def _add_card(self, n, c, more):
        card = Card(self.area, self.theme, c['title'], c['text'], n,
                    c['colour'])
        self._fill(card.body, c['main'])
        for title, text, names in more:
            g = More(card.body, self.theme, title, on_open=self.scroll.show)
            g.grid(row=900 + len(self.groups), column=0, columnspan=4,
                   sticky='ew')
            first = 0
            if text:
                l = ttk.Label(g.body, text=text, style='CardMuted.TLabel')
                l.grid(row=0, column=0, columnspan=4, sticky='ew')
                wrap(l)
                first = 1
            g.rows = self._fill(g.body, names, first)
            self.groups.append(g)
        self.cards.append(card)

    def _fill(self, parent, names, first=0):
        """Add a row for each input."""

        made = []
        for i, k in enumerate(names):
            row = Row(parent, first + 3 * i, k, title_of(k), units_of(k),
                      self.app.vars[k], self.app.usual[k], TOOLTIPS.get(k, ''),
                      self.theme, on_focus=self._focused)
            self.rows[k] = row
            made.append(row)
            if k == 'atm_d18O':
                row.extra2 = ttk.Button(parent, text='VSMOW to VPDB…',
                    style='Link.TButton', command=self.app.show_vpdb)
                row.extra2.grid(row=first + 3 * i + 2, column=0, columnspan=4,
                                sticky='w')
        return made

    def _focused(self, row):
        """Scroll to a box when the Tab key reaches it."""

        self.scroll.show(row.box)

    def _resized(self):
        self.columns_now = None
        self.picture.configure(width=self.theme.px(190),
                               height=self.theme.px(470))
        self._arrange()

    def _arrange(self, event=None):
        """Put the cards in two columns, or one if the window is narrow."""

        px = self.theme.px
        width = self.scroll.canvas.winfo_width()
        if width < 50:
            return
        picture = width > px(1040)
        columns = 2 if width - (px(210) if picture else 0) > px(900) else 1
        if (columns, picture) == self.columns_now:
            return
        self.columns_now = (columns, picture)
        if picture:
            self.picture.pack(side='left', anchor='n', padx=(px(20), 0),
                              pady=px(10))
        else:
            self.picture.pack_forget()
        self.area.pack_forget()
        self.area.pack(side='left', fill='both', expand=True, padx=px(14),
                       pady=px(4))
        for w in self.area.winfo_children():
            if w not in self.cards:
                w.grid_forget()
        for i, card in enumerate(self.cards):
            # with two columns: soil and bedrock on the left, cave and
            # speleothem on the right
            card.pack_forget()
            card.grid_forget()
        if not hasattr(self, 'sides'):
            self.sides = [ttk.Frame(self.area, style='Page.TFrame')
                          for i in range(2)]
        for i in range(2):
            self.area.columnconfigure(i, weight=0, uniform='')
            self.sides[i].grid_forget()
        for i in range(columns):
            self.area.columnconfigure(i, weight=1, uniform='side')
            self.sides[i].grid(row=0, column=i, sticky='new')
        for i, card in enumerate(self.cards):
            side = self.sides[i // 2 if columns == 2 else 0]
            card.pack(in_=side, fill='x', padx=px(6), pady=px(6))
            card.lift()

    def check(self):
        """Check every box. Returns the rows that need fixing."""

        bad = [r for r in self.rows.values() if not r.check()]
        for g in self.groups:
            g.relabel()
        return bad

    def go_to(self, row):
        """Show a row, opening the group it is in."""

        for g in self.groups:
            if row in g.rows and not g.is_open:
                g.toggle()
        self.update_idletasks()
        row.box.focus_set()
        self.scroll.show(row.box)


class DataPage(ttk.Frame):
    """Measured data for the Carbonate Data Analyser (CDA)."""

    def __init__(self, master, app):
        super().__init__(master, style='Page.TFrame')
        self.app, self.theme = app, app.theme
        px = self.theme.px
        self.data = None        # the measured data, once it has been read
        self.problem = ''
        self.rows = {}

        self.scroll = ScrollArea(self, self.theme)
        self.scroll.pack(fill='both', expand=True)
        page = self.scroll.inner
        top = ttk.Frame(page, style='Page.TFrame')
        top.pack(fill='x', padx=px(20), pady=(px(14), px(4)))
        l = ttk.Label(top, style='Page.TLabel', text="This page is optional. "
            "Add your own speleothem measurements, and the Carbonate Data "
            "Analyser (CDA) will find which of the conditions you test could "
            "explain them.")
        l.pack(fill='x')
        wrap(l)

        # the file
        card = Card(page, self.theme, 'Your measurements', 'A .csv file with '
                    'one row per age, and a column for each thing you '
                    'measured. Leave gaps blank.', 1)
        card.pack(fill='x', padx=px(20), pady=px(6))
        f = ttk.Frame(card.body)
        f.grid(row=0, column=0, sticky='ew')
        f.columnconfigure(0, weight=1)
        e = ttk.Entry(f, textvariable=app.data_file, font='cc.body')
        e.grid(row=0, column=0, sticky='ew', padx=(0, px(8)))
        ttk.Button(f, text='Choose file…', command=self.choose).grid(
            row=0, column=1)
        self.remove = ttk.Button(f, text='Remove', command=lambda:
                                 app.data_file.set(''))
        self.remove.grid(row=0, column=2, padx=(px(8), 0))
        links = ttk.Frame(card.body)
        links.grid(row=1, column=0, sticky='w', pady=(px(6), 0))
        ttk.Button(links, text='Make a blank file to fill in…',
                   style='Link.TButton', command=self.make_template).pack(
                   side='left')
        ttk.Button(links, text='Use example data', style='Link.TButton',
                   command=app.example_cda).pack(side='left', padx=px(12))
        self.status = ttk.Label(card.body, style='Good.TLabel')
        self.status.grid(row=2, column=0, sticky='ew', pady=(px(8), 0))
        wrap(self.status)
        self.table = ttk.Treeview(card.body, show='headings', height=5,
                                  selectmode='none')
        app.data_file.trace_add('write', lambda *a: self.read())

        # tolerances
        self.card2 = Card(page, self.theme, 'How close is close enough?',
                          'A model matches when it is within this distance of '
                          'every measurement at that age. Set these to suit '
                          'your data.', 2)
        self.card2.body.columnconfigure(0, weight=0)
        self.card2.body.columnconfigure(3, weight=1)
        for i, k in enumerate(TOLERANCES):
            row = Row(self.card2.body, 2 * i, k, title_of(k), units_of(k),
                      app.vars[k], app.usual[k], 'The largest difference '
                      'allowed between the model and your measurement.',
                      self.theme, on_focus=lambda r: self.scroll.show(r.box))
            row.extra.grid_remove()
            row.seen = ttk.Label(self.card2.body, style='CardMuted.TLabel')
            row.seen.grid(row=2 * i, column=3, sticky='w', padx=px(10))
            self.rows[k] = row

        # things to check
        self.card3 = Card(page, self.theme, 'Before you run', '', 3)
        self.notes = ttk.Frame(self.card3.body)
        self.notes.grid(row=0, column=0, sticky='ew')
        self.read()

    @staticmethod
    def proxy(name):
        """The simplified column name that goes with a tolerance."""

        return name.replace('tolerance_', '').lower()

    def choose(self):
        """Choose the file of measurements."""

        f = filedialog.askopenfilename(parent=self, title='Your measurements',
            filetypes=[('CSV files', '*.csv'), ('All files', '*')])
        if f:
            self.app.data_file.set(os.path.normpath(f))

    def make_template(self):
        """Save a file with the right columns, and open it."""

        f = filedialog.asksaveasfilename(parent=self, initialfile='my_data.csv',
            defaultextension='.csv', filetypes=[('CSV files', '*.csv')],
            title='Save a blank file to fill in')
        if not f:
            return
        with open(f, 'w', encoding='utf-8', newline='') as out:
            out.write(TEMPLATE)
        th.open_path(f)
        messagebox.showinfo('Blank file made', 'Add your measurements to this '
            'file, and save it as a .csv file:\n\n' + os.path.normpath(f) +
            '\n\nUse ‰ VPDB for d13C and d18O, % for DCP, and mmol/mol for '
            'trace elements. Delete any columns you don\'t need. Then click '
            'Choose file to add it.', parent=self)

    def read(self):
        """Read the file, and show what is in it."""

        px = self.theme.px
        path = self.app.data_file.get().strip()
        self.data, self.problem = None, ''
        if path:
            try:
                self.data = cda.read_measured_data(os.path.abspath(path))
            except FileNotFoundError:
                self.problem = 'There is no file with this name. Click Choose ' \
                               'file to find it.'
            except Exception as e:
                self.problem = str(e).replace('CDA: ', '').split('\n')[0]
                self.problem = self.problem[:1].upper() + self.problem[1:]

        found = [] if self.data is None else [k for k in TOLERANCES
            if cda.find_column(self.data, self.proxy(k)) is not None]
        self.found = found
        if self.data is not None:
            n = len(self.data)
            self.status.configure(style='Good.TLabel', text='✓  %i age%s, with '
                '%s' % (n, '' if n == 1 else 's',
                        ', '.join(title_of(k) for k in found)))
            self._fill_table()
            self.table.grid(row=3, column=0, sticky='ew', pady=(px(8), 0))
        else:
            self.status.configure(style='Error.TLabel' if path else
                'CardMuted.TLabel', text=('⚠ ' + self.problem) if path else
                'No file chosen, so the models will run without the CDA.')
            self.table.grid_forget()
        self.remove.state(['!disabled' if path else 'disabled'])

        for k, row in self.rows.items():
            widgets = [row.label, row.box, row.seen]
            widgets += [w for w in self.card2.body.grid_slaves(
                row=int(row.box.grid_info().get('row', 0) or 0), column=2)] \
                if row.box.grid_info() else getattr(row, 'hidden', [])
            if k in found:
                for w in widgets + getattr(row, 'hidden', []):
                    w.grid()
                values = self.data[cda.find_column(self.data, self.proxy(k))]
                row.seen.configure(text='Your data: %s to %s' % (
                    plain(float(values.min())), plain(float(values.max())))
                    if values.notna().any() else 'Your data: blank')
            else:
                row.hidden = widgets
                for w in widgets:
                    w.grid_remove()
        for card in (self.card2, self.card3):
            if self.data is not None:
                card.pack(fill='x', padx=px(20), pady=px(6))
            else:
                card.pack_forget()
        self.app.changed()

    def _fill_table(self):
        """Show the measurements."""

        t = self.table
        t.delete(*t.get_children())
        names = {cda.find_column(self.data, 'age'): 'Age'}
        for k in self.found:
            names[cda.find_column(self.data, self.proxy(k))] = \
                '%s (%s)' % (title_of(k), units_of(k))
        t.configure(columns=list(names), height=min(max(len(self.data), 2), 7))
        for c, text in names.items():
            t.heading(c, text=text, anchor='w')
            t.column(c, width=self.theme.px(110), anchor='w')
        for _, r in self.data.head(200).iterrows():
            t.insert('', 'end', values=['' if pd.isna(r[c]) else plain(r[c])
                                        for c in names])

    def check(self):
        """Check the tolerances, and list anything that looks wrong. Returns
        the rows that need fixing."""

        bad = []
        for k, row in self.rows.items():
            fine = row.check()
            if fine and len(row.values) > 1:
                row.error = 'Use one tolerance for each measurement.'
                row.message.configure(text='⚠ ' + row.error,
                                      style='Error.TLabel')
                row.message.grid()
                fine = False
            if k not in getattr(self, 'found', []):
                row.message.grid_remove()
            elif not fine:
                bad.append(row)
        if self.data is not None:
            self._notes()
        return bad

    def _notes(self):
        """List what will be tested, and likely reasons for no matches."""

        for w in self.notes.winfo_children():
            w.destroy()
        px, rows = self.theme.px, self.app.inputs.rows
        value = lambda k: rows[k].values if k in rows else []
        notes = []
        tested = [k for k, r in rows.items() if len(r.values) > 1]
        if tested:
            notes.append(('ok', 'You are testing several values of: %s.' %
                          ', '.join(title_of(k) for k in tested)))
        else:
            notes.append(('warn', 'You are only testing one set of conditions. '
                'Go to Inputs, and type several values in the boxes you want '
                'to test.'))
        if 'tolerance_d18O' in self.found:
            shown = ', '.join(plain(v) for v in value('atm_d18O')[:4])
            notes.append(('info', 'Your rainfall δ¹⁸O is %s. It needs to be in '
                'VPDB, like your measurements. CaveCalc does not convert it.'
                % (shown or 'blank')))
        for k, metal in [('tolerance_MgCa', 'Mg'), ('tolerance_SrCa', 'Sr'),
                         ('tolerance_BaCa', 'Ba'), ('tolerance_UCa', 'U')]:
            rock, soil = 'bedrock_%sCa' % metal, 'soil_%s' % metal
            dolomite = metal == 'Mg' and 'Dolomite' in value('bedrock_mineral')
            if k in self.found and not dolomite and not any(
                    v for v in value(rock) + value(soil)):
                notes.append(('warn', 'You measured %s/Ca, but the bedrock '
                    '%s/Ca is 0. Set it on the Inputs page, or nothing can '
                    'match.' % (metal, metal)))
        if 'tolerance_d44Ca' in self.found and not any(value('bedrock_d44Ca')):
            notes.append(('info', 'You measured δ⁴⁴Ca, and the bedrock δ⁴⁴Ca '
                'is 0. Change it on the Inputs page if yours is different.'))
        for kind, text in notes:
            f = ttk.Frame(self.notes)
            f.pack(fill='x', pady=px(2))
            mark, style = {'ok': ('✓', 'Good.TLabel'), 'warn': ('⚠',
                'Error.TLabel'), 'info': ('•', 'CardBold.TLabel')}[kind]
            ttk.Label(f, text=mark, style=style, width=3).pack(side='left',
                                                               anchor='n')
            l = ttk.Label(f, text=text, style='Card.TLabel')
            l.pack(side='left', fill='x', expand=True)
            wrap(l)


STEPS = ['Carbonate only', 'All steps', 'All steps except the soil water',
         'After the bedrock dissolves', 'The last step']


class ResultsPage(ttk.Frame):
    """A graph of the results, the CDA matches, and buttons for the files."""

    def __init__(self, master, theme):
        super().__init__(master, style='Page.TFrame')
        self.theme = theme
        px = theme.px
        self.e = None           # the models, as an Evaluate object
        self.folders = []
        self.names = {}         # graph menu text: name in the results

        self.top = ttk.Frame(self, style='Page.TFrame')
        self.top.pack(fill='x', padx=px(20), pady=(px(14), px(6)))
        buttons = ttk.Frame(self.top, style='Page.TFrame')
        buttons.pack(side='right', anchor='n')
        self.open_table = ttk.Button(buttons, text='Open the table',
                                     command=self._open_table)
        self.open_table.pack(side='left', padx=(px(12), px(8)))
        Help(self.open_table, 'Opens settings_results.csv, with every input '
             'and output. It usually opens in Excel.', theme)
        self.open_folder = ttk.Button(buttons, text='Open the folder',
            command=lambda: th.open_path(self.folders[-1]))
        self.open_folder.pack(side='left', padx=(0, px(8)))
        self.menu_button = ttk.Menubutton(buttons, text='More')
        self.menu_button.pack(side='left')
        m = tk.Menu(self.menu_button, tearoff=0, font='cc.body')
        m.add_command(label='Open earlier results…', command=self.choose)
        m.add_command(label='Add more results to the graph…',
                      command=lambda: self.choose(add=True))
        m.add_separator()
        m.add_command(label='Save as .csv files, one per output…',
                      command=self._save_csvs)
        m.add_command(label='Save for MATLAB (.mat)…', command=self._save_mat)
        self.menu = self.menu_button['menu'] = m
        self.menu = m
        self.summary = ttk.Label(self.top, style='Page.TLabel')
        self.summary.pack(side='left', fill='x', expand=True)
        wrap(self.summary)

        self.empty = ttk.Frame(self, style='Page.TFrame')
        ttk.Label(self.empty, text='No results yet', style='PageH2.TLabel'
                  ).pack(pady=(px(90), px(6)))
        ttk.Label(self.empty, text='Run some models, and your graph will '
                  'appear here.', style='Page.TLabel').pack()
        ttk.Button(self.empty, text='Open earlier results…',
                   command=self.choose).pack(pady=px(16))

        self.tabs = ttk.Notebook(self)
        self._make_graph_tab()
        self._make_cda_tabs()
        self.show_empty()

    # Showing and loading

    def show_empty(self):
        """Nothing to show yet."""

        self.tabs.pack_forget()
        self.empty.pack(fill='both', expand=True)
        for b in (self.open_table, self.open_folder):
            b.state(['disabled'])
        for i in (1, 3, 4):
            self.menu.entryconfigure(i, state='disabled')

    def choose(self, add=False):
        """Ask for a folder of results, and show them."""

        d = filedialog.askdirectory(parent=self, title='Choose the output '
                                    'folder of a run')
        if d:
            self.load(os.path.normpath(d), add=add)

    def load(self, folder, add=False, message=None):
        """Show the results in a folder. Returns True if that worked.

        Args:
            folder: The output folder of a run.
            add: If True, keep the results already shown too.
            message: What to say above the graph.
        """

        folder = os.path.abspath(folder)
        if os.path.basename(folder) == 'CDA_Results':
            folder = os.path.dirname(folder)
        if not os.path.isfile(os.path.join(folder, 'results.pkl')):
            messagebox.showerror('No results here', 'There are no CaveCalc '
                'results in:\n%s\n\nChoose the output folder of a run. It '
                'contains settings_results.csv and results.pkl.' % folder,
                parent=self)
            return False
        if add and folder in self.folders:
            return True
        e = self.e if add and self.e else Evaluate()
        with contextlib.redirect_stdout(io.StringIO()):
            e.load_data(folder)
        self.e = e
        self.folders = (self.folders if add else []) + [folder]
        self.results = e.model_results
        self.settings = e.model_settings

        n = len(self.results)
        self.summary.configure(text=message or '%i model%s from %s' % (
            n, '' if n == 1 else 's', ' and '.join(self.folders)))
        self.empty.pack_forget()
        self.tabs.pack(fill='both', expand=True, padx=self.theme.px(4))
        for b in (self.open_table, self.open_folder):
            b.state(['!disabled'])
        for i in (1, 3, 4):
            self.menu.entryconfigure(i, state='normal')
        self._fill_menus()
        self.draw()
        self._load_cda(folder)
        self.tabs.select(self.graph_tab)
        self.after(300, self.canvas.draw)   # once the page has settled
        return True

    # The graph

    def _make_graph_tab(self):
        px = self.theme.px
        tab = self.graph_tab = ttk.Frame(self.tabs, padding=px(14))
        self.tabs.add(tab, text='Graph')
        tab.columnconfigure(1, weight=1)
        tab.rowconfigure(0, weight=1)
        left = ttk.Frame(tab)
        left.grid(row=0, column=0, sticky='n', padx=(0, px(14)))
        self.y, self.x = tk.StringVar(self), tk.StringVar(self)
        self.by, self.steps = tk.StringVar(self), tk.StringVar(self, STEPS[0])
        self.menus = {}
        for text, var, key in [('Up the side', self.y, 'y'),
                ('Along the bottom', self.x, 'x'),
                ('A colour for each', self.by, 'by'),
                ('Show', self.steps, 'steps')]:
            ttk.Label(left, text=text, style='CardBold.TLabel').pack(
                anchor='w', pady=(0, px(2)))
            b = ttk.Combobox(left, textvariable=var, state='readonly', width=29,
                             font='cc.body', height=18)
            b.pack(anchor='w', pady=(0, px(12)))
            b.bind('<<ComboboxSelected>>', self._picked)
            self.menus[key] = b
        self.menus['steps'].configure(values=STEPS)
        self.hint = ttk.Label(left, style='CardMuted.TLabel',
                              wraplength=px(230), justify='left')
        self.hint.pack(anchor='w')

        right = ttk.Frame(tab)
        right.grid(row=0, column=1, sticky='nsew')
        self.figure = Figure(figsize=(6, 4.5), dpi=100)
        self.figure.set_layout_engine('constrained')
        self.canvas = FigureCanvasTkAgg(self.figure, master=right)
        bar = NavigationToolbar2Tk(self.canvas, right, pack_toolbar=False)
        bar.update()
        for w in [bar] + list(bar.winfo_children()):
            try:
                w.configure(background=th.CARD)
            except tk.TclError:
                pass
        bar.configure(borderwidth=0)
        bar.pack(side='bottom', fill='x')
        self.canvas.get_tk_widget().configure(highlightthickness=0, bd=0)
        self.canvas.get_tk_widget().pack(fill='both', expand=True)

    def _fill_menus(self):
        """List what can be plotted, with the most useful things first."""

        columns = list(self.results[0])
        minerals = sorted({s['precipitate_mineralogy'] for s in self.settings},
                          reverse=True)
        names = {}
        for m in minerals:
            tail = '' if len(minerals) == 1 else ' (%s)' % m.lower()
            for text, c in [('Carbonate δ¹³C (‰)', 'd13C_'),
                            ('Carbonate δ¹⁸O (‰)', 'd18O_'),
                            ('Carbonate δ⁴⁴Ca (‰)', 'd44Ca_')]:
                names[text.replace(' (‰)', tail + ' (‰)')] = c + m
            for t in ('Mg', 'Sr', 'Ba', 'U'):
                names['Carbonate %s/Ca%s (mol/mol)' % (t, tail)] = \
                    '%s/Ca(mol/mol)_%s' % (t, m)
        names.update({
            'DCP (%)': 'DCP',
            'Fraction of Ca left, f_ca': 'f_ca',
            'Water pH': 'pH',
            'Water Ca (mol/kg)': 'Ca(mol/kgw)',
            'Water δ¹³C (‰)': 'd13C',
            'Water δ¹⁸O (‰)': 'd18O',
            'Saturation index of calcite': 'si_Calcite',
            'Saturation index of aragonite': 'si_Aragonite'})
        names = {k: c for k, c in names.items() if c in columns}
        used = set(names.values())
        rest = sorted((c for c in columns if c not in used and
                       c != 'step_desc'), key=str.lower)
        self.names = dict(names, **{c: c for c in rest})
        values = list(names) + ['── Everything else ──'] + rest
        self.menus['x'].configure(values=values)
        self.menus['y'].configure(values=values)
        if self.y.get() not in self.names:
            self.y.set(values[0])
        if self.x.get() not in self.names:
            self.x.set('Fraction of Ca left, f_ca')

        varied = []
        for k in self.settings[0]:
            if k in HIDDEN or k in TOLERANCES:
                continue
            if len({str(s.get(k)) for s in self.settings}) > 1:
                varied.append(k)
        self.varied = {title_of(k): k for k in varied}
        options = list(self.varied) + ['Nothing (one colour)']
        self.menus['by'].configure(values=options)
        if self.by.get() not in options:
            self.by.set(options[0])

        mineral = self.settings[0]['precipitate_mineralogy']
        dry = not any('precip' in d for r in self.results
                      for d in r['step_desc'])
        if dry and self.steps.get() == STEPS[0]:
            self.steps.set(STEPS[1])
            self.y.set('Water pH')
            self.x.set('Water Ca (mol/kg)')

    def _picked(self, event=None):
        event.widget.selection_clear()
        for var, other in ((self.x, 'Fraction of Ca left, f_ca'),
                           (self.y, list(self.names)[0])):
            if var.get() not in self.names:     # the dividing line
                var.set(other)
        self.draw()

    def _chosen_steps(self, result):
        """The positions of the steps to plot from one model."""

        steps = result['step_desc']
        n = len(steps)
        which = STEPS.index(self.steps.get())
        if which == 0:
            return [i for i, d in enumerate(steps) if 'precip' in d]
        return [range(n), range(1, n), [1] if n > 1 else [],
                [n - 1]][which - 1]

    def draw(self):
        """Draw the graph that has been chosen."""

        f = self.figure
        f.clear()
        size = self.theme.fonts['cc.body'][0].cget('size')
        family = [n for n in (self.theme.family, 'Segoe UI', 'Helvetica Neue',
                              'Arial') if n in matplotlib.font_manager
                  .get_font_names()] + ['DejaVu Sans']
        xc, yc = self.names[self.x.get()], self.names[self.y.get()]
        by = self.varied.get(self.by.get())
        number = lambda v: np.nan if v is None or isinstance(v, str) else v
        with matplotlib.rc_context({'font.family': family}):
            ax = f.add_subplot()
            groups, points, drawn = {}, self.steps.get() in STEPS[3:], False
            values = [s[by] if by else None for s in self.settings]
            kinds = sorted(set(map(str, values)), key=self._order)
            colours = self._colours(kinds)
            for r, v in zip(self.results, values):
                keep = self._chosen_steps(r)
                xs = [number(r[xc][i]) for i in keep] if xc in r else []
                ys = [number(r[yc][i]) for i in keep] if yc in r else []
                if not any(a == a and b == b for a, b in zip(xs, ys)):
                    continue
                drawn = True
                label = None if str(v) in groups or not by else \
                    plain(v) if not isinstance(v, str) else v
                groups[str(v)] = True
                ax.plot(xs, ys, 'o' if points or len(xs) == 1 else '-',
                        color=colours[str(v)], lw=2, ms=6, label=label)
            # the same size as the rest of the window
            fs = size * (0.72 if sys.platform == 'darwin' else 0.96)
            ax.set_xlabel(self.x.get(), fontsize=fs, color=th.TEXT)
            ax.set_ylabel(self.y.get(), fontsize=fs, color=th.TEXT)
            ax.tick_params(labelsize=fs * .92, colors=th.MUTED, length=3)
            ax.grid(color='#e5eaee', lw=.8)
            ax.set_axisbelow(True)
            for s in ('top', 'right'):
                ax.spines[s].set_visible(False)
            for s in ('left', 'bottom'):
                ax.spines[s].set_color('#98a5b1')
            if by and drawn:
                title = '%s%s' % (self.by.get(), ' (%s)' % units_of(by)
                                  if units_of(by) else '')
                handles, labels = ax.get_legend_handles_labels()
                order = sorted(range(len(labels)),
                               key=lambda i: self._order(labels[i]))
                ax.legend([handles[i] for i in order], [labels[i] for i in
                          order], title=title, fontsize=fs * .9, frameon=False,
                          title_fontsize=fs * .9, loc='center left',
                          bbox_to_anchor=(1.01, .5), alignment='left',
                          ncols=1 if len(labels) <= 20 else 2)
            if not drawn:
                ax.text(.5, .5, 'There is nothing to show for this choice',
                        ha='center', transform=ax.transAxes, fontsize=fs,
                        color=th.MUTED)
        hint = {'Fraction of Ca left, f_ca': '1 is water that has just '
                'dissolved the bedrock. It gets smaller as carbonate forms.'}
        self.hint.configure(text=hint.get(self.x.get(), ''))
        self.canvas.draw_idle()

    @staticmethod
    def _order(v):
        """Put numbers in order, then words."""

        try:
            return (0, float(v), '')
        except ValueError:
            return (1, 0, v)

    @staticmethod
    def _colours(kinds):
        """A colour for each value: light to dark for numbers, and different
        colours for words. Both can be told apart if you are colour blind."""

        if len(kinds) == 1:
            return {kinds[0]: th.BLUE}
        if all(ResultsPage._order(k)[0] == 0 for k in kinds):
            scale = matplotlib.colormaps['viridis']
            return {k: scale(0.85 - 0.85 * i / (len(kinds) - 1))
                    for i, k in enumerate(kinds)}
        set_ = ['#0072B2', '#D55E00', '#009E73', '#CC79A7', '#56B4E9',
                '#E69F00', '#1c2733']
        return {k: set_[i % len(set_)] for i, k in enumerate(kinds)}

    # CDA

    def _make_cda_tabs(self):
        px = self.theme.px
        self.match_tab = ttk.Frame(self.tabs, padding=px(14))
        self.match_text = ttk.Label(self.match_tab, style='Card.TLabel')
        self.match_text.pack(fill='x', pady=(0, px(10)))
        wrap(self.match_text)
        b = ttk.Frame(self.match_tab)
        b.pack(side='bottom', fill='x', pady=(px(10), 0))
        ttk.Button(b, text='Open all the matches', command=lambda: th.open_path(
            os.path.join(self.folders[-1], 'CDA_Results', 'Matches.csv'))
            ).pack(side='left')
        self.match_button = b
        box = ttk.Frame(self.match_tab)
        box.pack(fill='both', expand=True)
        self.match_table = ttk.Treeview(box, show='headings',
                                        selectmode='browse')
        sx = AutoScrollbar(box, orient='horizontal',
                           command=self.match_table.xview)
        sy = AutoScrollbar(box, orient='vertical',
                           command=self.match_table.yview)
        self.match_table.configure(xscrollcommand=sx.set, yscrollcommand=sy.set)
        box.rowconfigure(0, weight=1)
        box.columnconfigure(0, weight=1)
        self.match_table.grid(row=0, column=0, sticky='nsew')
        sy.grid(row=0, column=1, sticky='ns')
        sx.grid(row=1, column=0, sticky='ew')

        self.figure_tab = ttk.Frame(self.tabs, padding=px(14))
        bar = ttk.Frame(self.figure_tab)
        bar.pack(fill='x', pady=(0, px(8)))
        ttk.Label(bar, text='Figure', style='CardBold.TLabel').pack(side='left')
        self.picture_name = tk.StringVar(self)
        self.pictures = {'Model and measured data': 'model_data_comparison',
                         'CO₂ conditions': 'CO2_processes',
                         'Bedrock and flow path': 'flow_path_controls'}
        c = ttk.Combobox(bar, textvariable=self.picture_name, state='readonly',
                         values=list(self.pictures), width=28, font='cc.body')
        c.pack(side='left', padx=px(10))
        c.bind('<<ComboboxSelected>>', lambda e: (c.selection_clear(),
                                                  self._show_picture(True)))
        ttk.Button(bar, text='Open full size', command=lambda: th.open_path(
            self._picture_path())).pack(side='left')
        self.picture_area = ScrollArea(self.figure_tab, self.theme, 'TFrame')
        self.picture_area.pack(fill='both', expand=True)
        self.picture = tk.Label(self.picture_area.inner, bg=th.CARD)
        self.picture.pack()
        self.picture_area.bind('<Configure>', lambda e: self._show_picture())
        self.loaded_picture = None

    def _load_cda(self, folder):
        """Add the CDA tabs, if these results have them."""

        for t in (self.match_tab, self.figure_tab):
            if str(t) in self.tabs.tabs():
                self.tabs.forget(t)
        d = os.path.join(folder, 'CDA_Results')
        self.matches = None
        if not self.settings[-1].get('user_filepath') or \
                not os.path.isfile(os.path.join(d, 'Measured_data.csv')):
            return
        data = pd.read_csv(os.path.join(d, 'Measured_data.csv'))
        ages = data[cda.find_column(data, 'age')].drop_duplicates()
        path = os.path.join(d, 'Matches.csv')
        m = pd.read_csv(path) if os.path.isfile(path) else None
        if m is not None and not len(m):
            m = None
        self.matches = m
        self.tabs.add(self.match_tab, text='Matches')
        t = self.match_table
        t.delete(*t.get_children())
        varied = [] if m is None else [k for k in self.varied.values()
                                       if k in m.columns]
        shown = varied + (['f_ca'] if m is not None else [])
        t.configure(columns=['age', 'n'] + shown)
        heads = ['Age', 'Matches'] + [
            (title_of(k) + (' (%s)' % units_of(k) if units_of(k) else ''))
            if k != 'f_ca' else 'Fraction of Ca left' for k in shown]
        for c, h in zip(t['columns'], heads):
            t.heading(c, text=h, anchor='w')
            t.column(c, anchor='w', stretch=False, width=max(
                self.theme.px(90), self.theme.fonts['cc.bold'][0].measure(h)
                + self.theme.px(24)))
        matched = 0
        for age in ages:
            rows = m[m['Age'] == age] if m is not None else []
            matched += bool(len(rows))
            t.insert('', 'end', values=[plain(float(age)) if isinstance(
                age, (int, float, np.number)) else age, len(rows) or 'None'] +
                [self._span(rows[k]) if len(rows) else '' for k in shown])
        if m is None:
            self.match_text.configure(text='No matches. None of the conditions '
                'you tested are close enough to your measurements. Try a wider '
                'range of values on the Inputs page, or larger tolerances on '
                'the Your data page.')
            self.match_button.pack_forget()
        else:
            self.match_text.configure(text='%i match%s, for %i of your %i ages. '
                'The table shows the conditions that matched at each age.' % (
                len(m), '' if len(m) == 1 else 'es', matched, len(ages)))
            self.match_button.pack(side='bottom', fill='x',
                                   before=self.match_table.master)
            if os.path.isfile(os.path.join(d, 'flow_path_controls.png')):
                self.tabs.add(self.figure_tab, text='Figures')
                self.loaded_picture = None
                self.picture_name.set(list(self.pictures)[0])

    @staticmethod
    def _span(values):
        """Describe the matched values of one input: 5000, or 2000 to 8000."""

        kinds = sorted(set(values), key=ResultsPage._order)
        show = lambda v: '%.3g' % v if isinstance(v, float) and v != int(v) \
            else plain(v)
        if len(kinds) == 1:
            return show(kinds[0])
        if all(isinstance(v, (int, float, np.number)) for v in kinds):
            return '%s to %s' % (show(kinds[0]), show(kinds[-1]))
        return ', '.join(map(str, kinds))

    def _picture_path(self):
        return os.path.join(self.folders[-1], 'CDA_Results',
            self.pictures[self.picture_name.get()] + '.png')

    def _show_picture(self, new=False):
        """Show a CDA figure, as wide as the window."""

        if not self.folders or not self.picture_name.get():
            return
        w = self.picture_area.winfo_width() - self.theme.px(24)
        if w < 50:
            return
        from PIL import Image, ImageTk
        path = self._picture_path()
        if self.loaded_picture is None or self.loaded_picture[0] != path:
            if not os.path.isfile(path):
                return
            im = Image.open(path).convert('RGB')
            im.thumbnail((2400, 2400))
            self.loaded_picture = (path, im, None)
        im = self.loaded_picture[1]
        k = min(w / im.width, self.theme.px(1100) / im.width, 1)
        size = (max(int(im.width * k), 1), max(int(im.height * k), 1))
        if size == self.loaded_picture[2]:
            return
        self.loaded_picture = (path, im, size)
        self.photo = ImageTk.PhotoImage(im.resize(size, Image.LANCZOS),
                                        master=self.picture)
        self.picture.configure(image=self.photo)
        if new:
            self.picture_area.canvas.yview_moveto(0)

    # Files

    def _open_table(self):
        path = os.path.join(self.folders[-1], 'settings_results.csv')
        if not th.open_path(path):
            messagebox.showinfo('Your results', 'Your results are in:\n%s' %
                                path, parent=self)

    def _save_csvs(self):
        d = filedialog.askdirectory(parent=self, title='Where should the files '
                                    'go?')
        if d:
            self.e.save_csvs(d)
            messagebox.showinfo('Saved', 'Saved in:\n%s' % os.path.normpath(d),
                                parent=self)

    def _save_mat(self):
        f = filedialog.asksaveasfilename(parent=self, title='Save for MATLAB',
            defaultextension='.mat', initialfile='cavecalc_results.mat',
            filetypes=[('MATLAB files', '*.mat')])
        if f:
            self.e.save_all_mat(file=f)
            messagebox.showinfo('Saved', 'Saved as:\n%s' % os.path.normpath(f),
                                parent=self)
