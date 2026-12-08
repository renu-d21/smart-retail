import csv
import io
import json
import time
import uuid
import zipfile
from pathlib import Path

from kafka import KafkaProducer

ZIP_PATH = "/mnt/d/click_proj_archive.zip"
CSV_PATH = "data/full/clickstream_full.csv"

KAFKA_SERVER = "localhost:9092"
KAFKA_TOPIC = "ecommerce-sessions-realtime"

CHECKPOINT_PATH = Path("data/realtime/producer_checkpoint.json")
EVENT_INTERVAL_SECONDS = 0.3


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
        except (ValueError, TypeError):
            revenue = 0.0

        yield {**common, "event_type": "purchase", "revenue": revenue}


def load_checkpoint():
    if not CHECKPOINT_PATH.exists():
        return 0

    with CHECKPOINT_PATH.open("r", encoding="utf-8") as file:
        data = json.load(file)

    return int(data["last_completed_index"])


def save_checkpoint(index, session_id):
    CHECKPOINT_PATH.parent.mkdir(parents=True, exist_ok=True)

    data = {
        "last_completed_index": index,
        "last_completed_session_id": session_id,
        "year": 2024
    }

    temp_path = CHECKPOINT_PATH.with_suffix(".tmp")

    with temp_path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)
        file.flush()

    temp_path.replace(CHECKPOINT_PATH)


def main():
    last_completed = load_checkpoint()
    session_index = 0
    sessions_sent = 0
    events_sent = 0

    print("SMART RETAIL RESUMABLE PRODUCER")
    print(f"Kafka topic: {KAFKA_TOPIC}")
    print("Dataset: ALL 2024 sessions")
    print(f"Last completed session position: {last_completed}")

    producer = KafkaProducer(
        bootstrap_servers=KAFKA_SERVER,
        key_serializer=lambda key: key.encode("utf-8"),
        value_serializer=lambda value: json.dumps(value).encode("utf-8"),
        acks="all",
        compression_type="gzip"
    )

    try:
        with zipfile.ZipFile(ZIP_PATH) as archive:
            with archive.open(CSV_PATH) as file:
                reader = csv.DictReader(
                    io.TextIOWrapper(file, encoding="utf-8")
                )

                for record in reader:
                    if not record.get("session_start", "").startswith("2024-"):
                        continue

                    session_index += 1

                    if session_index <= last_completed:
                        continue

                    current_session_events = 0

                    for event in create_events(record):
                        event["event_id"] = str(uuid.uuid4())
                        event["simulated"] = True

                        producer.send(
                            KAFKA_TOPIC,
                            key=record["session_id"],
                            value=event
                        ).get(timeout=60)

                        events_sent += 1
                        current_session_events += 1
                        time.sleep(EVENT_INTERVAL_SECONDS)

                    # Save progress only after all events for this session
                    # have been acknowledged by Kafka.
                    save_checkpoint(session_index, record["session_id"])

                    sessions_sent += 1

                    if sessions_sent % 100 == 0:
                        print(
                            f"Sessions completed: {session_index} | "
                            f"New sessions this run: {sessions_sent} | "
                            f"Events sent this run: {events_sent}"
                        )

        producer.flush()

        print("\n2024 DATASET PROCESSING COMPLETED.")
        print(f"Total 2024 sessions found: {session_index}")
        print(f"Sessions processed this run: {sessions_sent}")
        print(f"Events sent this run: {events_sent}")
        print(f"Checkpoint: {CHECKPOINT_PATH}")

    except KeyboardInterrupt:
        print("\nProducer stopped. Progress has been saved.")
        print(f"Last completed session: {session_index}")

    finally:
        producer.flush()
        producer.close()


if __name__ == "__main__":
    main()
