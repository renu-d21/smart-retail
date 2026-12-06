from pyspark.sql import SparkSession
from delta import configure_spark_with_delta_pip

KAFKA_SERVER = "localhost:9092"
KAFKA_TOPIC = "ecommerce-sessions-2024"

BRONZE_PATH = "data/bronze/clickstream_sessions_2024"
CHECKPOINT_PATH = "data/checkpoints/clickstream_sessions_2024"

builder = (
    SparkSession.builder
    .appName("ClickstreamHistoricalKafkaConsumer")
    .master("local[2]")
    .config("spark.sql.shuffle.partitions", "3")
    .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
    .config(
        "spark.sql.catalog.spark_catalog",
        "org.apache.spark.sql.delta.catalog.DeltaCatalog"
    )
    .config(
        "spark.jars.packages",
        "org.apache.spark:spark-sql-kafka-0-10_2.13:4.1.4"
    )
)

spark = configure_spark_with_delta_pip(
    builder,
    extra_packages=[
        "org.apache.spark:spark-sql-kafka-0-10_2.13:4.1.4"
    ]
).getOrCreate()

spark.sparkContext.setLogLevel("WARN")

print("Historical Kafka consumer started.")
print(f"Topic: {KAFKA_TOPIC}")
print(f"Bronze: {BRONZE_PATH}")
print("Resuming with the existing checkpoint.")

kafka_stream = (
    spark.readStream
    .format("kafka")
    .option("kafka.bootstrap.servers", KAFKA_SERVER)
    .option("subscribe", KAFKA_TOPIC)
    .option("startingOffsets", "earliest")
    .option("maxOffsetsPerTrigger", 5000)
    .load()
)

bronze_stream = kafka_stream.selectExpr(
    "CAST(value AS STRING) AS raw_json",
    "topic",
    "partition",
    "offset",
    "timestamp"
)

query = (
    bronze_stream.writeStream
    .format("delta")
    .outputMode("append")
    .option("checkpointLocation", CHECKPOINT_PATH)
    .option("path", BRONZE_PATH)
    .trigger(processingTime="10 seconds")
    .start()
)

print("Streaming into historical Bronze. Press Ctrl+C to stop.")
query.awaitTermination()
