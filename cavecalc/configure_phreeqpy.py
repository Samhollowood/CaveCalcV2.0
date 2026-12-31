"""Check that PHREEQC works.

Older versions of CaveCalc needed this script to swap a PHREEQC file after
installation. CaveCalc now opens the right file by itself, so you don't need to
run it. It is kept so that older instructions still work.
"""

def main():
    """Start PHREEQC. Returns 0 if it works and 1 if it does not."""

    try:
        from cavecalc.caves import load_phreeqc
        load_phreeqc()
    except Exception as e:
        print(e)
        return 1
    print("PHREEQC is ready. You don't need to run this script any more.")
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
