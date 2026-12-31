"""The Cavecalc module provides a model for cave dripwater and carbonate
chemistry.

CaveCalcV2.0    :   Samuel Hollowood
Original model  :   Robert Owen (Owen et al., 2018)
Help            :   https://github.com/Samhollowood/CaveCalcV2.0/issues

Package structure:
    /__init__.py
    /caves.py           - Core geochemical code & IPhreeqc IO
    /forward_models.py  - High-level scripting of Cavecalc models.
    /setter.py          - Utility code to generate model settings.
    /cda.py             - The Carbonate Data Analyser (CDA).
    /util.py            - Database reading, output processing and file IO.
    /analyse.py         - Analysis and processing of model output.
    /gui/
        /__init__.py
        /gui.py         - GUI Programming
        /layout.py      - Layout data for GUI
        /mapping.py     - Name mapping for gui.py and setter.py
        /tooltips.py    - Help text for the input window
    /data/
        /__init__.py
        /defaults.py           - default model input parameters
        /phreeqc_templates.py  - PHREEQC format strings for caves.py
        /types_and_limits.py   - Model parameter allowable values for setter.py
        /calcite.dat           - PHREEQC database for calcite speleothems
        /aragonite.dat         - PHREEQC database for aragonite speleothems
        /oxotope.dat           - older PHREEQC database, not used by default
"""

import cavecalc.caves
import cavecalc.setter
import cavecalc.util
import cavecalc.forward_models
import cavecalc.analyse
