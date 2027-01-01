# CaveCalcV2.0

[![Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/Samhollowood/CaveCalcV2.0/main?urlpath=lab%2Ftree%2Fexamples%2Fquick_start.ipynb)
[![License: CC BY-NC 4.0](https://img.shields.io/badge/License-CC%20BY--NC%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by-nc/4.0/)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25799169.svg)](https://doi.org/10.5281/zenodo.25799169)
[![Latest release](https://img.shields.io/github/v/release/Samhollowood/CaveCalcV2.0)](https://github.com/Samhollowood/CaveCalcV2.0/releases)

CaveCalcV2.0 models the chemistry of cave dripwater and speleothems (stalagmites and other cave carbonates). You describe the soil, bedrock and cave. The model then calculates the isotopes and trace elements of the carbonate that forms.

<img src="manual/figures/how_it_works.svg" width="800" alt="Diagram of the four steps: rainwater takes up CO2 in the soil, dissolves bedrock, loses CO2 in the cave, and carbonate forms. Steps 3 and 4 repeat.">

*The four steps of a model. Blue names are the main inputs for steps 1 to 3, and the results for step 4.*

It can also work the other way round. The **Carbonate Data Analyser (CDA)** compares your measured speleothem data with many model runs, and tells you which soil, bedrock and cave conditions could explain your measurements.

## Three ways to use it

| | What you need | How to start |
|---|---|---|
| **In your browser** | Nothing | [Open the quick start](https://mybinder.org/v2/gh/Samhollowood/CaveCalcV2.0/main?urlpath=lab%2Ftree%2Fexamples%2Fquick_start.ipynb). It can take a few minutes to load. |
| **A window with boxes and buttons** (the GUI) | Python, but no programming | [Install CaveCalc](#installation), then type `cavecalc`. |
| **Python scripts** | A little Python | [Install CaveCalc](#installation), then copy [this script](#option-2-a-python-script). |

The quick start runs some models, draws a graph and compares CaveCalc with example data. If you have Jupyter, you can also open it on your own computer: it is [`examples/quick_start.ipynb`](examples/quick_start.ipynb).

**New to CaveCalc? Read the [user manual (PDF)](CaveCalcV2_0_Manual.pdf).** It covers everything on this page in more detail, with figures and worked examples.

CaveCalcV2.0 is modified from [CaveCalc version 1](https://github.com/Rob-Owen/cavecalc) by Robert Owen (Owen et al., 2018). Version 2 and the CDA are under active development, so the code may be more prone to errors than a stable release. Please get in touch with anything you find.

## Contents

1. [What's new in version 2](#whats-new-in-version-2)
2. [Installation](#installation)
3. [Run your first model](#run-your-first-model)
4. [How the model works](#how-the-model-works)
5. [Model inputs](#model-inputs)
6. [Which d18O scale to use](#which-d18o-scale-to-use)
7. [Carbonate Data Analyser (CDA)](#carbonate-data-analyser-cda)
8. [Aragonite](#aragonite)
9. [Using your own partition coefficients](#using-your-own-partition-coefficients)
10. [Model outputs](#model-outputs)
11. [Plotting](#plotting)
12. [Problems and fixes](#problems-and-fixes)
13. [For developers](#for-developers)
14. [Citing, contact and licence](#citing-contact-and-licence)

## What's new in version 2

- **Carbonate Data Analyser (CDA):** compares model runs with your measured data.
- **Aragonite:** the speleothem can form as calcite or aragonite.
- **U/Ca:** uranium is included as well as Mg, Sr and Ba.
- **Your own partition coefficients:** set them as inputs, without editing the database files.
- **One results table:** settings and results are saved together in a single `.csv` file.

## Installation

You need **Python 3.10 or newer**. If you don't have Python, [Anaconda](https://www.anaconda.com/download) is the easiest way to get it, and it includes everything the GUI needs.

Open **Anaconda Prompt** (Windows) or **Terminal** (Mac and Linux), and paste in the commands below, one line at a time.

**Step 1. Make a separate environment.** This keeps CaveCalc apart from your other Python projects.

```shell
conda create -n cavecalc python=3.12
conda activate cavecalc
```

**Step 2. Install CaveCalc.** This also installs PHREEQC, the chemistry program that it uses.

```shell
pip install cavecalc
```

**Step 3. Open it.**

```shell
cavecalc
```

The CaveCalc window should appear. The first time can take a little longer.

**Next time**, you only need two commands: `conda activate cavecalc`, then `cavecalc`.

### Getting the example scripts

The example scripts and data come with the full download. Click the green **Code** button at the top of this page, choose **Download ZIP** and unzip it. If you have [Git](https://git-scm.com/downloads), you can use this instead:

```shell
git clone https://github.com/Samhollowood/CaveCalcV2.0.git
```

Use `cd` to move into the folder, then try the first example. If you used the ZIP, the folder is called `CaveCalcV2.0-main`, and Windows may put it inside another folder with the same name. A graph of d13C against Ca concentration should appear.

```shell
cd CaveCalcV2.0
cd examples
python example1.py
```

### Updating to a newer version

```shell
conda activate cavecalc
pip install --upgrade cavecalc
```

Use a new output folder for your next models. If you change the code yourself, run `pip install .` in the CaveCalcV2.0 folder to use your version.

## Run your first model

### Option 1: the GUI

```shell
cavecalc
```

1. Click a heading, such as **Soil Gas End-member**, to open it. Hover over a name to see what it does.
2. Change any values you want. Anything you leave alone keeps its default value. Inputs in red have the most influence.
3. To run several models at once, type several values with spaces between them (for example `1000 5000 10000`). You can also click `*` to make evenly spaced values.
4. Choose an **Output Directory** (the folder for your results).
5. Click **Run CaveCalc only!**. A message tells you when it has finished and where your results are. Until then, the window won't respond to clicks. Progress appears in the window where you typed the command.

**To draw a graph**, click **CaveCalc Output**, then **Open Plotting Window**, then **Plot Graph**. Your latest models are already loaded and a first graph is filled in. Change the variables to plot something else.

<img src="manual/figures/gui_open.png" width="800" alt="The CaveCalc window, with the soil gas, cave air, bedrock dissolution and general sections open">

*The GUI with four sections open. This is set up to run three models, one for each value of Soil Gas pCO2.*

### Option 2: a Python script

Save this as `my_model.py` and run it with `python my_model.py`:

```python
from cavecalc.forward_models import ForwardModels

# Only list the inputs you want to change
settings = {
    'soil_pCO2': [5000, 10000, 20000],   # a list runs one model per value
    'soil_d13C': -22,
    'gas_volume': 100,
    'cave_pCO2': 500,
    'temperature': 15,
}

model = ForwardModels(settings=settings, output_dir='my_first_results')
model.run_models()
model.save()
```

Your results are in `my_first_results/settings_results.csv`, which opens in Excel. To draw them as a graph, see [Plotting](#plotting).

If you give lists for more than one input, CaveCalc runs **every combination**. Three values of `soil_pCO2` and four of `gas_volume` make 12 models. Each model takes one or two seconds, so start small.

If you have many models, you can run several at the same time. This needs the extra first line shown here, and doesn't work with the CDA:

```python
from cavecalc.forward_models import ForwardModels

if __name__ == '__main__':
    settings = {'temperature': [5, 10, 15, 20]}
    model = ForwardModels(settings=settings, output_dir='my_parallel_results')
    model.run_models(mode='Parallel')
    model.save()
```

### Scripts to copy

These come with the [full download](#getting-the-example-scripts).

| Script | What it does |
|---|---|
| `API_model/run_models.py` | Runs your own models. It lists most of the inputs |
| `API_model/run_CDA.py` | Runs the CDA on example data |
| `examples/quick_start.ipynb` | The quick start, for Jupyter |
| `examples/example1.py` | Runs one model with the default inputs and plots it |
| `examples/example2.py` | Compares calcite and dolomite bedrock |
| `examples/example3.py` | Shows how temperature changes bedrock dissolution |
| `examples/example4.py` | For programmers: lets the water react with bedrock while it degasses |

## How the model works

Each model follows one parcel of water from the soil to the cave, as in the diagram at the top of this page:

1. **Soil:** rainwater takes up CO2 from the soil gas.
2. **Bedrock:** the water dissolves bedrock until it is saturated.
3. **Degassing:** the water loses a little CO2, as it does in a cave.
4. **Carbonate forms:** losing CO2 makes calcite or aragonite form.

Steps 3 and 4 repeat until the water reaches the CO2 level of the cave air (`cave_pCO2`). The results record every one of these steps, so one model gives a series of carbonate compositions. Early steps show carbonate that formed first. Later steps show carbonate that formed after more had already been lost along the way, which is known as prior carbonate precipitation.

If the water has less CO2 than the cave air, it doesn't degas and no carbonate forms.

## Model inputs

These are the inputs most people change. Any input you leave out uses its default.

| Input | Meaning | Units | Default |
|---|---|---|---|
| `soil_pCO2` | CO2 in the soil gas | ppmv | 20000 |
| `soil_d13C` | d13C of the soil gas CO2 | ‰ VPDB | -25 |
| `soil_R14C` | Radiocarbon of the soil gas CO2 | pMC | 100 |
| `atm_R14C` | Radiocarbon of the atmosphere, used to calculate DCP | pMC | 100 |
| `gas_volume` | Total soil gas that the water exchanges with while bedrock dissolves. 0 is a closed system. Higher is more open. | L per kg of water | 10 |
| `cave_pCO2` | CO2 in the cave air, where degassing stops | ppmv | 1000 |
| `temperature` | Temperature | °C | 20 |
| `atm_d18O` | d18O of the rainfall | ‰, see [d18O scale](#which-d18o-scale-to-use) | -10 |
| `bedrock_mineral` | `'Calcite'`, `'Dolomite'` or `'Aragonite'` | | `'Calcite'` |
| `bedrock_d13C` | d13C of the bedrock | ‰ VPDB | 0 |
| `bedrock_d18O` | d18O of the bedrock | ‰, same scale as rainfall | 0 |
| `bedrock_d44Ca` | d44Ca of the bedrock | ‰ | 0 |
| `bedrock_MgCa`, `bedrock_SrCa`, `bedrock_BaCa`, `bedrock_UCa` | Trace elements in the bedrock | mmol/mol | 0 |
| `precipitate_mineralogy` | Speleothem mineral, `'Calcite'` or `'Aragonite'` | | `'Calcite'` |

<img src="manual/figures/input_effects.png" width="700" alt="Four graphs of how gas volume, loss of Ca and temperature change the isotopes, DCP and trace elements of the carbonate">

*How some inputs change the carbonate. **A** and **B**: a more open system (a higher `gas_volume`) gives lower d13C and DCP. **C**: as Ca is lost, Mg/Ca and Sr/Ca rise in calcite, but Sr/Ca falls in aragonite. **D**: d18O falls as temperature rises, and is higher in aragonite.*

Things to know:

- **Gas volume** is not the gas in the pores at one moment. It is all the soil gas that the water meets as the rock dissolves, so values of 100 or more are realistic. The [manual](CaveCalcV2_0_Manual.pdf) explains how to choose one.
- **Trace elements start at 0.** If you don't set a bedrock (or soil) value for Mg, Sr, Ba or U, the modelled speleothem contains none of it.
- **Dolomite bedrock** ignores `bedrock_MgCa` and uses equal amounts of Mg and Ca.
- **Oxygen gas is a fraction.** For `soil_O2`, `atm_O2` and `cave_O2`, enter 0.21 for 21%.
- **Pyrite** (`bedrock_pyrite`, in moles) needs oxygen in the soil gas to react, so set `soil_O2` above 0 as well.
- **Radiocarbon and DCP:** DCP is calculated relative to `atm_R14C`. Either leave `atm_R14C` at 100 and enter `soil_R14C` relative to it (95 means 5% less than the atmosphere), or enter real values for both. Don't change only `atm_R14C`.
- **Atmosphere inputs** (`atm_pCO2`, `atm_d13C`, `atm_O2`) only matter if `atmo_exchange` is above 0. This is the fraction of atmosphere mixed into the soil gas, from 0 to 1. `atm_d18O` and `atm_R14C` are different and are always used.
- **Re-precipitation** (`reprecip`) lets carbonate form again while the bedrock dissolves, so the water exchanges carbon with the rock. This raises d13C and DCP. `bedrock` then sets how much rock the water can exchange with. The default of 10 mol gives almost complete exchange and a DCP close to 100%, so use a small value such as 0.003 to 0.1. It can't be used with calcite bedrock and an aragonite speleothem.
- **Step size:** `co2_decrement` is the fraction of dissolved CO2 removed at each step (default 0.5). Smaller values, such as 0.1, give more precise d13C but take longer.
- **Degassing style:** `kinetics_mode` changes how degassing and precipitation happen. The default is `'multi_step_degassing'`. Real dripwater is often supersaturated, and `'allow_supersaturation'` lets the model do the same: carbonate only forms once the saturation index reaches `calcite_sat_limit`. The [manual](CaveCalcV2_0_Manual.pdf) explains every option. The other cave air inputs (`cave_d13C`, `cave_d18O`, `cave_R14C`, `cave_O2`, `cave_air_volume`) are only used by `'single_step_degassing'`.

The full list, with defaults, is in [`cavecalc/data/defaults.py`](cavecalc/data/defaults.py). The [manual](CaveCalcV2_0_Manual.pdf) explains each one.

## Which d18O scale to use

Rainfall d18O is usually reported on the VSMOW scale. Speleothem d18O is usually reported on the VPDB scale. The two differ by about 30 ‰.

**CaveCalc does not convert between them.** The carbonate d18O comes out on whichever scale you used for the rainfall:

| You enter `atm_d18O` in | Modelled carbonate d18O is in |
|---|---|
| VPDB | VPDB |
| VSMOW | VSMOW |

**For the CDA, enter `atm_d18O` in VPDB**, so that it matches your measured data. Convert rainfall values first with:

```
VPDB = (0.97001 x VSMOW) - 29.99
```

For example, rainfall of -5.68 ‰ VSMOW is -35.5 ‰ VPDB, so you would enter `-35.5`. In the GUI, the **Preview as VPDB** button does this sum for you. It doesn't change the box, so type the VPDB value in yourself.

Use the same scale for `bedrock_d18O` and `cave_d18O` as you use for rainfall.

The other isotopes don't have this problem. d13C is always VPDB. For d44Ca, use the same standard (such as SRM 915a) for your bedrock, soil and measured data.

## Carbonate Data Analyser (CDA)

The CDA finds which model runs could explain your measured speleothem data.

### Step 1. Prepare your measured data

Make a `.csv` file with one row per age and one column per proxy. In Excel, use **Save As** and choose CSV. `CDA_template.csv` is a blank example.

```
Age,d13C,d18O,MgCa
500,-10,-7.5,0.3
1000,-5,-7.5,1.2
1500,-7.5,-8,0.7
```

- You need an age column, with "age" in its name, and at least one proxy. The figures use this name as their axis label, so include the units, for example `Age (ka)`.
- You can use any of these: d13C, d18O, d44Ca, DCP, Mg/Ca, Sr/Ca, Ba/Ca and U/Ca. Names such as `MgCa`, `Mg/Ca` and `Mg/Ca (mmol/mol)` all work.
- Units are ‰ for isotopes (VPDB for d13C and d18O), % for DCP and mmol/mol for trace elements.
- Leave gaps blank. Don't type text such as `n.d.` or `<0.1`.

### Step 2. Choose your tolerances

The tolerance is how close the model must be to your measurement to count as a match.

| Input | Default | Input | Default |
|---|---|---|---|
| `tolerance_d13C` | 1 ‰ | `tolerance_MgCa` | 0.5 mmol/mol |
| `tolerance_d18O` | 1 ‰ | `tolerance_SrCa` | 0.3 mmol/mol |
| `tolerance_d44Ca` | 1 ‰ | `tolerance_BaCa` | 0.3 mmol/mol |
| `tolerance_DCP` | 3 % | `tolerance_UCa` | 0.3 mmol/mol |

Set these to suit your own data. The trace element defaults are often much larger than the values in real speleothems, especially for Ba/Ca and U/Ca. If the tolerance is larger than your measurements, almost every model will match.

### Step 3. Run it

**In the GUI:** open **CDA Settings**, browse to your data file, set your model inputs and click **Run CaveCalc with CDA!**.

**In a script:**

```python
from cavecalc.forward_models import ForwardModels

settings = {
    # Conditions to test
    'soil_pCO2': [2000, 5000, 8000],
    'soil_d13C': [-18, -21],
    'gas_volume': [50, 200],
    'cave_pCO2': 260,
    'atm_d18O': -35.5,              # rainfall, converted to VPDB
    'bedrock_MgCa': [50, 100],

    # CDA
    'user_filepath': 'Example_CDA.csv',
    'tolerance_d13C': 0.5,
    'tolerance_d18O': 0.5,
    'tolerance_MgCa': 0.3,
}

model = ForwardModels(settings=settings, output_dir='my_CDA_results')
model.run_models()
model.save()
```

Run the script from the folder that holds your data file, or give the full path to the file in `user_filepath`.

To try the full example, which runs 288 models and takes several minutes, get the [full download](#getting-the-example-scripts) and run:

```shell
cd API_model
python run_CDA.py
```

If there are matches, three figures open one at a time. Close each one to see the next. They are also saved for you.

### How a match is decided

The CDA looks at every step where carbonate forms, in every model, and compares it with every row of your data. A step matches a row when this is true for **all** the proxies measured in that row:

```
|CaveCalc value - measured value| <= tolerance
```

- Blank cells are skipped. The other proxies in that row must still match.
- If you measured a trace element but left its bedrock value at 0, the model value is 0. It is compared like any other value, so it will only match if your measurement is within the tolerance of 0.
- One model can match several rows, and can match the same row at several steps.

### CDA results

These are saved in a `CDA_Results` folder inside your output folder:

| File | Contents |
|---|---|
| `Matches.csv` | Every match, with the model inputs that produced it. This is the main result. It is only made if there are matches. |
| `All_outputs.csv` | Every step of every model, matched or not |
| `Tolerances.csv` | The tolerances from your latest run |
| `Input_Ranges.csv` | The smallest and largest value tested for the main inputs |
| `Measured_data.csv` | A copy of your measured data |
| `CO2_processes`, `flow_path_controls`, `model_data_comparison` | The three figures, as `.png` and `.pdf` |

<img src="manual/figures/cda_flow_path.png" width="700" alt="The flow path controls figure from the CDA, with box plots of the soil gas volume and f_ca values that match the data at each age">

*`flow_path_controls` from the full example. Each point is one match with the data at that age. In panel B, the carbonate at age 1000 only matches after about half of the Ca has been lost (`f_ca` of about 0.5). At age 1500, only about 20% has been lost. So there was more prior precipitation at age 1000. Nothing matched at age 500, so it isn't shown.*

Residuals in these files are the CaveCalc value minus the measured value. The files also give `f_ca` (the fraction of Ca left in the water), `d13C_init` (d13C of the dissolved carbon just after the bedrock dissolves) and the Ca concentration at the same point.

### Tips

- **Start wide, then narrow down.** Test a broad range of conditions with a few values each. Then add more values around the ones that match.
- **Adding more runs:** use the same output folder and new matches are added to the old ones.
- **Changing your measured data:** use a new output folder. CaveCalc stops with a message if you forget.
- **If a run is interrupted:** start again in a new output folder. Otherwise some matches will be counted twice.
- **Reading the box plots:** they show the inputs that produced a match, so they can only include values you tested.
- **Cave pCO2:** this only sets where degassing stops. Earlier steps are the same whatever value you choose, so matched `cave_pCO2` values are usually not a reconstruction of past cave air.

## Aragonite

To form aragonite, set **Precipitate mineralogy** to `Aragonite` in the GUI (under **Aragonite/Calcite Mode**), or in a script:

```python
'precipitate_mineralogy': 'Aragonite'
```

CaveCalc switches to the aragonite database for you. Output names then end in `_Aragonite` instead of `_Calcite`, for example `d13C_Aragonite`.

## Using your own partition coefficients

A partition coefficient (D) is the trace element to Ca ratio in the carbonate, divided by the ratio in the water. CaveCalc takes these from its database. If you have values for your own cave, you can use them instead:

| Input | Replaces | Form |
|---|---|---|
| `D_MgCa` | D for Mg/Ca | A number above 0 |
| `D_SrCa` | D for Sr/Ca | A number above 0 |
| `D_BaCa` | D for Ba/Ca | A number above 0 |
| `D_UCa` | D for U/Ca | A number above 0 |
| `D_44Ca` | Ca isotope fractionation | 1000 ln(alpha) in ‰, usually negative |

```python
'D_MgCa': 0.02,
'D_44Ca': -0.85,
```

In the GUI, these are under **Partition Coefficient Overrides**. Leave a box blank to use the database value.

Your value applies to whichever mineral is forming, and stays the same at every temperature. Values far outside the published range can stop the model from solving.

## Model outputs

Each run saves these in your output folder:

| File | Contents |
|---|---|
| `settings_results.csv` | All settings and results in one table. Start here. |
| `settings.pkl`, `results.pkl` | The same information, for CaveCalc's own plotting tools |

In `settings_results.csv`, each row is one step of one model. The `Model` column says which model, and `step_desc` says which step:

| `step_desc` | Step |
|---|---|
| `initial_water` | Soil water, before it meets the bedrock |
| `dissolve bedrock` | Water after the bedrock has dissolved |
| `Kinetic Degassing, CaCO3_precipitation` | One degassing step, with the carbonate that formed |

The most useful columns are below. For aragonite, replace `_Calcite` with `_Aragonite`.

| Column | Meaning |
|---|---|
| `d13C_Calcite`, `d18O_Calcite`, `d44Ca_Calcite` | Isotopes of the carbonate formed at that step (‰) |
| `Mg/Ca(mol/mol)_Calcite` (also Sr, Ba, U) | Trace elements in the carbonate, in **mol/mol**. Multiply by 1000 for mmol/mol. |
| `DCP` | Dead carbon proportion (%) |
| `f_ca` | Fraction of Ca left in the water. 1 is just after the bedrock dissolves. Lower means more carbonate has been lost. |
| `d13C`, `d18O`, `d44Ca`, `Mg/Ca(mol/mol)` | The same measurements for the water |
| `Ca(mol/kgw)`, `C(mol/kgw)`, `pH` | Water chemistry |
| `si_Calcite`, `si_Aragonite` | Saturation index. Above 0, the mineral can form. |

If you run more models in the same folder, they are added to this table. Models that are already there are not repeated.

If you run the same settings again in the same folder, CaveCalc reuses the saved results to save time. **Use a new folder after updating CaveCalc or editing its database**, or you will get the old results back.

## Plotting

**Compare models as lines.** This plots carbonate d13C as Ca is lost from the water, with one line per model:

```python
import cavecalc.analyse as cca

e = cca.Evaluate()
e.load_data('my_first_results')           # your output folder
e = e.filter_by_index(0, n=True)          # leave out the first step (soil water)
e.plot_models(x_key='f_ca', y_key='d13C_Calcite', label_with='soil_pCO2')
cca.plt.show()
```

<img src="manual/figures/first_plot.png" width="450" alt="Graph of calcite d13C against f_ca, with one line for each of three soil pCO2 values">

*The graph this makes. Water loses Ca from right to left, and d13C rises as it does.*

**Compare one step from each model.** This plots the final step of each model as points:

```python
import cavecalc.analyse as cca

e = cca.Evaluate()
e.load_data('my_first_results')
e.plot_points('o', x_key='f_ca', y_key='d13C_Calcite', plot_index=-1, label_with='soil_pCO2')
cca.plt.show()
```

`plot_index` picks the step: `0` is the soil water, `1` is after the bedrock dissolves and `-1` is the final step. `x_key` and `y_key` can be any output column, and `label_with` can be any input.

**Redraw the CDA figures** from saved results. In the GUI, open **CDA Settings**, choose your data file and results folder, and click **Plot**. In a script:

```python
import cavecalc.analyse as cca

plotter = cca.CDAPlotter()
plotter.plot_CDA('Example_CDA.csv', 'my_CDA_results/CDA_Results')
```

**Use the results in MATLAB.** This saves all your models to `my_results.mat`:

```python
import cavecalc.analyse as cca

e = cca.Evaluate()
e.load_data('my_first_results')
e.save_all_mat('my_results')
```

## Problems and fixes

| Problem | Try this |
|---|---|
| `PHREEQC did not start` | Follow the instructions in the message. |
| `cavecalc` is not recognised, or `No module named 'cavecalc'` | Run `conda activate cavecalc` first. If that doesn't help, repeat step 2 of the [installation](#installation). |
| The window says it is not responding | It is probably still running your models. Look for progress in the window where you typed `cavecalc`. |
| `No module named 'tkinter'` | On Linux, run `sudo apt install python3-tk`. Anaconda already includes it. |
| An update or my own changes made no difference | See [Updating](#updating-to-a-newer-version), and use a new output folder. |
| The CDA finds no matches | Check that rainfall d18O is in VPDB. Check that bedrock values are set for every trace element you measured. Then widen your input ranges or tolerances. |
| The CDA says the folder holds results for different data | Your measured data has changed. Use a new output folder. |
| No carbonate forms | `soil_pCO2` must be high enough for the water to degas in the cave. Raise `soil_pCO2` or `gas_volume`, or lower `cave_pCO2`. With `allow_supersaturation`, try a lower `calcite_sat_limit` too. |
| PHREEQC gives an error, or says it has not converged | One of the inputs is probably extreme. Check that oxygen is a fraction and that partition coefficients are realistic. |

## For developers

| Folder or file | Contents |
|---|---|
| `cavecalc/caves.py` | The core chemistry, and the link to PHREEQC |
| `cavecalc/forward_models.py` | Runs and saves batches of models |
| `cavecalc/cda.py` | The Carbonate Data Analyser (CDA) |
| `cavecalc/util.py` | Reads the database and processes results |
| `cavecalc/analyse.py` | Loads and plots results |
| `cavecalc/setter.py` | Checks inputs and builds combinations of them |
| `cavecalc/data/` | Default inputs, input limits and the `calcite.dat` and `aragonite.dat` databases |
| `cavecalc/gui/` | The GUI |
| `API_model/`, `examples/`, `scripts/` | Scripts to copy, examples, and the files that open the GUI |

To add a new input, add it to `cavecalc/data/defaults.py`, `cavecalc/data/types_and_limits.py`, `cavecalc/gui/mapping.py` and `cavecalc/gui/layout.py`.

**To release a new version**, change the version number in `setup.py` and `CITATION.cff`, then publish a release on GitHub with the same number (for example `v2.0.2`). It goes to PyPI and Zenodo automatically.

## Citing, contact and licence

If you use CaveCalcV2.0, please cite it:

- Hollowood, S. (2027). CaveCalcV2.0 (version 2.0.1) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.25799169

Please also cite the original model:

- Owen, R., Day, C.C. and Henderson, G.M. (2018). CaveCalc: A new model for speleothem chemistry and isotopes. *Computers & Geosciences*, 119, 115-122. https://doi.org/10.1016/j.cageo.2018.06.011

Questions and suggestions are welcome. Open an [issue](https://github.com/Samhollowood/CaveCalcV2.0/issues) or [email Samuel Hollowood](mailto:samuel.hollowood@earth.ox.ac.uk). If you can't reach that address, use [hollowood16@gmail.com](mailto:hollowood16@gmail.com).

[![License: CC BY-NC 4.0](https://i.creativecommons.org/l/by-nc/4.0/88x31.png)](https://creativecommons.org/licenses/by-nc/4.0/)

CaveCalcV2.0 is licensed under a [Creative Commons Attribution-NonCommercial 4.0 International Licence](https://creativecommons.org/licenses/by-nc/4.0/) (CC BY-NC 4.0). The full text is in [LICENSE](LICENSE).

- You can use, share and adapt CaveCalcV2.0 for non-commercial work, such as research and teaching, as long as you give credit.
- You can't sell CaveCalcV2.0 or use it commercially.

**Modified from CaveCalc version 1.** CaveCalcV2.0 is a modified version of [CaveCalc version 1](https://github.com/Rob-Owen/cavecalc) by Robert Owen (Owen et al., 2018). The main changes are the CDA, aragonite, U/Ca and user-decided partition coefficients. Version 1 was released under the MIT licence, which still covers the parts of the code that come from it. That licence is included in full here and in [NOTICE.txt](NOTICE.txt).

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

It uses [PHREEQC](https://www.usgs.gov/software/phreeqc-version-3) through phreeqpy, along with numpy, scipy, pandas, matplotlib, seaborn and inflection. These are installed automatically. Thank you to everyone who develops them.

Samuel J. Hollowood is funded by a UKRI NERC DTP Award (NE/S007474/1) and gratefully acknowledges their support.
