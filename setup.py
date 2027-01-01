import re
import sys

try:
    from setuptools import setup
except ImportError:
    from distutils.core import setup

# Check system meets basic requirements
assert sys.platform in ('darwin', 'linux', 'win32'), \
    "Platform not supported: %s" % (sys.platform)

GITHUB = 'https://github.com/Samhollowood/CaveCalcV2.0'


def read_readme():
    """The README, for the PyPI page. Links to files and headings are changed
    to full GitHub addresses, because they don't work outside GitHub."""
    with open('README.md', encoding='utf-8') as f:
        text = f.read()
    raw = GITHUB.replace('github.com', 'raw.githubusercontent.com') + '/main/'
    text = re.sub(r'src="(?!http)', 'src="' + raw, text)
    text = re.sub(r'\]\(#', '](' + GITHUB + '#', text)
    return re.sub(r'\]\((?!http|mailto)', '](' + GITHUB + '/blob/main/', text)


# pywin32 is only needed on Windows
install_requires = [
    'scipy', 'numpy', 'matplotlib', 'inflection', 'phreeqpy>=0.6,<0.7',
    'seaborn', 'pandas', 'pywin32; sys_platform == "win32"'
]


setup(
    name='cavecalc',
    description='Models the chemistry of cave dripwater and speleothems, '
                'and compares it with measured data',
    long_description=read_readme(),
    long_description_content_type='text/markdown',
    author='Samuel Hollowood',
    author_email='samuel.hollowood@earth.ox.ac.uk',
    url=GITHUB,
    project_urls={
        'Manual': GITHUB + '/blob/main/CaveCalcV2_0_Manual.pdf',
        'Report a problem': GITHUB + '/issues',
        'Cite': 'https://doi.org/10.5281/zenodo.25799169',
    },
    license='CC BY-NC 4.0',
    keywords='speleothem stalagmite cave palaeoclimate geochemistry isotopes PHREEQC',
    classifiers=[
        'Intended Audience :: Science/Research',
        'Operating System :: Microsoft :: Windows',
        'Operating System :: MacOS',
        'Operating System :: POSIX :: Linux',
        'Programming Language :: Python :: 3',
        'Topic :: Scientific/Engineering',
    ],
    python_requires='>=3.10',
    version='2.0.2',
    packages=['cavecalc', 'cavecalc.data', 'cavecalc.gui'],
    package_data={'cavecalc.data': ['*.dat'], 'cavecalc.gui': ['*.txt', '*.png']},
    scripts=['scripts/cc_input_gui.py', 'scripts/cc_output_gui.py'],
    install_requires=install_requires,
    entry_points={
        'console_scripts': [
            'cavecalc = cavecalc.__main__:main',
            'cc-config-phreeqpy = cavecalc.configure_phreeqpy:main',
        ],
    },
)
