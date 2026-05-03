"""Unit tests for `aurora_solution.validation.steps.quality_report`."""

import pandas as pd

from aurora_solution.const import ProductColumn
from aurora_solution.validation.steps.quality_report import (
    null_presence, duplicate_rows, positive_values, outliers_iqr,
    referential_integrity, date_range_validity, collect_report,
)
from aurora_solution.validation.steps.suit import CUSTOMERS_SUIT, PRODUCTS_SUIT


class TestNullPresence:

    def test_no_nulls_passes(self, customers_df: pd.DataFrame):
        """Passes when the DataFrame has no NULL values across all columns."""
        result = null_presence(customers_df)
        assert result['passed'] is True

    def test_with_nulls_fails(self):
        """Fails and reports the NULL count when nulls are present."""
        df = pd.DataFrame({'a': [1, None]})
        result = null_presence(df)
        assert result['passed'] is False
        assert '1' in result['details']


class TestDuplicateRows:

    def test_no_duplicates_passes(self, customers_df: pd.DataFrame):
        """Passes when there are no fully duplicated rows."""
        result = duplicate_rows(customers_df)
        assert result['passed'] is True

    def test_with_duplicates_fails(self, customers_df: pd.DataFrame):
        """Fails when at least one fully duplicated row is present."""
        df = pd.concat([customers_df, customers_df.iloc[[0]]], ignore_index=True)
        result = duplicate_rows(df)
        assert result['passed'] is False


class TestPositiveValues:

    def test_all_positive_passes(self, products_df: pd.DataFrame):
        """Passes when every value in the column is strictly positive."""
        result = positive_values(products_df, ProductColumn.PRICE)
        assert result['passed'] is True

    def test_zero_or_negative_fails(self):
        """Fails when the column contains zero or negative values."""
        df = pd.DataFrame({'price': [0, 1.0, -5]})
        result = positive_values(df, 'price')
        assert result['passed'] is False


class TestOutliersIqr:

    def test_no_outliers_passes(self):
        """Passes when no value falls outside the IQR-derived bounds."""
        df = pd.DataFrame({'v': [10, 11, 12, 13, 14, 15]})
        result = outliers_iqr(df, 'v')
        assert result['passed'] is True

    def test_extreme_outlier_fails(self):
        """Fails when at least one value falls outside the IQR-derived bounds."""
        df = pd.DataFrame({'v': [10, 11, 12, 13, 14, 15, 10_000]})
        result = outliers_iqr(df, 'v')
        assert result['passed'] is False


class TestReferentialIntegrity:

    def test_no_orphans_passes(self):
        """Passes when all child keys exist in the parent table."""
        parent = pd.DataFrame({'id': [1, 2, 3]})
        child = pd.DataFrame({'id': [1, 2]})
        result = referential_integrity(child, parent, 'id')
        assert result['passed'] is True

    def test_orphans_fail(self):
        """Fails when some child keys do not exist in the parent table."""
        parent = pd.DataFrame({'id': [1, 2]})
        child = pd.DataFrame({'id': [1, 99]})
        result = referential_integrity(child, parent, 'id')
        assert result['passed'] is False


class TestDateRangeValidity:

    def test_dates_in_range_pass(self):
        """Passes when every date falls within `[min_year, max_year]`."""
        df = pd.DataFrame({'d': pd.to_datetime(['2024-01-01', '2024-06-15'])})
        result = date_range_validity(df, 'd', 2010, 2030)
        assert result['passed'] is True

    def test_dates_out_of_range_fail(self):
        """Fails when any date falls outside `[min_year, max_year]`."""
        df = pd.DataFrame({'d': pd.to_datetime(['1999-01-01', '2050-06-15'])})
        result = date_range_validity(df, 'd', 2010, 2030)
        assert result['passed'] is False


class TestCollectReport:

    def test_all_rules_present_for_customers(self, customers_df: pd.DataFrame):
        """Includes baseline `null_presence` and `duplicate_rows` rules."""
        report = collect_report(CUSTOMERS_SUIT, customers_df)
        assert 'null_presence' in report
        assert 'duplicate_rows' in report

    def test_includes_positive_and_outlier_rules_for_products(self, products_df: pd.DataFrame):
        """Includes per-column positive and outlier rules from the suit config."""
        report = collect_report(PRODUCTS_SUIT, products_df)
        assert f'positive_{ProductColumn.PRICE}' in report
        assert f'{ProductColumn.PRICE}_outliers' in report
