"""Global constants: table identifiers, column keys, loading defaults."""


class TableName:
    CUSTOMERS = 'customers'
    PRODUCTS = 'products'
    PURCHASES = 'purchases'
    INVOICE_ITEMS = 'invoice_items'


class CustomerColumn:
    ID = 'CustomerID'
    TYPE = 'customer_type'


class ProductColumn:
    ID = 'product_id'
    ITEM = 'item'
    CATEGORY = 'category'
    PRICE = 'price'


class PurchaseColumn:
    INVOICE_ID = 'InvoiceID'
    CUSTOMER_ID = CustomerColumn.ID
    PRODUCT_ID = ProductColumn.ID
    QUANTITY = 'quantity'
    DATE = 'date'


class InvoiceItemColumn:
    INVOICE_ID = PurchaseColumn.INVOICE_ID
    PRODUCT_ID = ProductColumn.ID
    QUANTITY = PurchaseColumn.QUANTITY
    PRICE = ProductColumn.PRICE
    LINE_TOTAL = 'line_total'


class ChunkConfig:
    TARGET_BYTES = 100 * 1024 * 1024
    MIN_ROWS = 10_000


ALL_TABLES = (TableName.CUSTOMERS, TableName.PRODUCTS, TableName.PURCHASES, TableName.INVOICE_ITEMS)
