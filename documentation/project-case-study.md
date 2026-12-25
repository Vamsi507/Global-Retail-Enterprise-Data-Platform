# Project Case Study — Global Retail Enterprise Data Intelligence Platform

## Executive summary

This portfolio project demonstrates the design and implementation of a retail analytics data platform using Microsoft Fabric. The solution ingests synthetic operational retail transactions, finance planning data and e-commerce clickstream events; organises the data through Bronze, Silver and Gold layers; builds dimensional facts and dimensions with PySpark; and copies the curated Gold layer into a Fabric Warehouse for SQL-based serving and semantic modelling.

The project was built as a hands-on development implementation, not as a production deployment for a real retailer.

## Business problem

A multinational retailer needs a consistent analytical view across physical stores, products, customers, payments, stock and e-commerce activity. These subject areas arrive from different systems and have different levels of detail. Finance also maintains planning targets at monthly, country, product-category and store levels.

The platform's purpose is to bring these data domains into a governed analytical structure and make them available for business intelligence.

## Solution

The implemented core flow is:

1. Generate a synthetic retail operational database in SQL Server.
2. Ingest operational tables into a Fabric Lakehouse using Fabric Copy pipelines.
3. Land and standardise source data across Bronze and Silver layers.
4. Use PySpark to build Gold dimensions and facts.
5. Integrate finance budget workbook data and synthetic clickstream events into the Gold analytics layer.
6. Copy Gold tables to a Fabric Warehouse.
7. Create a Power BI semantic model and begin refining relationships and measures.

## Architecture and technology

- **Source:** SQL Server 2022, Excel workbook, synthetic JSON clickstream.
- **Integration:** Microsoft Fabric Data Factory Copy activities.
- **Storage:** OneLake and Fabric Lakehouse using Delta tables.
- **Transformation:** PySpark and Spark SQL.
- **Serving:** Fabric Warehouse with a dedicated Gold schema.
- **Analytics:** Power BI semantic model; report pages and semantic model diagnostics remain in progress.

The full logical architecture is available in [solution architecture](../architecture/solution-architecture.md) and [the SVG architecture diagram](../architecture/global-retail-architecture.svg).

## Data scale

All volumes below refer to generated portfolio data and recorded development outputs.

| Data domain | Recorded records |
|---|---:|
| Customers | 10,000 |
| Products | 1,000 |
| Stores | 50 |
| Orders | 100,000 |
| Order details / sales lines | 300,000 |
| Payments | 100,000 |
| Inventory snapshots | 50,000 |
| Finance budget workbook | 2,340 |
| Gold clickstream events | 100,000 |

The Gold layer includes seven dimensions, three operational facts, four budget facts and clickstream event/aggregate outputs. Refer to [the data model](data-model.md) for table grains and [validation evidence](validation-results.md) for recorded reconciliations.

## Engineering highlights

### Medallion data processing
Separated raw landing, standardisation and business-ready modelling responsibilities across Bronze, Silver and Gold.

### Dimensional modelling
Created customer, product, store, date and channel dimensions, then added country and product-category lookup dimensions to support business slicing. Fact tables retain surrogate dimension keys rather than repeating all descriptive attributes.

### Multi-grain finance modelling
Built monthly, country-month, category-month and store-month budget facts. The project includes a reconciliation correction so product-category profit allocations reconcile to the monthly profit target.

### Warehouse serving layer
Copied 17 Gold tables into the Warehouse in a successful recorded run: **596,644 rows read and 596,644 rows written**. A subsequent copy successfully refreshed four revised dimensions with **11,014 rows**.

### Troubleshooting and iterative engineering
The build required resolving issues including source/destination schema mismatch when new dimension keys were added, budget reconciliation, and ambiguous semantic-model filter paths. The Power BI semantic model is not yet signed off; see the limitations section.

## Recorded outcomes

- Gold dimension uniqueness checks recorded no duplicate surrogate keys across the seven dimensions.
- Recorded Gold row counts matched the expected synthetic data volumes for the documented tables.
- Revenue and profit budget totals were reconciled after correcting the product-category profit allocation logic.
- The Warehouse full copy completed for 17 tables, and four revised dimensions were subsequently copied successfully.

These are development test outcomes from the recorded environment. They are not independent production certification or live business KPIs.

## Limitations and honest scope

The following items should not be represented as completed:
- SharePoint integration (no SharePoint/OneDrive access was available in the development environment).
- REST API enrichment (exchange rates, country metadata or public holidays).
- Azure Blob Storage shortcut or ingestion.
- Integration of a genuine public retail dataset such as UCI Online Retail II.
- Production-grade incremental orchestration, alerting, deployment automation and operational SLAs.
- Final Power BI report pages and a fully validated semantic model. Direct Lake warning and relationship diagnostics were still under investigation.

The [source inventory](source-inventory.md) records the source-by-source status.

## What this project demonstrates

- Building a multi-layer data platform in Microsoft Fabric.
- Using PySpark for data transformation and dimensional modelling.
- Designing facts and dimensions with explicit grains and surrogate keys.
- Handling multi-grain finance facts and reconciliation.
- Moving curated Delta tables from a Lakehouse into a Warehouse.
- Investigating schema evolution and semantic model relationship issues.
- Documenting provenance, recorded test results and outstanding engineering work.

## Reproduction notes

The published notebook source exports require a Fabric Spark notebook with the relevant Silver tables available in the attached Lakehouse. Review the [notebook guide](../notebooks/README.md) before executing the scripts. Gold build scripts use overwrite operations and should only be run in a controlled development environment.

## Author

**Vamsi507** · Ireland  
GitHub: https://github.com/Vamsi507
