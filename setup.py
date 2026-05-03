import setuptools

with open('./requirements.txt') as requirements_file:
    install_requires = requirements_file.readlines()

scripts = [
    './scripts/aurora.py',
    './scripts/etl_pipeline.py',
    './scripts/data_quality_checks.py',
    './scripts/sql_analytics.py',
]

setuptools.setup(
    name='task-aurora',
    version='0.1.0',
    description='Aurora Data Engineering Pipeline - test assignment',
    python_requires='>=3.10',
    package_dir={'': 'src', 'scripts': 'scripts', 'contrib': 'contrib'},
    packages=(
        setuptools.find_packages(where='src')
        + ['scripts']
        + ['contrib', 'contrib.io', 'contrib.cli']
    ),
    install_requires=install_requires,
    entry_points='''
    [console_scripts]
    aurora=scripts.aurora:aurora_solution_cli
    aurora_etl_pipeline=scripts.etl_pipeline:run_etl_pipeline_cli
    aurora_data_quality_checks=scripts.data_quality_checks:run_data_quality_checks_cli
    aurora_sql_analytics=scripts.sql_analytics:run_sql_analytics_cli
    ''',
    scripts=scripts,
)
