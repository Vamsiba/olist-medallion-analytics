# Olist E-Commerce Medallion Lakehouse & BI Dashboard

An end-to-end **Bronze -> Silver -> Gold** analytics engineering project built on the **Olist Brazilian E-Commerce dataset** using **Python, DuckDB, SQL, Plotly, and Streamlit**—designed with a zero-cost, open-source stack.

## Architecture Overview
- **Bronze Layer (`pipelines/01_bronze_ingest.py`)**: Ingests raw Olist CSV datasets into persistent `bronze.*` tables in `warehouse/olist.duckdb` with ingestion timestamps and row-count logging.
- **Silver Layer (`pipelines/02_silver_transform.py`)**: Deduplicates records, casts timestamps, standardizes text fields, maps Portuguese product categories to English, aggregates order-level payments to prevent fan-out, and computes delivery duration and delay metrics.
- **Gold Layer (`pipelines/03_gold_star_schema.py`)**: Models analytical tables in a Star Schema (`dim_customers`, `dim_products`, `dim_date`, and `fact_order_items` at the order-item grain).
- **Data Quality (`pipelines/04_data_quality_tests.py`)**: Runs automated assertions for null keys, orphan foreign keys, negative prices, and dimension uniqueness.
- **BI Dashboard (`app/dashboard.py`)**: Interactive Streamlit + Plotly application displaying executive KPIs, monthly revenue trends, top categories, and state-level delivery performance.

## Key Metrics & Insights
- **Delivered Orders**: `96,478`
- **Gross Revenue (BRL)**: `R$ 15,419,773.75`
- **Average Delivery Time**: `12.4 days` with a `6.6%` late-delivery rate
- **Category & Logistics Highlights**: Revenue scales steadily through 2017–2018 with strong contributions from `health_beauty`, `watches_gifts`, and `bed_bath_table`, while remote northern and northeastern states (`RR`, `AP`, `AM`) experience the longest average delivery times.

## How to Run Locally or in Codespaces
```bash
pip install duckdb pandas plotly streamlit
python pipelines/01_bronze_ingest.py
python pipelines/02_silver_transform.py
python pipelines/03_gold_star_schema.py
python pipelines/04_data_quality_tests.py
streamlit run app/dashboard.py