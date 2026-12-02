## Databricks Rebuild (Delta Lake)
I rebuilt the same medallion pipeline on Databricks Free Edition (serverless,
Unity Catalog Volumes, PySpark, Delta Lake) to compare it with the DuckDB version.

- **Bronze:** 9 raw CSVs loaded as Delta tables with ingestion metadata
- **Silver:** typed and deduplicated data, English product categories,
  geolocation reduced from ~1M rows to 19,015 (one per zip prefix)
- **Gold:** star schema with `fact_order_items` (112,650 rows) and customer,
  product, seller and date dimensions
- **Delta features:** `MERGE` upsert, table history, and time travel

Notebook: [olist_medallion_databricks.ipynb](olist_medallion_databricks.ipynb)

### Finding: late delivery vs review score
| Delivery | Orders | Avg review score |
|---|---|---|
| On time or early | 89,443 | 4.29 |
| 1-3 days late | 1,852 | 3.29 |
| 4-7 days late | 1,748 | 2.11 |
| 8+ days late | 2,781 | 1.70 |

This shows an association, not proof that lateness caused the low scores.
The table covers delivered orders that have both a delivery date and a review,
so it totals 95,824 rather than the 96,478 delivered orders in the DuckDB metrics.

**Gold KPI table in Databricks**

![Delivery vs review](kpi_delivery_vs_review.png)

**Delta table history (MERGE and time travel)**

![Delta history](delta_history.png)
