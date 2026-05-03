from typing import Dict, Optional

import pandas as pd

from .const import IQR_MULTIPLIER
from .suit import TableSuit


def _build_result(passed: bool, details: str) -> dict:
    """Wraps a check outcome into the standard result dictionary.

    Args:
        passed: Whether the check passed.
        details: Human-readable details for the check.

    Returns:
        Dictionary with `passed` and `details` keys.

    """
    return {'passed': passed, 'details': details}


def null_presence(df: pd.DataFrame) -> dict:
    """Reports total NULL values across all columns.

    Args:
        df: Input DataFrame.

    Returns:
        Result dictionary with NULL count details.

    """
    total = int(df.isna().sum().sum())
    return _build_result(total == 0, f'{total} null values' if total else 'No nulls')


def duplicate_rows(df: pd.DataFrame) -> dict:
    """Reports the count of fully-duplicated rows.

    Args:
        df: Input DataFrame.

    Returns:
        Result dictionary with duplicate-row count details.

    """
    count = int(df.duplicated().sum())
    return _build_result(count == 0, f'{count} duplicates' if count else 'No duplicates')


def positive_values(df: pd.DataFrame, column: str) -> dict:
    """Reports the count of non-positive values in a numeric column.

    Args:
        df: Input DataFrame.
        column: Numeric column to check.

    Returns:
        Result dictionary with non-positive value count details.

    """
    non_positive = int((df[column] <= 0).sum())
    return _build_result(non_positive == 0, f'{non_positive} non-positive in `{column}`')


def outliers_iqr(df: pd.DataFrame, column: str) -> dict:
    """Reports the count of IQR-based outliers in a numeric column.

    Args:
        df: Input DataFrame.
        column: Numeric column to check.

    Returns:
        Result dictionary with outlier count and bounds.

    """
    q1 = df[column].quantile(0.25)
    q3 = df[column].quantile(0.75)
    iqr = q3 - q1

    lower = q1 - IQR_MULTIPLIER * iqr
    upper = q3 + IQR_MULTIPLIER * iqr
    outliers = int(((df[column] < lower) | (df[column] > upper)).sum())

    return _build_result(outliers == 0, f'{outliers} outliers outside [{lower:.2f}, {upper:.2f}]')


def referential_integrity(child: pd.DataFrame, parent: pd.DataFrame, key: str) -> dict:
    """Reports the count of orphan keys in a child table.

    Args:
        child: Child DataFrame referencing `parent`.
        parent: Parent DataFrame providing the canonical keys.
        key: Foreign-key column.

    Returns:
        Result dictionary with orphan-key count details.

    """
    orphans = set(child[key].unique()) - set(parent[key].unique())
    count = len(orphans)
    return _build_result(count == 0, f'{count} orphan keys in `{key}`')


def date_range_validity(df: pd.DataFrame, column: str, min_year: int, max_year: int) -> dict:
    """Reports the count of dates outside the `[min_year, max_year]` range.

    Args:
        df: Input DataFrame.
        column: Date column to check.
        min_year: Inclusive lower bound year.
        max_year: Inclusive upper bound year.

    Returns:
        Result dictionary with the count of out-of-range dates.

    """
    col = pd.to_datetime(df[column], errors='coerce')
    out_of_range = int(((col.dt.year < min_year) | (col.dt.year > max_year)).sum())
    return _build_result(out_of_range == 0, f'{out_of_range} dates outside {min_year}-{max_year}')


def collect_report(
        suit: TableSuit, df: pd.DataFrame,
        datasets: Optional[Dict[str, pd.DataFrame]] = None,
        date_min_year: Optional[int] = None, date_max_year: Optional[int] = None,
) -> dict:
    """Builds the full per-table quality report for a single suit.

    Args:
        suit: Validation suit describing the table contract.
        df: Input DataFrame for the table.
        datasets: Mapping of all datasets, used for referential checks.
        date_min_year: Override for the suit's `date_min_year` bound.
        date_max_year: Override for the suit's `date_max_year` bound.

    Returns:
        Dictionary mapping rule name to its result dictionary.

    """
    report = {
        'null_presence': null_presence(df),
        'duplicate_rows': duplicate_rows(df),
    }

    for col in suit.positive:
        report[f'positive_{col}'] = positive_values(df, col)

    for col in suit.outlier:
        report[f'{col}_outliers'] = outliers_iqr(df, col)

    if suit.date_column:
        min_year = date_min_year if date_min_year is not None else suit.date_min_year
        max_year = date_max_year if date_max_year is not None else suit.date_max_year
        report['date_range'] = date_range_validity(df, suit.date_column, min_year, max_year)

    if datasets:
        for ref in suit.referential:
            parent_df = datasets.get(ref.parent_table)
            if parent_df is not None:
                report[f'{ref.parent_table}_integrity'] = referential_integrity(df, parent_df, ref.key)

    return report
