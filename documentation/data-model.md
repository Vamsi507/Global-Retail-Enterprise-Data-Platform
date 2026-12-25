# Data Model and Table Grain

## Dimensions

| Table | Key | Attributes / purpose |
|---|---|---|
| dim_customer | CustomerKey | Customer ID/code, name, email, country, city, registration date, status; includes CountryKey after the country lookup update. |
| dim_product | ProductKey | SKU, product name, category, subcategory, brand, unit cost, unit price, currency and active flag; includes CategoryKey after the category lookup update. |
| dim_store | StoreKey | Store code/name, country, city, region, opening date and status. |
| dim_date | DateKey | Daily date dimension for 2024-01-01 through 2026-12-31; includes FullDate, year, quarter, month, day, week and fiscal attributes. |
| dim_channel | ChannelKey | Distinct order channels. |
| dim_country | CountryKey | Distinct country lookup used by customer and country-budget modelling. |
| dim_product_category | CategoryKey | Distinct product-category lookup used by product and category-budget modelling. |

## Transaction facts

| Table | Grain | Main measures / identifiers |
|---|---|---|
| fact_sales | One row per order-detail / sales line | Quantity, unit price, discount amount, line total, order status and currency. |
| fact_payments | One row per payment transaction | Payment amount, method, status, date, reference and currency. |
| fact_inventory | One row per source inventory record | Quantity on hand, reorder level and derived stock status. |

## Finance budget facts

| Table | Grain | Main measures |
|---|---|---|
| fact_monthly_budget | One row per budget month | Revenue, cost, profit and margin targets. |
| fact_country_budget | One row per budget month and country | Local and EUR revenue targets, profit target and allocation share. |
| fact_product_budget | One row per budget month and product category | Revenue, cost, profit, units and allocation share. |
| fact_store_budget | One row per budget month and store | Revenue, profit and store allocation share. |

## Clickstream outputs

| Table | Recorded grain / purpose |
|---|---|
| fact_clickstream_events | Event-level web activity. |
| agg_clickstream_daily | Daily clickstream aggregate. |
| agg_clickstream_funnel | Funnel aggregate for the available date/event grouping. |

## Important modelling rules
- Dimension primary keys must be unique.
- Fact foreign keys may repeat; the dimension key belongs on the one side.
- Budget fact tables have different grains. Do not join monthly and category/country/store facts directly without aggregating to a common grain.
- Country filtering can flow through dim_country -> dim_customer -> fact_sales when the two relationships are active and single-direction.
- Product-category filtering can flow through dim_product_category -> dim_product -> fact_sales when the two relationships are active and single-direction.
- Inactive budget lookup relationships may be required to prevent ambiguous filter paths in the semantic model. Use explicit DAX relationship activation for measures that need those paths.
- dim_date[FullDate] is the actual date attribute in the inspected Gold date dimension; DateKey is an integer key formatted as YYYYMMDD.

## Key implementation caveat
The documented surrogate keys are generated with deterministic ordering over synthetic natural keys in the development build. A production slowly changing dimension process would need persistent surrogate-key management and explicit historical versioning rather than regenerating keys on every full rebuild.
