import duckdb

con = duckdb.connect("warehouse/olist.duckdb")
con.execute("CREATE SCHEMA IF NOT EXISTS silver;")

con.execute("""
    CREATE OR REPLACE TABLE silver.orders AS
    SELECT DISTINCT
        order_id,
        customer_id,
        LOWER(TRIM(order_status)) AS order_status,
        CAST(order_purchase_timestamp AS TIMESTAMP) AS order_purchase_ts,
        CAST(order_approved_at AS TIMESTAMP) AS order_approved_ts,
        CAST(order_delivered_carrier_date AS TIMESTAMP) AS delivered_carrier_ts,
        CAST(order_delivered_customer_date AS TIMESTAMP) AS delivered_customer_ts,
        CAST(order_estimated_delivery_date AS TIMESTAMP) AS estimated_delivery_ts,
        DATE_DIFF('day', CAST(order_purchase_timestamp AS DATE), CAST(order_delivered_customer_date AS DATE)) AS actual_delivery_days,
        DATE_DIFF('day', CAST(order_estimated_delivery_date AS DATE), CAST(order_delivered_customer_date AS DATE)) AS delivery_delay_days
    FROM bronze.orders
    WHERE order_id IS NOT NULL;
""")

con.execute("""
    CREATE OR REPLACE TABLE silver.order_items AS
    SELECT DISTINCT
        order_id,
        CAST(order_item_id AS INTEGER) AS order_item_id,
        product_id,
        seller_id,
        CAST(shipping_limit_date AS TIMESTAMP) AS shipping_limit_ts,
        CAST(price AS DECIMAL(10,2)) AS price,
        CAST(freight_value AS DECIMAL(10,2)) AS freight_value
    FROM bronze.order_items
    WHERE order_id IS NOT NULL;
""")

con.execute("""
    CREATE OR REPLACE TABLE silver.customers AS
    SELECT DISTINCT
        customer_id,
        customer_unique_id,
        CAST(customer_zip_code_prefix AS VARCHAR) AS zip_code_prefix,
        UPPER(TRIM(customer_city)) AS customer_city,
        UPPER(TRIM(customer_state)) AS customer_state
    FROM bronze.customers
    WHERE customer_id IS NOT NULL;
""")

con.execute("""
    CREATE OR REPLACE TABLE silver.products AS
    SELECT DISTINCT
        p.product_id,
        COALESCE(t.product_category_name_english, p.product_category_name, 'uncategorized') AS category_english,
        CAST(p.product_weight_g AS DOUBLE) AS weight_g,
        CAST(p.product_length_cm AS DOUBLE) AS length_cm,
        CAST(p.product_height_cm AS DOUBLE) AS height_cm,
        CAST(p.product_width_cm AS DOUBLE) AS width_cm
    FROM bronze.products p
    LEFT JOIN bronze.category_translation t
        ON p.product_category_name = t.product_category_name
    WHERE p.product_id IS NOT NULL;
""")

con.execute("""
    CREATE OR REPLACE TABLE silver.order_payments_agg AS
    SELECT
        order_id,
        SUM(CAST(payment_value AS DECIMAL(10,2))) AS total_payment_value,
        MAX(CAST(payment_installments AS INTEGER)) AS max_installments,
        FIRST(payment_type ORDER BY payment_value DESC) AS primary_payment_type
    FROM bronze.payments
    GROUP BY order_id;
""")

print("Silver transformations completed.")
con.close()
