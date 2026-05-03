"""Shared pytest fixtures for the Aurora test suite."""

import pandas as pd
import pytest

from aurora_solution.const import (
    TableName, CustomerColumn, ProductColumn, PurchaseColumn, InvoiceItemColumn,
)


@pytest.fixture
def customers_df() -> pd.DataFrame:
    """Returns a small valid customers DataFrame."""
    return pd.DataFrame({
        CustomerColumn.ID: [1, 2, 3],
        CustomerColumn.TYPE: ['retail', 'wholesale', 'retail'],
    })


@pytest.fixture
def products_df() -> pd.DataFrame:
    """Returns a small valid products DataFrame."""
    return pd.DataFrame({
        ProductColumn.ID: [10, 20, 30],
        ProductColumn.ITEM: ['Apple', 'Bread', 'Cheese'],
        ProductColumn.CATEGORY: ['fruit', 'bakery', 'dairy'],
        ProductColumn.PRICE: [1.50, 2.00, 5.50],
    })


@pytest.fixture
def purchases_df() -> pd.DataFrame:
    """Returns a small valid purchases DataFrame."""
    return pd.DataFrame({
        PurchaseColumn.INVOICE_ID: [100, 100, 101, 102],
        PurchaseColumn.CUSTOMER_ID: [1, 1, 2, 3],
        PurchaseColumn.PRODUCT_ID: [10, 20, 30, 10],
        PurchaseColumn.QUANTITY: [2, 1, 3, 5],
        PurchaseColumn.DATE: pd.to_datetime(['2024-01-15', '2024-01-15', '2024-02-20', '2024-03-10']),
    })


@pytest.fixture
def invoice_items_df() -> pd.DataFrame:
    """Returns a small valid invoice items DataFrame with computed line totals."""
    return pd.DataFrame({
        InvoiceItemColumn.INVOICE_ID: [100, 100, 101, 102],
        InvoiceItemColumn.PRODUCT_ID: [10, 20, 30, 10],
        InvoiceItemColumn.QUANTITY: [2, 1, 3, 5],
        InvoiceItemColumn.PRICE: [1.50, 2.00, 5.50, 1.50],
        InvoiceItemColumn.LINE_TOTAL: [3.00, 2.00, 16.50, 7.50],
    })


@pytest.fixture
def datasets(
        customers_df: pd.DataFrame, products_df: pd.DataFrame,
        purchases_df: pd.DataFrame, invoice_items_df: pd.DataFrame,
) -> dict:
    """Returns a `datasets` mapping ready for downstream processing."""
    return {
        TableName.CUSTOMERS: customers_df,
        TableName.PRODUCTS: products_df,
        TableName.PURCHASES: purchases_df,
        TableName.INVOICE_ITEMS: invoice_items_df,
    }
