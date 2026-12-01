import duckdb

con = duckdb.connect("warehouse/olist.duckdb")
con.execute("CREATE SCHEMA IF NOT EXISTS gold;")

con.execute("""
    CREATE OR REPLACE TABLE gold.dim_customers AS
    SELECT
        customer_id,
        customer_unique_id,
        zip_code_prefix,
        customer_city,
        customer_state
    FROM silver.customers;
""")

con.execute("""
    CREATE OR REPLACE TABLE gold.dim_products AS
    SELECT
        product_id,
        category_english,
        weight_g,
        length_cm,
        height_cm,
        width_cm
    FROM silver.products;
""")

con.execute("""
    CREATE OR REPLACE TABLE gold.dim_date AS
    SELECT DISTINCT
        CAST(order_purchase_ts AS DATE) AS date_key,
        EXTRACT(YEAR FROM order_purchase_ts) AS year,
        EXTRACT(MONTH FROM order_purchase_ts) AS month,
        STRFTIME(order_purchase_ts, '%Y-%m') AS year_month,
        STRFTIME(order_purchase_ts, '%B') AS month_name,
        EXTRACT(QUARTER FROM order_purchase_ts) AS quarter,
        DAYNAME(order_purchase_ts) AS day_of_week
    FROM silver.orders
    WHERE order_purchase_ts IS NOT NULL;
""")

con.execute("""
    CREATE OR REPLACE TABLE gold.fact_order_items AS
    SELECT
        oi.order_id,
        oi.order_item_id,
        o.customer_id,
        oi.product_id,
        oi.seller_id,
        CAST(o.order_purchase_ts AS DATE) AS order_date_key,
        o.order_status,
        oi.price AS item_price,
        oi.freight_value,
        (oi.price + oi.freight_value) AS gross_item_revenue,
        p.primary_payment_type,
        o.actual_delivery_days,
        o.delivery_delay_days,
        CASE WHEN o.delivery_delay_days > 0 THEN 1 ELSE 0 END AS is_late_delivery
    FROM silver.order_items oi
    INNER JOIN silver.orders o ON oi.order_id = o.order_id
    LEFT JOIN silver.order_payments_agg p ON oi.order_id = p.order_id;
""")

print("Gold star schema built successfully.")
con.close()
