"""SQL DDL and analytical queries for the target star schema."""

DDL = """
-- Target data model: star schema (dim + fact)

CREATE TABLE IF NOT EXISTS dim_customers (
    customer_id     INTEGER PRIMARY KEY,
    customer_type   VARCHAR(20) NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_products (
    product_id      INTEGER PRIMARY KEY,
    item            VARCHAR(300) NOT NULL,
    category        VARCHAR(100) NOT NULL,
    price           DECIMAL(10, 2) NOT NULL CHECK (price > 0)
);

CREATE TABLE IF NOT EXISTS fact_sales (
    invoice_id      INTEGER NOT NULL,
    product_id      INTEGER NOT NULL REFERENCES dim_products(product_id),
    customer_id     INTEGER NOT NULL REFERENCES dim_customers(customer_id),
    purchase_date   DATE NOT NULL,
    quantity        INTEGER NOT NULL CHECK (quantity > 0),
    unit_price      DECIMAL(10, 2) NOT NULL,
    line_total      DECIMAL(12, 2) NOT NULL,
    PRIMARY KEY (invoice_id, product_id)
);

CREATE INDEX IF NOT EXISTS idx_fact_sales_customer ON fact_sales(customer_id);
CREATE INDEX IF NOT EXISTS idx_fact_sales_date ON fact_sales(purchase_date);
CREATE INDEX IF NOT EXISTS idx_fact_sales_product ON fact_sales(product_id);
"""

QUERY_TOP_N_BY_CATEGORY = """
SELECT category, item, revenue, rnk FROM (
    SELECT p.category, p.item, SUM(f.line_total) AS revenue,
           RANK() OVER (PARTITION BY p.category ORDER BY SUM(f.line_total) DESC) AS rnk
    FROM fact_sales f
    JOIN dim_products p ON f.product_id = p.product_id
    GROUP BY p.category, p.item
) ranked
WHERE rnk <= 3
ORDER BY category, rnk;
"""

QUERY_RETENTION = """
SELECT
    curr.month AS cohort_month,
    COUNT(DISTINCT curr.customer_id) AS customers_this_month,
    COUNT(DISTINCT next_m.customer_id) AS retained_next_month,
    ROUND(COUNT(DISTINCT next_m.customer_id) * 100.0 / COUNT(DISTINCT curr.customer_id), 1) AS retention_pct
FROM (
    SELECT customer_id, strftime('%Y-%m', purchase_date) AS month
    FROM fact_sales GROUP BY customer_id, strftime('%Y-%m', purchase_date)
) curr
LEFT JOIN (
    SELECT customer_id, strftime('%Y-%m', purchase_date) AS month
    FROM fact_sales GROUP BY customer_id, strftime('%Y-%m', purchase_date)
) next_m
    ON curr.customer_id = next_m.customer_id
    AND next_m.month = strftime('%Y-%m', date(curr.month || '-01', '+1 month'))
GROUP BY curr.month
ORDER BY curr.month;
"""

QUERY_ANTI_JOIN = """
SELECT p.product_id, p.item, p.category, p.price
FROM dim_products p
WHERE p.product_id NOT IN (SELECT DISTINCT product_id FROM fact_sales)
ORDER BY p.category, p.item;
"""

ANALYTICAL_QUERIES = {
    'top_n_by_category': QUERY_TOP_N_BY_CATEGORY,
    'retention': QUERY_RETENTION,
    'anti_join': QUERY_ANTI_JOIN,
}
