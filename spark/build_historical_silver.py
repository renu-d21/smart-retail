from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from delta import configure_spark_with_delta_pip

SOURCE = "data/historical/raw_2024_100k.csv"
OUTPUT = "data/historical/silver_sessions_2024"

builder = (
    SparkSession.builder
    .appName("SmartRetailHistoricalSilver")
    .master("local[2]")
    .config("spark.driver.memory", "4g")
    .config("spark.sql.shuffle.partitions", "3")
    .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
    .config(
        "spark.sql.catalog.spark_catalog",
        "org.apache.spark.sql.delta.catalog.DeltaCatalog"
    )
)

spark = configure_spark_with_delta_pip(builder).getOrCreate()
spark.sparkContext.setLogLevel("WARN")

print("Reading 100,000 historical sessions...")

df = (
    spark.read
    .option("header", True)
    .option("inferSchema", True)
    .csv(SOURCE)
)

required = [
    "session_id", "session_start", "platform", "traffic_source",
    "customer_segment", "user_archetype", "had_purchase",
    "session_revenue_usd", "loyalty_score",
    "product_category_l1", "product_category_l2", "product_avg_rating"
]

missing = [c for c in required if c not in df.columns]
if missing:
    raise ValueError(f"Missing required columns: {missing}")

df = (
    df.withColumn("session_start", F.to_timestamp("session_start"))
      .filter(F.col("session_id").isNotNull())
      .dropDuplicates(["session_id"])
)

print("Validating historical records...")
total = df.count()

if total == 0:
    raise RuntimeError("No valid sessions found.")

print(f"Valid unique sessions: {total:,}")

print("Writing separate historical Silver Delta table...")
(
    df.write
    .format("delta")
    .mode("overwrite")
    .option("overwriteSchema", "true")
    .save(OUTPUT)
)

check = spark.read.format("delta").load(OUTPUT)
print(f"Silver Delta verification: {check.count():,} rows")
print("Date range:")
check.select(
    F.min("session_start").alias("earliest"),
    F.max("session_start").alias("latest")
).show(truncate=False)

print("===== HISTORICAL SILVER COMPLETED =====")
print(f"Output: {OUTPUT}")

spark.stop()
