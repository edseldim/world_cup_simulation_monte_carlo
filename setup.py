from setuptools import setup, find_packages

setup(
    name='monte_carlo_world_cup_2026_album',
    package_dir={'': 'src'},
    packages=find_packages(where='src'),
    version='0.0.1',
    install_requires=[
        'pandas',
        'matplotlib',
        'seaborn'
    ],
)
