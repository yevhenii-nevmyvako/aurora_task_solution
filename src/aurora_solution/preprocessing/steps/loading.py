import glob
import logging
import os
from typing import Generator, Optional

import pandas as pd

from aurora_solution.const import ChunkConfig


def _resolve_csv_filepath(src_dirpath: str, table: str) -> str:
    """Resolves the CSV file path for a given table by glob prefix.

    Args:
        src_dirpath: Directory containing source CSV files.
        table: Table name used as a filename prefix.

    Raises:
        FileNotFoundError: If no matching CSV file exists in `src_dirpath`.

    Returns:
        Path to the first matching CSV file.

    """
    prefix = f'{table}_'
    matches = sorted(glob.glob(os.path.join(src_dirpath, f'{prefix}*.csv')))
    if not matches:
        raise FileNotFoundError(f'No CSV matching `{prefix}*` in `{src_dirpath}`.')
    return matches[0]


def _estimate_chunk_size(filepath: str, target_bytes: int = ChunkConfig.TARGET_BYTES) -> int:
    """Estimates a row-based chunk size to keep each chunk near `target_bytes`.

    Args:
        filepath: Path to the CSV file.
        target_bytes: Target chunk size in bytes.

    Returns:
        Number of rows per chunk, or 0 if the file fits within `target_bytes`.

    """
    file_size = os.path.getsize(filepath)

    if file_size <= target_bytes:
        return 0

    with open(filepath, 'r') as f:
        header = f.readline()
        sample_line = f.readline()

    if not sample_line:
        return 0

    avg_row_bytes = len(sample_line.encode())
    header_bytes = len(header.encode())
    total_rows = max(1, (file_size - header_bytes) // avg_row_bytes)

    num_chunks = max(1, file_size // target_bytes)
    chunk_rows = max(ChunkConfig.MIN_ROWS, total_rows // num_chunks)

    logging.info(
        f'`{os.path.basename(filepath)}`: {file_size // (1024 * 1024)} MB, ~{total_rows} rows '
        f'-> {num_chunks} chunks of {chunk_rows} rows.'
    )
    return chunk_rows


def load_table(src_dirpath: str, table: str) -> pd.DataFrame:
    """Loads a full table CSV into a DataFrame.

    Args:
        src_dirpath: Directory containing source CSV files.
        table: Table name used as a filename prefix.

    Returns:
        DataFrame with the full table content.

    """
    filepath = _resolve_csv_filepath(src_dirpath, table)

    logging.info(f'Loading `{table}` from `{os.path.basename(filepath)}`.')
    df = pd.read_csv(filepath)
    logging.info(f'Loaded `{table}`: {len(df)} rows, {len(df.columns)} columns.')
    return df


def load_table_chunked(
        src_dirpath: str, table: str, target_chunk_mb: Optional[int] = None
) -> Generator[pd.DataFrame, None, None]:
    """Yields a table in chunks, sized to fit `target_chunk_mb` per chunk.

    Args:
        src_dirpath: Directory containing source CSV files.
        table: Table name used as a filename prefix.
        target_chunk_mb: Target chunk size in MB. Uses `ChunkConfig.TARGET_BYTES` if None.

    Yields:
        Successive DataFrame chunks of the table.

    """
    filepath = _resolve_csv_filepath(src_dirpath, table)

    target_bytes = target_chunk_mb * 1024 * 1024 if target_chunk_mb else ChunkConfig.TARGET_BYTES
    chunk_size = _estimate_chunk_size(filepath, target_bytes)

    if chunk_size == 0:
        logging.info(f'Loading `{table}` fully (fits in target memory).')
        yield pd.read_csv(filepath)
        return

    logging.info(f'Loading `{table}` in chunks of {chunk_size} rows.')

    total_rows = 0
    chunk_count = 0
    for chunk in pd.read_csv(filepath, chunksize=chunk_size):
        chunk_count += 1
        chunk_rows = len(chunk)
        total_rows += chunk_rows
        logging.debug(
            f'`{table}` chunk #{chunk_count}: {chunk_rows} rows '
            f'(running total: {total_rows}).'
        )
        yield chunk

    logging.info(f'Loaded `{table}`: {total_rows} rows in {chunk_count} chunks.')
