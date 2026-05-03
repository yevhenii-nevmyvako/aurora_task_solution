"""CLI command: generate DDL and run analytical SQL queries."""

import os

import click

from contrib.cli.helpers import cli_error_handler
from aurora_solution.preprocessing import apply_preprocessing
from aurora_solution.postprocessing.steps.sqlite_loader import connect, load_all_tables
from aurora_solution.postprocessing.steps.sql_analytics import save_ddl, execute_analytical_queries


@click.command()
@click.option(
    '-src', '--src_dirpath', type=click.Path(exists=True, file_okay=False, dir_okay=True), default='data',
    help='Input CSV directory.'
)
@click.option(
    '-dst', '--dst_dirpath', type=click.Path(exists=False, file_okay=False, dir_okay=True, writable=True),
    default='output', help='Output directory.'
)
@cli_error_handler
def run_sql_analytics_cli(src_dirpath: str, dst_dirpath: str) -> None:
    """Generates DDL and runs analytical SQL queries against the SQLite database.

    SRC_DIRPATH: Path to the directory with input CSV tables.

    DST_DIRPATH: Path to the directory where DDL, queries.sql, the SQLite
    database (`aurora.db`) and per-query CSV results are written.

    Steps:\n
        1. Loads and cleans source tables (preprocessing).\n
        2. Saves DDL and queries to .sql files.\n
        3. Loads dim/fact tables into SQLite.\n
        4. Executes analytical queries and saves each result as `sql_<name>.csv`.\n

    """
    os.makedirs(dst_dirpath, exist_ok=True)
    datasets = apply_preprocessing(src_dirpath)
    save_ddl(dst_dirpath)
    conn = connect(dst_dirpath)
    try:
        load_all_tables(conn, datasets)
        execute_analytical_queries(conn, dst_dirpath)
    finally:
        conn.close()


if __name__ == '__main__':
    run_sql_analytics_cli()
