import sys

try:
    from setuptools import setup
except ImportError:
    from distutils.core import setup

# Check system meets basic requirements
assert sys.platform in ('darwin', 'linux', 'win32'), \
    "Platform not supported: %s" % (sys.platform)
assert sys.version_info >= (3, 0), \
    "Python version not supported. Python 3.5+ is recommended."

# Define install_requires
install_requires = [
    'scipy', 'numpy', 'matplotlib', 'inflection', 'phreeqpy>=0.6,<0.7', 'seaborn', 'pandas'
]

# If running on Windows, add pywin32
if sys.platform.lower() == 'win32':
    install_requires.append('pywin32')


setup(
    name='cavecalc',
    description='Cave Geochemical Modelling',
    author='Samuel Hollowood',
    author_email='samuel.hollowood@earth.ox.ac.uk',
    url='https://www.earth.ox.ac.uk/people/samuel-hollowood',
    version='2.0.1',
    packages=['cavecalc', 'cavecalc.data', 'cavecalc.gui'],
    package_data={'cavecalc.data': ['*.dat'], 'cavecalc.gui': ['*.txt']},
    scripts=['scripts/cc_input_gui.py', 'scripts/cc_output_gui.py'],
    install_requires=install_requires,
    entry_points={
        'console_scripts': [
            'cc-config-phreeqpy = cavecalc.configure_phreeqpy:main',
        ],
    },
)
