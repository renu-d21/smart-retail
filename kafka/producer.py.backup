import csv
import io
import json
import time
import uuid
import zipfile
from kafka import KafkaProducer

ZIP_PATH = "/mnt/d/click_proj_archive.zip"
CSV_PATH = "data/full/clickstream_full.csv"

KAFKA_SERVER = "localhost:9092"
KAFKA_TOPIC = "ecommerce-sessions-realtime"

REPLAY_LIMIT = 1000
EVENT_INTERVAL_SECONDS = 0.3
BATCH_SIZE = 100


def is_true(value):
    return str(value).strip().lower() in ("true", "1", "yes")


def create_events(record):
    session_id = record["session_id"]

    common = {
        "session_id": session_id,
        "user_id": record.get("user_id_hash", ""),
        "event_time": record.get("session_start", ""),
        "platform": record.get("platform", "Unknown"),
        "device_type": record.get("device_type", "Unknown"),
        "traffic_source": record.get("traffic_source", "Unknown"),
    }

    yield {**common, "event_type": "product_view", "revenue": 0.0}

    if is_true(record.get("had_cart_event", "")):
        yield {**common, "event_type": "add_to_cart", "revenue": 0.0}

    if is_true(record.get("had_purchase", "")):
        try:
            revenue = float(record.get("session_revenue_usd") or 0)
        except ValueError:
            revenue = 0.0

        yield {**common, "event_type": "purchase", "revenue": revenue}


def main():
    producer = KafkaProducer(
        bootstrap_servers=KAFKA_SERVER,
        key_serializer=lambda key: key.encode("utf-8"),
        value_serializer=lambda value: json.dumps(value).encode("utf-8"),
        acks="all",
        compression_type="gzip"
    )

    sent = 0
    session_count = 0

    print("CONTINUOUS EVENT PRODUCER STARTED")
    print(f"Kafka topic: {KAFKA_TOPIC}")
    print(f"Replaying up to {REPLAY_LIMIT} 2024 sessions continuously.")
    print("Press Ctrl+C to stop.")

    try:
        while True:
            session_count = 0
            print("\nStarting another dataset replay...")

            with zipfile.ZipFile(ZIP_PATH) as archive:
                with archive.open(CSV_PATH) as file:
                    reader = csv.DictReader(
                        io.TextIOWrapper(file, encoding="utf-8")
                    )

                    for record in reader:
                        if not record["session_start"].startswith("2024-"):
                            continue

                        session_count += 1

                        for event in create_events(record):
                            event["event_id"] = str(uuid.uuid4())
                            event["simulated"] = True

                            producer.send(
                                KAFKA_TOPIC,
                                key=record["session_id"],
                                value=event
                            )
                            sent += 1

                            if sent % BATCH_SIZE == 0:
                                producer.flush()
                                print(f"Events sent: {sent}")

                            time.sleep(EVENT_INTERVAL_SECONDS)

                        if session_count >= REPLAY_LIMIT:
                            break

            producer.flush()
            print(
                f"Replay completed: {session_count} sessions. "
                f"Total events sent: {sent}"
            )

    except KeyboardInterrupt:
        print("\nProducer stopped by user.")

    finally:
        producer.flush()
        producer.close()
        print(f"Total events sent: {sent}")


if __name__ == "__main__":
    main()
