# CaveCalcV2.0

[![Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/Samhollowood/CaveCalcV2.0/main?urlpath=lab%2Ftree%2Fexamples%2Fquick_start.ipynb)
[![License: CC BY-NC 4.0](https://img.shields.io/badge/License-CC%20BY--NC%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by-nc/4.0/)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25799169.svg)](https://doi.org/10.5281/zenodo.25799169)
[![Latest release](https://img.shields.io/github/v/release/Samhollowood/CaveCalcV2.0)](https://github.com/Samhollowood/CaveCalcV2.0/releases)

CaveCalcV2.0 models the chemistry of cave dripwater and speleothems (stalagmites and other cave carbonates). You describe the soil, bedrock and cave. The model then calculates the isotopes, trace elements and dead carbon proportion (DCP) of the carbonate that forms.

It can also work the other way round. The **Carbonate Data Analyser (CDA)** compares your measurements with many models, and tells you which soil, bedrock and cave conditions could explain them.

<img src="manual/figures/how_it_works.svg" width="800" alt="Diagram of the four steps: rainwater takes up CO2 in the soil, dissolves bedrock, loses CO2 in the cave, and carbonate forms. Steps 3 and 4 repeat.">

- **Try it now:** [open the quick start in your browser](https://mybinder.org/v2/gh/Samhollowood/CaveCalcV2.0/main?urlpath=lab%2Ftree%2Fexamples%2Fquick_start.ipynb). There is nothing to install, but it can take a few minutes to load.
- **Use it on your computer:** [install it](#installation), then [run your first model](#run-your-first-model). You don't need to know any Python.
- **Look something up:** the [user manual (PDF)](CaveCalcV2_0_Manual.pdf) explains every input, output and option. [Find the right section](#find-out-more).

Version 2 and the CDA are under active development, so the code may be more prone to errors than a stable release. Please [get in touch](#contact) with anything you find.

## Installation

You need **Python 3.10 or newer**. [Anaconda](https://www.anaconda.com/download) is the easiest way to get it.

Open **Anaconda Prompt** (Windows) or **Terminal** (Mac and Linux), and make a separate environment for CaveCalc:

```shell
conda create -n cavecalc python=3.12
conda activate cavecalc
```

Then choose one of these. Both give you the same CaveCalc.

**Quick install.** Best if you only want to run it.

```shell
pip install cavecalc
```

**Full install.** Best if you also want the example scripts, data and code in a folder on your computer.

```shell
git clone https://github.com/Samhollowood/CaveCalcV2.0.git
cd CaveCalcV2.0
pip install .
```

If you don't have [Git](https://git-scm.com/downloads), click the green **Code** button on the [GitHub page](https://github.com/Samhollowood/CaveCalcV2.0) and choose **Download ZIP**. Unzip it, use `cd` to move into the folder, then run `pip install .` (the full stop is part of the command).

**To update,** run `pip install --upgrade cavecalc`. For the full install, download the new files and run `pip install .` again.

## Run your first model

### In a window

```shell
conda activate cavecalc
cavecalc
```

1. Fill in what you know about your cave, and leave the rest as it is. Rest the mouse on a name for help.
2. To compare conditions, type several values with spaces between them, such as `5000 10000 20000`.
3. Click **Run**. Your graph appears when the models finish.

New to CaveCalc? Click **Try an example**, then **Run**.

<img src="manual/figures/gui_open.png" width="800" alt="The Inputs page of the CaveCalc window, with a picture of the soil, bedrock and cave beside the boxes for each of them">

<img src="manual/figures/gui_results.png" width="800" alt="The Results page, with a graph of carbonate d13C as Ca is lost, and one line for each of three soil CO2 values">

You can also save your inputs as a Python script, from the **File** menu.

### In a Python script

This runs the three models shown above and draws the same graph. Save it as `my_model.py` and run it with `python my_model.py`.

```python
from cavecalc.forward_models import ForwardModels
import cavecalc.analyse as cca

# Only list the inputs you want to change
settings = {
    'soil_pCO2': [5000, 10000, 20000],   # a list runs one model per value
    'soil_d13C': -22,
    'gas_volume': 100,
    'cave_pCO2': 500,
    'temperature': 15,
}

# Run the models and save the results
model = ForwardModels(settings=settings, output_dir='my_first_results')
model.run_models()
model.save()

# Draw a graph with one line per model
e = cca.Evaluate()
e.load_data('my_first_results')
e = e.filter_by_index(0, n=True)         # leave out the soil water
e.plot_models(x_key='f_ca', y_key='d13C_Calcite', label_with='soil_pCO2')
cca.plt.show()
```

If you give lists for more than one input, CaveCalc runs **every combination**. Each model takes one or two seconds, so start small.

## Model inputs

These are the main ones. Anything you leave out keeps its default value.

| Input | Meaning | Units | Default |
|---|---|---|---|
| `soil_pCO2` | CO2 in the soil gas | ppmv | 20000 |
| `soil_d13C` | d13C of the soil gas | ‰ VPDB | -25 |
| `gas_volume` | Total soil gas that the water meets while bedrock dissolves. 0 is a closed system. Higher is more open. | L per kg of water | 10 |
| `cave_pCO2` | CO2 in the cave air, where degassing stops | ppmv | 1000 |
| `temperature` | Temperature | °C | 20 |
| `atm_d18O` | d18O of the rainfall | ‰ | -10 |
| `bedrock_d13C` | d13C of the bedrock | ‰ VPDB | 0 |
| `bedrock_MgCa`, `bedrock_SrCa`, `bedrock_BaCa`, `bedrock_UCa` | Trace elements in the bedrock | mmol/mol | 0 |
| `bedrock_mineral` | `'Calcite'`, `'Dolomite'` or `'Aragonite'` | | `'Calcite'` |
| `precipitate_mineralogy` | Speleothem mineral, `'Calcite'` or `'Aragonite'` | | `'Calcite'` |

<img src="manual/figures/input_effects.png" width="700" alt="Four graphs of how gas volume, loss of Ca and temperature change the isotopes, DCP and trace elements of the carbonate">

Two things catch people out:

- **Trace elements start at 0.** Set a bedrock value for each one you want to model.
- **CaveCalc does not convert d18O between scales.** The carbonate comes out on the scale you used for the rainfall. To get carbonate in VPDB, enter `atm_d18O` in VPDB: `VPDB = (0.97001 x VSMOW) - 29.99`.

## Model outputs

Everything is in `settings_results.csv` in your output folder, which opens in Excel. Each row is one step of one model. The first two rows of each model are the water before any carbonate forms. After that, each row is the next carbonate to form, as more and more Ca is lost from the water.

| Column | Meaning |
|---|---|
| `d13C_Calcite`, `d18O_Calcite`, `d44Ca_Calcite` | Isotopes of the carbonate (‰) |
| `Mg/Ca(mol/mol)_Calcite` (also Sr, Ba and U) | Trace elements in the carbonate. Multiply by 1000 for mmol/mol. |
| `DCP` | Dead carbon proportion (%) |
| `f_ca` | Fraction of Ca left in the water. 1 is just after the bedrock dissolves. Lower means more carbonate has formed. |

For an aragonite speleothem, the names end in `_Aragonite`.

## Carbonate Data Analyser (CDA)

The CDA finds the conditions that could explain your measured speleothem data.

**1. Save your data as a `.csv` file**, with one row per age. This example is `my_data.csv`:

```
Age,d13C,d18O,MgCa
500,-10,-7.5,0.3
1000,-5,-7.5,1.2
1500,-7.5,-8,0.7
```

You can use d13C and d18O (‰ VPDB), d44Ca (‰), DCP (%), and MgCa, SrCa, BaCa and UCa (mmol/mol). Leave gaps blank.

**2. Choose the conditions to test, and your tolerances.** A tolerance is how close the model must be to your measurement. Set these to suit your data, because the defaults for trace elements are larger than the values in many speleothems.

**3. Run it.** In the window, choose your file and set your tolerances on the **Your data** page. Type the conditions to test on the **Inputs** page, then click **Run with the CDA**. Or use a script:

```python
from cavecalc.forward_models import ForwardModels

settings = {
    # Conditions to test
    'soil_pCO2': [5000, 8000],
    'soil_d13C': [-18, -21],
    'gas_volume': [50, 200],
    'cave_pCO2': 260,
    'atm_d18O': -36,                     # rainfall, in VPDB
    'bedrock_MgCa': [25, 50],

    # Your data, and how close a model must be to match it
    'user_filepath': 'my_data.csv',
    'tolerance_d13C': 0.5,
    'tolerance_d18O': 0.5,
    'tolerance_MgCa': 0.3,
}

model = ForwardModels(settings=settings, output_dir='my_CDA_results')
model.run_models()
model.save()
```

A model step matches when it is within the tolerance for **every** proxy measured at that age. All the matches, and the conditions that gave them, are in `CDA_Results/Matches.csv` in your output folder. The window also sums them up for each age:

<img src="manual/figures/gui_matches.png" width="800" alt="The Matches tab of the Results page. For each age, it shows how many matches there are and the range of each condition that matched">

Three figures are saved too. This is one of them, from a bigger run on the same data:

<img src="manual/figures/cda_flow_path.png" width="700" alt="The flow path controls figure from the CDA, with box plots of the soil gas volume and f_ca values that match the data at each age">

*Each point is one match. Here, the carbonate at age 1000 only matches after more Ca has been lost (a lower `f_ca`) than at age 1500, so there was more prior precipitation.*

**If nothing matches,** check that rainfall d18O is in VPDB and that you set a bedrock value for every trace element you measured. Then test a wider range of conditions. Use a new output folder if you change your data.

## Problems and fixes

| Problem | Try this |
|---|---|
| `cavecalc` is not recognised, or `No module named 'cavecalc'` | Run `conda activate cavecalc` first. |
| `PHREEQC did not start` | Follow the instructions in the message. |
| `No module named 'tkinter'` | On Linux, run `sudo apt install python3-tk`. Anaconda already includes it. |
| CaveCalc can't write to `settings_results.csv` | Close the file in Excel, then run again. |
| No carbonate forms | Raise `soil_pCO2` or `gas_volume`, or lower `cave_pCO2`. |
| An update, or a change to the code, made no difference | Install it again, and use a new output folder. CaveCalc reuses saved results in an old one. |

There are more in section 10 of the [manual](CaveCalcV2_0_Manual.pdf).

## Find out more

These are all in the [user manual (PDF)](CaveCalcV2_0_Manual.pdf):

| To find out about | See |
|---|---|
| Running hundreds of models faster | Section 3 |
| The chemistry, `gas_volume` and the degassing modes | Section 4 |
| Radiocarbon, pyrite, aragonite, re-precipitation and your own partition coefficients | Section 5 |
| Graphs, and using your results in Python or MATLAB | Sections 6 and 7 |
| The CDA, with a full worked example | Section 8 |
| The databases and the code | Section 9 |
| Every input and output | Appendices A and B |

## Cite

If you use CaveCalcV2.0, please cite it, and the original model:

- Hollowood, S. (2027). CaveCalcV2.0 (version 2.0.2) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.25799169
- Owen, R., Day, C.C. and Henderson, G.M. (2018). CaveCalc: A new model for speleothem chemistry and isotopes. *Computers & Geosciences*, 119, 115-122. https://doi.org/10.1016/j.cageo.2018.06.011

## Contact

Questions and suggestions are welcome. Open an [issue](https://github.com/Samhollowood/CaveCalcV2.0/issues) or [email Samuel Hollowood](mailto:samuel.hollowood@earth.ox.ac.uk). If you can't reach that address, use [hollowood16@gmail.com](mailto:hollowood16@gmail.com).

## Licence

CaveCalcV2.0 is licensed under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). You can use, share and adapt it for non-commercial work, such as research and teaching, as long as you give credit. You can't sell it or use it commercially. The full text is in [LICENSE](LICENSE).

It is modified from [CaveCalc version 1](https://github.com/Rob-Owen/cavecalc) by Robert Owen (Owen et al., 2018). The main changes are the CDA, aragonite, U/Ca and user-decided partition coefficients. Version 1 was released under the MIT licence, which still covers the parts of the code that come from it. That licence is included here and in [NOTICE.txt](NOTICE.txt).

<details>
<summary>Licence of CaveCalc version 1 (MIT)</summary>

```
MIT License

Copyright (c) 2017 Robert Owen

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

</details>

CaveCalcV2.0 uses [PHREEQC](https://www.usgs.gov/software/phreeqc-version-3) through phreeqpy, along with numpy, scipy, pandas, matplotlib, seaborn and inflection. Thank you to everyone who develops them. Samuel J. Hollowood is funded by a UKRI NERC DTP Award (NE/S007474/1) and gratefully acknowledges their support.
