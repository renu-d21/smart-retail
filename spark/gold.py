from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from delta import configure_spark_with_delta_pip

SILVER_PATH = "data/silver/clickstream_sessions_2024"
GOLD_BASE_PATH = "data/gold"

builder = (
    SparkSession.builder
    .appName("ClickstreamGoldAnalytics")
    .master("local[2]")
    .config("spark.sql.shuffle.partitions", "3")
    .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
    .config(
        "spark.sql.catalog.spark_catalog",
        "org.apache.spark.sql.delta.catalog.DeltaCatalog"
    )
)

spark = configure_spark_with_delta_pip(builder).getOrCreate()
spark.sparkContext.setLogLevel("WARN")

print("Reading Silver Delta table...")
df = spark.read.format("delta").load(SILVER_PATH)

required_columns = [
    "session_id", "session_start", "platform", "traffic_source",
    "customer_segment", "user_archetype", "had_purchase",
    "session_revenue_usd", "loyalty_score",
    "product_category_l1", "product_category_l2", "product_avg_rating"
]

missing = [c for c in required_columns if c not in df.columns]
if missing:
    raise ValueError(f"Missing required Silver columns: {missing}")

purchase = F.coalesce(F.col("had_purchase"), F.lit(False))

def metrics():
    return [
        F.countDistinct("session_id").alias("total_sessions"),
        F.sum(F.when(purchase, 1).otherwise(0)).alias("purchase_sessions"),
        F.round(
            F.sum(F.when(purchase, 1).otherwise(0))
            / F.countDistinct("session_id") * 100, 2
        ).alias("conversion_rate_pct"),
        F.round(
            F.sum(F.coalesce(F.col("session_revenue_usd"), F.lit(0.0))), 2
        ).alias("total_revenue_usd"),
        F.round(
            F.avg(
                F.when(purchase, F.col("session_revenue_usd"))
            ), 2
        ).alias("average_order_value_usd")
    ]

def save_gold(dataframe, table_name):
    path = f"{GOLD_BASE_PATH}/{table_name}"
    (
        dataframe.write
        .format("delta")
        .mode("overwrite")
        .option("overwriteSchema", "true")
        .save(path)
    )
    count = spark.read.format("delta").load(path).count()
    print(f"{table_name}: {count} rows saved")

print("Building Gold platform performance...")
platform_gold = (
    df.groupBy("platform")
    .agg(*metrics())
    .orderBy(F.desc("total_sessions"))
)
save_gold(platform_gold, "gold_platform_performance")

print("Building Gold customer performance...")
customer_gold = (
    df.groupBy("customer_segment", "user_archetype")
    .agg(
        *metrics(),
        F.round(F.avg("loyalty_score"), 2).alias("average_loyalty_score")
    )
    .orderBy(F.desc("total_sessions"))
)
save_gold(customer_gold, "gold_customer_performance")

print("Building Gold traffic performance...")
traffic_gold = (
    df.groupBy("traffic_source")
    .agg(*metrics())
    .orderBy(F.desc("total_sessions"))
)
save_gold(traffic_gold, "gold_traffic_performance")

print("Building Gold monthly performance...")
monthly_gold = (
    df.withColumn("session_month", F.date_format("session_start", "yyyy-MM"))
    .groupBy("session_month")
    .agg(*metrics())
    .orderBy("session_month")
)
save_gold(monthly_gold, "gold_monthly_performance")

print("Building Gold product performance...")
product_gold = (
    df.groupBy("product_category_l1", "product_category_l2", "platform")
    .agg(
        *metrics(),
        F.round(F.avg("product_avg_rating"), 2).alias("average_product_rating")
    )
    .orderBy(F.desc("total_sessions"))
)
save_gold(product_gold, "gold_product_performance")

print("\n===== GOLD LAYER COMPLETED =====")
print("Source: Silver Delta")
print("Output: data/gold/")
print("All five Gold tables refreshed successfully.")

spark.stop()
