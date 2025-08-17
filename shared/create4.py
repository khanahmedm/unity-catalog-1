from pyspark.sql import SparkSession
from delta import configure_spark_with_delta_pip

# Replace 'my_catalog' and 'my_schema' with your actual catalog and schema names in Unity Catalog
CATALOG_NAME = "my_catalog"
SCHEMA_NAME = "my_schema"
TABLE_NAME = "genomic_table"
TABLE_FULL_NAME = f"{CATALOG_NAME}.{SCHEMA_NAME}.{TABLE_NAME}"

builder = SparkSession.builder \
    .appName("DeltaAtlasUnityCatalogDemo") \
    .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension") \
    .config(f"spark.sql.catalog.{CATALOG_NAME}", "com.databricks.unitycatalog.client.UnityCatalogCatalog") \
    .config(f"spark.sql.catalog.{CATALOG_NAME}.url", "http://unitycatalog-backend:8080") \
    .config("spark.sql.warehouse.dir", "/shared/spark-warehouse") \
    .enableHiveSupport()

spark = configure_spark_with_delta_pip(builder).getOrCreate()

sc = spark.sparkContext
sc.setLogLevel("WARN")

spark.sql("SHOW CATALOGS").show()

try:
    spark.sql("SHOW SCHEMAS IN my_catalog").show()
except Exception:
    pass

spark.sql("SHOW CATALOGS").show()

#spark.sql(f"SHOW CATALOGS").show()

data = [("G001", "geneA", 1, 100), ("G002", "geneB", 101, 200)]
columns = ["genome_id", "gene_name", "start_position", "end_position"]

df = spark.createDataFrame(data, columns)
df.write.format("delta").mode("overwrite").save("/shared/delta/genomic_table")

spark.sql(f"""
CREATE TABLE IF NOT EXISTS {TABLE_FULL_NAME}
USING delta
LOCATION '/shared/delta/genomic_table'
""")

print(f"Table {TABLE_FULL_NAME} created or verified.")

spark.sql(f"SHOW CATALOGS").show()
spark.sql(f"SHOW SCHEMAS IN {CATALOG_NAME}").show()
spark.sql(f"SHOW TABLES IN {CATALOG_NAME}.{SCHEMA_NAME}").show()
spark.sql(f"DESCRIBE TABLE {TABLE_FULL_NAME}").show()
spark.sql(f"SELECT * FROM {TABLE_FULL_NAME}").show()

print("✅ Delta table created and registered with Unity Catalog.")

spark.stop()

