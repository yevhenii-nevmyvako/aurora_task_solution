from dataclasses import dataclass
from typing import Optional, Tuple

from aurora_solution.const import (
    TableName, CustomerColumn, ProductColumn, PurchaseColumn, InvoiceItemColumn,
)
from .const import DateBound


@dataclass(frozen=True)
class ReferentialRule:
    parent_table: str
    key: str


@dataclass(frozen=True)
class TableSuit:
    table: str
    primary_key: Optional[str] = None
    not_null: Tuple[str, ...] = ()
    positive: Tuple[str, ...] = ()
    outlier: Tuple[str, ...] = ()
    date_column: Optional[str] = None
    date_min_year: int = DateBound.MIN_YEAR
    date_max_year: int = DateBound.MAX_YEAR
    referential: Tuple[ReferentialRule, ...] = ()


CUSTOMERS_SUIT = TableSuit(
    table=TableName.CUSTOMERS,
    primary_key=CustomerColumn.ID,
    not_null=(CustomerColumn.ID, CustomerColumn.TYPE),
)

PRODUCTS_SUIT = TableSuit(
    table=TableName.PRODUCTS,
    primary_key=ProductColumn.ID,
    not_null=(ProductColumn.ID, ProductColumn.ITEM, ProductColumn.PRICE),
    positive=(ProductColumn.PRICE,),
    outlier=(ProductColumn.PRICE,),
)

PURCHASES_SUIT = TableSuit(
    table=TableName.PURCHASES,
    not_null=(PurchaseColumn.INVOICE_ID, PurchaseColumn.CUSTOMER_ID, PurchaseColumn.PRODUCT_ID),
    positive=(PurchaseColumn.QUANTITY,),
    outlier=(PurchaseColumn.QUANTITY,),
    date_column=PurchaseColumn.DATE,
    referential=(
        ReferentialRule(parent_table=TableName.CUSTOMERS, key=PurchaseColumn.CUSTOMER_ID),
        ReferentialRule(parent_table=TableName.PRODUCTS, key=PurchaseColumn.PRODUCT_ID),
    ),
)

INVOICE_ITEMS_SUIT = TableSuit(
    table=TableName.INVOICE_ITEMS,
    not_null=(InvoiceItemColumn.INVOICE_ID, InvoiceItemColumn.PRODUCT_ID, InvoiceItemColumn.QUANTITY),
    positive=(InvoiceItemColumn.PRICE,),
    outlier=(InvoiceItemColumn.LINE_TOTAL,),
)

ALL_SUITS = (CUSTOMERS_SUIT, PRODUCTS_SUIT, PURCHASES_SUIT, INVOICE_ITEMS_SUIT)
