from pyspark.sql import SparkSession, functions as F
from delta import configure_spark_with_delta_pip
from datetime import datetime
import os
import shutil

SILVER = "data/historical/silver_sessions_2024"
GOLD = "data/historical/gold"
DASHBOARD = "dashboard/data"

builder = (
    SparkSession.builder
    .appName("SmartRetailHistoricalGold")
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

print("Reading historical Silver...")
df = spark.read.format("delta").load(SILVER)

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
            F.avg(F.when(purchase, F.col("session_revenue_usd"))), 2
        ).alias("average_order_value_usd")
    ]

tables = {
    "gold_platform_performance": (
        df.groupBy("platform").agg(*metrics())
    ),
    "gold_customer_performance": (
        df.groupBy("customer_segment", "user_archetype")
        .agg(
            *metrics(),
            F.round(F.avg("loyalty_score"), 2)
            .alias("average_loyalty_score")
        )
    ),
    "gold_traffic_performance": (
        df.groupBy("traffic_source").agg(*metrics())
    ),
    "gold_monthly_performance": (
        df.withColumn(
            "session_month", F.date_format("session_start", "yyyy-MM")
        )
        .groupBy("session_month").agg(*metrics())
    ),
    "gold_product_performance": (
        df.groupBy(
            "product_category_l1", "product_category_l2", "platform"
        )
        .agg(
            *metrics(),
            F.round(F.avg("product_avg_rating"), 2)
            .alias("average_product_rating")
        )
    )
}

os.makedirs(DASHBOARD, exist_ok=True)
backup = os.path.join(
    DASHBOARD, "backup-" + datetime.now().strftime("%Y%m%d-%H%M%S")
)
os.makedirs(backup)

for name, data in tables.items():
    print(f"\nBuilding {name}...")

    data = data.orderBy(F.desc("total_sessions"))
    delta_path = f"{GOLD}/{name}"

    data.write.format("delta").mode("overwrite").option(
        "overwriteSchema", "true"
    ).save(delta_path)

    verified = spark.read.format("delta").load(delta_path)
    print(f"Verified Gold rows: {verified.count():,}")

    csv_path = f"{DASHBOARD}/{name}.csv"
    if os.path.exists(csv_path):
        shutil.copy2(csv_path, backup)

    verified.toPandas().to_csv(csv_path, index=False)
    print(f"Dashboard CSV refreshed: {csv_path}")

print("\n===== HISTORICAL GOLD COMPLETED =====")
print("Source: 100,000 historical Silver sessions")
print("Gold tables: 5")
print(f"Previous CSV backup: {backup}")

spark.stop()
