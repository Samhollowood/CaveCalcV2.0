"""Opens the CaveCalc window. Run with: python cc_input_gui.py"""

try:
    import tkinter as tk
except ImportError:
    raise SystemExit("CaveCalc's window needs tkinter, which is missing.\n"
                     "On Linux, run: sudo apt install python3-tk\n"
                     "Anaconda already includes it.")

from cavecalc.gui.gui import CCInputGUI

if __name__ == '__main__':
    root = tk.Tk()
    app = CCInputGUI(root)
    root.mainloop()
