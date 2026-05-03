import logging
from typing import Dict

import pandas as pd

from aurora_solution.const import CustomerColumn, ProductColumn, PurchaseColumn, TableName
from .const import JoinHow, MergeSuffix


def _merge_invoice_with_purchases(invoice_items: pd.DataFrame, purchases: pd.DataFrame) -> pd.DataFrame:
    """Joins invoice items with purchases on invoice/product/quantity.

    Args:
        invoice_items: Invoice items DataFrame.
        purchases: Purchases DataFrame.

    Returns:
        Inner-joined DataFrame.

    """
    return invoice_items.merge(
        purchases,
        on=[PurchaseColumn.INVOICE_ID, PurchaseColumn.PRODUCT_ID, PurchaseColumn.QUANTITY], how=JoinHow.INNER,
    )


def _merge_with_products(df: pd.DataFrame, products: pd.DataFrame) -> pd.DataFrame:
    """Left-joins a DataFrame with the products table by product id.

    Args:
        df: Input DataFrame.
        products: Products DataFrame.

    Returns:
        Joined DataFrame.

    """
    return df.merge(products, on=ProductColumn.ID, how=JoinHow.LEFT, suffixes=('', MergeSuffix.PRODUCT))


def _merge_with_customers(df: pd.DataFrame, customers: pd.DataFrame) -> pd.DataFrame:
    """Left-joins a DataFrame with the customers table by customer id.

    Args:
        df: Input DataFrame.
        customers: Customers DataFrame.

    Returns:
        Joined DataFrame.

    """
    return df.merge(customers, on=CustomerColumn.ID, how=JoinHow.LEFT)


def build_enriched_dataset(datasets: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Joins invoice items, purchases, products, and customers into a single dataset.

    Args:
        datasets: Mapping of table name to its cleaned DataFrame.

    Returns:
        Enriched DataFrame with one row per invoice line and all dimensional attributes.

    """
    df = _merge_invoice_with_purchases(datasets[TableName.INVOICE_ITEMS], datasets[TableName.PURCHASES])
    df = _merge_with_products(df, datasets[TableName.PRODUCTS])
    df = _merge_with_customers(df, datasets[TableName.CUSTOMERS])

    logging.info(f'Enriched dataset: {len(df)} rows, {len(df.columns)} columns.')
    return df
