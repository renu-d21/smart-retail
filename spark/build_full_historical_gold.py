import zipfile
import pandas as pd
import os
from collections import defaultdict

ARCHIVE = "/mnt/d/click_proj_archive.zip"
MEMBER = "data/full/clickstream_full.csv"
OUTPUT = "dashboard/data/full_2024_staging"
CHUNK_SIZE = 100_000

os.makedirs(OUTPUT, exist_ok=True)

columns = [
    "session_id", "session_start", "platform", "traffic_source",
    "customer_segment", "user_archetype", "had_purchase",
    "session_revenue_usd", "loyalty_score",
    "product_category_l1", "product_category_l2",
    "product_avg_rating"
]

groups = {
    "gold_platform_performance": ["platform"],
    "gold_customer_performance": ["customer_segment", "user_archetype"],
    "gold_traffic_performance": ["traffic_source"],
    "gold_monthly_performance": ["session_month"],
    "gold_product_performance": [
        "product_category_l1", "product_category_l2", "platform"
    ]
}

aggregates = {name: defaultdict(lambda: {
    "total_sessions": 0,
    "purchase_sessions": 0,
    "total_revenue": 0.0,
    "purchase_revenue": 0.0,
    "loyalty_sum": 0.0,
    "loyalty_count": 0,
    "rating_sum": 0.0,
    "rating_count": 0
}) for name in groups}

total_2024 = 0

def add_group(name, keys, frame):
    grouped = frame.groupby(keys, dropna=False)
    for key, part in grouped:
        if not isinstance(key, tuple):
            key = (key,)
        key = tuple("(Unknown)" if pd.isna(x) else str(x) for x in key)

        item = aggregates[name][key]
        purchases = part["had_purchase"].fillna(False).astype(bool)
        revenue = pd.to_numeric(
            part["session_revenue_usd"], errors="coerce"
        ).fillna(0)
        item["total_sessions"] += len(part)
        item["purchase_sessions"] += int(purchases.sum())
        item["total_revenue"] += float(revenue.sum())
        item["purchase_revenue"] += float(revenue[purchases].sum())

        if name == "gold_customer_performance":
            values = pd.to_numeric(part["loyalty_score"], errors="coerce")
            item["loyalty_sum"] += values.sum()
            item["loyalty_count"] += values.count()

        if name == "gold_product_performance":
            values = pd.to_numeric(part["product_avg_rating"], errors="coerce")
            item["rating_sum"] += values.sum()
            item["rating_count"] += values.count()

print("Reading full CSV directly from ZIP in batches...")

with zipfile.ZipFile(ARCHIVE) as archive:
    with archive.open(MEMBER) as source:
        reader = pd.read_csv(
            source, usecols=columns, chunksize=CHUNK_SIZE
        )

        for number, chunk in enumerate(reader, start=1):
            dates = pd.to_datetime(
                chunk["session_start"], errors="coerce"
            )
            chunk = chunk.loc[dates.dt.year == 2024].copy()
            if chunk.empty:
                continue

            chunk["session_start"] = dates.loc[chunk.index]
            chunk = chunk.dropna(subset=["session_id"])
            chunk = chunk.drop_duplicates(subset=["session_id"])


            if chunk.empty:
                continue

            total_2024 += len(chunk)
            chunk["session_month"] = chunk["session_start"].dt.strftime("%Y-%m")

            for name, keys in groups.items():
                add_group(name, keys, chunk)

            print(
                f"Batch {number}: processed {total_2024:,} unique 2024 sessions",
                flush=True
            )

if total_2024 == 0:
    raise RuntimeError("No 2024 sessions found.")

print(f"\nTotal 2024 sessions: {total_2024:,}")
if total_2024 != 2_885_525:
    raise RuntimeError(
        f"Expected 2,885,525 sessions; found {total_2024:,}. "
        "Stopping before creating Gold outputs."
    )

for name, keys in groups.items():
    rows = []

    for key, item in aggregates[name].items():
        row = dict(zip(keys, key))
        sessions = item["total_sessions"]
        purchases = item["purchase_sessions"]

        row.update({
            "total_sessions": sessions,
            "purchase_sessions": purchases,
            "conversion_rate_pct": round(purchases / sessions * 100, 2),
            "total_revenue_usd": round(item["total_revenue"], 2),
            "average_order_value_usd": round(
                item["purchase_revenue"] / purchases, 2
            ) if purchases else 0.0
        })

        if name == "gold_customer_performance":
            row["average_loyalty_score"] = round(
                item["loyalty_sum"] / item["loyalty_count"], 2
            ) if item["loyalty_count"] else None

        if name == "gold_product_performance":
            row["average_product_rating"] = round(
                item["rating_sum"] / item["rating_count"], 2
            ) if item["rating_count"] else None

        rows.append(row)

    result = pd.DataFrame(rows).sort_values(
        "total_sessions", ascending=False
    )
    path = os.path.join(OUTPUT, name + ".csv")
    result.to_csv(path, index=False)
    print(f"Created {path} ({len(result)} groups)")

print("\n===== FULL 2024 GOLD BUILD COMPLETED =====")
print(f"Verified source session count: {total_2024:,}")
print(f"Staging folder: {OUTPUT}")
