"""CLI command: run data quality checks only."""

import json
from typing import Optional

import click

from contrib.cli.helpers import cli_error_handler
from aurora_solution.preprocessing import apply_preprocessing
from aurora_solution.validation import apply_validation


@click.command()
@click.option(
    '-src', '--src_dirpath', type=click.Path(exists=True, file_okay=False, dir_okay=True), default='data',
    help='Input CSV directory.'
)
@click.option(
    '--date_min_year', type=int, default=None,
    help='Override the per-suit minimum year used in date validation.'
)
@click.option(
    '--date_max_year', type=int, default=None,
    help='Override the per-suit maximum year used in date validation.'
)
@cli_error_handler
def run_data_quality_checks_cli(
        src_dirpath: str, date_min_year: Optional[int], date_max_year: Optional[int],
) -> None:
    """Runs data quality checks only (preprocessing + validation).

    SRC_DIRPATH: Path to the directory with input CSV tables to validate.

    DATE_MIN_YEAR / DATE_MAX_YEAR: Optional overrides for the year range applied
    by date-validation checks (defaults to the per-suit configuration).

    Prints the per-table quality report as JSON to stdout. Critical schema
    violations raise a `ValidationError` aggregating all messages.

    """
    datasets = apply_preprocessing(src_dirpath)
    report = apply_validation(datasets, date_min_year=date_min_year, date_max_year=date_max_year)
    click.echo(json.dumps(report, indent=2, default=str))


if __name__ == '__main__':
    run_data_quality_checks_cli()
