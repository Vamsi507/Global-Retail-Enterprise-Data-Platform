# Validation and Reconciliation Evidence

This file records outcomes observed during the Fabric build. These are development validation results, not an independent production audit. Rerun the included validation queries if the model is rebuilt or data is reloaded.

## Gold dimensions

| Dimension | Rows | Distinct keys | Duplicate keys |
|---|---:|---:|---:|
| dim_customer | 10,000 | 10,000 | 0 |
| dim_product | 1,000 | 1,000 | 0 |
| dim_store | 50 | 50 | 0 |
| dim_date | 1,096 | 1,096 | 0 |
| dim_channel | 2 | 2 | 0 |
| dim_country | 8 | 8 | 0 |
| dim_product_category | 6 | 6 | 0 |

## Gold transactional facts

| Fact | Recorded rows |
|---|---:|
| fact_sales | 300,000 |
| fact_payments | 100,000 |
| fact_inventory | 50,000 |

The Gold model validation notebook included row-count, null dimension-key and duplicate-grain checks for sales, payments and inventory.

## Finance budget facts

| Budget fact | Recorded rows | Expected grain |
|---|---:|---|
| fact_monthly_budget | 36 | Month |
| fact_country_budget | 288 | Month + country |
| fact_product_budget | 216 | Month + category |
| fact_store_budget | 1,800 | Month + store |

Recorded total reconciliations after the product-profit correction:
- Revenue target total across monthly and allocation facts: EUR 87,840,000.
- Profit target total across monthly and allocation facts: EUR 21,169,440.
- Monthly-to-product budget reconciliation was corrected by proportionally scaling category profit allocations to the monthly profit target.

These are synthetic planning values, not actual commercial results.

## Warehouse copy
A Fabric Copy job transferred 17 Gold tables from the Lakehouse into the Warehouse. The recorded run reported 596,644 rows read and 596,644 rows written. A later update copied four revised dimensions:
- dim_customer: 10,000 rows
- dim_product: 1,000 rows
- dim_country: 8 rows
- dim_product_category: 6 rows

## Clickstream outputs

| Gold object | Rows |
|---|---:|
| fact_clickstream_events | 100,000 |
| agg_clickstream_daily | 16,071 |
| agg_clickstream_funnel | 16,071 |

## Validation interpretation
A row-count match alone does not establish full data quality. A production acceptance suite should also test:
- Null and duplicate business keys.
- Referential integrity from facts to dimensions.
- Business rules such as non-negative stock.
- Source-to-target financial reconciliations.
- Data freshness and pipeline execution history.
- Repeatability after reruns.

The Power BI semantic model was still being refined when this repository snapshot was prepared. Some relationship/fallback diagnostics were observed and should be resolved before claiming the reporting layer is complete.
