"""Aurora pipeline main entry point."""

import logging
import time
from typing import Optional

from aurora_solution.preprocessing import apply_preprocessing
from aurora_solution.validation import apply_validation
from aurora_solution.processing import apply_processing
from aurora_solution.postprocessing import apply_postprocessing
from aurora_solution.postprocessing.steps.idempotency import check_should_skip

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')


def run_pipeline(
        src_dirpath: str, dst_dirpath: str, target_chunk_mb: Optional[int] = None,
        date_min_year: Optional[int] = None, date_max_year: Optional[int] = None,
) -> None:
    """Runs the full Aurora ETL pipeline.

    The pipeline executes the following steps:\n
        1. Idempotency check: skip if input files unchanged since last run.\n
        2. Preprocessing: load CSV files and clean tables.\n
        3. Validation: critical schema checks + quality report.\n
        4. Processing: enrich datasets and compute analytics.\n
        5. Postprocessing: save quality report, analytics CSVs, SQL artifacts, manifest.\n

    Args:
        src_dirpath: Path to the directory with source CSV files.
        dst_dirpath: Path to the destination directory for all generated artifacts.
        target_chunk_mb: Target chunk size in MB for chunked CSV loading (auto if None).
        date_min_year: Override for the per-suit `date_min_year` bound used in date validation.
        date_max_year: Override for the per-suit `date_max_year` bound used in date validation.

    """
    start = time.time()

    logging.info(f'Pipeline starting. Source: `{src_dirpath}`. Destination: `{dst_dirpath}`.')

    if check_should_skip(dst_dirpath, src_dirpath):
        return

    logging.info('Step 1: Loading and preparing source tables.')
    datasets = apply_preprocessing(src_dirpath, target_chunk_mb=target_chunk_mb)

    logging.info('Step 2: Running data quality validation.')
    quality_report = apply_validation(datasets, date_min_year=date_min_year, date_max_year=date_max_year)

    logging.info('Step 3: Building enriched dataset and computing analytics.')
    enriched, analytics = apply_processing(datasets)

    logging.info('Step 4: Persisting outputs and SQL artifacts.')
    apply_postprocessing(datasets, analytics, quality_report, src_dirpath, dst_dirpath, enriched=enriched)

    elapsed = time.time() - start
    logging.info(f'Pipeline completed in {elapsed:.1f} seconds.')
