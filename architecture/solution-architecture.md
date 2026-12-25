# Solution Architecture

## Overview
The Global Retail Enterprise Data Intelligence Platform is a development portfolio implementation for a multinational retailer. The core path consolidates operational SQL Server data, finance planning data and e-commerce event data into OneLake, transforms it through Bronze/Silver/Gold layers, and publishes Gold tables to a Fabric Warehouse for semantic modelling and reporting.

## Logical architecture

```mermaid
flowchart TB
  subgraph Sources["Source systems"]
    SQL["SQL Server 2022 - Retail OLTP"]
    XLS["Finance workbook - 4 planning sheets"]
    JS["Synthetic JSON - Clickstream events"]
  end
  subgraph Lake["OneLake - Lakehouse"]
    B["Bronze - source-aligned landing"]
    S["Silver - cleaned and typed Delta tables"]
    G["Gold - business dimensions and facts"]
  end
  subgraph Serving["Serving and analytics"]
    WH["Fabric Warehouse"]
    SM["Power BI semantic model"]
    R["Power BI reports"]
  end
  SQL --> B
  XLS --> B
  JS --> B
  B --> S
  S --> G
  G --> WH
  WH --> SM
  SM --> R
```

## Layer responsibilities

### Source systems
- **SQL Server OLTP:** customers, products, stores, orders, order details, inventory and payments. The portfolio dataset is synthetic.
- **Finance workbook:** monthly, country, product-category and store target data. The workbook is synthetic planning data.
- **Clickstream JSON:** synthetic web interaction events used to demonstrate event parsing and funnel analysis.

### Bronze
Retains source-aligned data in the Lakehouse. The aim is traceability back to the source and a repeatable starting point for transformations.

### Silver
Standardises data types, field names and business attributes. The inspected Silver schemas include ingestion timestamps and source workbook metadata on finance tables.

### Gold
Creates dimensions and facts at explicit business grains:
- Customer, product, store, date, channel, country and product category dimensions.
- Sales-line, payment-transaction and inventory-record facts.
- Monthly, country-month, category-month and store-month budget facts.
- Clickstream event and aggregate outputs.

### Warehouse and semantic layer
The Gold tables are copied into WH_GlobalRetail_DEV. A Power BI semantic model was created and relationships were being refined. The report layer should be treated as a work in progress until relationship validation and Direct Lake diagnostics are completed.

## Design decisions
1. **Separate transformation and serving responsibilities.** The Lakehouse and Spark notebooks provide the main transformation environment; the Warehouse provides a SQL-oriented serving layer.
2. **Use surrogate keys in dimensions.** Gold facts join to conformed dimension keys rather than repeating descriptive attributes on every fact row.
3. **Keep the fact grain explicit.** Sales is one row per order detail; payment is one row per payment; inventory is one row per inventory record. Budget facts have different grains and should not be joined to each other without aligning their grain.
4. **Preserve provenance.** Finance Silver tables contain source-file and source-sheet metadata.
5. **Be transparent about scope.** The architecture allows further source connectors and operational controls, but the repository status identifies which integrations have actually been implemented.

## Development environment
- Workspace: WS_GlobalRetail_DEV
- Lakehouse: LH_GlobalRetail_DEV
- Warehouse: WH_GlobalRetail_DEV

No tenant URLs, access tokens, passwords or connection secrets belong in this repository.
