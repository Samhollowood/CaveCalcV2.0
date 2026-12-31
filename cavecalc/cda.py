"""The Carbonate Data Analyser (CDA).

The CDA compares CaveCalc models with measured speleothem data. If the user has
given a file of measured data ('user_filepath'), it runs after every model.

The match rule
    Each step of the model is compared with each row (age) of measured data.
    They match if carbonate forms at that step, and
        |CaveCalc - measured| <= tolerance
    for every proxy measured in that row. See is_match().

Functions, in the order they are used:
    prepare_CDA         - checks the measured data before any models are run
    run_CDA             - runs the CDA on one finished model
        read_measured_data  - reads the user's .csv file
        modelled_carbonate  - gets the modelled proxies at one step
        is_match            - applies the match rule
        match_record        - one row of Matches.csv
        output_record       - one row of All_outputs.csv
        save_...            - add the results to the .csv files
"""

import math
import os
import numpy as np
import pandas as pd

# The proxies the CDA can compare, and the CaveCalc output each one is compared
# with. {} is the mineral that forms (Calcite or Aragonite).
MODEL_OUTPUTS = {
    'd13C'  : 'd13C_{}',
    'd18O'  : 'd18O_{}',
    'MgCa'  : 'Mg/Ca(mol/mol)_{}',
    'DCP'   : 'DCP',
    'd44Ca' : 'd44Ca_{}',
    'SrCa'  : 'Sr/Ca(mol/mol)_{}',
    'BaCa'  : 'Ba/Ca(mol/mol)_{}',
    'UCa'   : 'U/Ca(mol/mol)_{}' }

PROXIES = list(MODEL_OUTPUTS)

# Measured in mmol/mol, but modelled in mol/mol
TRACE_ELEMENTS = ['MgCa', 'SrCa', 'BaCa', 'UCa']

# Model inputs saved with the results
SAVED_INPUTS = [
    'temperature', 'kinetics_mode',
    'atm_O2', 'atm_d18O', 'atm_pCO2', 'atm_d13C', 'atm_R14C',
    'soil_O2', 'soil_R14C', 'soil_d13C', 'soil_pCO2',
    'soil_Ba', 'soil_Ca', 'soil_Mg', 'soil_Sr', 'soil_U',
    'bedrock_BaCa', 'bedrock_MgCa', 'bedrock_SrCa',
    'bedrock_UCa', 'bedrock_d13C', 'bedrock_d44Ca',
    'bedrock_mineral', 'bedrock_pyrite',
    'gas_volume', 'reprecip', 'precipitate_mineralogy', 'cave_pCO2',
    'cave_R14C', 'cave_d13C']

# Model inputs listed in Input_Ranges.csv
RANGE_INPUTS = [
    'soil_pCO2', 'soil_d13C', 'cave_pCO2', 'gas_volume', 'temperature',
    'atm_d18O', 'bedrock_pyrite', 'soil_U', 'bedrock_UCa', 'soil_Mg',
    'bedrock_MgCa', 'soil_Ba', 'bedrock_BaCa', 'soil_Sr', 'bedrock_SrCa',
    'soil_O2', 'soil_R14C', 'atm_pCO2', 'atm_d13C']


# Reading the measured data

def read_measured_data(file_path):
    """Read the user's measured speleothem data for the CDA.

    Column names are matched after removing capitals, spaces and symbols, so
    'Mg/Ca (mmol/mol)' is read as MgCa.

    Args:
        file_path (str): Path to the user's .csv file.
    Returns:
        A pandas DataFrame with simplified column names (e.g. 'mgca').
    Raises:
        FileNotFoundError or ValueError, with an explanation, if the file
        cannot be used.
    """

    if not os.path.isfile(file_path):
        raise FileNotFoundError("CDA: cannot find your measured data file:\n"
            "    %s\nCheck the path given in 'user_filepath'." % file_path)

    df = pd.read_csv(file_path)
    df.columns = df.columns.str.strip().str.lower().str.replace(
        r'[^a-z0-9]', '', regex=True)

    if find_column(df, 'age') is None:
        raise ValueError("CDA: your measured data needs a column with 'age' in "
            "its name.\n    File: %s" % file_path)

    columns = [find_column(df, p) for p in PROXIES]
    columns = [c for c in columns if c is not None]
    if not columns:
        raise ValueError("CDA: no proxy columns found in your measured data. "
            "Use names such as d13C, d18O, d44Ca, DCP, Mg/Ca, Sr/Ca, Ba/Ca or "
            "U/Ca.\n    File: %s" % file_path)

    for column in columns:
        if not pd.api.types.is_numeric_dtype(df[column]):
            raise ValueError("CDA: the column '%s' in your measured data "
                "contains text. Use numbers only, and leave gaps blank.\n"
                "    File: %s" % (column, file_path))
    return df


def find_column(df, name):
    """Return the first column with 'name' in its title, or None."""

    columns = [c for c in df.columns if name.lower() in c]
    return columns[0] if columns else None


def prepare_CDA(file_path, output_dir):
    """Check the measured data and output folder before any models are run.

    A copy of the measured data is kept in CDA_Results/Measured_data.csv. CDA
    results are added to on each run, so this makes sure that one folder only
    ever holds results for one set of measured data.

    Args:
        file_path (str): Full path to the user's .csv file.
        output_dir (str): The model output directory.
    Returns:
        True if CDA results already exist in the folder for this data.
    """

    df = read_measured_data(file_path)
    cda_dir = os.path.join(output_dir, 'CDA_Results')
    data_copy = os.path.join(cda_dir, 'Measured_data.csv')
    results_exist = os.path.exists(os.path.join(cda_dir, 'All_outputs.csv'))

    if results_exist:
        if not os.path.exists(data_copy):
            raise ValueError("CDA: this output folder holds results from an "
                "earlier version of the CDA. Choose a new output folder.\n"
                "    Folder: %s" % os.path.abspath(output_dir))
        with open(data_copy, 'r', encoding='utf-8') as f:
            previous = f.read().splitlines()
        if df.to_csv(index=False).splitlines() != previous:
            raise ValueError("CDA: this output folder holds results for "
                "different measured data. Choose a new output folder.\n"
                "    Folder: %s" % os.path.abspath(output_dir))
    else:
        os.makedirs(cda_dir, exist_ok=True)
        df.to_csv(data_copy, index=False, encoding='utf-8')

    return results_exist


# The match rule

def within_tolerance(modelled, measured, tolerance):
    """Test one proxy: is |modelled - measured| <= tolerance?

    A blank measurement puts no constraint on the match, so returns True.
    """

    if pd.isna(measured):
        return True
    if modelled is None:
        return False
    return bool(abs(modelled - measured) <= tolerance)


def is_match(modelled, measured, tolerances):
    """Does this model step match this row of measured data?

    Match rule: carbonate forms at this step, and every measured proxy
    satisfies |CaveCalc - measured| <= tolerance. Blank measurements are
    skipped, but at least one is needed.

    Args:
        modelled (dict): Modelled value of each proxy at this step.
        measured (dict): Measured value of each proxy in the user's file.
        tolerances (dict): Tolerance of each proxy.
    """

    comparisons = [(modelled[p], measured[p], tolerances[p]) for p in measured]

    carbonate_forms = not math.isnan(modelled['d13C'])
    any_measured = any(not pd.isna(value) for _, value, _ in comparisons)
    all_within = all(within_tolerance(*c) for c in comparisons)

    return carbonate_forms and any_measured and all_within


# Running the CDA

def run_CDA(simulator):
    """Compare a finished model with the user's measured data.

    Results are added to the .csv files in the CDA_Results folder:
        Matches.csv      - steps that match, with model inputs and residuals
        All_outputs.csv  - every step, matched or not
        Tolerances.csv   - tolerance used for each proxy
        Input_Ranges.csv - smallest and largest value of each model input

    Args:
        simulator: The caves.Simulator object, after its model has run.
    """

    settings = simulator.settings
    output = simulator.output

    # The CDA only runs if the user has provided measured data
    if not settings['user_filepath']:
        return

    data = read_measured_data(os.path.abspath(settings['user_filepath']))
    ages = data[find_column(data, 'age')].tolist()
    measured_data = {p: data[find_column(data, p)].tolist() for p in PROXIES
                     if find_column(data, p) is not None}
    tolerances = {p: settings['tolerance_' + p] for p in PROXIES}

    matches = []
    all_outputs = []
    for step in range(len(output['step_desc'])):
        modelled = modelled_carbonate(output, step,
                                      settings['precipitate_mineralogy'])
        water = {
            'f_ca'      : output['f_ca'][step],
            # the water just after the bedrock has dissolved
            'd13C_init' : output['d13C'][1],
            'Ca_init'   : output['Ca(mol/kgw)'][1] }

        for row, age in enumerate(ages):
            measured = {p: values[row] for p, values in measured_data.items()}

            all_outputs.append(
                output_record(age, modelled, measured, water, settings))
            if is_match(modelled, measured, tolerances):
                matches.append(
                    match_record(age, modelled, measured, water, settings))

    folder = os.path.join(os.getcwd(), 'CDA_Results')
    os.makedirs(folder, exist_ok=True)
    save_all_outputs(all_outputs, os.path.join(folder, 'All_outputs.csv'))
    save_tolerances(tolerances, os.path.join(folder, 'Tolerances.csv'))
    save_input_ranges(settings, os.path.join(folder, 'Input_Ranges.csv'))
    if matches:
        save_matches(matches, os.path.join(folder, 'Matches.csv'))


def modelled_carbonate(output, step, mineral):
    """Get the modelled value of each proxy at one step.

    Values are nan if no carbonate forms at this step. X/Ca ratios are
    converted from mol/mol to mmol/mol. No VSMOW to VPDB conversion is made:
    users must enter atm_d18O on the same scale as their measured CaCO3 d18O
    (normally VPDB).
    """

    modelled = {}
    for proxy, name in MODEL_OUTPUTS.items():
        value = output[name.format(mineral)][step]
        if value is None:
            value = np.nan
        elif proxy in TRACE_ELEMENTS:
            value = value * 1000
        modelled[proxy] = value
    return modelled


# Results tables. Residuals are always CaveCalc - measured.

def match_record(age, modelled, measured, water, settings):
    """Make one row of Matches.csv."""

    record = {'Age': age}
    for name in SAVED_INPUTS:
        record[name] = settings[name]
        if name == 'reprecip':
            record['d13C_init'] = water['d13C_init']
            record['Ca (mol/kgw)_init'] = water['Ca_init']
            record['f_ca'] = water['f_ca']

    for proxy in PROXIES:
        # d13C columns are always given, even if d13C was not measured
        if proxy in measured or proxy == 'd13C':
            value = measured.get(proxy, np.nan)
            residual = 'Residual' if proxy in ['d18O', 'MgCa'] else 'residual'
            record[proxy] = value
            record['CaveCalc ' + proxy] = modelled[proxy]
            record[proxy + ' ' + residual] = modelled[proxy] - value
    return record


def output_record(age, modelled, measured, water, settings):
    """Make one row of All_outputs.csv."""

    record = {'Age': age}
    for proxy in PROXIES:
        # d13C columns are always given, even if d13C was not measured
        if proxy in measured or proxy == 'd13C':
            value = measured.get(proxy, np.nan)
            record[proxy] = value
            record['CaveCalc ' + proxy] = modelled[proxy]
            if proxy == 'd18O':
                record['rainfall d18O'] = settings['atm_d18O']
            record[proxy + ' residual'] = modelled[proxy] - value
        if proxy == 'd13C':
            record['f_ca'] = water['f_ca']
            record['d13C_init'] = water['d13C_init']
            record['Ca (mol/kgw)'] = water['Ca_init']

    for name in SAVED_INPUTS:
        record[name] = settings[name]
    return record


# Saving the results

def save_all_outputs(records, path):
    """Add the results of this model to All_outputs.csv."""

    first_model = not os.path.exists(path)
    pd.DataFrame(records).to_csv(path, mode='a', header=first_model, index=False)
    if first_model:
        print("CDA was initialised for the first time in the output directory. "
              f"Created new {path}")


def save_matches(records, path):
    """Add the matches of this model to Matches.csv."""

    first_match = not os.path.exists(path)
    pd.DataFrame(records).to_csv(path, mode='a', header=first_match, index=False)
    if first_match:
        print(f"Match! Created new file '{path}' and saved results.")
    else:
        print(f"Match! Appended to '{path}' and saved results.")


def save_tolerances(tolerances, path):
    """Save the tolerances used to Tolerances.csv."""

    table = pd.DataFrame({'Proxy': list(tolerances),
                          'Tolerance Value': list(tolerances.values())})
    table.to_csv(path, index=False)


def save_input_ranges(settings, path):
    """Update the smallest and largest value of each input so far."""

    values = [settings[name] for name in RANGE_INPUTS]
    if os.path.exists(path):
        table = pd.read_csv(path)
        table['Minimum'] = np.fmin(table['Minimum'], values)
        table['Maximum'] = np.fmax(table['Maximum'], values)
    else:
        table = pd.DataFrame({'Variable': RANGE_INPUTS, 'Minimum': values,
                              'Maximum': values})
    table.to_csv(path, index=False)
