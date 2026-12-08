import os
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, from_json, current_timestamp
from pyspark.sql.types import (
    StructType, StructField, StringType, DoubleType, BooleanType
)

KAFKA_TOPIC = "ecommerce-sessions-realtime"
KAFKA_SERVER = "localhost:9092"

BASE = "data/realtime"
DELTA_PATH = f"{BASE}/events_delta"
PARQUET_PATH = f"{BASE}/events_parquet"

os.makedirs(BASE, exist_ok=True)

schema = StructType([
    StructField("event_id", StringType()),
    StructField("session_id", StringType()),
    StructField("user_id", StringType()),
    StructField("event_time", StringType()),
    StructField("event_type", StringType()),
    StructField("platform", StringType()),
    StructField("device_type", StringType()),
    StructField("traffic_source", StringType()),
    StructField("revenue", DoubleType()),
    StructField("simulated", BooleanType())
])

spark = (
    SparkSession.builder
    .appName("EcommerceRealtimeStreaming")
    .master("local[2]")
    .config(
        "spark.jars.packages",
        "org.apache.spark:spark-sql-kafka-0-10_2.13:4.1.4,"
        "io.delta:delta-spark_4.1_2.13:4.4.1"
    )
    .config(
        "spark.sql.extensions",
        "io.delta.sql.DeltaSparkSessionExtension"
    )
    .config(
        "spark.sql.catalog.spark_catalog",
        "org.apache.spark.sql.delta.catalog.DeltaCatalog"
    )
    .config("spark.sql.shuffle.partitions", "2")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")

print("\nREAL-TIME SPARK CONSUMER STARTED")
print(f"Kafka topic: {KAFKA_TOPIC}")
print(f"Delta output: {DELTA_PATH}")
print(f"Parquet output: {PARQUET_PATH}")

raw = (
    spark.readStream
    .format("kafka")
    .option("kafka.bootstrap.servers", KAFKA_SERVER)
    .option("subscribe", KAFKA_TOPIC)
    .option("startingOffsets", "latest")
    .option("maxOffsetsPerTrigger", "300")
    .option("failOnDataLoss", "false")
    .load()
)

events = (
    raw.select(
        from_json(col("value").cast("string"), schema).alias("event")
    )
    .select("event.*")
    .filter(col("event_id").isNotNull())
    .withColumn("processed_at", current_timestamp())
)

delta_query = (
    events.writeStream
    .format("delta")
    .outputMode("append")
    .option("checkpointLocation", f"{BASE}/checkpoint_delta")
    .trigger(processingTime="5 seconds")
    .start(DELTA_PATH)
)

parquet_query = (
    events.writeStream
    .format("parquet")
    .outputMode("append")
    .option("path", PARQUET_PATH)
    .option("checkpointLocation", f"{BASE}/checkpoint_parquet")
    .trigger(processingTime="5 seconds")
    .start()
)

print("\nStreaming to Delta Lake and Parquet.")
print("Press Ctrl+C to stop.")

try:
    spark.streams.awaitAnyTermination()
except KeyboardInterrupt:
    print("\nStopping streaming queries...")
finally:
    for query in spark.streams.active:
        query.stop()
    spark.stop()
    print("Spark streaming stopped.")
