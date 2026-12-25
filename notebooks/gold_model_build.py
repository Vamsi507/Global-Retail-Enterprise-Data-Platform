# GOLD MODEL BUILD - MICROSOFT FABRIC NOTEBOOK SOURCE
# Requires the existing Silver Delta tables in the attached Lakehouse.

from pyspark.sql import functions as F
from pyspark.sql.window import Window

spark.sql("CREATE SCHEMA IF NOT EXISTS gold")

# Conformed country lookup: customer countries, store countries and budget countries.
customers_src = spark.table("silver.silver_customers")
products_src = spark.table("silver.silver_products")
stores_src = spark.table("silver.silver_stores")
country_targets_src = spark.table("silver.silver_country_targets")
product_budget_src = spark.table("silver.silver_product_budget")

country_values = (
    customers_src.select(F.trim("Country").alias("Country"))
    .unionByName(stores_src.select(F.trim("Country").alias("Country")))
    .unionByName(country_targets_src.select(F.trim("Country").alias("Country")))
    .filter(F.col("Country").isNotNull() & (F.col("Country") != ""))
    .distinct()
)
dim_country = country_values.withColumn(
    "CountryKey", F.row_number().over(Window.orderBy("Country"))
).select("CountryKey", "Country")

# Conformed category lookup: product master categories and budget categories.
category_values = (
    products_src.select(F.trim("Category").alias("Category"))
    .unionByName(product_budget_src.select(F.trim("Category").alias("Category")))
    .filter(F.col("Category").isNotNull() & (F.col("Category") != ""))
    .distinct()
)
dim_product_category = category_values.withColumn(
    "CategoryKey", F.row_number().over(Window.orderBy("Category"))
).select("CategoryKey", "Category")

# Customer dimension enriched with CountryKey.
w_customer = Window.orderBy("CustomerID")
dim_customer = (
    customers_src.alias("c")
    .join(dim_country.alias("g"),
          F.trim(F.col("c.Country")) == F.col("g.Country"), "left")
    .select(
        F.row_number().over(w_customer).alias("CustomerKey"),
        F.col("c.CustomerID"), F.col("c.CustomerCode"),
        F.col("c.FirstName"), F.col("c.LastName"), F.col("c.Email"),
        F.col("c.Country"), F.col("g.CountryKey"), F.col("c.City"),
        F.col("c.RegistrationDate"), F.col("c.CustomerStatus")
    )
)

# Product dimension enriched with CategoryKey.
w_product = Window.orderBy("ProductID")
dim_product = (
    products_src.alias("p")
    .join(dim_product_category.alias("c"),
          F.trim(F.col("p.Category")) == F.col("c.Category"), "left")
    .select(
        F.row_number().over(w_product).alias("ProductKey"),
        F.col("p.ProductID"), F.col("p.SKU"), F.col("p.ProductName"),
        F.col("p.Category"), F.col("c.CategoryKey"), F.col("p.SubCategory"),
        F.col("p.Brand"), F.col("p.UnitCost"), F.col("p.UnitPrice"),
        F.col("p.CurrencyCode"), F.col("p.IsActive")
    )
)

w_store = Window.orderBy("StoreID")
dim_store = stores_src.select(
    F.row_number().over(w_store).alias("StoreKey"),
    "StoreID", "StoreCode", "StoreName", "Country", "City", "Region",
    "OpeningDate", "StoreStatus"
)

date_df = spark.range(1).select(
    F.explode(F.sequence(
        F.to_date(F.lit("2024-01-01")),
        F.to_date(F.lit("2026-12-31")),
        F.expr("INTERVAL 1 DAY")
    )).alias("FullDate")
)
dim_date = (
    date_df
    .withColumn("DateKey", F.date_format("FullDate", "yyyyMMdd").cast("int"))
    .withColumn("Year", F.year("FullDate"))
    .withColumn("Quarter", F.quarter("FullDate"))
    .withColumn("Month", F.month("FullDate"))
    .withColumn("MonthName", F.date_format("FullDate", "MMMM"))
    .withColumn("MonthShortName", F.date_format("FullDate", "MMM"))
    .withColumn("YearMonth", F.date_format("FullDate", "yyyy-MM"))
    .withColumn("Day", F.dayofmonth("FullDate"))
    .withColumn("DayOfWeek", F.dayofweek("FullDate"))
    .withColumn("DayName", F.date_format("FullDate", "EEEE"))
    .withColumn("WeekOfYear", F.weekofyear("FullDate"))
    .withColumn("IsWeekend", F.dayofweek("FullDate").isin([1, 7]))
    .withColumn("FiscalYear", F.year("FullDate"))
    .withColumn("FiscalMonth", F.month("FullDate"))
)

channel_src = spark.table("silver.silver_orders")
dim_channel = (
    channel_src.select("OrderChannel").distinct()
    .withColumn("ChannelKey", F.row_number().over(Window.orderBy("OrderChannel")))
    .select(F.col("ChannelKey"), F.col("OrderChannel").alias("ChannelName"))
)

dimensions = {
    "dim_customer": dim_customer,
    "dim_product": dim_product,
    "dim_store": dim_store,
    "dim_date": dim_date,
    "dim_channel": dim_channel,
    "dim_country": dim_country,
    "dim_product_category": dim_product_category
}
for name, df in dimensions.items():
    (df.write.format("delta").mode("overwrite")
       .option("overwriteSchema", "true").saveAsTable(f"gold.{name}"))
    print(f"CREATED gold.{name}: {spark.table(f'gold.{name}').count():,} rows")

# Sales fact: one row per order-detail / sales line.
orders = spark.table("silver.silver_orders").alias("o")
details = spark.table("silver.silver_orderdetails").alias("od")
c = spark.table("gold.dim_customer").alias("c")
p = spark.table("gold.dim_product").alias("p")
s = spark.table("gold.dim_store").alias("s")
d = spark.table("gold.dim_date").alias("d")
ch = spark.table("gold.dim_channel").alias("ch")

sales = (
    details
    .join(orders, F.col("od.OrderID") == F.col("o.OrderID"), "inner")
    .join(c, F.col("o.CustomerID") == F.col("c.CustomerID"), "left")
    .join(p, F.col("od.ProductID") == F.col("p.ProductID"), "left")
    .join(s, F.col("o.StoreID") == F.col("s.StoreID"), "left")
    .join(d, F.to_date(F.col("o.OrderDate")) == F.col("d.FullDate"), "left")
    .join(ch, F.col("o.OrderChannel") == F.col("ch.ChannelName"), "left")
)
fact_sales = sales.select(
    F.col("od.OrderDetailID").alias("SalesLineID"),
    F.col("o.OrderID"), F.col("c.CustomerKey"), F.col("p.ProductKey"),
    F.col("s.StoreKey"), F.col("d.DateKey"), F.col("ch.ChannelKey"),
    F.col("o.OrderNumber"), F.col("o.OrderStatus"), F.col("o.CurrencyCode"),
    F.col("od.Quantity"), F.col("od.UnitPrice"),
    F.col("od.DiscountAmount"), F.col("od.LineTotal"), F.col("o.OrderDate")
)
(fact_sales.write.format("delta").mode("overwrite")
 .option("overwriteSchema", "true").saveAsTable("gold.fact_sales"))

# Payment fact: one row per payment transaction.
payments = spark.table("silver.silver_payments").alias("pay")
payment_data = (
    payments
    .join(orders, F.col("pay.OrderID") == F.col("o.OrderID"), "inner")
    .join(c, F.col("o.CustomerID") == F.col("c.CustomerID"), "left")
    .join(s, F.col("o.StoreID") == F.col("s.StoreID"), "left")
    .join(d, F.to_date(F.col("pay.PaymentDate")) == F.col("d.FullDate"), "left")
)
fact_payments = payment_data.select(
    F.col("pay.PaymentID").alias("PaymentKey"), F.col("pay.OrderID"),
    F.col("c.CustomerKey"), F.col("s.StoreKey"), F.col("d.DateKey"),
    F.col("pay.PaymentReference"), F.col("pay.PaymentDate"),
    F.col("pay.PaymentMethod"),
    F.upper(F.col("pay.PaymentStatus")).alias("PaymentStatus"),
    F.col("pay.Amount"), F.col("pay.CurrencyCode")
)
(fact_payments.write.format("delta").mode("overwrite")
 .option("overwriteSchema", "true").saveAsTable("gold.fact_payments"))

# Inventory fact: one row per source inventory record.
inv = spark.table("silver.silver_inventory").alias("i")
inventory_data = (
    inv
    .join(p, F.col("i.ProductID") == F.col("p.ProductID"), "left")
    .join(s, F.col("i.StoreID") == F.col("s.StoreID"), "left")
    .join(d, F.to_date(F.col("i.LastStockUpdated")) == F.col("d.FullDate"), "left")
)
fact_inventory = inventory_data.select(
    F.col("i.InventoryID"), F.col("s.StoreKey"), F.col("p.ProductKey"),
    F.col("d.DateKey").alias("LastStockUpdatedDateKey"),
    F.col("i.QuantityOnHand"), F.col("i.ReorderLevel"),
    F.when(F.col("i.QuantityOnHand") <= F.col("i.ReorderLevel"),
           "REORDER REQUIRED").otherwise("SUFFICIENT STOCK").alias("StockStatus"),
    F.col("i.LastStockUpdated"), F.col("i.CreatedAt"), F.col("i.ModifiedAt")
)
(fact_inventory.write.format("delta").mode("overwrite")
 .option("overwriteSchema", "true").saveAsTable("gold.fact_inventory"))

print("\nTRANSACTIONAL GOLD BUILD SUMMARY")
for name in ["fact_sales", "fact_payments", "fact_inventory"]:
    print(name, spark.table(f"gold.{name}").count())
