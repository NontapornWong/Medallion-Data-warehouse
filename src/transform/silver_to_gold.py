from pyspark.sql import SparkSession
from pyspark.sql.functions import col, count, sum as spark_sum


SILVER_DIR = "/app/data/silver"
GOLD_DIR = "/app/data/gold"


def transform_to_gold(spark: SparkSession) -> None:
    """Create Gold-layer aggregate tables from Silver data."""

    orders = spark.read.format("delta").load(f"{SILVER_DIR}/orders_enriched")
    customers = spark.read.format("delta").load(f"{SILVER_DIR}/customers")

    print("[Gold] Building revenue_by_category...")
    revenue_by_category = (
        orders
        .groupBy("category")
        .agg(
            spark_sum("price").alias("total_revenue"),
            count("order_id").alias("total_orders"),
        )
        .orderBy(col("total_revenue").desc())
    )
    revenue_by_category.write.format("delta").mode("overwrite").save(f"{GOLD_DIR}/revenue_by_category")
    revenue_by_category.show()

    print("[Gold] Building top_customers...")
    top_customers = (
        orders
        .groupBy("customer_id")
        .agg(
            spark_sum("price").alias("total_spend"),
            count("order_id").alias("total_orders"),
        )
        .join(customers.select("customer_id", "name", "country"), on="customer_id", how="left")
        .orderBy(col("total_spend").desc())
        .limit(20)
    )
    top_customers.write.format("delta").mode("overwrite").save(f"{GOLD_DIR}/top_customers")
    top_customers.show(truncate=False)

    print("[Gold] Building daily_order_summary...")
    daily_summary = (
        orders
        .groupBy("order_date")
        .agg(
            count("order_id").alias("order_count"),
            spark_sum("price").alias("daily_revenue"),
        )
        .orderBy("order_date")
    )
    daily_summary.write.format("delta").mode("overwrite").save(f"{GOLD_DIR}/daily_order_summary")
    print(f"[Gold] daily_order_summary: {daily_summary.count()} days of data")

    # Validation
    print(f"[Gold] revenue_by_category: {revenue_by_category.count()} categories")
    print(f"[Gold] top_customers: {top_customers.count()} customers")
