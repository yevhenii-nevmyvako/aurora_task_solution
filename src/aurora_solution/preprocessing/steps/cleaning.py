import logging
from typing import List, Optional, Tuple

import pandas as pd

from aurora_solution.const import CustomerColumn, InvoiceItemColumn, ProductColumn, PurchaseColumn


def _drop_duplicates(df: pd.DataFrame, subset: Optional[List[str]] = None) -> Tuple[pd.DataFrame, int]:
    """Drops duplicate rows from a DataFrame.

    Args:
        df: Input DataFrame.
        subset: Optional list of columns used to identify duplicates.

    Returns:
        Tuple of (deduplicated DataFrame, number of dropped rows).

    """
    before = len(df)
    df = df.drop_duplicates(subset=subset).copy()
    return df, before - len(df)


def _cast_to_category(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """Casts a column to pandas category dtype.

    Args:
        df: Input DataFrame.
        column: Column name to cast.

    Returns:
        DataFrame with the casted column.

    """
    df[column] = df[column].astype('category')
    return df


def _clip_column(df: pd.DataFrame, column: str, lower: float) -> pd.DataFrame:
    """Clips a numeric column to a lower bound.

    Args:
        df: Input DataFrame.
        column: Column name to clip.
        lower: Lower bound value.

    Returns:
        DataFrame with the clipped column.

    """
    df[column] = df[column].clip(lower=lower)
    return df


def _normalize_text(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """Strips whitespace and lowercases a text column.

    Args:
        df: Input DataFrame.
        column: Column name to normalize.

    Returns:
        DataFrame with the normalized column.

    """
    df[column] = df[column].str.strip().str.lower()
    return df


def _parse_dates(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """Parses a column as datetime, coercing invalid values to NaT.

    Args:
        df: Input DataFrame.
        column: Column name to parse.

    Returns:
        DataFrame with the parsed column.

    """
    df[column] = pd.to_datetime(df[column], errors='coerce')
    return df


def _drop_null_rows(df: pd.DataFrame, columns: List[str]) -> Tuple[pd.DataFrame, int]:
    """Drops rows where any of the given columns is null.

    Args:
        df: Input DataFrame.
        columns: Columns checked for null values.

    Returns:
        Tuple of (filtered DataFrame, number of dropped rows).

    """
    before = len(df)
    df = df.dropna(subset=columns)
    return df, before - len(df)


def _filter_positive(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """Keeps only rows where `column` value is strictly positive.

    Args:
        df: Input DataFrame.
        column: Numeric column to filter on.

    Returns:
        DataFrame with only positive-value rows.

    """
    return df[df[column] > 0]


def _recalculate_line_total(df: pd.DataFrame) -> pd.DataFrame:
    """Recalculates the `LINE_TOTAL` column as `QUANTITY * PRICE`.

    Args:
        df: Input DataFrame.

    Returns:
        DataFrame with refreshed `LINE_TOTAL` column.

    """
    df[InvoiceItemColumn.LINE_TOTAL] = df[InvoiceItemColumn.QUANTITY] * df[InvoiceItemColumn.PRICE]
    return df


def clean_customers(df: pd.DataFrame) -> pd.DataFrame:
    """Cleans the customers table: deduplicates by ID, casts type to category.

    Args:
        df: Raw customers DataFrame.

    Returns:
        Cleaned customers DataFrame.

    """
    df, dupes = _drop_duplicates(df, subset=[CustomerColumn.ID])
    df = _cast_to_category(df, CustomerColumn.TYPE)

    logging.info(f'Customers cleaned: {len(df)} rows, -{dupes} duplicates.')
    return df


def clean_products(df: pd.DataFrame) -> pd.DataFrame:
    """Cleans the products table: deduplicates, clips price, normalizes item, casts category.

    Args:
        df: Raw products DataFrame.

    Returns:
        Cleaned products DataFrame.

    """
    df, dupes = _drop_duplicates(df, subset=[ProductColumn.ID])
    df = _clip_column(df, ProductColumn.PRICE, lower=0.01)
    df = _normalize_text(df, ProductColumn.ITEM)
    df = _cast_to_category(df, ProductColumn.CATEGORY)

    logging.info(f'Products cleaned: {len(df)} rows, -{dupes} duplicates.')
    return df


def clean_purchases(df: pd.DataFrame) -> pd.DataFrame:
    """Cleans the purchases table: deduplicates, parses dates, drops invalid dates and non-positive quantities.

    Args:
        df: Raw purchases DataFrame.

    Returns:
        Cleaned purchases DataFrame.

    """
    df, dupes = _drop_duplicates(df)
    df = _parse_dates(df, PurchaseColumn.DATE)

    df, null_dates = _drop_null_rows(df, [PurchaseColumn.DATE])
    if null_dates > 0:
        logging.warning(f'Purchases: dropped {null_dates} invalid dates.')

    df = _filter_positive(df, PurchaseColumn.QUANTITY)

    logging.info(f'Purchases cleaned: {len(df)} rows, -{dupes + null_dates} removed.')
    return df


def clean_invoice_items(df: pd.DataFrame) -> pd.DataFrame:
    """Cleans the invoice items table: deduplicates, clips price, recomputes line total.

    Args:
        df: Raw invoice items DataFrame.

    Returns:
        Cleaned invoice items DataFrame.

    """
    df, dupes = _drop_duplicates(df)
    df = _clip_column(df, InvoiceItemColumn.PRICE, lower=0.0)
    df = _recalculate_line_total(df)

    logging.info(f'Invoice items cleaned: {len(df)} rows, -{dupes} duplicates.')
    return df
