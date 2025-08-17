from pyspark.sql import SparkSession
from delta import configure_spark_with_delta_pip

builder = SparkSession.builder \
    .appName("DeltaAtlasDemo") \
    .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension") \
    .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog") \
    .config("spark.sql.warehouse.dir", "/shared/spark-warehouse") \
    .config("spark.hadoop.hive.metastore.client.factory.class", "com.databricks.unitycatalog.client.UnityCatalogClientFactory") \
    .config("spark.databricks.service.server.url", "http://unitycatalog-backend:8080") \
    .enableHiveSupport()

spark = configure_spark_with_delta_pip(builder).getOrCreate()

data = [("G001", "geneA", 1, 100), ("G002", "geneB", 101, 200)]
columns = ["genome_id", "gene_name", "start_position", "end_position"]

df = spark.createDataFrame(data, columns)
df.write.format("delta").mode("overwrite").save("/shared/delta/genomic_table")

spark.sql("""
CREATE TABLE IF NOT EXISTS genomic_table
USING delta
LOCATION '/shared/delta/genomic_table'
""")

spark.sql("SHOW DATABASES").show()
spark.sql("SHOW TABLES").show()
spark.sql("DESCRIBE TABLE genomic_table").show()
spark.sql("SELECT * FROM genomic_table").show()

print("✅ Delta table created and registered with Unity Catalog.")
spark.stop()

