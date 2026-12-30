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
from cavecalc.forward_models import ForwardModels

# Bedrock used for the calcite and aragonite models
BEDROCK = {'bedrock_MgCa': 30, 'bedrock_SrCa': 0.3, 'bedrock_BaCa': 0.01,
           'bedrock_UCa': 0.0005}

# Expected values at the last step of each model
EXPECTED = {
    'Calcite': {
        'f_ca': 0.3600891,
        'pH': 7.969197,
        'd13C_Calcite': -9.613968,
        'd18O_Calcite': 19.2124,
        'd44Ca_Calcite': -0.006956576,
        'DCP': 19.82704,
        'Mg/Ca(mol/mol)_Calcite': 0.001243777,
        'Sr/Ca(mol/mol)_Calcite': 9.62267e-05,
        'Ba/Ca(mol/mol)_Calcite': 2.880985e-06,
        'U/Ca(mol/mol)_Calcite': 1.11954e-07,
    },
    'Aragonite': {
        'f_ca': 0.4046121,
        'pH': 8.028379,
        'd13C_Aragonite': -9.063231,
        'd18O_Aragonite': 19.99569,
        'd44Ca_Aragonite': -0.1253123,
        'DCP': 19.82704,
        'Mg/Ca(mol/mol)_Aragonite': 7.729921e-05,
        'Sr/Ca(mol/mol)_Aragonite': 0.0003057921,
        'Ba/Ca(mol/mol)_Aragonite': 1.026118e-05,
        'U/Ca(mol/mol)_Aragonite': 3.450834e-07,
    },
}

# Measured data for the CDA: the same as API_model/Example_CDA.csv
MEASURED = """Age,d18O,d13C,MgCa
500,-7.5,-10,0.3
1000,-7.5,-5,1.2
1500,-8,-7.5,0.7
"""
EXPECTED_MATCHES = 23


def check_values(folder):
    """Calcite and aragonite models, run in parallel, against known values."""
    s = dict(BEDROCK, precipitate_mineralogy=['Calcite', 'Aragonite'])
    m = ForwardModels(settings=s, output_dir=os.path.join(folder, 'models'))
    m.run_models(mode='Parallel')
    m.save()
    assert len(m.results) == 2, 'A model is missing'
    for (result, i), mineral in zip(m.results, ('Calcite', 'Aragonite')):
        for name, expected in EXPECTED[mineral].items():
            value = result[name][-1]
            assert abs(value - expected) <= 1e-4 * abs(expected), (
                '%s %s is %r, but should be %r' % (mineral, name, value,
                                                   expected))
            print('%-10s %-26s %.6g  OK' % (mineral, name, value))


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
    assert len(matches) == EXPECTED_MATCHES, (
        'The CDA found %d matches, but should find %d' % (len(matches),
                                                          EXPECTED_MATCHES))
    print('CDA: %d matches  OK' % len(matches))


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        check_values(folder)
        check_cda(folder)
    print('CaveCalc is working.')
