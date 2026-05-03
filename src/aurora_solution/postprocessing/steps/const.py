class SqlTable:
    DIM_CUSTOMERS = 'dim_customers'
    DIM_PRODUCTS = 'dim_products'
    FACT_SALES = 'fact_sales'


class SqlColumn:
    CUSTOMER_ID = 'customer_id'
    INVOICE_ID = 'invoice_id'
    PURCHASE_DATE = 'purchase_date'
    UNIT_PRICE = 'unit_price'
    PRICE_PRODUCT = 'price_product'


class OutputFile:
    DATABASE = 'aurora.db'
    MANIFEST = 'manifest.json'
    QUALITY_REPORT = 'quality_report.json'
    DDL = 'ddl.sql'
    QUERIES = 'queries.sql'


class WriteMode:
    REPLACE = 'replace'
