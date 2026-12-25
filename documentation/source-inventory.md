# Source Inventory and Implementation Status

This document separates implemented sources from planned extensions. All generated retail and finance data in this portfolio environment is synthetic unless explicitly stated otherwise.

| Source | Data used | Status | Notes |
|---|---|---|---|
| SQL Server OLTP | Customers, Products, Stores, Orders, OrderDetails, Inventory, Payments | Implemented | Seven transactional/master tables; data ingested to Fabric. |
| Finance Excel workbook | Monthly_Budget, Country_Targets, Product_Budget, Store_Targets | Implemented | Synthetic workbook with 2,340 rows across four sheets; Silver tables retain source-file and source-sheet metadata. |
| JSON clickstream | User/session/event/device/country-oriented events | Implemented in project outputs | Synthetic event data; Gold event and aggregate outputs were recorded. |
| SharePoint | Regional targets / reference documents | Not implemented | No SharePoint or OneDrive access was available in the development environment. The workbook/file route was used instead. |
| REST APIs | Exchange rates, country metadata, holidays/economic indicators | Planned | No API ingestion is claimed as completed in this repository snapshot. |
| External public dataset | UCI Online Retail II or equivalent | Planned | The genuine external dataset has not been integrated into the recorded build. |
| Azure Blob Storage | Historical/partner files | Planned | No Blob shortcut or ingestion pipeline is claimed as completed. |

## SQL Server data
Recorded Silver tables and row counts:

| Silver table | Rows |
|---|---:|
| silver_customers | 10,000 |
| silver_products | 1,000 |
| silver_stores | 50 |
| silver_orders | 100,000 |
| silver_orderdetails | 300,000 |
| silver_payments | 100,000 |
| silver_inventory | 50,000 |

The inspected Silver schemas contain operational identifiers, business attributes, created/modified timestamps and a Silver processing timestamp.

## Finance workbook
The synthetic workbook contains:

| Sheet | Rows |
|---|---:|
| Monthly_Budget | 36 |
| Country_Targets | 288 |
| Product_Budget | 216 |
| Store_Targets | 1,800 |
| **Total** | **2,340** |

Budget values are planning/simulation data. Country local-currency amounts and conversions are illustrative rather than live FX rates.

## Clickstream
The project recorded 100,000 Gold clickstream event rows and two aggregate tables with 16,071 rows each. These records are synthetic and should not be described as real customer telemetry.

## Provenance and safe publication
- Do not upload client data, real customer data, credentials, connection strings or tenant secrets.
- Keep generated examples clearly labelled synthetic.
- If adding an external dataset later, document its source, licence, retrieval date and transformation steps.
