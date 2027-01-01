"""Where each input goes in the CaveCalc window, with its label and units.

To show a new input in the window, add it to INPUTS and to one of the CARDS.
An input that is in defaults.py but not here still appears, under 'Technical
options', with its name from mapping.py.

The kind of box comes from types_and_limits.py: a list makes a drop-down menu,
True makes a tick box, and anything else makes a box to type in.
"""

# name: (label, units)
INPUTS = {
    # Soil and rain
    'soil_pCO2':     ('CO₂ in the soil gas', 'ppmv'),
    'soil_d13C':     ('δ¹³C of the soil gas', '‰ VPDB'),
    'atm_d18O':      ('δ¹⁸O of the rainfall', '‰'),
    'soil_R14C':     ('Radiocarbon in the soil gas', 'pMC'),
    'atm_R14C':      ('Radiocarbon in the atmosphere', 'pMC'),
    'soil_O2':       ('Oxygen in the soil gas', 'fraction'),
    'soil_Ca':       ('Ca in the soil water', 'mmol/kg'),
    'soil_Mg':       ('Mg in the soil water', 'mmol/kg'),
    'soil_Sr':       ('Sr in the soil water', 'mmol/kg'),
    'soil_Ba':       ('Ba in the soil water', 'mmol/kg'),
    'soil_U':        ('U in the soil water', 'mmol/kg'),
    'soil_d44Ca':    ('δ⁴⁴Ca of the soil water', '‰'),
    'atmo_exchange': ('Share of outside air', '0 to 1'),
    'atm_pCO2':      ('CO₂ in the outside air', 'ppmv'),
    'atm_d13C':      ('δ¹³C of the outside air', '‰ VPDB'),
    'atm_O2':        ('Oxygen in the outside air', 'fraction'),
    'init_pCO2':     ('CO₂ of the mixed gas', 'ppmv'),
    'init_d13C':     ('δ¹³C of the mixed gas', '‰ VPDB'),
    'init_R14C':     ('Radiocarbon of the mixed gas', 'pMC'),
    'init_O2':       ('Oxygen in the mixed gas', 'fraction'),

    # Bedrock
    'bedrock_mineral': ('Bedrock type', ''),
    'gas_volume':    ('Gas volume', 'L per kg'),
    'bedrock_d13C':  ('δ¹³C of the bedrock', '‰ VPDB'),
    'bedrock_MgCa':  ('Bedrock Mg/Ca', 'mmol/mol'),
    'bedrock_SrCa':  ('Bedrock Sr/Ca', 'mmol/mol'),
    'bedrock_BaCa':  ('Bedrock Ba/Ca', 'mmol/mol'),
    'bedrock_UCa':   ('Bedrock U/Ca', 'mmol/mol'),
    'bedrock_d18O':  ('δ¹⁸O of the bedrock', '‰'),
    'bedrock_d44Ca': ('δ⁴⁴Ca of the bedrock', '‰'),
    'bedrock':       ('Amount of bedrock', 'moles'),
    'bedrock_pyrite': ('Pyrite in the bedrock', 'moles'),
    'reprecip':      ('Let carbonate form again as bedrock dissolves', ''),

    # Cave
    'cave_pCO2':     ('CO₂ in the cave air', 'ppmv'),
    'temperature':   ('Temperature', '°C'),
    'kinetics_mode': ('Degassing mode', ''),
    'co2_decrement': ('CO₂ lost at each step', 'fraction'),
    'calcite_sat_limit': ('Saturation index limit', ''),
    'cave_air_volume': ('Volume of cave air', 'L'),
    'cave_d13C':     ('δ¹³C of the cave air', '‰ VPDB'),
    'cave_d18O':     ('δ¹⁸O of the cave air', '‰'),
    'cave_R14C':     ('Radiocarbon in the cave air', 'pMC'),
    'cave_O2':       ('Oxygen in the cave air', 'fraction'),

    # Speleothem
    'precipitate_mineralogy': ('Speleothem mineral', ''),
    'D_MgCa':        ('Mg/Ca partition coefficient', ''),
    'D_SrCa':        ('Sr/Ca partition coefficient', ''),
    'D_BaCa':        ('Ba/Ca partition coefficient', ''),
    'D_UCa':         ('U/Ca partition coefficient', ''),
    'D_44Ca':        ('Ca isotope fractionation', '1000 ln α'),

    # Technical options
    'totals':        ('Extra elements to report', ''),
    'molalities':    ('Dissolved species to report', ''),
    'isotopes':      ('Isotope ratios to report', ''),
    'phreeqc_log_file': ('Save the PHREEQC input of every model', ''),
    'database':      ('PHREEQC database', ''),

    # Measured data (CDA)
    'tolerance_d13C': ('δ¹³C', '‰'),
    'tolerance_d18O': ('δ¹⁸O', '‰'),
    'tolerance_d44Ca': ('δ⁴⁴Ca', '‰'),
    'tolerance_DCP': ('DCP', '%'),
    'tolerance_MgCa': ('Mg/Ca', 'mmol/mol'),
    'tolerance_SrCa': ('Sr/Ca', 'mmol/mol'),
    'tolerance_BaCa': ('Ba/Ca', 'mmol/mol'),
    'tolerance_UCa': ('U/Ca', 'mmol/mol'),
}

# The cards on the Inputs page, in the order the water meets them.
# 'main' inputs always show. 'more' inputs are hidden until they are opened.
CARDS = [
    dict(title='Soil and rain', colour='#8a5a3b',
         text='Rainwater takes up CO₂ from the soil gas.',
         main=['soil_pCO2', 'soil_d13C', 'atm_d18O'],
         more=[
            ('Radiocarbon and oxygen', '',
             ['soil_R14C', 'atm_R14C', 'soil_O2']),
            ('Metals added by the soil', '',
             ['soil_Ca', 'soil_Mg', 'soil_Sr', 'soil_Ba', 'soil_U',
              'soil_d44Ca']),
            ('Mixing with outside air',
             'The outside air values are only used if its share is above 0. '
             'For the mixed gas, leave "mix" to have it worked out for you.',
             ['atmo_exchange', 'atm_pCO2', 'atm_d13C', 'atm_O2', 'init_pCO2',
              'init_d13C', 'init_R14C', 'init_O2']),
         ]),
    dict(title='Bedrock', colour='#5d6874',
         text='The water dissolves bedrock until it is saturated.',
         main=['bedrock_mineral', 'gas_volume', 'bedrock_d13C', 'bedrock_MgCa',
               'bedrock_SrCa', 'bedrock_BaCa', 'bedrock_UCa'],
         more=[
            ('Other bedrock inputs', '',
             ['bedrock_d18O', 'bedrock_d44Ca', 'bedrock_pyrite', 'bedrock',
              'reprecip']),
         ]),
    dict(title='Cave', colour='#1b6a9c',
         text='The water loses CO₂ to the cave air, a little at a time.',
         main=['cave_pCO2', 'temperature'],
         more=[
            ('How the water loses CO₂', '',
             ['kinetics_mode', 'co2_decrement', 'calcite_sat_limit']),
            ('Other cave air inputs',
             'Only used in the single_step_degassing mode.',
             ['cave_air_volume', 'cave_d13C', 'cave_d18O', 'cave_R14C',
              'cave_O2']),
         ]),
    dict(title='Speleothem', colour='#9a6510',
         text='Carbonate forms, with its isotopes and trace elements.',
         main=['precipitate_mineralogy'],
         more=[
            ('Your own partition coefficients',
             'Leave these blank to use the published values.',
             ['D_MgCa', 'D_SrCa', 'D_BaCa', 'D_UCa', 'D_44Ca']),
            ('Technical options', '',
             ['totals', 'molalities', 'isotopes', 'phreeqc_log_file',
              'database']),
         ]),
]

# Inputs for the 'Your data' page, and the column each one goes with
TOLERANCES = ['tolerance_d13C', 'tolerance_d18O', 'tolerance_d44Ca',
              'tolerance_DCP', 'tolerance_MgCa', 'tolerance_SrCa',
              'tolerance_BaCa', 'tolerance_UCa']

# Inputs that are set elsewhere in the window, or only make sense in scripts
HIDDEN = ['out_dir', 'user_filepath', 'phreeqc_log_file_name', 'soil_pH',
          'init_solution_d13c']

# Plain descriptions of the choices in drop-down menus
CHOICES = {
    'kinetics_mode': {
        'multi_step_degassing': 'Loses CO₂ in small steps. Carbonate forms '
            'after each one. This is the usual choice.',
        'single_step_degassing': 'Meets a fixed volume of cave air, in one '
            'step. Set the volume of cave air too.',
        'allow_supersaturation': 'Loses CO₂ until the saturation index below '
            'is reached, and only then forms carbonate.',
        'allow_supersaturation_max': 'Loses all the CO₂ it can, and then forms '
            'carbonate.',
        'degas_only': 'Loses CO₂ without forming carbonate.',
        'diss_only': 'Stops after the bedrock has dissolved.',
    },
}

# Short notes that always show under an input
NOTES = {
    'gas_volume': '0 is a closed system. Higher is more open.',
    'atm_d18O': 'The carbonate comes out on the same scale as this.',
    'bedrock_UCa': 'Set a value for each trace element you want to model. 0 '
                   'leaves it out.',
}
