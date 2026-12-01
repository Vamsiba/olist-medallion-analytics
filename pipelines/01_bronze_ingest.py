import duckdb
import os

os.makedirs("warehouse", exist_ok=True)
con = duckdb.connect("warehouse/olist.duckdb")

con.execute("CREATE SCHEMA IF NOT EXISTS bronze;")

tables = {
    "orders": "data/raw/olist_orders_dataset.csv",
    "order_items": "data/raw/olist_order_items_dataset.csv",
    "customers": "data/raw/olist_customers_dataset.csv",
    "products": "data/raw/olist_products_dataset.csv",
    "payments": "data/raw/olist_order_payments_dataset.csv",
    "reviews": "data/raw/olist_order_reviews_dataset.csv",
    "sellers": "data/raw/olist_sellers_dataset.csv",
    "category_translation": "data/raw/product_category_name_translation.csv",
}

for table_name, file_path in tables.items():
    con.execute(f"""
        CREATE OR REPLACE TABLE bronze.{table_name} AS
        SELECT *, CURRENT_TIMESTAMP AS _ingested_at
        FROM read_csv_auto('{file_path}', header=True);
    """)
    count = con.execute(f"SELECT COUNT(*) FROM bronze.{table_name}").fetchone()[0]
    print(f"Loaded bronze.{table_name}: {count:,} rows")

con.close()
