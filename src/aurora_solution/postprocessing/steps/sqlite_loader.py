import logging
import os
import sqlite3
from typing import Dict, Optional

import pandas as pd

from aurora_solution.const import (
    TableName, CustomerColumn, ProductColumn, PurchaseColumn, InvoiceItemColumn,
)
from aurora_solution.processing.steps.enrichment import build_enriched_dataset
from .const import SqlTable, SqlColumn, OutputFile, WriteMode


def _load_dim_customers(conn: sqlite3.Connection, datasets: Dict[str, pd.DataFrame]) -> None:
    """Writes the `dim_customers` table into SQLite.

    Args:
        conn: Open SQLite connection.
        datasets: Mapping of table name to its cleaned DataFrame.

    """
    df = datasets[TableName.CUSTOMERS].rename(columns={CustomerColumn.ID: SqlColumn.CUSTOMER_ID})
    df.to_sql(SqlTable.DIM_CUSTOMERS, conn, if_exists=WriteMode.REPLACE, index=False)


def _load_dim_products(conn: sqlite3.Connection, datasets: Dict[str, pd.DataFrame]) -> None:
    """Writes the `dim_products` table into SQLite.

    Args:
        conn: Open SQLite connection.
        datasets: Mapping of table name to its cleaned DataFrame.

    """
    df = datasets[TableName.PRODUCTS]
    df.to_sql(SqlTable.DIM_PRODUCTS, conn, if_exists=WriteMode.REPLACE, index=False)


def _load_fact_sales(conn: sqlite3.Connection, enriched: pd.DataFrame) -> None:
    """Writes the `fact_sales` table into SQLite from the enriched dataset.

    Args:
        conn: Open SQLite connection.
        enriched: Enriched DataFrame produced by `build_enriched_dataset`.

    """
    price_col = SqlColumn.PRICE_PRODUCT if SqlColumn.PRICE_PRODUCT in enriched.columns else ProductColumn.PRICE
    cols = [
        PurchaseColumn.INVOICE_ID, ProductColumn.ID, CustomerColumn.ID,
        PurchaseColumn.DATE, PurchaseColumn.QUANTITY, price_col, InvoiceItemColumn.LINE_TOTAL,
    ]
    fact = enriched[cols].copy()
    fact = fact.rename(columns={
        PurchaseColumn.INVOICE_ID: SqlColumn.INVOICE_ID, CustomerColumn.ID: SqlColumn.CUSTOMER_ID,
        PurchaseColumn.DATE: SqlColumn.PURCHASE_DATE, price_col: SqlColumn.UNIT_PRICE,
    })
    fact = fact.drop_duplicates(subset=[SqlColumn.INVOICE_ID, ProductColumn.ID])
    fact.to_sql(SqlTable.FACT_SALES, conn, if_exists=WriteMode.REPLACE, index=False)


def connect(dst_dirpath: str) -> sqlite3.Connection:
    """Opens a SQLite connection to the database file under `dst_dirpath`.

    Args:
        dst_dirpath: Directory that holds the SQLite database file.

    Returns:
        Open SQLite connection.

    """
    db_filepath = os.path.join(dst_dirpath, OutputFile.DATABASE)
    return sqlite3.connect(db_filepath)


def load_all_tables(
        conn: sqlite3.Connection, datasets: Dict[str, pd.DataFrame],
        enriched: Optional[pd.DataFrame] = None,
) -> None:
    """Loads dim and fact tables into the SQLite database.

    Args:
        conn: Open SQLite connection.
        datasets: Mapping of table name to its cleaned DataFrame.
        enriched: Pre-computed enriched dataset. If `None`, it is built from `datasets`.

    """
    if enriched is None:
        enriched = build_enriched_dataset(datasets)

    _load_dim_customers(conn, datasets)
    _load_dim_products(conn, datasets)
    _load_fact_sales(conn, enriched)
    logging.info('SQLite tables loaded: `dim_customers`, `dim_products`, `fact_sales`.')
