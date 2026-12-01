import duckdb

con = duckdb.connect("warehouse/olist.duckdb")

checks = [
    ("Null order_id in fact", "SELECT COUNT(*) FROM gold.fact_order_items WHERE order_id IS NULL"),
    ("Orphan customer_id in fact", """
        SELECT COUNT(*) FROM gold.fact_order_items f
        LEFT JOIN gold.dim_customers c ON f.customer_id = c.customer_id
        WHERE c.customer_id IS NULL
    """),
    ("Negative item prices", "SELECT COUNT(*) FROM gold.fact_order_items WHERE item_price < 0"),
    ("Duplicate customer_id in dim_customers", """
        SELECT COUNT(*) - COUNT(DISTINCT customer_id) FROM gold.dim_customers
    """),
]

for name, query in checks:
    failed_rows = con.execute(query).fetchone()[0]
    assert failed_rows == 0, f"FAILED: {name} ({failed_rows} bad rows)"
    print(f"PASSED: {name}")

con.close()
