from pathlib import Path
import subprocess
import sys

import duckdb
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Olist E-Commerce Analytics", layout="wide")
st.title("Olist E-Commerce Executive & Logistics Analytics")

db_path = Path("warehouse/olist.duckdb")
if not db_path.exists():
    with st.spinner("Building DuckDB medallion warehouse from pipeline scripts..."):
        db_path.parent.mkdir(parents=True, exist_ok=True)
        for script in [
            "pipelines/01_bronze_ingest.py",
            "pipelines/02_silver_transform.py",
            "pipelines/03_gold_star_schema.py",
            "pipelines/04_data_quality_tests.py",
        ]:
            subprocess.run([sys.executable, script], check=True)

con = duckdb.connect("warehouse/olist.duckdb", read_only=True)

kpi = con.execute("""
    SELECT
        COUNT(DISTINCT order_id) AS total_orders,
        ROUND(SUM(gross_item_revenue), 2) AS total_revenue,
        ROUND(AVG(actual_delivery_days), 1) AS avg_delivery_days,
        ROUND(100.0 * AVG(is_late_delivery), 1) AS late_delivery_pct
    FROM gold.fact_order_items
    WHERE order_status = 'delivered'
""").df()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Delivered Orders", f"{kpi['total_orders'][0]:,}")
col2.metric("Gross Revenue (BRL)", f"R$ {kpi['total_revenue'][0]:,.2f}")
col3.metric("Avg Delivery Time", f"{kpi['avg_delivery_days'][0]} days")
col4.metric("Late Delivery Rate", f"{kpi['late_delivery_pct'][0]}%")

monthly_df = con.execute("""
    SELECT d.year_month, SUM(f.gross_item_revenue) AS revenue
    FROM gold.fact_order_items f
    JOIN gold.dim_date d ON f.order_date_key = d.date_key
    WHERE f.order_status = 'delivered'
    GROUP BY d.year_month
    ORDER BY d.year_month
""").df()

st.plotly_chart(px.line(monthly_df, x="year_month", y="revenue", title="Monthly Gross Revenue Trend"), use_container_width=True)

c1, c2 = st.columns(2)
cat_df = con.execute("""
    SELECT p.category_english, SUM(f.gross_item_revenue) AS revenue
    FROM gold.fact_order_items f
    JOIN gold.dim_products p ON f.product_id = p.product_id
    GROUP BY p.category_english
    ORDER BY revenue DESC
    LIMIT 10
""").df()
c1.plotly_chart(px.bar(cat_df, x="revenue", y="category_english", orientation="h", title="Top 10 Categories by Revenue"), use_container_width=True)

state_df = con.execute("""
    SELECT c.customer_state, ROUND(AVG(f.actual_delivery_days), 1) AS avg_days
    FROM gold.fact_order_items f
    JOIN gold.dim_customers c ON f.customer_id = c.customer_id
    WHERE f.order_status = 'delivered'
    GROUP BY c.customer_state
    ORDER BY avg_days DESC
    LIMIT 10
""").df()
c2.plotly_chart(px.bar(state_df, x="customer_state", y="avg_days", title="Slowest Delivery States (Avg Days)"), use_container_width=True)
