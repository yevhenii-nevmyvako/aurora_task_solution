"""Unit tests for `aurora_solution.preprocessing.steps.cleaning`."""

import pandas as pd

from aurora_solution.const import (
    CustomerColumn, ProductColumn, PurchaseColumn, InvoiceItemColumn,
)
from aurora_solution.preprocessing.steps.cleaning import (
    clean_customers, clean_products, clean_purchases, clean_invoice_items,
)


class TestCleanCustomers:

    def test_drops_duplicate_customer_ids(self, customers_df: pd.DataFrame):
        """Removes rows with duplicated `CustomerID` and keeps PK unique."""
        df_with_dupes = pd.concat([customers_df, customers_df.iloc[[0]]], ignore_index=True)
        result = clean_customers(df_with_dupes)
        assert len(result) == len(customers_df)
        assert result[CustomerColumn.ID].is_unique

    def test_casts_type_to_category(self, customers_df: pd.DataFrame):
        """Casts `customer_type` column to pandas `category` dtype."""
        result = clean_customers(customers_df)
        assert isinstance(result[CustomerColumn.TYPE].dtype, pd.CategoricalDtype)

    def test_preserves_unique_rows(self, customers_df: pd.DataFrame):
        """Returns the same row count when there are no duplicates."""
        result = clean_customers(customers_df)
        assert len(result) == len(customers_df)


class TestCleanProducts:

    def test_clips_negative_price(self):
        """Clips negative `price` values up to the `0.01` lower bound."""
        df = pd.DataFrame({
            ProductColumn.ID: [1, 2],
            ProductColumn.ITEM: ['a', 'b'],
            ProductColumn.CATEGORY: ['x', 'y'],
            ProductColumn.PRICE: [-1.0, 5.0],
        })
        result = clean_products(df)
        assert result[ProductColumn.PRICE].min() >= 0.01

    def test_normalizes_item_text(self):
        """Strips whitespace and lowercases `item` text values."""
        df = pd.DataFrame({
            ProductColumn.ID: [1],
            ProductColumn.ITEM: ['  HELLO World  '],
            ProductColumn.CATEGORY: ['x'],
            ProductColumn.PRICE: [1.0],
        })
        result = clean_products(df)
        assert result[ProductColumn.ITEM].iloc[0] == 'hello world'

    def test_casts_category_to_category(self, products_df: pd.DataFrame):
        """Casts `category` column to pandas `category` dtype."""
        result = clean_products(products_df)
        assert isinstance(result[ProductColumn.CATEGORY].dtype, pd.CategoricalDtype)


class TestCleanPurchases:

    def test_filters_zero_quantity(self):
        """Drops rows where `quantity` is zero or negative."""
        df = pd.DataFrame({
            PurchaseColumn.INVOICE_ID: [1, 2, 3],
            PurchaseColumn.CUSTOMER_ID: [1, 1, 1],
            PurchaseColumn.PRODUCT_ID: [10, 20, 30],
            PurchaseColumn.QUANTITY: [1, 0, -2],
            PurchaseColumn.DATE: ['2024-01-01', '2024-01-02', '2024-01-03'],
        })
        result = clean_purchases(df)
        assert (result[PurchaseColumn.QUANTITY] > 0).all()
        assert len(result) == 1

    def test_drops_invalid_dates(self):
        """Drops rows where `date` cannot be parsed to datetime."""
        df = pd.DataFrame({
            PurchaseColumn.INVOICE_ID: [1, 2],
            PurchaseColumn.CUSTOMER_ID: [1, 1],
            PurchaseColumn.PRODUCT_ID: [10, 20],
            PurchaseColumn.QUANTITY: [1, 1],
            PurchaseColumn.DATE: ['2024-01-01', 'not-a-date'],
        })
        result = clean_purchases(df)
        assert len(result) == 1
        assert pd.api.types.is_datetime64_any_dtype(result[PurchaseColumn.DATE])

    def test_parses_dates_to_datetime(self, purchases_df: pd.DataFrame):
        """Parses string `date` values into datetime dtype."""
        df = purchases_df.copy()
        df[PurchaseColumn.DATE] = df[PurchaseColumn.DATE].astype(str)
        result = clean_purchases(df)
        assert pd.api.types.is_datetime64_any_dtype(result[PurchaseColumn.DATE])


class TestCleanInvoiceItems:

    def test_recalculates_line_total(self):
        """Recomputes `line_total` as `quantity * price` overriding stale values."""
        df = pd.DataFrame({
            InvoiceItemColumn.INVOICE_ID: [1],
            InvoiceItemColumn.PRODUCT_ID: [10],
            InvoiceItemColumn.QUANTITY: [3],
            InvoiceItemColumn.PRICE: [4.0],
            InvoiceItemColumn.LINE_TOTAL: [999.0],
        })
        result = clean_invoice_items(df)
        assert result[InvoiceItemColumn.LINE_TOTAL].iloc[0] == 12.0

    def test_clips_negative_price_to_zero(self):
        """Clips negative `price` values up to the `0.0` lower bound."""
        df = pd.DataFrame({
            InvoiceItemColumn.INVOICE_ID: [1],
            InvoiceItemColumn.PRODUCT_ID: [10],
            InvoiceItemColumn.QUANTITY: [1],
            InvoiceItemColumn.PRICE: [-5.0],
            InvoiceItemColumn.LINE_TOTAL: [0.0],
        })
        result = clean_invoice_items(df)
        assert result[InvoiceItemColumn.PRICE].iloc[0] == 0.0

    def test_drops_full_duplicate_rows(self, invoice_items_df: pd.DataFrame):
        """Drops rows that are exact duplicates across all columns."""
        df_with_dupes = pd.concat([invoice_items_df, invoice_items_df.iloc[[0]]], ignore_index=True)
        result = clean_invoice_items(df_with_dupes)
        assert len(result) == len(invoice_items_df)
