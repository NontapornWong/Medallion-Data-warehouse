"""Bronze layer: Ingest raw CSVs into Delta format with ingestion timestamp."""

from pyspark.sql import SparkSession
from pyspark.sql.functions import current_timestamp


SOURCE_DIR = "/app/data/source"
BRONZE_DIR = "/app/data/bronze"

TABLES = ["customers", "orders", "products"]


def ingest_to_bronze(spark: SparkSession) -> None:
    """Read each source CSV and write to Bronze as Delta with ingestion_timestamp."""
    for table in TABLES:
        source_path = f"{SOURCE_DIR}/{table}.csv"
        bronze_path = f"{BRONZE_DIR}/{table}"

        print(f"[Bronze] Ingesting {table}...")

        df = (
            spark.read
            .option("header", "true")
            .option("inferSchema", "true")
            .csv(source_path)
        )

        df_with_ts = df.withColumn("ingestion_timestamp", current_timestamp())

        df_with_ts.write.format("delta").mode("overwrite").save(bronze_path)

        # Data quality check
        count = spark.read.format("delta").load(bronze_path).count()
        print(f"[Bronze] {table}: {count} rows written")
