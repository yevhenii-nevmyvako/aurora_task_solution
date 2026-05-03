import logging

import pandas as pd

from aurora_solution.const import CustomerColumn, ProductColumn, PurchaseColumn, InvoiceItemColumn
from .const import ComputedColumn, DEFAULT_TOP_N


def _add_period_column(df: pd.DataFrame, period: str, alias: str) -> pd.DataFrame:
    """Adds a string period column derived from the purchase date.

    Args:
        df: Input DataFrame containing the date column.
        period: Pandas period alias (e.g. `'M'`, `'Q'`).
        alias: Name of the new period column.

    Returns:
        DataFrame with the new period column.

    """
    df = df.copy()
    df[alias] = df[PurchaseColumn.DATE].dt.to_period(period).astype(str)
    return df


def compute_top_customers(df: pd.DataFrame, n: int = DEFAULT_TOP_N) -> pd.DataFrame:
    """Computes the top-N customers by total revenue.

    Args:
        df: Enriched dataset.
        n: Number of top customers to return.

    Returns:
        DataFrame with `CustomerID` and `total_revenue` columns.

    """
    result = (
        df.groupby(CustomerColumn.ID)[InvoiceItemColumn.LINE_TOTAL]
        .sum().nlargest(n).reset_index()
        .rename(columns={InvoiceItemColumn.LINE_TOTAL: ComputedColumn.TOTAL_REVENUE})
    )
    logging.info(f'Top {n} customers by revenue.')
    return result


def compute_top_products(df: pd.DataFrame, n: int = DEFAULT_TOP_N) -> pd.DataFrame:
    """Computes the top-N products by total quantity sold.

    Args:
        df: Enriched dataset.
        n: Number of top products to return.

    Returns:
        DataFrame with product id, item, and `total_quantity` columns.

    """
    result = (
        df.groupby([ProductColumn.ID, ProductColumn.ITEM])[PurchaseColumn.QUANTITY]
        .sum().nlargest(n).reset_index()
        .rename(columns={PurchaseColumn.QUANTITY: ComputedColumn.TOTAL_QUANTITY})
    )
    logging.info(f'Top {n} products by quantity.')
    return result


def compute_monthly_revenue(df: pd.DataFrame) -> pd.DataFrame:
    """Computes monthly revenue, order count, item count, and average order value.

    Args:
        df: Enriched dataset.

    Returns:
        DataFrame indexed by `year_month` with the aggregated metrics.

    """
    df = _add_period_column(df, 'M', ComputedColumn.YEAR_MONTH)

    result = (
        df.groupby(ComputedColumn.YEAR_MONTH)
        .agg(
            total_revenue=(InvoiceItemColumn.LINE_TOTAL, 'sum'),
            total_orders=(PurchaseColumn.INVOICE_ID, 'nunique'),
            total_items=(PurchaseColumn.QUANTITY, 'sum'),
            avg_order_value=(InvoiceItemColumn.LINE_TOTAL, 'mean'),
        )
        .reset_index().sort_values(ComputedColumn.YEAR_MONTH)
    )
    logging.info(f'Monthly revenue: {len(result)} periods.')
    return result


def compute_category_share(df: pd.DataFrame) -> pd.DataFrame:
    """Computes per-category revenue share as percentage of total.

    Uses `groupby(...).agg(...)` for the per-category sum and a single division
    by the total (computed once via `.sum()` rather than via `.transform('sum')`
    on the row-level dataset, which would scan all 4xx k rows).

    Args:
        df: Enriched dataset.

    Returns:
        DataFrame with `category`, `revenue`, and `share_pct` columns sorted by share desc.

    """
    cat_rev = (
        df.groupby(ProductColumn.CATEGORY, observed=True)
        .agg(**{ComputedColumn.REVENUE: (InvoiceItemColumn.LINE_TOTAL, 'sum')})
        .reset_index()
    )
    total_revenue = cat_rev[ComputedColumn.REVENUE].sum()
    cat_rev[ComputedColumn.SHARE_PCT] = (cat_rev[ComputedColumn.REVENUE] / total_revenue * 100).round(2)

    logging.info(f'Category share: {len(cat_rev)} categories.')
    return cat_rev.sort_values(ComputedColumn.SHARE_PCT, ascending=False).reset_index(drop=True)


def compute_cumulative_revenue(df: pd.DataFrame) -> pd.DataFrame:
    """Computes monthly revenue and its cumulative sum across periods.

    Args:
        df: Enriched dataset.

    Returns:
        DataFrame with `year_month`, `monthly_revenue`, and `cumulative_revenue`.

    """
    df = _add_period_column(df, 'M', ComputedColumn.YEAR_MONTH)

    monthly = df.groupby(ComputedColumn.YEAR_MONTH)[InvoiceItemColumn.LINE_TOTAL].sum().reset_index()
    monthly.columns = [ComputedColumn.YEAR_MONTH, ComputedColumn.MONTHLY_REVENUE]
    monthly = monthly.sort_values(ComputedColumn.YEAR_MONTH)
    monthly[ComputedColumn.CUMULATIVE_REVENUE] = monthly[ComputedColumn.MONTHLY_REVENUE].cumsum()

    logging.info('Cumulative revenue computed.')
    return monthly


def compute_customer_type_comparison(df: pd.DataFrame) -> pd.DataFrame:
    """Compares aggregate metrics across customer types.

    Args:
        df: Enriched dataset.

    Returns:
        DataFrame with one row per customer type and aggregated metrics.

    """
    result = (
        df.groupby(CustomerColumn.TYPE, observed=True)
        .agg(
            customer_count=(CustomerColumn.ID, 'nunique'),
            total_revenue=(InvoiceItemColumn.LINE_TOTAL, 'sum'),
            avg_order_value=(InvoiceItemColumn.LINE_TOTAL, 'mean'),
            total_orders=(PurchaseColumn.INVOICE_ID, 'nunique'),
            median_quantity=(PurchaseColumn.QUANTITY, 'median'),
        )
        .reset_index()
    )
    result[ComputedColumn.REVENUE_PER_CUSTOMER] = round(
        result[ComputedColumn.TOTAL_REVENUE] / result[ComputedColumn.CUSTOMER_COUNT], 2,
    )

    logging.info('Customer type comparison computed.')
    return result


def compute_quarterly_trend(df: pd.DataFrame) -> pd.DataFrame:
    """Computes quarterly revenue and quarter-over-quarter percentage change.

    Args:
        df: Enriched dataset.

    Returns:
        DataFrame with `quarter`, `revenue`, `orders`, `revenue_change_pct`.

    """
    df = _add_period_column(df, 'Q', ComputedColumn.QUARTER)

    result = (
        df.groupby(ComputedColumn.QUARTER)
        .agg(
            revenue=(InvoiceItemColumn.LINE_TOTAL, 'sum'),
            orders=(PurchaseColumn.INVOICE_ID, 'nunique'),
        )
        .reset_index().sort_values(ComputedColumn.QUARTER)
    )
    result[ComputedColumn.REVENUE_CHANGE_PCT] = round(result[ComputedColumn.REVENUE].pct_change() * 100, 2)

    logging.info(f'Quarterly trend: {len(result)} periods.')
    return result
