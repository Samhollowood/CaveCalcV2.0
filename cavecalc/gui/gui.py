"""The CaveCalc window.

The command 'cavecalc' opens it. There are also scripts that open it, or only
the results part of it:
    cc_input_gui.py
    cc_output_gui.py

Files in this folder:
    gui.py       The window itself, its menus, and the bar that runs models
    pages.py     The Inputs, Your data and Results pages
    layout.py    Which inputs are shown, where, and with what label
    tooltips.py  The help for each input
    widgets.py   Boxes, cards and help notes
    theme.py     Colours, fonts and text size
    drawing.py   The cave picture
    runner.py    Runs the models in the background
    mapping.py   Longer names for the inputs, which scripts can also use
"""

import json
import math
import os
import time
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import cavecalc.data.types_and_limits as limits
from cavecalc.gui import theme as th
from cavecalc.gui.layout import HIDDEN, INPUTS, TOLERANCES
from cavecalc.gui.pages import (EXAMPLE_DATA, DataPage, InputsPage, ResultsPage,
                                title_of, units_of)
from cavecalc.gui.runner import Job
from cavecalc.gui.widgets import parse_values, plain, wrap
from cavecalc.setter import SettingsObject

GITHUB = 'https://github.com/Samhollowood/CaveCalcV2.0'
MANUAL = GITHUB + '/blob/main/CaveCalcV2_0_Manual.pdf'
SECONDS = 1.5       # a first guess at how long each model takes

EXAMPLES = {
    'Three amounts of soil CO₂': dict(
        soil_pCO2='5000 10000 20000', soil_d13C='-22', gas_volume='100',
        cave_pCO2='500', temperature='15'),
    'Closed to open bedrock dissolution': dict(
        gas_volume='0 10 50 200 500', soil_pCO2='10000', cave_pCO2='500',
        temperature='15'),
    'Trace elements in calcite': dict(
        bedrock_MgCa='20', bedrock_SrCa='0.3', bedrock_BaCa='0.01',
        soil_pCO2='10000', gas_volume='100', cave_pCO2='400 1000 3000',
        temperature='15'),
}
EXAMPLE_CDA = dict(
    soil_pCO2='5000 8000', soil_d13C='-18 -21', gas_volume='50 200',
    cave_pCO2='260', atm_d18O='-36', bedrock_MgCa='25 50',
    tolerance_d13C='0.5', tolerance_d18O='0.5', tolerance_MgCa='0.3')

th.sharp_text()     # this has to come before the first window opens


def start_folder():
    """The folder to save in: this one if possible, or the home folder."""

    here = os.getcwd()
    return here if os.access(here, os.W_OK) else os.path.expanduser('~')


class CCInputGUI(object):
    """The CaveCalc window."""

    def __init__(self, master):
        """Fill a window with the CaveCalc pages."""

        self.master = master
        self.theme = th.Theme(master)
        self.job = None
        self.waiting = None
        self.per_model = SECONDS
        self.last_output = None     # folder of the latest run
        px = self.theme.px

        master.title('CaveCalc')
        w = min(px(1240), master.winfo_screenwidth() - px(40))
        h = min(px(860), master.winfo_screenheight() - px(110))
        master.geometry('%ix%i+%i+%i' % (w, h, max((master.winfo_screenwidth()
            - w) // 2, 0), max((master.winfo_screenheight() - h) // 3, 0)))
        master.protocol('WM_DELETE_WINDOW', self.close)
        # the mouse wheel scrolls the page, and never changes a menu choice
        for e in ('<MouseWheel>', '<Button-4>', '<Button-5>'):
            master.unbind_class('TCombobox', e)

        self.theme.listeners.append(self._smallest)
        self._smallest()

        self._make_inputs()
        self._make_menus()
        self._make_header()
        self._make_footer()
        self.tabs = ttk.Notebook(master)
        self.tabs.pack(fill='both', expand=True)
        self.tabs.enable_traversal()
        self.data = None
        self.inputs = InputsPage(self.tabs, self)
        self.data = DataPage(self.tabs, self)
        self.results = ResultsPage(self.tabs, self.theme)
        for page, text in [(self.inputs, '1  Inputs'),
                           (self.data, '2  Your data (optional)'),
                           (self.results, '3  Results')]:
            self.tabs.add(page, text=text)
        for v in self.vars.values():
            v.trace_add('write', lambda *a: self.changed())
        self.folder.trace_add('write', lambda *a: self.changed())
        self.check()

    # Building the window

    def _smallest(self):
        """Stop the window from being made too small to use."""

        px, m = self.theme.px, self.master
        m.minsize(min(px(720), m.winfo_screenwidth() - 40),
                  min(px(480), m.winfo_screenheight() - 110))

    def _make_inputs(self):
        """Make a variable for every input, holding its usual value."""

        self.vars, self.usual = {}, {}
        for k, v in SettingsObject().dict().items():
            if k in HIDDEN:
                continue
            if type(getattr(limits, k)) is bool:
                self.vars[k] = tk.BooleanVar(self.master, v)
                self.usual[k] = v
            else:
                if k == 'database':
                    v = os.path.basename(v)
                v = '' if v is None else ' '.join(plain(v).split())
                self.vars[k] = tk.StringVar(self.master, v)
                self.usual[k] = v
        # called settings in scripts that open the window
        self.settings = self.vars
        self.data_file = tk.StringVar(self.master)
        self.folder = tk.StringVar(self.master, os.path.join(
            start_folder(), 'cavecalc_output'))

    def _make_menus(self):
        """Make the menu bar and the keyboard shortcuts."""

        root = self.master
        bar = tk.Menu(root)
        mac = root.tk.call('tk', 'windowingsystem') == 'aqua'
        if root.tk.call('tk', 'windowingsystem') == 'x11':
            bar.configure(bg=th.CARD, fg=th.TEXT, relief='flat', borderwidth=0,
                          activebackground=th.BLUE_PALE,
                          activeforeground=th.TEXT)
        key, name = ('Command', 'Cmd') if mac else ('Control', 'Ctrl')

        def menu(title, items):
            m = tk.Menu(bar, tearoff=0)
            for item in items:
                if item is None:
                    m.add_separator()
                    continue
                text, command, shortcut, event = (item + (None, None))[:4]
                m.add_command(label=text, command=command, accelerator='%s+%s' %
                              (name, shortcut) if shortcut else '')
                if event:
                    root.bind('<%s-%s>' % (key, event),
                              lambda e, c=command: (c(), 'break')[1])
            bar.add_cascade(label=title, menu=m)

        menu('File', [
            ('Open inputs…', self.open_inputs, 'O', 'o'),
            ('Save inputs…', self.save_inputs, 'S', 's'),
            ('Save as a Python script…', self.save_script), None,
            ('Open earlier results…', self.open_results), None,
            ('Close', self.close)])
        bar.add_cascade(label='Examples', menu=self.example_menu(bar))
        menu('View', [
            ('Larger text', lambda: self.theme.resize(1), '+', 'equal'),
            ('Smaller text', lambda: self.theme.resize(-1), '-', 'minus'),
            ('Normal text', lambda: self.theme.resize(0), '0', 'Key-0')])
        root.bind('<%s-plus>' % key, lambda e: self.theme.resize(1))
        menu('Help', [
            ('User manual', lambda: self.web(MANUAL)),
            ('Help with the CDA', self.show_cda_help),
            ('Keyboard shortcuts', self.show_shortcuts), None,
            ('How to cite CaveCalc', self.show_citation),
            ('Ask a question or report a problem',
             lambda: self.web(GITHUB + '/issues'))])
        root.bind('<F5>', lambda e: self.run())
        root.bind('<%s-Return>' % key, lambda e: self.run())
        for i in range(3):
            root.bind('<%s-Key-%i>' % (key, i + 1),
                      lambda e, i=i: self.tabs.select(i))
        root.configure(menu=bar)

    def example_menu(self, master):
        """Make a menu of the examples."""

        m = tk.Menu(master, tearoff=0)
        for name in EXAMPLES:
            m.add_command(label=name, command=lambda n=name: self.example(n))
        m.add_separator()
        m.add_command(label='Compare with measured data (CDA)',
                      command=self.example_cda)
        return m

    def _make_header(self):
        px = self.theme.px
        f = ttk.Frame(self.master, style='Page.TFrame')
        f.pack(fill='x', padx=px(20), pady=(px(12), px(6)))
        ttk.Label(f, text='CaveCalc', style='PageH1.TLabel').pack(side='left')
        ttk.Label(f, text='Always go feet first into CaveCalc',
                  style='PageMuted.TLabel').pack(side='left', padx=px(14),
                                                 pady=(px(8), 0))
        ttk.Button(f, text='User manual', style='PageLink.TButton',
                   command=lambda: self.web(MANUAL)).pack(side='right')
        for text, step, name in [('A+', 1, 'Larger text'),
                                 ('A−', -1, 'Smaller text')]:
            b = ttk.Button(f, text=text, width=3, style='PageLink.TButton',
                           command=lambda s=step: self.theme.resize(s))
            b.configure(style='PageLink.TButton')
            b.pack(side='right')

    def _make_footer(self):
        """Make the bar with the output folder and the Run button."""

        px = self.theme.px
        outer = tk.Frame(self.master, bg=th.CARD, highlightthickness=1,
                         highlightbackground=th.LINE)
        outer.pack(side='bottom', fill='x')
        f = self.footer = ttk.Frame(outer)
        f.pack(fill='x', padx=px(20), pady=px(12))
        f.columnconfigure(0, weight=1)

        # before a run
        a = self.ready = ttk.Frame(f)
        a.grid(row=0, column=0, sticky='ew', padx=(0, px(20)))
        a.columnconfigure(1, weight=1)
        ttk.Label(a, text='Save results in').grid(row=0, column=0, sticky='w',
                                                  padx=(0, px(10)))
        ttk.Entry(a, textvariable=self.folder, font='cc.body').grid(
            row=0, column=1, sticky='ew')
        ttk.Button(a, text='Choose folder…', command=self.choose_folder).grid(
            row=0, column=2, padx=(px(8), 0))
        line = ttk.Frame(a)
        line.grid(row=1, column=0, columnspan=3, sticky='ew', pady=(px(6), 0))
        self.note = ttk.Label(line, style='CardMuted.TLabel')
        self.note.pack(side='left')
        self.fix = ttk.Button(line, text='Show me', style='Link.TButton',
                              command=self.show_problem)
        self.new_folder = ttk.Button(line, text='Use a new folder',
            style='Link.TButton', command=self.use_new_folder)

        # during a run
        b = self.running = ttk.Frame(f)
        b.columnconfigure(0, weight=1)
        self.progress = ttk.Progressbar(b, mode='indeterminate')
        self.progress.grid(row=0, column=0, sticky='ew', pady=(px(6), px(6)))
        line = ttk.Frame(b)
        line.grid(row=1, column=0, sticky='ew')
        self.progress_text = ttk.Label(line)
        self.progress_text.pack(side='left')
        ttk.Button(line, text='Show details', style='Link.TButton',
                   command=self.show_log).pack(side='left', padx=px(12))

        self.button = ttk.Button(f, text='Run', style='Main.TButton',
                                 command=self.run, width=14)
        self.button.grid(row=0, column=1)
        self.theme.listeners.append(self._steady_footer)
        self._steady_footer()

    def _steady_footer(self):
        """Keep the bar at one height, so that the page above stays still."""

        shown = self.new_folder.winfo_manager()
        if not shown:
            self.new_folder.pack(side='left')
        self.master.update_idletasks()
        self.footer.rowconfigure(0, minsize=max(
            self.ready.winfo_reqheight(), self.running.winfo_reqheight()))
        if not shown:
            self.new_folder.pack_forget()

    # Checking the inputs

    def changed(self):
        """Something has been typed: check it once the typing pauses."""

        if self.waiting:
            self.master.after_cancel(self.waiting)
        self.waiting = self.master.after(150, self.check)

    def check(self):
        """Check every box, and say what the Run button will do. Returns True
        if everything is fine."""

        if self.waiting:
            self.master.after_cancel(self.waiting)
            self.waiting = None
        if self.data is None or not hasattr(self, 'results'):
            return False
        self.bad = [(self.inputs, r) for r in self.inputs.check()]
        self.bad += [(self.data, r) for r in self.data.check()]
        rows = self.inputs.rows
        self.count = math.prod(max(len(r.values), 1) for r in rows.values())

        has_data = bool(self.data_file.get().strip())
        problem = ''
        if self.bad:
            n = len(self.bad)
            problem = '%i box%s need%s fixing.' % (
                n, '' if n == 1 else 'es', 's' if n == 1 else '')
        elif has_data and self.data.problem:
            problem = 'There is a problem with your data file.'
        elif not self.folder.get().strip():
            problem = 'Choose a folder for the results.'
        else:
            problem = self._clash(rows, has_data)
        self.problem = problem

        for w in (self.fix, self.new_folder):
            w.pack_forget()
        if problem:
            self.note.configure(text='⚠ ' + problem, style='Error.TLabel')
            if self.bad or self.data.problem:
                self.fix.pack(side='left', padx=self.theme.px(8))
        else:
            text = '%s model%s, about %s.' % (format(self.count, ','),
                '' if self.count == 1 else 's',
                self._time(self.count * self.per_model))
            style = 'CardMuted.TLabel'
            dry = self._dry(rows)
            if dry:
                text, style = '⚠ ' + dry, 'Error.TLabel'
            elif os.path.exists(os.path.join(self.folder.get(),
                                             'settings_results.csv')):
                text += '  This folder already has results. New ones will be ' \
                        'added to its table.'
                self.new_folder.pack(side='left', padx=self.theme.px(8))
            self.note.configure(text=text, style=style)
        if not self.job:
            self.button.configure(text='Run with the CDA' if has_data else
                                  'Run', width=16 if has_data else 14)
            self.button.state(['disabled' if problem else '!disabled'])
        return not problem

    @staticmethod
    def _clash(rows, has_data):
        """Combinations of inputs that can't be run."""

        v = lambda k: rows[k].var.get()
        if (v('reprecip') and v('bedrock_mineral') == 'Calcite' and
                v('precipitate_mineralogy') == 'Aragonite'):
            return 'Carbonate can\'t form again in calcite bedrock if the ' \
                   'speleothem is aragonite. Change one of them.'
        if has_data and v('kinetics_mode') in ('degas_only', 'diss_only'):
            return 'The CDA needs carbonate, and this degassing mode doesn\'t ' \
                   'form any.'
        if v('kinetics_mode') == 'single_step_degassing' and \
                0 in rows['cave_air_volume'].values:
            return 'single_step_degassing needs a volume of cave air above 0.'
        return ''

    @staticmethod
    def _dry(rows):
        """Warn if no carbonate is likely to form."""

        soil, cave = rows['soil_pCO2'].values, rows['cave_pCO2'].values
        if rows['kinetics_mode'].var.get() in ('degas_only', 'diss_only'):
            return ''
        if soil and cave and max(soil) <= min(cave):
            return 'Carbonate may not form, because there is no more CO₂ in ' \
                   'the soil than in the cave.'
        return ''

    def show_problem(self):
        """Go to the first thing that needs fixing."""

        if self.bad:
            page, row = self.bad[0]
            self.tabs.select(page)
            page.go_to(row) if page is self.inputs else row.box.focus_set()
        else:
            self.tabs.select(self.data)

    @staticmethod
    def _time(seconds):
        """Describe a length of time roughly."""

        if seconds < 50:
            return '%i seconds' % max(5 * round(seconds / 5), 5) \
                if seconds > 2 else '2 seconds'
        if seconds < 5400:
            m = max(round(seconds / 60), 1)
            return '%i minute%s' % (m, '' if m == 1 else 's')
        return '%.1f hours' % (seconds / 3600)

    # The output folder

    def choose_folder(self):
        """Ask for the output folder."""

        d = filedialog.askdirectory(parent=self.master, title='Where should '
                                    'the results go?')
        if d:
            self.folder.set(os.path.normpath(d))

    def use_new_folder(self):
        """Change to a similar folder name that is not in use."""

        base = self.folder.get().rstrip('/\\')
        stem, _, end = base.rpartition('_')
        n = 2
        if stem and end.isdigit():
            base, n = stem, int(end) + 1
        while os.path.exists('%s_%i' % (base, n)):
            n += 1
        self.folder.set('%s_%i' % (base, n))

    # Running

    def get_settings(self):
        """The inputs, in the form that ForwardModels takes."""

        out = {}
        for k, var in self.vars.items():
            v = var.get()
            if type(getattr(limits, k)) is tuple:
                v = parse_values(v)
                if not v:
                    continue        # left blank: use the usual value
                v = v[0] if len(v) == 1 else v
            elif getattr(limits, k) == 'str' and v == self.usual[k]:
                continue            # keep the usual text exactly as it is
            out[k] = v
        out['soil_pH'] = float(SettingsObject().get('soil_pH'))
        path = self.data_file.get().strip()
        out['user_filepath'] = os.path.abspath(path) if path else ''
        return out

    def run(self):
        """Run the models, or stop them if they are running."""

        if self.job:
            self.stop()
            return
        if not self.check():
            self.show_problem()
            return
        if self.count > 300 and not messagebox.askokcancel('Run CaveCalc',
                'This will run %s models, which may take about %s.\n\nYou can '
                'keep using your computer, and stop it at any time.' % (
                format(self.count, ','), self._time(self.count *
                self.per_model)), parent=self.master):
            return
        folder = os.path.abspath(os.path.expanduser(
            self.folder.get().strip()))
        try:
            os.makedirs(folder, exist_ok=True)
            table = os.path.join(folder, 'settings_results.csv')
            if os.path.exists(table):   # Excel stops it being changed
                open(table, 'a').close()
        except OSError as e:
            messagebox.showerror('CaveCalc can\'t save there', 'If '
                'settings_results.csv is open in another program, such as '
                'Excel, close it and run again. Otherwise, choose a different '
                'folder.\n\n%s' % e, parent=self.master)
            return
        self.job = Job(self.get_settings(), folder)
        self.job.folder = folder
        self.job.started = self.job.first = time.time()
        self.ready.grid_remove()
        self.running.grid(row=0, column=0, sticky='ew',
                          padx=(0, self.theme.px(20)))
        self.progress.configure(mode='indeterminate')
        self.progress.start(15)
        self.progress_text.configure(text='Starting…')
        self.button.configure(text='Stop', style='TButton')
        self._follow()

    def _follow(self):
        """Keep the progress bar up to date until the models finish."""

        job = self.job
        finished = job.update()
        if job.total:
            if str(self.progress.cget('mode')) != 'determinate':
                self.progress.stop()
                self.progress.configure(mode='determinate', maximum=job.total)
                job.first = time.time()
            self.progress.configure(value=job.done)
            text = 'Model %i of %i' % (min(job.done + 1, job.total), job.total)
            if job.done >= job.total:
                text = 'Saving the results…'
            elif job.done >= 2:
                each = (time.time() - job.first) / job.done
                left = each * (job.total - job.done)
                text += ', about %s left' % self._time(left)
                self.per_model = each
            self.progress_text.configure(text=text)
        if finished:
            self._finish()
        else:
            self.master.after(120, self._follow)

    def _finish(self):
        """Say how it went, and show the results."""

        job, self.job = self.job, None
        self.last_job = job
        result = job.result()
        self.progress.stop()
        self.running.grid_remove()
        self.ready.grid()
        self.button.configure(style='Main.TButton')
        self.check()
        if job.stopped:
            self.note.configure(text='Stopped. These models were not saved.',
                                style='CardMuted.TLabel')
            return
        if 'error' in result:
            if messagebox.askyesno('CaveCalc stopped', '%s\n\nDo you want to '
                    'see the details?' % result['error'], icon='error',
                    default='no', parent=self.master):
                self.show_log()
            return

        n, dry = result['models'], result['dry']
        text = '%i model%s finished and saved in %s.' % (
            n, '' if n == 1 else 's', job.folder)
        lost = result['asked'] - n
        if lost > 0:
            text += '\n⚠ %i model%s did not work, and %s left out.' % (
                lost, '' if lost == 1 else 's', 'is' if lost == 1 else 'are')
        if dry:
            text += ('\n⚠ No carbonate formed in %s, usually because the water '
                'can\'t lose CO₂ to the cave air. Try more CO₂ in the soil, '
                'more soil gas for the water to meet, or less CO₂ in the '
                'cave.' % ('this model' if n == 1 else '%i of them' % dry))
        self.last_output = job.folder
        if n and self.results.load(job.folder, message=text):
            self.tabs.select(self.results)
            if self.data_file.get().strip():
                self.results.tabs.select(self.results.match_tab)

    def stop(self):
        """Stop the models, after checking."""

        if messagebox.askyesno('Stop the models?', 'The models that have '
                'finished will not be saved.', parent=self.master) and self.job:
            self.job.stop()

    def close(self):
        """Close the window."""

        if self.job:
            if not messagebox.askyesno('Models are still running', 'Stop them '
                    'and close CaveCalc?', parent=self.master):
                return
            self.job.stop()
        self.master.destroy()

    # Examples, and opening and saving inputs

    def set_inputs(self, values):
        """Set some inputs, and put the rest back to their usual values."""

        for k, var in self.vars.items():
            var.set(values.get(k, self.usual[k]))

    def reset(self):
        """Put everything back to its usual value."""

        if messagebox.askokcancel('Start again', 'Put every input back to its '
                'usual value, and remove your data file from the window? Your '
                'files and results are kept.', parent=self.master):
            self.set_inputs({})
            self.data_file.set('')

    def example(self, name):
        """Fill in one of the examples."""

        self.set_inputs(EXAMPLES[name])
        self.data_file.set('')
        self.tabs.select(self.inputs)
        self._example_folder()

    def example_cda(self):
        """Fill in the CDA example, and make a copy of its data."""

        folder = start_folder()
        path = os.path.join(folder, 'cavecalc_example_data.csv')
        with open(path, 'w', encoding='utf-8', newline='') as f:
            f.write(EXAMPLE_DATA)
        self.set_inputs(EXAMPLE_CDA)
        self.data_file.set(path)
        self.tabs.select(self.data)
        self._example_folder()

    def _example_folder(self):
        """Keep examples out of folders that already have results."""

        if os.path.exists(os.path.join(self.folder.get(),
                                       'settings_results.csv')):
            self.use_new_folder()

    def changed_inputs(self):
        """The inputs that are not at their usual value, as text."""

        rows = dict(self.inputs.rows, **self.data.rows)
        return {k: self.vars[k].get() for k in self.vars if rows[k].changed()}

    def save_inputs(self):
        """Save the inputs, to open again later."""

        f = filedialog.asksaveasfilename(parent=self.master, title='Save inputs',
            defaultextension='.json', initialfile='my_inputs.json',
            filetypes=[('CaveCalc inputs', '*.json')])
        if f:
            with open(f, 'w', encoding='utf-8') as out:
                json.dump(dict(cavecalc_inputs=self.changed_inputs(),
                               measured_data=self.data_file.get().strip(),
                               output_folder=self.folder.get()), out, indent=2)

    def open_inputs(self):
        """Open inputs that were saved earlier."""

        f = filedialog.askopenfilename(parent=self.master, title='Open inputs',
            filetypes=[('CaveCalc inputs', '*.json'), ('All files', '*')])
        if not f:
            return
        try:
            with open(f, encoding='utf-8') as opened:
                saved = json.load(opened)
            values = saved['cavecalc_inputs']
            self.set_inputs(values)
        except (ValueError, KeyError, TypeError, AttributeError, tk.TclError):
            messagebox.showerror('Open inputs', 'This file was not saved by '
                'CaveCalc:\n%s' % f, parent=self.master)
            return
        self.data_file.set(saved.get('measured_data', ''))
        if saved.get('output_folder'):
            self.folder.set(saved['output_folder'])
        unknown = [k for k in values if k not in self.vars]
        if unknown:
            messagebox.showwarning('Open inputs', 'This version of CaveCalc '
                'does not have these inputs, so they were left out:\n%s' %
                ', '.join(unknown), parent=self.master)

    def script(self):
        """Write a Python script that runs these models."""

        def write(k, v):
            if type(getattr(limits, k)) is tuple:
                v = parse_values(v)
                v = [plain(x) if isinstance(x, float) else repr(x) for x in v]
                return v[0] if len(v) == 1 else '[%s]' % ', '.join(v)
            return repr(v)

        lines = []
        for k, v in self.changed_inputs().items():
            if k in TOLERANCES and k not in self.data.found:
                continue
            about = title_of(k) + (' (%s)' % units_of(k) if units_of(k) else '')
            if k in TOLERANCES:
                about = 'tolerance for ' + about
            entry = '    %r: %s,' % (k, write(k, v))
            lines.append('%-44s # %s' % (entry, about))
        path = self.data_file.get().strip()
        if path:
            lines.append("    'user_filepath': %r," % os.path.abspath(path))
        return ('"""Made by the CaveCalc window. Run it with: python and the '
                'name of this file."""\n\n'
                'from cavecalc.forward_models import ForwardModels\n\n'
                '# Anything that is not listed keeps its usual value\n'
                'settings = {\n%s\n}\n\n'
                'model = ForwardModels(settings=settings,\n'
                '                      output_dir=%r)\n'
                'model.run_models()\nmodel.save()\n' % (
                    '\n'.join(lines), os.path.abspath(self.folder.get())))

    def save_script(self):
        """Save the inputs as a Python script."""

        if not self.check():
            self.show_problem()
            return
        f = filedialog.asksaveasfilename(parent=self.master,
            title='Save as a Python script', defaultextension='.py',
            initialfile='my_model.py', filetypes=[('Python scripts', '*.py')])
        if f:
            with open(f, 'w', encoding='utf-8') as out:
                out.write(self.script())

    def open_results(self):
        """Show the results of an earlier run."""

        self.tabs.select(self.results)
        self.results.choose()

    # Help

    def web(self, address):
        """Open a web page."""

        if not th.open_path(address):
            messagebox.showinfo('CaveCalc', 'Open this page in your browser:\n'
                                '%s' % address, parent=self.master)

    def show_vpdb(self):
        """Show the rainfall d18O converted from VSMOW to VPDB. This is for
        information only. The value in the box is not changed."""

        values = parse_values(self.vars['atm_d18O'].get())
        if not values or not all(isinstance(v, float) for v in values):
            messagebox.showinfo('VSMOW to VPDB', 'Type a number in the rainfall '
                                'box first.', parent=self.master)
            return
        messagebox.showinfo('VSMOW to VPDB', 'If your rainfall value is in '
            'VSMOW:\n\n%s\n\nThis does not change the box. The carbonate comes '
            'out on the scale you type in, so for carbonate in VPDB, type the '
            'VPDB value in the box yourself.' % '\n'.join(
                '%s VSMOW  =  %.2f VPDB' % (plain(v), 0.97001 * v - 29.99)
                for v in values), parent=self.master)

    def _text_window(self, title, text, width=86):
        """Show a page of text."""

        top = tk.Toplevel(self.master, bg=th.CARD)
        top.title(title)
        top.transient(self.master)
        box = tk.Text(top, wrap='word', width=width, height=28, font='cc.mono',
                      bg=th.CARD, fg=th.TEXT, relief='flat', padx=16, pady=12)
        bar = ttk.Scrollbar(top, command=box.yview)
        box.configure(yscrollcommand=bar.set)
        bar.pack(side='right', fill='y')
        box.pack(fill='both', expand=True)
        box.insert('1.0', text)
        box.configure(state='disabled')
        top.bind('<Escape>', lambda e: top.destroy())
        box.focus_set()
        return box

    def show_log(self):
        """Show the messages from the models."""

        job = self.job or getattr(self, 'last_job', None)
        if job:
            box = self._text_window('Details', '\n'.join(job.log) or
                                    'No messages yet.')
            box.see('end')

    def show_cda_help(self):
        """Show the help for the CDA."""

        with open(os.path.join(os.path.dirname(__file__), 'CDA_help.txt'),
                  encoding='utf-8') as f:
            self._text_window('Help with the CDA', f.read())

    def show_shortcuts(self):
        """List the keyboard shortcuts."""

        key = 'Cmd' if self.master.tk.call('tk', 'windowingsystem') == 'aqua' \
            else 'Ctrl'
        messagebox.showinfo('Keyboard shortcuts', (
            'Tab and Shift+Tab:  move between boxes\n'
            'F1:  help for the box you are in\n'
            'F5:  run, or stop\n'
            '{k}+1, {k}+2, {k}+3:  go to each page\n'
            '{k}+O and {k}+S:  open and save inputs\n'
            '{k}++ and {k}+-:  larger and smaller text').format(k=key),
            parent=self.master)

    def show_citation(self):
        """Show how to cite CaveCalc."""

        self._text_window('How to cite CaveCalc',
            'If you use CaveCalcV2.0, please cite it, and the original model:\n'
            '\nHollowood, S. (2027). CaveCalcV2.0 [Computer software]. Zenodo. '
            'https://doi.org/10.5281/zenodo.25799169\n'
            '\nOwen, R., Day, C.C. and Henderson, G.M. (2018). CaveCalc: A new '
            'model for speleothem chemistry and isotopes. Computers & '
            'Geosciences, 119, 115-122. '
            'https://doi.org/10.1016/j.cageo.2018.06.011\n')


class CCAnalyseGUI(object):
    """A window with only the results page."""

    def __init__(self, master, folder=None):
        """Open the window. If a folder is given, show the results in it."""

        self.master = master
        self.theme = th.Theme(master.winfo_toplevel())
        px = self.theme.px
        master.title('CaveCalc results')
        master.geometry('%ix%i' % (px(1060), px(680)))
        self.results = ResultsPage(master, self.theme)
        self.results.pack(fill='both', expand=True)
        if folder:
            self.results.load(folder)


if __name__ == '__main__':
    root = tk.Tk()
    CCInputGUI(root)
    root.mainloop()
