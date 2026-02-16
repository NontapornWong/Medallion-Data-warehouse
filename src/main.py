"""Main entry point: runs the full Medallion pipeline (Bronze -> Silver -> Gold)."""

import sys
import time

from shared.spark_session import get_spark_session
from extract.ingest_bronze import ingest_to_bronze
from transform.bronze_to_silver import transform_to_silver
from transform.silver_to_gold import transform_to_gold


def main() -> None:
    """Execute the full pipeline."""
    start = time.time()
    spark = get_spark_session()

    try:
        print("=" * 60)
        print("MEDALLION PIPELINE - Starting")
        print("=" * 60)

        print("\n--- BRONZE LAYER ---")
        ingest_to_bronze(spark)

        print("\n--- SILVER LAYER ---")
        transform_to_silver(spark)

        print("\n--- GOLD LAYER ---")
        transform_to_gold(spark)

        elapsed = time.time() - start
        print("\n" + "=" * 60)
        print(f"PIPELINE COMPLETE ({elapsed:.1f}s)")
        print("=" * 60)

    except Exception as e:
        print(f"Pipeline failed: {e}", file=sys.stderr)
        raise
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
