
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, from_json, to_timestamp, to_date, lower, trim, when
from delta import configure_spark_with_delta_pip
from delta.tables import DeltaTable

BRONZE_PATH = "data/bronze/clickstream_sessions_2024"
SILVER_PATH = "data/silver/clickstream_sessions_2024"
CHECKPOINT_PATH = "data/checkpoints/clickstream_silver_2024"

builder = (
    SparkSession.builder
    .appName("ClickstreamSilverStreaming")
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

# Infer the JSON schema from an existing Bronze record.
bronze_batch = spark.read.format("delta").load(BRONZE_PATH)
sample = bronze_batch.select("raw_json").first()["raw_json"]

json_schema = spark.read.json(
    spark.sparkContext.parallelize([sample])
).schema

integer_columns = [
    "total_events", "unique_products_viewed",
    "unique_categories_viewed", "session_depth",
    "items_in_cart", "session_rank", "platforms_visited",
    "user_lifetime_sessions", "user_lifetime_purchases",
    "enrolled_experiment_count", "product_review_count",
    "sessions_to_purchase"
]

double_columns = [
    "session_duration_seconds", "session_revenue_usd",
    "avg_price_viewed_usd", "days_since_last_session",
    "avg_dwell_time_ms", "max_scroll_depth_pct",
    "min_modifier", "max_modifier", "mean_modifier",
    "fake_discount_sensitivity", "sale_event_responsiveness",
    "platform_price_elasticity", "loyalty_score",
    "user_lifetime_spend_usd", "recency_days",
    "observed_sale_lift", "purchase_price_usd",
    "purchase_price_30d_avg", "purchase_price_52w_max",
    "purchase_discount_pct", "purchase_line_total_usd",
    "purchase_order_total_usd", "exp_revenue_usd",
    "sale_event_conversion_uplift",
    "product_avg_rating", "product_msrp_usd",
    "product_popularity_score",
    "product_avg_all_time_low_conversion_rate"
]

boolean_columns = [
    "had_cart_event", "had_purchase", "had_search", "bounce",
    "cart_abandonment", "checkout_started", "discount_exposure",
    "fake_discount_exposure", "all_time_low_exposure",
    "all_time_high_exposure", "price_spike_exposure",
    "anchor_price_displayed", "decoy_effect_exposure",
    "post_purchase_regret_flag", "is_return_visitor",
    "is_cross_platform_comparison", "is_bot_suspect",
    "anchor_to_cart", "is_window_shopper",
    "fake_discount_flag_at_purchase",
    "is_all_time_low_at_purchase", "exp_any_conversion",
    "product_is_active", "active_sale_event"
]

timestamp_columns = [
    "session_start", "session_end", "first_seen_at",
    "last_seen_at", "last_purchase_at"
]


def process_batch(batch_df, batch_id):
    if batch_df.isEmpty():
        return

    parsed = (
        batch_df
        .withColumn("data", from_json(col("raw_json"), json_schema))
        .select(
            "data.*",
            col("topic").alias("_kafka_topic"),
            col("partition").alias("_kafka_partition"),
            col("offset").alias("_kafka_offset"),
            col("timestamp").alias("_kafka_timestamp")
        )
    )

    for name in integer_columns:
    	if name in parsed.columns:
            parsed = parsed.withColumn(
            	name, col(name).cast("double").cast("integer")
        )

    for name in double_columns:
        if name in parsed.columns:
            parsed = parsed.withColumn(
                name, col(name).cast("double")
            )

    for name in boolean_columns:
        if name in parsed.columns:
            parsed = parsed.withColumn(
                name,
                when(
                    lower(trim(col(name))).isin("true", "1", "yes"),
                    True
                ).when(
                    lower(trim(col(name))).isin("false", "0", "no"),
                    False
                ).otherwise(None).cast("boolean")
            )

    for name in timestamp_columns:
        if name in parsed.columns:
            parsed = parsed.withColumn(
                name, to_timestamp(col(name))
            )

    if "valid_from" in parsed.columns:
        parsed = parsed.withColumn(
            "valid_from", to_date(col("valid_from"))
        )

    cleaned = (
        parsed
        .filter(col("session_id").isNotNull())
        .dropDuplicates(["session_id"])
    )

    if cleaned.isEmpty():
        return

    if not DeltaTable.isDeltaTable(spark, SILVER_PATH):
        (
            cleaned.write
            .format("delta")
            .mode("overwrite")
            .save(SILVER_PATH)
        )
    else:
        target = DeltaTable.forPath(spark, SILVER_PATH)

        (
            target.alias("target")
            .merge(
                cleaned.alias("source"),
                "target.session_id = source.session_id"
            )
            .whenNotMatchedInsertAll()
            .execute()
        )

    print(f"Batch {batch_id}: processed Silver records")


print("Starting Silver streaming job...")
print(f"Reading Bronze: {BRONZE_PATH}")
print(f"Writing Silver: {SILVER_PATH}")

bronze_stream = (
    spark.readStream
    .format("delta")
    .load(BRONZE_PATH)
)

query = (
    bronze_stream.writeStream
    .foreachBatch(process_batch)
    .option("checkpointLocation", CHECKPOINT_PATH)
    .trigger(processingTime="10 seconds")
    .start()
)

print("Silver streaming started. Press Ctrl+C to stop.")
query.awaitTermination()
