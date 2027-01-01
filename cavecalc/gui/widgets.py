"""The building blocks of the CaveCalc window."""

import tkinter as tk
from tkinter import ttk

from numpy import linspace

import cavecalc.data.types_and_limits as limits
from cavecalc.gui import theme as th
from cavecalc.gui.layout import CHOICES, NOTES


def plain(value):
    """Write a number as people do: 20 rather than 20.0."""

    if isinstance(value, float):
        return '%.10g' % value
    return str(value)


def parse_values(text):
    """Turn the text in a box into a list of values.

    Values can be separated by spaces or commas, and brackets are ignored. If
    any value is not a number, they are all kept as text.
    """

    for c in '()[],;':
        text = text.replace(c, ' ')
    values = text.replace('\u2212', '-').split()
    try:
        return [float(v) for v in values]
    except ValueError:
        return values


def problem_with(name, values):
    """Say what is wrong with the values of an input, or return ''."""

    rule = getattr(limits, name)
    low, high = rule[0], rule[1]
    words = list(rule[2:])
    for v in values:
        if isinstance(v, str):
            if v in words:
                continue
            try:
                v = float(v)
            except ValueError:
                extra = ' or ' + ', '.join(words) if words else ''
                return 'Use numbers%s. "%s" is not a number.' % (extra, v)
        if v != v or v in (float('inf'), float('-inf')):
            return 'Use ordinary numbers.'
        if (low is not None and v < low) or (high is not None and v > high):
            if high is None:
                return 'This needs to be %g or more.' % low
            if low is None:
                return 'This needs to be %g or less.' % high
            extra = ' (0.21 is 21%)' if name.endswith('_O2') else ''
            return 'This needs to be from %g to %g%s.' % (low, high, extra)
    return ''


class Help(object):
    """A help note that appears when the mouse rests on a widget. F1 shows it
    for the box you are typing in, and Escape hides it."""

    current = None

    def __init__(self, widget, text, theme, also=()):
        self.widget, self.text, self.theme = widget, text, theme
        self.waiting = None
        for w in (widget,) + tuple(also):
            w.bind('<Enter>', self._wait, add='+')
            w.bind('<Leave>', self.hide, add='+')
            w.bind('<ButtonPress>', self.hide, add='+')

    def _wait(self, event=None):
        self._cancel()
        self.waiting = self.widget.after(350, self.show)

    def _cancel(self):
        if self.waiting:
            self.widget.after_cancel(self.waiting)
            self.waiting = None

    def show(self, event=None):
        """Show the note just below the widget, inside the screen."""

        self._cancel()
        if Help.current:
            Help.current.hide()
        if not self.widget.winfo_exists():
            return
        px = self.theme.px
        self.top = tk.Toplevel(self.widget)
        self.top.wm_overrideredirect(True)
        text = self.text() if callable(self.text) else self.text
        tk.Label(self.top, text=text, justify='left', font='cc.small',
                 wraplength=px(330), bg='#22313d', fg='white', padx=px(10),
                 pady=px(8)).pack()
        self.top.update_idletasks()
        w, h = self.top.winfo_reqwidth(), self.top.winfo_reqheight()
        x = self.widget.winfo_rootx()
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + px(4)
        x = min(x, self.widget.winfo_screenwidth() - w - px(8))
        if y + h > self.widget.winfo_screenheight() - px(8):
            y = self.widget.winfo_rooty() - h - px(4)
        self.top.wm_geometry('+%i+%i' % (max(x, 0), max(y, 0)))
        Help.current = self

    def hide(self, event=None):
        """Hide the note."""

        self._cancel()
        if Help.current is self:
            Help.current = None
            self.top.destroy()


class ScrollArea(ttk.Frame):
    """A frame that can be scrolled up and down. Put things in .inner"""

    def __init__(self, master, theme, style='Page.TFrame'):
        super().__init__(master, style=style)
        self.theme = theme
        bg = th.BG if style == 'Page.TFrame' else th.CARD
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        self.bar = ttk.Scrollbar(self, orient='vertical',
                                 command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.bar.set)
        self.canvas.pack(side='left', fill='both', expand=True)
        self.bar.pack(side='right', fill='y')
        self.inner = ttk.Frame(self.canvas, style=style)
        self.item = self.canvas.create_window(0, 0, window=self.inner,
                                              anchor='nw')
        self.inner.bind('<Configure>', self._sizes)
        self.canvas.bind('<Configure>', self._sizes)
        # the mouse wheel works anywhere over the area
        top = self.winfo_toplevel()
        top.bind('<MouseWheel>', self._wheel, add='+')
        top.bind('<Button-4>', lambda e: self._wheel(e, -1), add='+')
        top.bind('<Button-5>', lambda e: self._wheel(e, 1), add='+')
        try:    # trackpads, in Tk 9
            top.bind('<TouchpadScroll>', self._trackpad, add='+')
        except tk.TclError:
            pass

    def _sizes(self, event=None):
        self.canvas.itemconfigure(self.item, width=self.canvas.winfo_width())
        h = max(self.inner.winfo_reqheight(), self.canvas.winfo_height())
        self.canvas.configure(scrollregion=(0, 0, 1, h))

    def _wheel(self, event, steps=None):
        if not self.winfo_ismapped():
            return
        w = event.widget
        if not str(w).startswith(str(self)):
            return
        if isinstance(w, ttk.Treeview):
            return          # tables scroll by themselves
        if steps is None:
            steps = -1 * (event.delta // 120 or (1 if event.delta > 0 else -1))
        if self.inner.winfo_reqheight() > self.canvas.winfo_height():
            self.canvas.yview_scroll(steps * 2, 'units')

    def _trackpad(self, event):
        down = event.delta & 0xffff     # the lower half is up and down
        if down >= 0x8000:
            down -= 0x10000
        if event.serial % 5 == 0 and down:
            self._wheel(event, -1 if down > 0 else 1)

    def show(self, widget):
        """Scroll until a widget can be seen."""

        self.update_idletasks()
        top = widget.winfo_rooty() - self.inner.winfo_rooty()
        bottom = top + widget.winfo_height()
        height = max(self.inner.winfo_reqheight(), 1)
        view = self.canvas.winfo_height()
        seen = self.canvas.canvasy(0)
        gap = self.theme.px(40)
        if top - gap < seen:
            self.canvas.yview_moveto(max(top - gap, 0) / height)
        elif bottom + gap > seen + view:
            self.canvas.yview_moveto((bottom + gap - view) / height)


class AutoScrollbar(ttk.Scrollbar):
    """A scrollbar that hides when everything fits. Place it with grid."""

    def set(self, first, last):
        if float(first) <= 0 and float(last) >= 1:
            self.grid_remove()
        else:
            self.grid()
        super().set(first, last)


class Card(tk.Frame):
    """A white box with a title. Put things in .body"""

    def __init__(self, master, theme, title, text='', number=None,
                 colour=th.BLUE):
        super().__init__(master, bg=th.CARD, highlightthickness=1,
                         highlightbackground=th.LINE, highlightcolor=th.LINE)
        px = theme.px
        tk.Frame(self, bg=colour, height=px(4)).pack(fill='x')
        head = ttk.Frame(self)
        head.pack(fill='x', padx=px(16), pady=(px(12), px(4)))
        if number is not None:
            self.badge = tk.Label(head, text=str(number), bg=colour, fg='white',
                                  font='cc.bold', width=2)
            self.badge.pack(side='left', padx=(0, px(10)))
        ttk.Label(head, text=title, style='CardH2.TLabel').pack(side='left')
        if text:
            l = ttk.Label(self, text=text, style='CardMuted.TLabel')
            l.pack(fill='x', padx=px(16), pady=(0, px(6)))
            wrap(l)
        self.body = ttk.Frame(self)
        self.body.pack(fill='both', expand=True, padx=px(16), pady=(0, px(14)))
        self.body.columnconfigure(0, weight=1)


def wrap(label):
    """Make a label wrap to the width it is given."""

    def fit(event):
        now = int(str(label.cget('wraplength') or 0))
        if abs(now - event.width + 4) > 2:
            label.configure(wraplength=max(event.width - 4, 50))

    label.configure(width=1)    # take the width it is given, and no more
    label.bind('<Configure>', fit, add='+')


class Row(object):
    """One input: its label, box, units, help and any message about it."""

    def __init__(self, parent, row, name, label, units, var, usual, help_text,
                 theme, on_focus=None):
        self.name, self.var, self.usual = name, var, usual
        self.label_text, self.theme = label, theme
        self.rule = getattr(limits, name)
        self.values = []
        self.error = ''
        px = theme.px

        self.label = ttk.Label(parent, text=label)
        kind = type(self.rule)
        self.extra = None
        if kind is bool:
            self.box = ttk.Checkbutton(parent, text=label, variable=var)
            self.box.grid(row=row, column=0, columnspan=3, sticky='w',
                          pady=px(3))
            self.label.destroy()
            self.label = self.box
        else:
            self.label.grid(row=row, column=0, sticky='ew', pady=px(3),
                            padx=(0, px(8)))
            if parent.grid_columnconfigure(0)['weight']:
                wrap(self.label)    # use two lines if there is no room
            if kind is list:
                self.box = ttk.Combobox(parent, textvariable=var,
                                        values=self.rule, state='readonly',
                                        width=15 if max(map(len, self.rule))
                                        < 15 else 24, font='cc.body')
                self.box.grid(row=row, column=1, columnspan=3, sticky='w',
                              pady=px(3))
                self.box.bind('<<ComboboxSelected>>',
                              lambda e: self.box.selection_clear(), add='+')
            else:
                self.box = ttk.Entry(parent, textvariable=var, font='cc.body',
                                     width=15 if kind is tuple else 24)
                self.box.grid(row=row, column=1, sticky='w', pady=px(3),
                              columnspan=1 if kind is tuple else 3)
            if kind is tuple:
                ttk.Label(parent, text=units, style='CardMuted.TLabel').grid(
                    row=row, column=2, sticky='w', padx=(px(6), px(6)))
                self.extra = ttk.Button(parent, text='Range', takefocus=0,
                    style='Small.TButton', command=self.choose_range)
                self.extra.grid(row=row, column=3, sticky='e')
                Help(self.extra, 'Fill the box with evenly spaced values, to '
                     'compare them.', theme)
        self.help = Help(self.label, lambda: self._help(help_text, units), theme,
                         also=() if self.label is self.box else (self.box,))
        self.box.bind('<F1>', self.help.show, add='+')
        self.box.bind('<Escape>', self.help.hide, add='+')
        self.box.bind('<KeyPress>', lambda e: e.keysym not in ('F1',)
                      and self.help.hide(), add='+')
        if on_focus:
            self.box.bind('<FocusIn>', lambda e: on_focus(self), add='+')
        self.message = ttk.Label(parent, style='Error.TLabel')
        self.message.grid(row=row + 1, column=0, columnspan=4, sticky='ew',
                          pady=(0, px(4)))
        wrap(self.message)
        self.message.grid_remove()

    def _help(self, text, units):
        """The help note: what it is, its usual value and its name."""

        lines = [text] if text else []
        if units:
            lines.append('Units: %s' % units)
        if self.usual != '' and type(self.rule) is not bool:
            lines.append('Usual value: %s' % self.usual)
        lines.append('Name in scripts and the manual: %s' % self.name)
        return '\n\n'.join([lines[0], '\n'.join(lines[1:])] if text else
                           ['\n'.join(lines)])

    def check(self):
        """Read the box, and show a message if it can't be used. Returns True
        if it is fine."""

        self.error, note = '', ''
        v = self.var.get()
        if type(self.rule) is tuple:
            self.values = parse_values(v)
            self.error = problem_with(self.name, self.values)
            if not self.error and len(self.values) > 1:
                shown = [plain(x) for x in self.values]
                if len(shown) > 6:
                    shown = shown[:3] + ['…'] + shown[-1:]
                note = '%i values: %s' % (len(self.values), ', '.join(shown))
            style = 'Bad' if self.error else \
                'Changed' if self.changed() else ''
            self.box.configure(style=(style + '.' if style else '') + 'TEntry')
        else:
            self.values = [v]
            note = CHOICES.get(self.name, {}).get(v, '')
        note = note or NOTES.get(self.name, '')
        if self.error or note:
            self.message.configure(
                text=('⚠ ' + self.error) if self.error else note,
                style='Error.TLabel' if self.error else 'CardMuted.TLabel')
            self.message.grid()
        else:
            self.message.grid_remove()
        return not self.error

    def changed(self):
        """True if this is not the usual value."""

        v = self.var.get()
        if type(self.rule) is tuple:
            return parse_values(v) != parse_values(self.usual) \
                and v.strip() != ''
        return v != self.usual and v != ''

    def choose_range(self):
        """Open a small window that makes evenly spaced values."""

        RangeWindow(self)


class RangeWindow(tk.Toplevel):
    """Asks for a smallest and largest value, and how many to make."""

    def __init__(self, row):
        super().__init__(row.box)
        self.row = row
        px = row.theme.px
        self.title('Evenly spaced values')
        self.configure(bg=th.CARD)
        self.resizable(False, False)
        self.transient(row.box.winfo_toplevel())
        f = ttk.Frame(self, padding=px(18))
        f.pack()
        ttk.Label(f, text=row.label_text, style='CardH2.TLabel').grid(
            row=0, column=0, columnspan=2, sticky='w', pady=(0, px(8)))
        now = [v for v in parse_values(row.var.get()) if isinstance(v, float)]
        start = [plain(min(now)), plain(max(now)), '5'] if now else ['', '', '5']
        self.vars = []
        for i, (text, v) in enumerate(zip(
                ['Smallest value', 'Largest value', 'How many values'], start)):
            var = tk.StringVar(self, v)
            var.trace_add('write', lambda *a: self.preview())
            ttk.Label(f, text=text).grid(row=i + 1, column=0, sticky='w',
                                         pady=px(3), padx=(0, px(12)))
            e = ttk.Entry(f, textvariable=var, width=12, font='cc.body')
            e.grid(row=i + 1, column=1, sticky='w')
            self.vars.append(var)
            if i == 0:
                e.focus_set()
                e.selection_range(0, 'end')
        self.note = ttk.Label(f, style='CardMuted.TLabel', wraplength=px(300))
        self.note.grid(row=4, column=0, columnspan=2, sticky='w',
                       pady=(px(8), px(12)))
        b = ttk.Frame(f)
        b.grid(row=5, column=0, columnspan=2, sticky='e')
        ttk.Button(b, text='Cancel', command=self.destroy).pack(side='left',
                                                                padx=px(8))
        self.ok = ttk.Button(b, text='Use these', style='Main.TButton',
                             command=self.use)
        self.ok.pack(side='left')
        self.bind('<Return>', lambda e: self.use())
        self.bind('<Escape>', lambda e: self.destroy())
        self.preview()
        self.update_idletasks()
        x = min(row.box.winfo_rootx(), self.winfo_screenwidth()
                - self.winfo_reqwidth() - px(20))
        y = row.box.winfo_rooty() + row.box.winfo_height() + px(4)
        y = min(y, self.winfo_screenheight() - self.winfo_reqheight() - px(60))
        self.geometry('+%i+%i' % (max(x, 0), max(y, 0)))
        self.wait_visibility()
        self.grab_set()

    def made(self):
        """The values, or None if the boxes are not filled in yet."""

        try:
            low, high = float(self.vars[0].get()), float(self.vars[1].get())
            n = int(self.vars[2].get())
        except ValueError:
            return None
        if not 2 <= n <= 1000 or low == high:
            return None
        return [float('%.6g' % v) for v in linspace(low, high, n)]

    def preview(self):
        """Show the values before they are used."""

        v = self.made()
        if v is None:
            self.note.configure(text='Fill in two different numbers, and how '
                                'many values you want (2 or more).')
        else:
            shown = [plain(x) for x in v]
            if len(shown) > 12:
                shown = shown[:5] + ['…'] + shown[-2:]
            self.note.configure(text='  '.join(shown))
        self.ok.state(['disabled' if v is None else '!disabled'])

    def use(self):
        """Put the values in the box, and close."""

        v = self.made()
        if v is not None:
            self.row.var.set(' '.join(plain(x) for x in v))
            self.destroy()
            self.row.box.focus_set()


class More(ttk.Frame):
    """A group of inputs that is hidden until it is opened."""

    def __init__(self, master, theme, title, on_open=None):
        super().__init__(master)
        self.theme, self.title, self.on_open = theme, title, on_open
        self.is_open = False
        self.rows = []
        self.button = ttk.Button(self, style='Link.TButton',
                                 command=self.toggle)
        self.button.pack(anchor='w', pady=(theme.px(4), 0))
        self.body = ttk.Frame(self)
        self.body.columnconfigure(0, weight=1)
        self.relabel()

    def toggle(self):
        """Open or close the group."""

        self.is_open = not self.is_open
        if self.is_open:
            self.body.pack(fill='x', padx=(self.theme.px(14), 0))
            if self.on_open:
                self.on_open(self)
        else:
            self.body.pack_forget()
        self.relabel()

    def relabel(self):
        """Show the title, and how many inputs inside have been changed."""

        n = sum(r.changed() for r in self.rows)
        self.button.configure(text='%s  %s%s' % ('▼' if self.is_open else '►',
            self.title, '  (%i changed)' % n if n else ''))
