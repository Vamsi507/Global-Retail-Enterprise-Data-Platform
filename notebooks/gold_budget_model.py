# GOLD FINANCIAL BUDGET MODEL - MICROSOFT FABRIC NOTEBOOK SOURCE
# Requires Silver finance tables and Gold dimensions from gold_model_build.py.

from pyspark.sql import functions as F
from pyspark.sql.window import Window

dates = spark.table("gold.dim_date").alias("d")

# Monthly budget: one row per budget month.
monthly = spark.table("silver.silver_monthly_budget").alias("b")
fact_monthly = (
    monthly.join(dates, F.to_date(F.col("b.BudgetMonth")) == F.col("d.FullDate"), "left")
    .select(
        F.col("d.DateKey"), F.col("b.BudgetMonth"), F.col("b.FiscalYear"),
        F.col("b.FiscalMonth"), F.col("b.RevenueTargetEUR"),
        F.col("b.CostTargetEUR"), F.col("b.ProfitTargetEUR"),
        F.col("b.ProfitMarginTarget"), F.col("b.BudgetVersion"),
        F.col("b.LastUpdatedUTC")
    )
)
(fact_monthly.write.format("delta").mode("overwrite")
 .option("overwriteSchema", "true").saveAsTable("gold.fact_monthly_budget"))

# Country budget: one row per month and country.
country = spark.table("silver.silver_country_targets").alias("b")
countries = spark.table("gold.dim_country").alias("c")
fact_country = (
    country
    .join(countries, F.trim(F.col("b.Country")) == F.col("c.Country"), "left")
    .join(dates, F.to_date(F.col("b.BudgetMonth")) == F.col("d.FullDate"), "left")
    .select(
        F.col("d.DateKey"), F.col("c.CountryKey"), F.col("b.BudgetMonth"),
        F.col("b.CurrencyCode"), F.col("b.RevenueTargetLocal"),
        F.col("b.RevenueTargetEUR"), F.col("b.ProfitTargetEUR"),
        F.col("b.AllocationShare"), F.col("b.BudgetVersion")
    )
)
(fact_country.write.format("delta").mode("overwrite")
 .option("overwriteSchema", "true").saveAsTable("gold.fact_country_budget"))

# Product-category budget: one row per month and category.
product = spark.table("silver.silver_product_budget").alias("b")
categories = spark.table("gold.dim_product_category").alias("c")
fact_product = (
    product
    .join(categories, F.trim(F.col("b.Category")) == F.col("c.Category"), "left")
    .join(dates, F.to_date(F.col("b.BudgetMonth")) == F.col("d.FullDate"), "left")
    .select(
        F.col("d.DateKey"), F.col("c.CategoryKey"), F.col("b.BudgetMonth"),
        F.col("b.RevenueTargetEUR"), F.col("b.CostTargetEUR"),
        F.col("b.ProfitTargetEUR"), F.col("b.UnitsTarget"),
        F.col("b.AllocationShare"), F.col("b.BudgetVersion")
    )
)
(fact_product.write.format("delta").mode("overwrite")
 .option("overwriteSchema", "true").saveAsTable("gold.fact_product_budget"))

# Store budget: one row per month and store.
store_budget = spark.table("silver.silver_store_targets").alias("b")
stores = spark.table("gold.dim_store").alias("s")
fact_store = (
    store_budget
    .join(stores, F.col("b.StoreCode") == F.col("s.StoreCode"), "left")
    .join(dates, F.to_date(F.col("b.BudgetMonth")) == F.col("d.FullDate"), "left")
    .select(
        F.col("d.DateKey"), F.col("s.StoreKey"), F.col("b.BudgetMonth"),
        F.col("b.RevenueTargetEUR"), F.col("b.ProfitTargetEUR"),
        F.col("b.StoreAllocationShare"), F.col("b.BudgetVersion")
    )
)
(fact_store.write.format("delta").mode("overwrite")
 .option("overwriteSchema", "true").saveAsTable("gold.fact_store_budget"))

# Reconcile product-category profit allocations to monthly profit targets.
monthly_profit = spark.table("gold.fact_monthly_budget").select(
    "DateKey", F.col("ProfitTargetEUR").alias("MonthlyProfitTarget")
)
product_fact = spark.table("gold.fact_product_budget")
month_window = Window.partitionBy("DateKey")
category_order = Window.partitionBy("DateKey").orderBy(
    F.col("RevenueTargetEUR").desc(), F.col("CategoryKey")
)
adjusted = (
    product_fact.join(monthly_profit, "DateKey", "inner")
    .withColumn("_current_profit", F.sum("ProfitTargetEUR").over(month_window))
    .withColumn("_scaled_profit", F.round(
        F.col("ProfitTargetEUR") * F.col("MonthlyProfitTarget") /
        F.col("_current_profit"), 2
    ))
    .withColumn("_residual", F.col("MonthlyProfitTarget") -
                F.sum("_scaled_profit").over(month_window))
    .withColumn("_rank", F.row_number().over(category_order))
    .withColumn("ProfitTargetEUR", (
        F.col("_scaled_profit") +
        F.when(F.col("_rank") == 1, F.col("_residual")).otherwise(F.lit(0))
    ).cast("decimal(18,2)"))
    .withColumn("CostTargetEUR", (
        F.col("RevenueTargetEUR") - F.col("ProfitTargetEUR")
    ).cast("decimal(18,2)"))
    .drop("MonthlyProfitTarget", "_current_profit", "_scaled_profit", "_residual", "_rank")
)
(adjusted.write.format("delta").mode("overwrite")
 .option("overwriteSchema", "true").saveAsTable("gold.fact_product_budget"))

print("GOLD FINANCIAL MODEL SUMMARY")
for name in ["fact_monthly_budget", "fact_country_budget",
             "fact_product_budget", "fact_store_budget"]:
    df = spark.table(f"gold.{name}")
    print(f"{name}: {df.count():,} rows")
