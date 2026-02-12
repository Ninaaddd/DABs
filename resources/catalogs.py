# Databricks notebook source
# init_catalog.py
#
# Purpose:
#   Create a Unity Catalog catalog if it does not already exist.
#   Designed to be executed as a Databricks Job notebook_task.
#
# Notes:
#   - Idempotent (safe to run multiple times)
#   - Uses Spark SQL (no CLI dependency)
#   - Compatible with DAB variables via base_parameters

from pyspark.sql import SparkSession

# Spark session (available by default in Databricks, but explicit is better)
spark = SparkSession.builder.getOrCreate()

# -------------------------------
# Parameters
# -------------------------------

# Databricks Jobs passes base_parameters as widgets
try:
    dbutils.widgets.text("catalog_name", "")
    catalog_name = dbutils.widgets.get("catalog_name")
except Exception as e:
    raise RuntimeError("Failed to read 'catalog_name' widget") from e

if not catalog_name or not catalog_name.strip():
    raise ValueError("catalog_name parameter is required and cannot be empty")

catalog_name = catalog_name.strip()

print(f"[INFO] Initializing catalog: '{catalog_name}'")

# -------------------------------
# Catalog existence check
# -------------------------------

try:
    catalogs_df = spark.sql("SHOW CATALOGS")
    catalog_exists = (
        catalogs_df
        .filter(catalogs_df.catalog == catalog_name)
        .limit(1)
        .count() > 0
    )
except Exception as e:
    raise RuntimeError("Failed to list catalogs. Check Unity Catalog permissions.") from e

# -------------------------------
# Create catalog if needed
# -------------------------------

if catalog_exists:
    print(f"[INFO] Catalog '{catalog_name}' already exists. No action taken.")
else:
    print(f"[INFO] Catalog '{catalog_name}' does not exist. Creating...")
    try:
        spark.sql(f"CREATE CATALOG IF NOT EXISTS `{catalog_name}`")
        print(f"[SUCCESS] Catalog '{catalog_name}' created successfully.")
    except Exception as e:
        raise RuntimeError(
            f"Failed to create catalog '{catalog_name}'. "
            "Ensure you have CREATE CATALOG permission."
        ) from e

print("[INFO] Catalog initialization complete.")
