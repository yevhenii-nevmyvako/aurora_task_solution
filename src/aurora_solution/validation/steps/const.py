from aurora_solution.const import (
    TableName, CustomerColumn, ProductColumn, PurchaseColumn, InvoiceItemColumn,
)


class DType:
    INT64 = "int64"
    FLOAT64 = "float64"
    OBJECT = "object"


class SchemaKey:
    COLUMNS = "columns"
    REQUIRED = "required"


class DateBound:
    MIN_YEAR = 2010
    MAX_YEAR = 2030


IQR_MULTIPLIER = 1.5

SCHEMA = {
    TableName.CUSTOMERS: {
        SchemaKey.COLUMNS: {
            CustomerColumn.ID: DType.INT64,
            CustomerColumn.TYPE: DType.OBJECT,
        },
        SchemaKey.REQUIRED: [CustomerColumn.ID, CustomerColumn.TYPE],
    },
    TableName.PRODUCTS: {
        SchemaKey.COLUMNS: {
            ProductColumn.ID: DType.INT64,
            ProductColumn.ITEM: DType.OBJECT,
            ProductColumn.CATEGORY: DType.OBJECT,
            ProductColumn.PRICE: DType.FLOAT64,
        },
        SchemaKey.REQUIRED: [ProductColumn.ID, ProductColumn.ITEM, ProductColumn.CATEGORY, ProductColumn.PRICE],
    },
    TableName.PURCHASES: {
        SchemaKey.COLUMNS: {
            PurchaseColumn.INVOICE_ID: DType.INT64,
            PurchaseColumn.DATE: DType.OBJECT,
            PurchaseColumn.CUSTOMER_ID: DType.INT64,
            PurchaseColumn.PRODUCT_ID: DType.INT64,
            PurchaseColumn.QUANTITY: DType.INT64,
        },
        SchemaKey.REQUIRED: [
            PurchaseColumn.INVOICE_ID, PurchaseColumn.DATE,
            PurchaseColumn.CUSTOMER_ID, PurchaseColumn.PRODUCT_ID, PurchaseColumn.QUANTITY,
        ],
    },
    TableName.INVOICE_ITEMS: {
        SchemaKey.COLUMNS: {
            InvoiceItemColumn.INVOICE_ID: DType.INT64,
            InvoiceItemColumn.PRODUCT_ID: DType.INT64,
            InvoiceItemColumn.QUANTITY: DType.INT64,
            InvoiceItemColumn.PRICE: DType.FLOAT64,
            InvoiceItemColumn.LINE_TOTAL: DType.FLOAT64,
        },
        SchemaKey.REQUIRED: [
            InvoiceItemColumn.INVOICE_ID, InvoiceItemColumn.PRODUCT_ID,
            InvoiceItemColumn.QUANTITY, InvoiceItemColumn.PRICE, InvoiceItemColumn.LINE_TOTAL,
        ],
    },
}
