"""Unit tests for `aurora_solution.processing.steps.aggregation`."""

import pandas as pd
import pytest

from aurora_solution.const import CustomerColumn
from aurora_solution.processing.steps.const import ComputedColumn
from aurora_solution.processing.steps.enrichment import build_enriched_dataset
from aurora_solution.processing.steps.aggregation import (
    compute_top_customers, compute_top_products, compute_monthly_revenue,
    compute_category_share, compute_cumulative_revenue,
    compute_customer_type_comparison, compute_quarterly_trend,
)


@pytest.fixture
def enriched(datasets: dict) -> pd.DataFrame:
    """Returns the enriched dataset built from the standard test fixtures."""
    return build_enriched_dataset(datasets)


class TestComputeTopCustomers:

    def test_returns_top_n_rows(self, enriched: pd.DataFrame):
        """Returns at most `n` rows."""
        result = compute_top_customers(enriched, n=2)
        assert len(result) <= 2

    def test_has_total_revenue_column(self, enriched: pd.DataFrame):
        """Output contains the renamed `total_revenue` column."""
        result = compute_top_customers(enriched)
        assert ComputedColumn.TOTAL_REVENUE in result.columns

    def test_sorted_descending(self, enriched: pd.DataFrame):
        """Rows are ordered by revenue descending."""
        result = compute_top_customers(enriched)
        revenues = result[ComputedColumn.TOTAL_REVENUE].tolist()
        assert revenues == sorted(revenues, reverse=True)


class TestComputeTopProducts:

    def test_has_total_quantity_column(self, enriched: pd.DataFrame):
        """Output contains the renamed `total_quantity` column."""
        result = compute_top_products(enriched)
        assert ComputedColumn.TOTAL_QUANTITY in result.columns

    def test_sorted_descending(self, enriched: pd.DataFrame):
        """Rows are ordered by total quantity descending."""
        result = compute_top_products(enriched)
        qty = result[ComputedColumn.TOTAL_QUANTITY].tolist()
        assert qty == sorted(qty, reverse=True)


class TestComputeMonthlyRevenue:

    def test_groups_by_year_month(self, enriched: pd.DataFrame):
        """Result is grouped by the `year_month` period column."""
        result = compute_monthly_revenue(enriched)
        assert ComputedColumn.YEAR_MONTH in result.columns

    def test_has_aggregate_columns(self, enriched: pd.DataFrame):
        """Result contains all four monthly aggregate columns."""
        result = compute_monthly_revenue(enriched)
        for col in ('total_revenue', 'total_orders', 'total_items', 'avg_order_value'):
            assert col in result.columns


class TestComputeCategoryShare:

    def test_share_pct_sums_to_100(self, enriched: pd.DataFrame):
        """Sum of category share percentages equals 100 (within rounding)."""
        result = compute_category_share(enriched)
        assert abs(result[ComputedColumn.SHARE_PCT].sum() - 100.0) < 0.5

    def test_sorted_descending(self, enriched: pd.DataFrame):
        """Rows are ordered by share percentage descending."""
        result = compute_category_share(enriched)
        shares = result[ComputedColumn.SHARE_PCT].tolist()
        assert shares == sorted(shares, reverse=True)


class TestComputeCumulativeRevenue:

    def test_cumulative_is_monotonic(self, enriched: pd.DataFrame):
        """Cumulative revenue series is monotonically non-decreasing."""
        result = compute_cumulative_revenue(enriched)
        cum = result[ComputedColumn.CUMULATIVE_REVENUE].tolist()
        assert cum == sorted(cum)

    def test_last_cumulative_equals_total(self, enriched: pd.DataFrame):
        """Final cumulative value equals the sum of monthly revenues."""
        result = compute_cumulative_revenue(enriched)
        total_monthly = result[ComputedColumn.MONTHLY_REVENUE].sum()
        assert abs(result[ComputedColumn.CUMULATIVE_REVENUE].iloc[-1] - total_monthly) < 0.01


class TestComputeCustomerTypeComparison:

    def test_one_row_per_type(self, enriched: pd.DataFrame):
        """Result has exactly one row per unique customer type."""
        result = compute_customer_type_comparison(enriched)
        assert len(result) == enriched[CustomerColumn.TYPE].nunique()

    def test_has_revenue_per_customer(self, enriched: pd.DataFrame):
        """Result includes the derived `revenue_per_customer` column."""
        result = compute_customer_type_comparison(enriched)
        assert ComputedColumn.REVENUE_PER_CUSTOMER in result.columns


class TestComputeQuarterlyTrend:

    def test_groups_by_quarter(self, enriched: pd.DataFrame):
        """Result is grouped by the `quarter` period column."""
        result = compute_quarterly_trend(enriched)
        assert ComputedColumn.QUARTER in result.columns

    def test_first_change_pct_is_nan(self, enriched: pd.DataFrame):
        """First-period `revenue_change_pct` is NaN (no previous period)."""
        result = compute_quarterly_trend(enriched)
        assert pd.isna(result[ComputedColumn.REVENUE_CHANGE_PCT].iloc[0])
