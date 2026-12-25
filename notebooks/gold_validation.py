# GOLD MODEL VALIDATION - MICROSOFT FABRIC NOTEBOOK SOURCE
# Run after Gold dimensions, facts and budgets have been created.

from pyspark.sql import functions as F

expected_counts = {
    "dim_customer": 10000, "dim_product": 1000, "dim_store": 50,
    "dim_date": 1096, "dim_channel": 2, "dim_country": 8,
    "dim_product_category": 6, "fact_sales": 300000,
    "fact_payments": 100000, "fact_inventory": 50000,
    "fact_monthly_budget": 36, "fact_country_budget": 288,
    "fact_product_budget": 216, "fact_store_budget": 1800
}

print("=" * 72)
print("GOLD ROW-COUNT VALIDATION")
print("=" * 72)

row_results = []
for table_name, expected in expected_counts.items():
    actual = spark.table(f"gold.{table_name}").count()
    row_results.append((table_name, expected, actual,
                        "PASS" if actual == expected else "INVESTIGATE"))
display(spark.createDataFrame(
    row_results, ["table_name", "expected_rows", "actual_rows", "status"]
))

dimension_keys = {
    "dim_customer": "CustomerKey", "dim_product": "ProductKey",
    "dim_store": "StoreKey", "dim_date": "DateKey",
    "dim_channel": "ChannelKey", "dim_country": "CountryKey",
    "dim_product_category": "CategoryKey"
}
print("\nDIMENSION KEY UNIQUENESS")
for table_name, key in dimension_keys.items():
    df = spark.table(f"gold.{table_name}")
    rows = df.count()
    distinct_keys = df.select(key).distinct().count()
    null_keys = df.filter(F.col(key).isNull()).count()
    print(
        f"{table_name}: rows={rows:,}, distinct={distinct_keys:,}, "
        f"null_keys={null_keys:,}, duplicates={rows-distinct_keys:,}, "
        f"status={'PASS' if rows == distinct_keys and null_keys == 0 else 'FAIL'}"
    )

fact_grains = {
    "fact_sales": ["SalesLineID"], "fact_payments": ["PaymentKey"],
    "fact_inventory": ["InventoryID"], "fact_monthly_budget": ["DateKey"],
    "fact_country_budget": ["DateKey", "CountryKey"],
    "fact_product_budget": ["DateKey", "CategoryKey"],
    "fact_store_budget": ["DateKey", "StoreKey"]
}
print("\nFACT GRAIN DUPLICATE CHECKS")
for table_name, grain_columns in fact_grains.items():
    df = spark.table(f"gold.{table_name}")
    duplicate_groups = (
        df.groupBy(*grain_columns).count()
          .filter(F.col("count") > 1).count()
    )
    print(
        f"{table_name}: duplicate_groups={duplicate_groups:,}, "
        f"status={'PASS' if duplicate_groups == 0 else 'FAIL'}"
    )

foreign_keys = {
    "fact_sales": ["CustomerKey", "ProductKey", "StoreKey", "DateKey", "ChannelKey"],
    "fact_payments": ["CustomerKey", "StoreKey", "DateKey"],
    "fact_inventory": ["StoreKey", "ProductKey", "LastStockUpdatedDateKey"],
    "fact_monthly_budget": ["DateKey"],
    "fact_country_budget": ["DateKey", "CountryKey"],
    "fact_product_budget": ["DateKey", "CategoryKey"],
    "fact_store_budget": ["DateKey", "StoreKey"]
}
print("\nNULL FOREIGN-KEY CHECKS")
for table_name, keys in foreign_keys.items():
    df = spark.table(f"gold.{table_name}")
    aggregates = [
        F.sum(F.when(F.col(key).isNull(), 1).otherwise(0)).alias(key)
        for key in keys if key in df.columns
    ]
    values = df.agg(*aggregates).first().asDict()
    total_nulls = sum(value or 0 for value in values.values())
    print(
        f"{table_name}: null_foreign_key_values={total_nulls:,}, "
        f"status={'PASS' if total_nulls == 0 else 'INVESTIGATE'}"
    )

monthly = (
    spark.table("gold.fact_monthly_budget").groupBy("DateKey")
    .agg(F.sum("RevenueTargetEUR").alias("MonthlyRevenue"),
         F.sum("ProfitTargetEUR").alias("MonthlyProfit"))
)
product = (
    spark.table("gold.fact_product_budget").groupBy("DateKey")
    .agg(F.sum("RevenueTargetEUR").alias("ProductRevenue"),
         F.sum("ProfitTargetEUR").alias("ProductProfit"))
)
reconciliation = (
    monthly.join(product, "DateKey", "full")
    .withColumn("RevenueDifference", F.round(
        F.col("MonthlyRevenue") - F.col("ProductRevenue"), 2))
    .withColumn("ProfitDifference", F.round(
        F.col("MonthlyProfit") - F.col("ProductProfit"), 2))
)
print("\nMONTHLY VS PRODUCT BUDGET RECONCILIATION")
display(reconciliation.orderBy("DateKey"))
reconciliation.agg(
    F.sum("RevenueDifference").alias("TotalRevenueDifference"),
    F.sum("ProfitDifference").alias("TotalProfitDifference")
).show(truncate=False)
