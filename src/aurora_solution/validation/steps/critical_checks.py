from typing import List

import pandas as pd

from .const import SCHEMA, SchemaKey
from .suit import TableSuit


def validate_table_not_empty(df: pd.DataFrame, table: str, errors: List[str]) -> None:
    """Records an error if the table has zero rows.

    Args:
        df: Input DataFrame.
        table: Table name used in error messages.
        errors: List that collects validation error messages.

    """
    if df.empty:
        errors.append(f'[{table}] Table is empty - 0 rows loaded.')


def validate_required_columns(df: pd.DataFrame, table: str, errors: List[str]) -> None:
    """Records an error for any required column missing in the DataFrame.

    Args:
        df: Input DataFrame.
        table: Table name used to look up the schema.
        errors: List that collects validation error messages.

    """
    schema = SCHEMA.get(table)
    if not schema:
        return

    missing = set(schema[SchemaKey.REQUIRED]) - set(df.columns)
    if missing:
        errors.append(f'[{table}] Missing required columns: {sorted(missing)}.')


def validate_primary_key_unique(
        df: pd.DataFrame, table: str, key_column: str, errors: List[str]
) -> None:
    """Records an error if the primary-key column contains duplicates.

    Args:
        df: Input DataFrame.
        table: Table name used in error messages.
        key_column: Primary-key column to check.
        errors: List that collects validation error messages.

    """
    if key_column not in df.columns:
        return

    duplicate_count = int(df[key_column].duplicated().sum())
    if duplicate_count > 0:
        errors.append(f'[{table}] Primary key `{key_column}` has {duplicate_count} duplicates.')


def validate_no_critical_nulls(
        df: pd.DataFrame, table: str, columns: List[str], errors: List[str]
) -> None:
    """Records an error for each column that contains NULL values.

    Args:
        df: Input DataFrame.
        table: Table name used in error messages.
        columns: Columns that must not have NULL values.
        errors: List that collects validation error messages.

    """
    for col in columns:
        if col not in df.columns:
            continue

        null_count = int(df[col].isna().sum())
        if null_count > 0:
            errors.append(f'[{table}] Column `{col}` has {null_count} NULL values (not allowed).')


def validate_table(suit: TableSuit, df: pd.DataFrame, errors: List[str]) -> None:
    """Runs all critical checks for a single table according to its suit.

    Args:
        suit: Validation suit describing the table contract.
        df: Input DataFrame for the table.
        errors: List that collects validation error messages.

    """
    validate_table_not_empty(df, suit.table, errors)
    validate_required_columns(df, suit.table, errors)

    if suit.primary_key:
        validate_primary_key_unique(df, suit.table, suit.primary_key, errors)

    for col in suit.not_null:
        validate_no_critical_nulls(df, suit.table, [col], errors)
