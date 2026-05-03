import logging
from typing import Dict, Optional

import pandas as pd

from aurora_solution.const import TableName, ALL_TABLES, PurchaseColumn
from .steps.loading import load_table, load_table_chunked
from .steps.cleaning import clean_customers, clean_products, clean_purchases, clean_invoice_items


def _load_all_tables(src_dirpath: str) -> Dict[str, pd.DataFrame]:
    """Loads every table listed in `ALL_TABLES` from `src_dirpath`.

    Args:
        src_dirpath: Directory containing source CSV files.

    Returns:
        Dictionary mapping table name to the loaded DataFrame.

    """
    return {table: load_table(src_dirpath, table) for table in ALL_TABLES}


def _clean_all_tables(datasets: Dict[str, pd.DataFrame]) -> Dict[str, pd.DataFrame]:
    """Applies the per-table cleaning function to every loaded dataset.

    Args:
        datasets: Mapping of table name to its raw DataFrame.

    Returns:
        Dictionary of cleaned DataFrames keyed by table name.

    """
    return {
        TableName.CUSTOMERS: clean_customers(datasets[TableName.CUSTOMERS]),
        TableName.PRODUCTS: clean_products(datasets[TableName.PRODUCTS]),
        TableName.PURCHASES: clean_purchases(datasets[TableName.PURCHASES]),
        TableName.INVOICE_ITEMS: clean_invoice_items(datasets[TableName.INVOICE_ITEMS]),
    }


def _demonstrate_chunked_loading(src_dirpath: str, target_chunk_mb: Optional[int] = None) -> None:
    """Iterates the purchases table in chunks to demonstrate the chunked loader.

    Args:
        src_dirpath: Directory containing source CSV files.
        target_chunk_mb: Target chunk size in MB (auto if None).

    """
    chunk_count = 0
    total_qty = 0
    for chunk in load_table_chunked(src_dirpath, TableName.PURCHASES, target_chunk_mb):
        chunk_count += 1
        total_qty += int(chunk[PurchaseColumn.QUANTITY].sum())
    logging.info(f'Chunked demo: {chunk_count} chunks, total quantity: {total_qty}.')


def apply_preprocessing(src_dirpath: str, target_chunk_mb: Optional[int] = None) -> Dict[str, pd.DataFrame]:
    """Loads, demonstrates chunked loading, and cleans every source table.

    Args:
        src_dirpath: Directory containing source CSV files.
        target_chunk_mb: Target chunk size in MB for the chunked loader (auto if None).

    Returns:
        Dictionary mapping table name to its cleaned DataFrame.

    """
    logging.info('Loading raw data.')
    datasets = _load_all_tables(src_dirpath)

    _demonstrate_chunked_loading(src_dirpath, target_chunk_mb)

    logging.info('Cleaning loaded tables.')
    datasets = _clean_all_tables(datasets)

    return datasets
