class AnalyticsKey:
    TOP_CUSTOMERS = 'top_customers'
    TOP_PRODUCTS = 'top_products'
    MONTHLY_REVENUE = 'monthly_revenue'
    CATEGORY_SHARE = 'category_share'
    CUMULATIVE_REVENUE = 'cumulative_revenue'
    CUSTOMER_TYPE_COMPARISON = 'customer_type_comparison'
    QUARTERLY_TREND = 'quarterly_trend'


class ComputedColumn:
    TOTAL_REVENUE = 'total_revenue'
    TOTAL_QUANTITY = 'total_quantity'
    TOTAL_ORDERS = 'total_orders'
    TOTAL_ITEMS = 'total_items'
    AVG_ORDER_VALUE = 'avg_order_value'
    REVENUE = 'revenue'
    SHARE_PCT = 'share_pct'
    MONTHLY_REVENUE = 'monthly_revenue'
    CUMULATIVE_REVENUE = 'cumulative_revenue'
    CUSTOMER_COUNT = 'customer_count'
    REVENUE_PER_CUSTOMER = 'revenue_per_customer'
    MEDIAN_QUANTITY = 'median_quantity'
    ORDERS = 'orders'
    REVENUE_CHANGE_PCT = 'revenue_change_pct'
    YEAR_MONTH = 'year_month'
    QUARTER = 'quarter'


class JoinHow:
    INNER = 'inner'
    LEFT = 'left'


class MergeSuffix:
    PRODUCT = '_product'


DEFAULT_TOP_N = 10
