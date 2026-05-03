"""Aurora CLI entry point that assembles all commands."""

import logging

import click

from scripts.etl_pipeline import run_etl_pipeline_cli
from scripts.data_quality_checks import run_data_quality_checks_cli
from scripts.sql_analytics import run_sql_analytics_cli


@click.group()
@click.option('-v', '--verbose', is_flag=True, default=False, help='Enable debug logging.')
def aurora_solution_cli(verbose: bool) -> None:
    """Aurora Data Engineering Pipeline CLI."""
    if verbose:
        logging.getLogger().setLevel(logging.DEBUG)


aurora_solution_cli.add_command(run_etl_pipeline_cli, 'etl_pipeline')
aurora_solution_cli.add_command(run_data_quality_checks_cli, 'data_quality_checks')
aurora_solution_cli.add_command(run_sql_analytics_cli, 'sql_analytics')

if __name__ == '__main__':
    aurora_solution_cli()
