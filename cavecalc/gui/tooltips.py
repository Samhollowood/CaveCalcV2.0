"""Help text shown when the mouse is over an input in the input window."""

TOOLTIPS = {
    # CDA
    'soil_d13C': 'Sets the stable carbon isotopic composition of the soil-water and soil-gas. Impacts speleothem d13C',
    'soil_pCO2': 'Sets the concentrations of CO2 within the soil. Alters the extent of bedrock dissolution, and amount of degassing steps. Impacts d13C, d44Ca, DCP, and X/Ca',
    'cave_pCO2': 'Sets the concentration of cave air CO2. Alters the amount of degassing and prior carbonate precipitation. Impacts d13C, d44Ca and X/Ca',
    'gas_volume': 'Sets the conditions of bedrock dissolution. More open-system conditions is given by a higher gas volume. Impacts DCP and d13C',
    'temperature': 'Alters temperature of the cave environment. Impacts fractionation factors of d18O, d13C, and partition coefficients of X/Ca',
    'atm_d18O': 'Sets the rainfall d18O infiltrating into the karst. Model CaCO3 d18O is given on the same scale you enter here. For the CDA, enter VPDB to match your measured data. Impacts d18O',

    # Other
    'atm_O2': 'Sets the atmospheric O2 (given as a decimal fraction)',
    'atm_pCO2': 'Provides the concentration of atmospheric pCO2. If atmo_exchange > 0, will impact soil-water equilibration',
    'atm_d13C': 'Provides the stable carbon isotope composition of atmospheric pCO2. If atmo_exchange > 0, will impact d13C after soil-water equilibration',
    'atm_R14C': 'Sets the radiocarbon activity of atmospheric 14C. DCP is calculated relative to this value',
    'soil_O2': 'Sets the percentage of O2 gas within the soil (given as a decimal fraction). If bedrock_pyrite > 0, will impact the amount of pyrite oxidation',
    'soil_R14C': 'Sets the radiocarbon activity within the soil. Impacts DCP',

    # Soil Gas Mixing
    'atmo_exchange': 'Sets the amount of atmospheric exchange with the soil, impacting soil-water equilibration',
    'init_O2': 'A mix of the soil and atm O2. Defines the final soilwater gas O2',
    'init_R14C': 'A mix of the soil and atm R14C. Defines final soilwater gas R14C',
    'init_d13C': 'A mix of the soil and atm d13C. Defines final soilwater gas d13C',
    'init_pCO2': 'A mix of the soil and atm pCO2. Defines final soilwater gas pCO2',
    'soil_Ba': 'Alters the amount of Ba provided by the soil. Impacts Ba/Ca',
    'soil_Ca': 'Alters the amount of Ca provided by the soil. Impacts X/Ca',
    'soil_Mg': 'Alters the amount of Mg provided by the soil. Impacts Mg/Ca',
    'soil_Sr': 'Alters the amount of Sr provided by the soil. Impacts Sr/Ca',
    'soil_U': 'Alters the amount of U provided by the soil. Impacts U/Ca',
    'soil_d44Ca': 'Alters the d44Ca of the soil. Impacts d44Ca',
    'bedrock_BaCa': 'Alters the amount of Ba provided by the bedrock. Impacts Ba/Ca',
    'bedrock_Ca': 'Alters the amount of Ca provided by the bedrock. Impacts X/Ca',
    'bedrock_MgCa': 'Alters the amount of Mg provided by the bedrock. Impacts Mg/Ca',
    'bedrock_SrCa': 'Alters the amount of Sr provided by the bedrock. Impacts Sr/Ca',
    'bedrock_UCa': 'Alters the amount of U provided by the bedrock. Impacts U/Ca',
    'bedrock_d44Ca': 'Alters the d44Ca of the bedrock. Impacts d44Ca',
    'bedrock_d13C': 'Alters the d13C of the bedrock. Impacts d13C',
    'bedrock_d18O': 'Alters the d18O of the bedrock. Use the same scale as rainfall d18O. Impacts d18O',

    # Bedrock Dissolution Conditions
    'bedrock': 'Alters the amount of bedrock equilibration with the soil gas. Impacts d13C and DCP',
    'bedrock_pyrite': 'Alters the amount of pyrite available for oxidation. Amount of oxidation also a function of soil_O2. Impacts d13C and DCP',
    'reprecip': 'Lets carbonate form again while the bedrock dissolves. The amount of bedrock then sets how much the water exchanges with the rock. Impacts d13C, d18O, DCP, d44Ca and X/Ca',

    # Cave Air
    'cave_d13C': 'Alters the stable carbon isotope composition of cave air. NOTE: Default mode does not allow for equilibration with the cave air. To do so, change Degassing/Precipitation Mode to single_step_degassing',
    'cave_R14C': 'Alters the radiocarbon value of cave air that is equilibrated with the solution R14C. NOTE: Default CaveCalc mode does not allow for equilibration with the cave air. Change Degassing/Precipitation Mode to single_step_degassing to test',
    'cave_d18O': 'Alters the cave air d18O that is equilibrated with the solution d18O. NOTE: Default CaveCalc mode does not allow for equilibration with the cave air. Change Degassing/Precipitation Mode to single_step_degassing to test',
    'cave_air_volume': 'Alters the extent of equilibration with the cave air. NOTE: Default CaveCalc mode does not allow for equilibration with the cave air. Change Degassing/Precipitation Mode to single_step_degassing to test',
    'kinetics_mode': 'Alters fundamental aspects of speleothem chemistry. Refer to Owen et al., 2018: CaveCalc: A new model for speleothem chemistry & isotopes',
    'precipitate_mineralogy': 'Alters the precipitate mineralogy. Impacts d13C, d18O, X/Ca, and d44Ca',

    # Partition Coefficient / Fractionation Factor Overrides
    'D_MgCa': 'Overrides the default Mg/Ca partition coefficient (leave blank to use the database value). Applies regardless of precipitate mineralogy selected. Impacts Mg/Ca',
    'D_SrCa': 'Overrides the default Sr/Ca partition coefficient (leave blank to use the database value). Applies regardless of precipitate mineralogy selected. Impacts Sr/Ca',
    'D_BaCa': 'Overrides the default Ba/Ca partition coefficient (leave blank to use the database value). Applies regardless of precipitate mineralogy selected. Impacts Ba/Ca',
    'D_UCa': 'Overrides the default U/Ca partition coefficient (leave blank to use the database value). Applies regardless of precipitate mineralogy selected. Impacts U/Ca',
    'D_44Ca': 'Overrides the default calcium isotope fractionation factor (leave blank to use the database value). Must be given as 1000ln(alpha), NOT a linear ratio. Applies regardless of precipitate mineralogy selected. Impacts d44Ca',
    'co2_decrement': 'Fraction of CO2(aq) removed on each degassing step. Alters the resolution of the evolution of d13C, d44Ca, and X/Ca',
    'calcite_sat_limit': 'Only used when Degassing/Precipitation Mode is allow_supersaturation. CaCO3 only precipitates when saturation index exceeds this value. Impacts d13C, d44Ca, X/Caand d18O',
    'user_filepath': 'Your measured data, saved as a .csv file with one row per age',
}
