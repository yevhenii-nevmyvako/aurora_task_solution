"""Unit tests for `aurora_solution.validation.steps.critical_checks`."""

import pandas as pd

from aurora_solution.const import CustomerColumn, TableName
from aurora_solution.validation.steps.critical_checks import (
    validate_table_not_empty, validate_required_columns,
    validate_primary_key_unique, validate_no_critical_nulls, validate_table,
)
from aurora_solution.validation.steps.suit import CUSTOMERS_SUIT


class TestValidateTableNotEmpty:

    def test_empty_table_appends_error(self):
        """Appends an error message when the DataFrame is empty."""
        errors = []
        validate_table_not_empty(pd.DataFrame(), 'customers', errors)
        assert len(errors) == 1
        assert 'empty' in errors[0]

    def test_non_empty_table_no_error(self, customers_df: pd.DataFrame):
        """Adds no error when the DataFrame has at least one row."""
        errors = []
        validate_table_not_empty(customers_df, 'customers', errors)
        assert errors == []


class TestValidateRequiredColumns:

    def test_missing_column_appends_error(self):
        """Appends an error when required schema columns are missing."""
        df = pd.DataFrame({CustomerColumn.ID: [1]})
        errors = []
        validate_required_columns(df, TableName.CUSTOMERS, errors)
        assert len(errors) == 1
        assert 'Missing' in errors[0]

    def test_all_columns_present_no_error(self, customers_df: pd.DataFrame):
        """Adds no error when all required columns are present."""
        errors = []
        validate_required_columns(customers_df, TableName.CUSTOMERS, errors)
        assert errors == []

    def test_unknown_table_no_error(self, customers_df: pd.DataFrame):
        """Skips the check silently for tables not declared in the schema."""
        errors = []
        validate_required_columns(customers_df, 'unknown_table', errors)
        assert errors == []


class TestValidatePrimaryKeyUnique:

    def test_duplicates_appends_error(self):
        """Appends an error when the primary-key column has duplicates."""
        df = pd.DataFrame({CustomerColumn.ID: [1, 1, 2]})
        errors = []
        validate_primary_key_unique(df, 'customers', CustomerColumn.ID, errors)
        assert len(errors) == 1
        assert 'duplicates' in errors[0]

    def test_unique_keys_no_error(self, customers_df: pd.DataFrame):
        """Adds no error when the primary-key column is unique."""
        errors = []
        validate_primary_key_unique(customers_df, 'customers', CustomerColumn.ID, errors)
        assert errors == []


class TestValidateNoCriticalNulls:

    def test_null_values_appends_error(self):
        """Appends an error when a critical column contains NULL values."""
        df = pd.DataFrame({CustomerColumn.ID: [1, None, 3]})
        errors = []
        validate_no_critical_nulls(df, 'customers', [CustomerColumn.ID], errors)
        assert len(errors) == 1
        assert 'NULL' in errors[0]

    def test_no_nulls_no_error(self, customers_df: pd.DataFrame):
        """Adds no error when the critical column has no NULL values."""
        errors = []
        validate_no_critical_nulls(customers_df, 'customers', [CustomerColumn.ID], errors)
        assert errors == []


class TestValidateTable:

    def test_aggregates_all_errors_for_broken_table(self):
        """Collects all critical errors for a broken table into a single list."""
        df = pd.DataFrame({CustomerColumn.ID: [1, 1, None]})
        errors = []
        validate_table(CUSTOMERS_SUIT, df, errors)
        assert len(errors) >= 2

    def test_valid_table_yields_no_errors(self, customers_df: pd.DataFrame):
        """Returns no errors for a fully valid table."""
        errors = []
        validate_table(CUSTOMERS_SUIT, customers_df, errors)
        assert errors == []
