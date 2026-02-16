# Medallion Data Warehouse POC

An end-to-end data pipeline using the **Medallion Architecture** (Bronze → Silver → Gold) built with PySpark and Delta Lake, running in Docker.

## Architecture

```
Source CSVs  →  Bronze (Raw)  →  Silver (Cleansed)  →  Gold (Aggregated)
```

| Layer | What it does | Output |
|-------|-------------|--------|
| Bronze | 1:1 copy of CSVs into Delta format, adds `ingestion_timestamp` | customers, products, orders |
| Silver | Dedup, null filtering, type casting, joins orders with products | customers, products, orders_enriched |
| Gold | Business-level aggregates | revenue_by_category, top_customers, daily_order_summary |

## Tech Stack

- **PySpark** -- processing engine
- **Delta Lake** -- ACID-compliant storage format
- **Docker** -- containerized runtime

## Directory Structure

```
medalion_architecture/
├── docker-compose.yml
├── docker/
│   ├── Dockerfile
│   └── requirements.txt
├── data/
│   ├── source/          # raw CSVs (checked into repo)
│   ├── bronze/          # generated Delta tables
│   ├── silver/          # generated Delta tables
│   └── gold/            # generated Delta tables
├── src/
│   ├── main.py
│   ├── shared/
│   │   └── spark_session.py
│   ├── extract/
│   │   └── ingest_bronze.py
│   └── transform/
│       ├── bronze_to_silver.py
│       └── silver_to_gold.py
└── scripts/
    └── generate_data.py
```

## Data

E-commerce domain with Southeast Asian markets (ASEAN countries).

| Table | Rows | Description |
|-------|------|-------------|
| customers | 100 | customer_id, name, email, country, created_at |
| products | 30 | product_id, product_name, category, unit_price |
| orders | 1500 | order_id, customer_id, product_id, quantity, price, order_date |

## Quick Start

```bash
# Build and start
docker compose up -d --build

# Run the pipeline
docker exec spark-master python /app/src/main.py

# Stop
docker compose down
```

## Querying Data

Start a PySpark session inside the container:

```bash
docker exec -it spark-master python
```

```python
import sys
sys.path.insert(0, "/app/src")
from shared.spark_session import get_spark_session

spark = get_spark_session("Query")

# Raw source
spark.read.csv("/app/data/source/orders.csv", header=True, inferSchema=True).show(5)

# Silver (cleaned + enriched)
spark.read.format("delta").load("/app/data/silver/orders_enriched").show(5)

# Gold (aggregated)
spark.read.format("delta").load("/app/data/gold/revenue_by_category").show()

spark.stop()
```

## Jupyter Notebook

A Jupyter server can be started inside the container for interactive analysis:

```bash
docker exec spark-master jupyter notebook \
  --ip=0.0.0.0 --port=8888 --no-browser --allow-root --NotebookApp.token=''
```

Then connect from VSCode: **Select Kernel → Existing Jupyter Server → `http://localhost:8888`**

## Delta Lake Time Travel

Delta Lake tracks every write as a version. You can query previous states:

```python
from delta.tables import DeltaTable

# View history
dt = DeltaTable.forPath(spark, "/app/data/silver/orders_enriched")
dt.history().show(truncate=False)

# Query a specific version
v0 = spark.read.format("delta").option("versionAsOf", 0).load("/app/data/silver/orders_enriched")
```

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Container fails to build | `docker compose build --no-cache` |
| `data/` folders empty after run | `docker exec spark-master ls /app/data/source/` |
| Regenerate source data | `python scripts/generate_data.py` |
