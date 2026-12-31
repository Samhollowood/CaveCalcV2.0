"""Check that an installed copy of CaveCalc works and gives the right numbers.

GitHub runs this after every push and once a week (see
.github/workflows/install-test.yml). You can also run it yourself:

    python tests/check_install.py
"""

import os
import tempfile
import matplotlib
matplotlib.use('agg')   # draw graphs without opening windows
import pandas as pd
from cavecalc.caves import phreeqc_library
from cavecalc.forward_models import ForwardModels

# Bedrock used for the calcite and aragonite models
BEDROCK = {'bedrock_MgCa': 30, 'bedrock_SrCa': 0.3, 'bedrock_BaCa': 0.01,
           'bedrock_UCa': 0.0005}

# Expected values at the last step of each model
EXPECTED = {
    'Calcite': {
        'f_ca': 0.3602632,
        'pH': 7.969039,
        'd13C_Calcite': -9.613052,
        'd18O_Calcite': 19.2124,
        'd44Ca_Calcite': -0.007544302,
        'DCP': 19.82457,
        'Mg/Ca(mol/mol)_Calcite': 0.001243182,
        'Sr/Ca(mol/mol)_Calcite': 9.618572e-05,
        'Ba/Ca(mol/mol)_Calcite': 2.879735e-06,
        'U/Ca(mol/mol)_Calcite': 1.119039e-07,
    },
    'Aragonite': {
        'f_ca': 0.4045797,
        'pH': 8.02837,
        'd13C_Aragonite': -9.064583,
        'd18O_Aragonite': 19.99569,
        'd44Ca_Aragonite': -0.1252303,
        'DCP': 19.82457,
        'Mg/Ca(mol/mol)_Aragonite': 7.730544e-05,
        'Sr/Ca(mol/mol)_Aragonite': 0.0003057856,
        'Ba/Ca(mol/mol)_Aragonite': 1.026107e-05,
        'U/Ca(mol/mol)_Aragonite': 3.450439e-07,
    },
}

# Carbonate that forms again as the bedrock dissolves (reprecip), with some
# pyrite. The rock is calcite, aragonite and dolomite in turn.
REPRECIP = {'reprecip': True, 'bedrock': 0.01, 'temperature': 10,
            'bedrock_pyrite': 1e-5, 'soil_O2': 0.2,
            'bedrock_mineral': ['Calcite', 'Aragonite', 'Dolomite']}
EXPECTED_REPRECIP = {
    'Calcite': {'d13C_Calcite': -3.148359, 'DCP': 51.9944},
    'Aragonite': {'d13C_Calcite': -3.148359, 'DCP': 51.9944},
    'Dolomite': {'d13C_Calcite': -9.693142, 'DCP': 32.18659},
}

# Carbonate that only forms once the water is supersaturated, and stops when the
# water reaches cave_pCO2
SUPERSATURATION = {'kinetics_mode': 'allow_supersaturation',
                   'calcite_sat_limit': 0.5}
EXPECTED_SUPERSATURATION = {
    'Calcite': {'f_ca': 0.509537, 'd13C_Calcite': -11.01852},
}

# Measured data for the CDA: the same as API_model/Example_CDA.csv
MEASURED = """Age,d18O,d13C,MgCa
500,-7.5,-10,0.3
1000,-7.5,-5,1.2
1500,-8,-7.5,0.7
"""
EXPECTED_MATCHES = 23


def close(name, value, expected):
    """Isotopes within 0.001 per mil, DCP within 0.01, and everything else
    within 0.01%."""

    if name.startswith(('d13C', 'd18O', 'd44Ca')):
        return abs(value - expected) <= 0.001
    if name == 'DCP':
        return abs(value - expected) <= 0.01
    return abs(value - expected) <= 1e-4 * abs(expected)


def check_values(folder):
    """Calcite and aragonite models, run in parallel, against known values."""

    s = dict(BEDROCK, precipitate_mineralogy=['Calcite', 'Aragonite'])
    m = ForwardModels(settings=s, output_dir=os.path.join(folder, 'models'))
    m.run_models(mode='Parallel')
    m.save()
    return compare(m.results, EXPECTED)


def check_other_options(folder):
    """Re-precipitation and supersaturation, against known values."""

    ok = True
    for name, settings, expected in (
            ('reprecip', REPRECIP, EXPECTED_REPRECIP),
            ('supersaturation', SUPERSATURATION, EXPECTED_SUPERSATURATION)):
        m = ForwardModels(settings=settings,
                          output_dir=os.path.join(folder, name))
        m.run_models()
        m.save()
        ok = compare(m.results, expected) and ok
    return ok


def compare(results, all_expected):
    """Compare the last value of each output with its known value."""

    ok = len(results) == len(all_expected)
    for (result, i), mineral in zip(results, all_expected):
        for name, expected in all_expected[mineral].items():
            value = [v for v in result[name] if v is not None][-1]
            good = close(name, value, expected)
            ok = ok and good
            print('%-10s %-26s %-14.7g expected %-14.7g %s' % (mineral, name,
                  value, expected, 'OK' if good else 'DIFFERENT'))
    return ok


def check_cda(folder):
    """A small CDA against a known number of matches."""

    data = os.path.join(folder, 'measured.csv')
    with open(data, 'w') as f:
        f.write(MEASURED)
    out = os.path.join(folder, 'cda')
    s = {'soil_d13C': -18, 'soil_pCO2': [2000, 5000], 'gas_volume': 50,
         'cave_pCO2': 260, 'atm_d18O': [-35.5, -36], 'bedrock_MgCa': 50,
         'user_filepath': data, 'tolerance_d13C': 0.5, 'tolerance_d18O': 0.5,
         'tolerance_MgCa': 0.3}
    m = ForwardModels(settings=s, output_dir=out)
    m.run_models()
    m.save()
    matches = pd.read_csv(os.path.join(out, 'CDA_Results', 'Matches.csv'))
    ok = len(matches) == EXPECTED_MATCHES
    print('CDA matches: %d, expected %d  %s' % (len(matches),
          EXPECTED_MATCHES, 'OK' if ok else 'DIFFERENT'))
    return ok


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        values_ok = check_values(folder)
        options_ok = check_other_options(folder)
        cda_ok = check_cda(folder)
    print('PHREEQC file: %s' % phreeqc_library())
    if not (values_ok and options_ok and cda_ok):
        raise SystemExit('CaveCalc gives different results from the ones '
                         'expected. See DIFFERENT above.')
    print('CaveCalc is working.')
