-- Global Retail Warehouse validation queries
-- Execute in WH_GlobalRetail_DEV.

-- 1. Row counts for the dimensions and facts.
SELECT 'dim_customer' AS table_name, COUNT_BIG(*) AS row_count FROM gold.dim_customer
UNION ALL SELECT 'dim_product', COUNT_BIG(*) FROM gold.dim_product
UNION ALL SELECT 'dim_store', COUNT_BIG(*) FROM gold.dim_store
UNION ALL SELECT 'dim_date', COUNT_BIG(*) FROM gold.dim_date
UNION ALL SELECT 'dim_channel', COUNT_BIG(*) FROM gold.dim_channel
UNION ALL SELECT 'dim_country', COUNT_BIG(*) FROM gold.dim_country
UNION ALL SELECT 'dim_product_category', COUNT_BIG(*) FROM gold.dim_product_category
UNION ALL SELECT 'fact_sales', COUNT_BIG(*) FROM gold.fact_sales
UNION ALL SELECT 'fact_payments', COUNT_BIG(*) FROM gold.fact_payments
UNION ALL SELECT 'fact_inventory', COUNT_BIG(*) FROM gold.fact_inventory
UNION ALL SELECT 'fact_monthly_budget', COUNT_BIG(*) FROM gold.fact_monthly_budget
UNION ALL SELECT 'fact_country_budget', COUNT_BIG(*) FROM gold.fact_country_budget
UNION ALL SELECT 'fact_product_budget', COUNT_BIG(*) FROM gold.fact_product_budget
UNION ALL SELECT 'fact_store_budget', COUNT_BIG(*) FROM gold.fact_store_budget
ORDER BY table_name;

-- 2. Confirm revised lookup keys are present.
SELECT TABLE_NAME, COLUMN_NAME, DATA_TYPE
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_SCHEMA = 'gold'
  AND (
       (TABLE_NAME = 'dim_customer' AND COLUMN_NAME = 'CountryKey')
    OR (TABLE_NAME = 'dim_product' AND COLUMN_NAME = 'CategoryKey')
  )
ORDER BY TABLE_NAME, COLUMN_NAME;

-- 3. Finance totals. Budget tables have different grains; compare
-- only after aggregating to a common period/grain.
SELECT SUM(RevenueTargetEUR) AS RevenueTargetEUR,
       SUM(ProfitTargetEUR) AS ProfitTargetEUR
FROM gold.fact_monthly_budget;

SELECT SUM(RevenueTargetEUR) AS CountryRevenueAllocationEUR,
       SUM(ProfitTargetEUR) AS CountryProfitAllocationEUR
FROM gold.fact_country_budget;

SELECT SUM(RevenueTargetEUR) AS ProductRevenueAllocationEUR,
       SUM(ProfitTargetEUR) AS ProductProfitAllocationEUR
FROM gold.fact_product_budget;

SELECT SUM(RevenueTargetEUR) AS StoreRevenueAllocationEUR,
       SUM(ProfitTargetEUR) AS StoreProfitAllocationEUR
FROM gold.fact_store_budget;
