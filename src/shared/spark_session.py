# shared Spark session builder with Delta Lake configuration.

from pyspark.sql import SparkSession
from delta import configure_spark_with_delta_pip


def get_spark_session(app_name: str = "MedallionPipeline") -> SparkSession:
    """Create and return a SparkSession configured for Delta Lake."""
    builder = (
        SparkSession.builder
        .appName(app_name)
        .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
        .config(
            "spark.sql.catalog.spark_catalog",
            "org.apache.spark.sql.delta.catalog.DeltaCatalog",
        )
        .config("spark.sql.shuffle.partitions", "2") 
        .master("local[*]")
    )
    return configure_spark_with_delta_pip(builder).getOrCreate()
