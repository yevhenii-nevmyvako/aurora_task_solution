import logging
import os
from typing import Dict, Optional

import pandas as pd

from contrib.io.helpers import write_json
from .steps.const import OutputFile
from .steps.sqlite_loader import connect, load_all_tables
from .steps.sql_analytics import save_ddl, execute_analytical_queries
from .steps.save_to_csv import save_analytics_csv
from .steps.idempotency import save_manifest


def _save_quality_report(report: dict, dst_dirpath: str) -> None:
    """Saves the quality report as JSON and logs failed checks.

    Args:
        report: Nested dictionary `{table: {rule: result}}`.
        dst_dirpath: Destination directory for the JSON file.

    """
    dst_filepath = os.path.join(dst_dirpath, OutputFile.QUALITY_REPORT)
    write_json(report, dst_filepath)
    logging.info(f'Quality report saved -> `{OutputFile.QUALITY_REPORT}`.')

    failed = [
        f'{table}.{check}'
        for table, checks in report.items()
        for check, result in checks.items()
        if not result['passed']
    ]
    if failed:
        logging.warning(f'{len(failed)} quality checks failed: {", ".join(failed)}.')
    else:
        logging.info('All quality checks passed.')


def _save_sql(
        datasets: Dict[str, pd.DataFrame], dst_dirpath: str,
        enriched: Optional[pd.DataFrame] = None,
) -> None:
    """Generates DDL, loads SQLite tables, and executes analytical queries.

    Args:
        datasets: Mapping of table name to its cleaned DataFrame.
        dst_dirpath: Destination directory for SQL artifacts.
        enriched: Pre-computed enriched dataset (avoids the second join).

    """
    save_ddl(dst_dirpath)
    conn = connect(dst_dirpath)
    try:
        load_all_tables(conn, datasets, enriched=enriched)
        execute_analytical_queries(conn, dst_dirpath)
    finally:
        conn.close()


def apply_postprocessing(
        datasets: Dict[str, pd.DataFrame],
        analytics: Dict[str, pd.DataFrame],
        quality_report: dict,
        src_dirpath: str,
        dst_dirpath: str,
        enriched: Optional[pd.DataFrame] = None,
) -> None:
    """Persists all pipeline outputs: quality report, analytics CSVs, SQL artifacts, manifest.

    Args:
        datasets: Mapping of table name to its cleaned DataFrame.
        analytics: Mapping of analytics key to its DataFrame.
        quality_report: Nested dictionary `{table: {rule: result}}` from the validation phase.
        src_dirpath: Directory with the source CSV files (used for the idempotency manifest).
        dst_dirpath: Destination directory for all generated artifacts.
        enriched: Pre-computed enriched dataset reused by the SQLite loader.

    """
    _save_quality_report(quality_report, dst_dirpath)
    save_analytics_csv(analytics, dst_dirpath)
    _save_sql(datasets, dst_dirpath, enriched=enriched)
    save_manifest(dst_dirpath, src_dirpath)
