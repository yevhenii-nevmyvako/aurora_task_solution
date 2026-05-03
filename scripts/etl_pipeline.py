"""CLI command: run the full ETL pipeline."""

import os
from typing import Optional

import click

from aurora_solution.base import run_pipeline
from contrib.cli.helpers import cli_error_handler


@click.command()
@click.option(
    '-src', '--src_dirpath', type=click.Path(exists=True, file_okay=False, dir_okay=True), default='data',
    help='Input CSV directory.'
)
@click.option(
    '-dst', '--dst_dirpath', type=click.Path(exists=False, file_okay=False, dir_okay=True, writable=True),
    default='output', help='Output directory.'
)
@click.option(
    '-c', '--chunk_mb', type=int, default=None,
    help='Target chunk size in MB (auto if omitted).'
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
def run_etl_pipeline_cli(
        src_dirpath: str, dst_dirpath: str, chunk_mb: Optional[int],
        date_min_year: Optional[int], date_max_year: Optional[int],
) -> None:
    """Runs the full ETL pipeline.

    SRC_DIRPATH: Path to the directory with input CSV tables (customers, products,
    purchases, invoice_items).

    DST_DIRPATH: Path to the directory where every artifact is written
    (analytics CSVs, SQLite database, DDL, quality report, manifest).

    CHUNK_MB: Target chunk size in MB used by the chunked CSV loader.
    Auto-detected from the file size if omitted.

    DATE_MIN_YEAR / DATE_MAX_YEAR: Optional overrides for the year range applied
    by date-validation checks (defaults to the per-suit configuration).

    Pipeline stages:\n
        1. Preprocessing (load + clean).\n
        2. Validation (critical + quality).\n
        3. Processing (enrichment + aggregations).\n
        4. Postprocessing (SQL + CSV exports + manifest).\n

    """
    os.makedirs(dst_dirpath, exist_ok=True)
    run_pipeline(
        src_dirpath, dst_dirpath, target_chunk_mb=chunk_mb,
        date_min_year=date_min_year, date_max_year=date_max_year,
    )


if __name__ == '__main__':
    run_etl_pipeline_cli()
