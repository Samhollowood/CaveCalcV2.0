"""The help for each input. It shows when the mouse rests on the input.

Units, usual values and the name used in scripts are added automatically.
"""

TOOLTIPS = {
    # Soil and rain
    'soil_pCO2': 'CO₂ in the soil gas. More CO₂ dissolves more bedrock, and '
        'gives more degassing in the cave.\n\nAffects δ¹³C, δ⁴⁴Ca, DCP and '
        'trace elements.',
    'soil_d13C': 'δ¹³C of the CO₂ in the soil gas.\n\nAffects δ¹³C.',
    'atm_d18O': 'δ¹⁸O of the rainfall. CaveCalc does not convert between '
        'scales, so the carbonate comes out on the scale you use here. To '
        'compare it with measurements in VPDB, enter the rainfall in VPDB.'
        '\n\nAffects δ¹⁸O.',
    'soil_R14C': 'Radiocarbon in the soil gas.\n\nAffects DCP.',
    'atm_R14C': 'Radiocarbon in the atmosphere. DCP is always worked out '
        'relative to this.\n\nAffects DCP.',
    'soil_O2': 'Oxygen in the soil gas, as a fraction. It only matters if '
        'there is pyrite in the bedrock.',
    'soil_Ca': 'Ca that the soil adds to the water.\n\nAffects trace elements.',
    'soil_Mg': 'Mg that the soil adds to the water.\n\nAffects Mg/Ca.',
    'soil_Sr': 'Sr that the soil adds to the water.\n\nAffects Sr/Ca.',
    'soil_Ba': 'Ba that the soil adds to the water.\n\nAffects Ba/Ca.',
    'soil_U': 'U that the soil adds to the water.\n\nAffects U/Ca.',
    'soil_d44Ca': 'δ⁴⁴Ca of the Ca that the soil adds.\n\nAffects δ⁴⁴Ca.',
    'atmo_exchange': 'How much outside air is mixed into the soil gas. 0 is '
        'pure soil gas, and 1 is pure outside air.',
    'atm_pCO2': 'CO₂ in the outside air. Only used if the share of outside air '
        'is above 0.',
    'atm_d13C': 'δ¹³C of CO₂ in the outside air. Only used if the share of '
        'outside air is above 0.',
    'atm_O2': 'Oxygen in the outside air, as a fraction. Only used if the '
        'share of outside air is above 0.',
    'init_pCO2': 'CO₂ in the gas that the water meets. Leave "mix" to have it '
        'worked out from the soil gas and outside air. You can also type soil, '
        'atm or a number.',
    'init_d13C': 'δ¹³C of the gas that the water meets. Leave "mix" to have it '
        'worked out from the soil gas and outside air. You can also type soil, '
        'atm or a number.',
    'init_R14C': 'Radiocarbon in the gas that the water meets. Leave "mix" to '
        'have it worked out from the soil gas and outside air. You can also '
        'type soil, atm or a number.',
    'init_O2': 'Oxygen in the gas that the water meets. Leave "mix" to have it '
        'worked out from the soil gas and outside air. You can also type soil, '
        'atm or a number.',

    # Bedrock
    'bedrock_mineral': 'The mineral that the bedrock is made of. Dolomite has '
        'equal amounts of Mg and Ca, so the bedrock Mg/Ca is not used for it.',
    'gas_volume': 'The total amount of soil gas that the water exchanges with '
        'while the bedrock dissolves, in litres for each kg of water. 0 is a '
        'closed system. Higher is more open.\n\nAffects DCP and δ¹³C.',
    'bedrock_d13C': 'δ¹³C of the bedrock.\n\nAffects δ¹³C.',
    'bedrock_MgCa': 'Mg/Ca of the bedrock. Not used for dolomite.\n\nAffects '
        'Mg/Ca.',
    'bedrock_SrCa': 'Sr/Ca of the bedrock.\n\nAffects Sr/Ca.',
    'bedrock_BaCa': 'Ba/Ca of the bedrock.\n\nAffects Ba/Ca.',
    'bedrock_UCa': 'U/Ca of the bedrock.\n\nAffects U/Ca.',
    'bedrock_d18O': 'δ¹⁸O of the bedrock, on the same scale as the rainfall.'
        '\n\nAffects δ¹⁸O.',
    'bedrock_d44Ca': 'δ⁴⁴Ca of the bedrock.\n\nAffects δ⁴⁴Ca.',
    'bedrock': 'How much bedrock there is to dissolve. The usual value is far '
        'more than the water can dissolve. Use less if you let carbonate form '
        'again.',
    'bedrock_pyrite': 'Pyrite in the bedrock. It needs oxygen in the soil gas '
        'above 0 to react.\n\nAffects δ¹³C and DCP.',
    'reprecip': 'Lets carbonate form again while the bedrock dissolves. The '
        'amount of bedrock then sets how much the water exchanges with the '
        'rock.\n\nAffects δ¹³C, δ¹⁸O, δ⁴⁴Ca, DCP and trace elements.',

    # Cave
    'cave_pCO2': 'CO₂ in the cave air. The water stops losing CO₂ when it '
        'reaches this, so a lower value means more carbonate forms.\n\nAffects '
        'δ¹³C, δ⁴⁴Ca and trace elements.',
    'temperature': 'Temperature of the soil, bedrock and cave. One value is '
        'used for the whole model.\n\nAffects δ¹⁸O, δ¹³C and trace elements.',
    'kinetics_mode': 'How the water loses CO₂ and forms carbonate. Most people '
        'only need the usual one. The manual and Owen et al. (2018) explain '
        'the others.',
    'co2_decrement': 'The fraction of the dissolved CO₂ that the water loses '
        'at each step. Smaller is more precise, but slower.',
    'calcite_sat_limit': 'The saturation index that the water has to reach '
        'before carbonate forms. Only used in the allow_supersaturation mode.',
    'cave_air_volume': 'The volume of cave air that the water meets. Only used '
        'in the single_step_degassing mode, which needs a value above 0.',
    'cave_d13C': 'δ¹³C of the cave air. Only used in the single_step_degassing '
        'mode.',
    'cave_d18O': 'δ¹⁸O used for the cave air. Only used in the '
        'single_step_degassing mode.',
    'cave_R14C': 'Radiocarbon in the cave air. Only used in the '
        'single_step_degassing mode.',
    'cave_O2': 'Oxygen in the cave air, as a fraction. Only used in the '
        'single_step_degassing mode.',

    # Speleothem
    'precipitate_mineralogy': 'The mineral that the speleothem is made of.'
        '\n\nAffects δ¹³C, δ¹⁸O, δ⁴⁴Ca and trace elements.',
    'D_MgCa': 'Your own Mg/Ca partition coefficient. Leave it blank to use the '
        'published value.\n\nAffects Mg/Ca.',
    'D_SrCa': 'Your own Sr/Ca partition coefficient. Leave it blank to use the '
        'published value.\n\nAffects Sr/Ca.',
    'D_BaCa': 'Your own Ba/Ca partition coefficient. Leave it blank to use the '
        'published value.\n\nAffects Ba/Ca.',
    'D_UCa': 'Your own U/Ca partition coefficient. Leave it blank to use the '
        'published value.\n\nAffects U/Ca.',
    'D_44Ca': 'Your own Ca isotope fractionation, as 1000 ln α. It is usually '
        'negative. Leave it blank to use the published value.\n\nAffects '
        'δ⁴⁴Ca.',

    # Technical options
    'totals': 'Extra elements to add to the results, in the way PHREEQC writes '
        'them.',
    'molalities': 'Dissolved species to add to the results, in the way PHREEQC '
        'writes them.',
    'isotopes': 'Isotope ratios to add to the results, in the way PHREEQC '
        'writes them.',
    'phreeqc_log_file': 'Saves the exact PHREEQC input of every model in the '
        'results folder.',
    'database': 'The PHREEQC database for calcite speleothems. Aragonite '
        'always uses aragonite.dat.',
}
