# Technical Decisions and Engineering Notes

## 1. Medallion architecture

The project separates source-aligned landing (Bronze), standardised data (Silver) and business-ready tables (Gold). This keeps ingestion concerns separate from business transformations and analytical modelling.

## 2. Fabric Lakehouse and Warehouse

The Lakehouse is the engineering storage and Spark transformation layer. The Warehouse is used as the SQL-oriented serving layer for the curated Gold tables. The recorded development copy job transferred 17 Gold tables (596,644 rows read/written).

## 3. Fact grain

| Fact | Grain |
|---|---|
| fact_sales | One row per order detail / sales line |
| fact_payments | One row per payment |
| fact_inventory | One row per inventory record |
| fact_monthly_budget | One row per month |
| fact_country_budget | One row per month and country |
| fact_product_budget | One row per month and product category |
| fact_store_budget | One row per month and store |

Budget facts have distinct grains. Summing or joining them together without common-grain aggregation can multiply results and produce incorrect totals.

## 4. Surrogate keys and dimensions

The Gold facts use surrogate keys from conformed dimensions. Country and product category are represented by lookup dimensions and can filter sales through customer and product dimensions respectively.

In the recorded semantic model, direct paths between a budget fact and a lookup dimension can create ambiguous routes when the same lookup also filters transactional facts. The model was being refined using single-direction relationships and inactive budget lookup relationships where needed.

## 5. Date key uniqueness

A date dimension should be on the one side of date-to-fact relationships. Budget facts intentionally contain repeated DateKey values because there are multiple countries, categories or stores for each budget month. DateKey in a budget fact is therefore a foreign key on the many side, not a primary key.

## 6. Finance budget reconciliation

The product-category budget profit allocation initially did not match the monthly profit target. A proportional allocation step was added to scale category profit to the monthly target, with rounding residual assigned deterministically to one category per month. The post-correction recorded totals reconciled.

## 7. Synthetic-data boundary

All generated customer, product, store, transaction, finance target and clickstream records are synthetic. Finance values and country local-currency conversions are illustrative planning values, not actual trading data or live FX rates.

## 8. Production gaps

This is a development portfolio implementation. A production solution would additionally require persistent surrogate-key handling, incremental/CDC strategy, metadata-driven orchestration, secrets management, automated deployment, alerting, SLA monitoring, comprehensive data quality quarantine and formal security reviews.
