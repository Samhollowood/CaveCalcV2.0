"""Opens the CaveCalc window. Run with: cavecalc"""


def main():
    """Open the CaveCalc window."""

    try:
        import tkinter as tk
    except ImportError:
        raise SystemExit("CaveCalc's window needs tkinter, which is missing.\n"
                         "On Linux, run: sudo apt install python3-tk\n"
                         "Anaconda already includes it.")

    print("Opening CaveCalc. This can take a few seconds. Keep this window "
          "open while you use it.")
    from cavecalc.gui.gui import CCInputGUI
    root = tk.Tk()
    CCInputGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()
