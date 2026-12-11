"""Shared paths and Spark session for the notebooks.

Notebooks run in the Docker `spark` service, from the repository root.
"""
import os
from pathlib import Path

from pyspark.sql import SparkSession

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RAW = DATA / "raw"
PARQUET = DATA / "parquet"
SECRETS = ROOT / "secrets"


def path(*parts: str) -> str:
    """Absolute path under data/parquet, as a string for Spark."""
    return str(PARQUET.joinpath(*parts))


def get_spark(app_name: str, packages: list[str] | None = None) -> SparkSession:
    """Spark session; `packages` are Maven coordinates downloaded at startup (JDBC driver, connectors)."""
    builder = (SparkSession.builder
               .appName(app_name)
               .config("spark.driver.memory", os.environ.get("SPARK_DRIVER_MEMORY", "4g"))
               .config("spark.sql.shuffle.partitions", os.environ.get("SPARK_SHUFFLE_PARTITIONS", "64")))
    if packages:
        builder = builder.config("spark.jars.packages", ",".join(packages))
    return builder.getOrCreate()
