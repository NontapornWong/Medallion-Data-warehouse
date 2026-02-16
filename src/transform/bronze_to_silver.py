"""Silver layer: Cleanse, deduplicate, and standardize Bronze data."""

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, to_date
from pyspark.sql.types import DoubleType, IntegerType


BRONZE_DIR = "/app/data/bronze"
SILVER_DIR = "/app/data/silver"


def transform_to_silver(spark: SparkSession) -> None:
    """Transform Bronze tables into cleansed Silver tables."""

    print("[Silver] Processing customers...")
    customers = spark.read.format("delta").load(f"{BRONZE_DIR}/customers")
    customers_clean = (
        customers
        .dropDuplicates(["customer_id"])
        .filter(col("customer_id").isNotNull())
        .filter(col("email") != "")  # remove rows with empty email
        .withColumn("created_at", to_date(col("created_at")))
        .drop("ingestion_timestamp")
    )
    customers_clean.write.format("delta").mode("overwrite").save(f"{SILVER_DIR}/customers")
    print(f"[Silver] customers: {customers.count()} -> {customers_clean.count()} rows (after cleaning)")

    print("[Silver] Processing products...")
    products = spark.read.format("delta").load(f"{BRONZE_DIR}/products")
    products_clean = (
        products
        .dropDuplicates(["product_id"])
        .filter(col("product_id").isNotNull())
        .withColumn("unit_price", col("unit_price").cast(DoubleType()))
        .drop("ingestion_timestamp")
    )
    products_clean.write.format("delta").mode("overwrite").save(f"{SILVER_DIR}/products")
    print(f"[Silver] products: {products.count()} -> {products_clean.count()} rows (after cleaning)")

    print("[Silver] Processing orders...")
    orders = spark.read.format("delta").load(f"{BRONZE_DIR}/orders")
    orders_deduped = (
        orders
        .dropDuplicates(["order_id"])
        .filter(col("order_id").isNotNull())
        .filter(col("customer_id").isNotNull())
        .withColumn("quantity", col("quantity").cast(IntegerType()))
        .withColumn("price", col("price").cast(DoubleType()))
        .withColumn("order_date", to_date(col("order_date")))
        .drop("ingestion_timestamp")
    )

    orders_enriched = (
        orders_deduped
        .join(products_clean.select("product_id", "product_name", "category"), on="product_id", how="left")
    )
    orders_enriched.write.format("delta").mode("overwrite").save(f"{SILVER_DIR}/orders_enriched")
    print(f"[Silver] orders: {orders.count()} -> {orders_enriched.count()} rows (deduplicated + enriched)")

    null_orders = orders_enriched.filter(col("category").isNull()).count()
    if null_orders > 0:
        print(f"[Silver] WARNING: {null_orders} orders have null category after join")
