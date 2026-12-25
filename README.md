# Global Retail Enterprise Data Intelligence Platform

An end-to-end retail data engineering portfolio project built with **Microsoft Fabric, SQL Server, PySpark, Delta Lake and a Fabric Warehouse**.

The project simulates a multinational retailer operating physical stores and an e-commerce channel. It brings operational transactions, finance planning data and digital interaction events into a medallion-style analytics platform.

> **Project status:** Core SQL Server-to-Fabric ingestion, Silver transformations, Gold dimensional modelling and Warehouse loading have been implemented. Power BI semantic-model refinement and several production extensions remain in progress. This repository distinguishes implemented work from planned work.

## Business scenario

Retail leadership needs a consistent view of sales, customers, products, stores, payments, inventory, finance targets and e-commerce activity.

The platform is designed to answer questions such as:
- How are actual sales performing over time?
- Which products, stores and countries contribute to performance?
- How do actual results compare with finance targets?
- What is the current inventory position and which items need replenishment?
- How do visitors move through e-commerce sessions and conversion events?

## Architecture

```mermaid
flowchart LR
    SQL["SQL Server OLTP"] --> B["Bronze - raw landing"]
    XLS["Finance Excel workbook"] --> B
    JSON["Synthetic clickstream JSON"] --> B
    B --> CP["Fabric Copy pipelines"]
    CP --> L["OneLake / Lakehouse"]
    L --> S["Silver - standardised Delta tables"]
    S --> N["Fabric PySpark notebooks"]
    N --> G["Gold - dimensions and facts"]
    G --> W["Fabric Warehouse"]
    W --> SM["Semantic model"]
    SM --> BI["Power BI reports"]
```

The diagram represents the implemented core path. Source-specific connectors and optional services are not all implemented; see the source inventory.

## Technology stack

| Layer | Technologies |
|---|---|
| Operational source | SQL Server 2022, T-SQL |
| Data integration | Microsoft Fabric Data Factory copy pipelines |
| Storage | OneLake, Fabric Lakehouse, Delta tables |
| Transformation | PySpark, Spark SQL |
| Analytics model | Dimensions, facts, conformed keys, budget facts |
| Serving | Fabric Warehouse, SQL |
| Reporting | Power BI semantic model (refinement in progress) |

## Implemented data platform

### Medallion layers
- **Bronze:** source-aligned landing tables/files in the Lakehouse.
- **Silver:** standardised and typed transaction, master and finance tables, with ingestion metadata.
- **Gold:** business-facing dimensions, transactional facts, finance budget facts and clickstream outputs.

### Gold dimensions
dim_customer, dim_product, dim_store, dim_date, dim_channel, dim_country and dim_product_category.

### Gold facts and analytics
fact_sales, fact_payments, fact_inventory, fact_monthly_budget, fact_country_budget, fact_product_budget and fact_store_budget, plus clickstream event and aggregate outputs.

See [data model](documentation/data-model.md) for table grain and relationships.

## Recorded implementation scale

These are recorded development outputs from the synthetic portfolio dataset, not live business results.

| Gold object | Recorded rows |
|---|---:|
| dim_customer | 10,000 |
| dim_product | 1,000 |
| dim_store | 50 |
| dim_date | 1,096 |
| dim_channel | 2 |
| dim_country | 8 |
| dim_product_category | 6 |
| fact_sales | 300,000 |
| fact_payments | 100,000 |
| fact_inventory | 50,000 |
| fact_monthly_budget | 36 |
| fact_country_budget | 288 |
| fact_product_budget | 216 |
| fact_store_budget | 1,800 |
| fact_clickstream_events | 100,000 |
| agg_clickstream_daily | 16,071 |
| agg_clickstream_funnel | 16,071 |

The Warehouse copy job successfully transferred 17 Gold tables, with **596,644 rows read and written** in the recorded run. Budget validation also reconciled revenue and profit across monthly and allocation facts after a product-budget correction. See [validation results](documentation/validation-results.md).

## Data sources and provenance

The current build uses synthetic retail operational data, a synthetic finance budget workbook and synthetic clickstream events. The finance workbook contains four sheets: monthly budget, country targets, product budget and store targets.

Not every source in the initial enterprise design has been integrated. SharePoint access was unavailable in the development environment; REST API enrichment, Azure Blob integration and the genuine UCI Online Retail II dataset are not presented as completed. See [source inventory](documentation/source-inventory.md).

## Repository contents

| Path | Contents |
|---|---|
| notebooks/ | PySpark source exports for Gold modelling and validation |
| sql/ | Warehouse verification and reconciliation queries |
| architecture/ | Solution architecture and end-to-end flow |
| documentation/ | Data model, source inventory and validation evidence |
| data/ | Small CSV previews of the four synthetic finance workbook sheets |

## Reproducing the Gold layer

1. Create or connect a Fabric workspace and Lakehouse.
2. Ensure the upstream Silver tables described in the source inventory exist in the attached Lakehouse.
3. Open a Fabric notebook and attach the Lakehouse.
4. Import or paste the relevant Python source from notebooks/ into notebook cells. These scripts require a Fabric Spark session; they are not intended to run as standalone local Python programs.
5. Run the Gold build in dependency order: dimensions and transactional facts, then finance facts.
6. Run the validation source and compare results with the documented recorded outputs.
7. Copy Gold tables to a Fabric Warehouse when the Warehouse serving layer is required.

The build code uses Delta overwrite for Gold table creation and is intended for a controlled development environment. Review upstream schemas and target tables before re-running.

## Current limitations and next steps

- Complete and verify semantic-model relationships and Direct Lake behaviour.
- Finish Power BI report pages and capture final report evidence.
- Add source-specific REST API and external public dataset integrations if extending the project.
- Add production-grade incremental orchestration, monitoring, alerting, deployment automation and security controls before describing the platform as production-ready.
- Publish final Fabric screenshots and any additional source notebooks after sanitising workspace identifiers and credentials.

## About

Built as a hands-on portfolio project to demonstrate practical work across Microsoft Fabric data engineering, PySpark transformations, dimensional modelling and analytics delivery.

**Author:** [Vamsi507](https://github.com/Vamsi507)  
**Location:** Ireland  
**Focus:** Data Engineering · Microsoft Fabric · Power BI · SQL · PySpark
