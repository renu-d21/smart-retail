import csv
import json
from pathlib import Path
from datetime import datetime, timezone

from airflow.sdk import dag, task


PROJECT_DIR = Path("/mnt/d/ecommerce-clickstream-analysis")
DATA_DIR = PROJECT_DIR / "dashboard" / "data"
REPORT_DIR = PROJECT_DIR / "reports"

GOLD_FILES = [
    "gold_monthly_performance.csv",
    "gold_platform_performance.csv",
    "gold_customer_performance.csv",
    "gold_product_performance.csv",
    "gold_traffic_performance.csv",
]

REQUIRED_METRICS = [
    "total_sessions",
    "purchase_sessions",
    "conversion_rate_pct",
    "total_revenue_usd",
]


@dag(
    dag_id="ecommerce_data_quality_pipeline",
    description="Validate e-commerce Gold datasets and generate a quality report",
    schedule="@daily",
    start_date=datetime(2026, 12, 6),
    catchup=False,
    tags=["ecommerce", "big-data", "data-quality"],
)
def ecommerce_data_quality_pipeline():

    @task
    def check_source_files():
        """Check that all five Gold CSV exports exist and are readable."""

        checked_files = []

        for filename in GOLD_FILES:
            file_path = DATA_DIR / filename

            if not file_path.exists():
                raise FileNotFoundError(f"Missing source file: {file_path}")

            if file_path.stat().st_size == 0:
                raise ValueError(f"Source file is empty: {filename}")

            checked_files.append(str(file_path))

        print(f"Successfully located {len(checked_files)} Gold datasets.")
        return checked_files

    @task
    def validate_datasets(file_paths):
        """Run data quality checks on each Gold dataset."""

        results = []
        total_records = 0

        for file_path in file_paths:
            filename = Path(file_path).name

            with open(file_path, "r", newline="", encoding="utf-8-sig") as file:
                reader = csv.DictReader(file)

                if not reader.fieldnames:
                    raise ValueError(f"Missing CSV headers: {filename}")

                missing_columns = [
                    column for column in REQUIRED_METRICS
                    if column not in reader.fieldnames
                ]

                if missing_columns:
                    raise ValueError(
                        f"{filename} is missing columns: {missing_columns}"
                    )

                rows = list(reader)

            if not rows:
                raise ValueError(f"No data records found in {filename}")

            duplicate_count = len(rows) - len({
                json.dumps(row, sort_keys=True) for row in rows
            })

            invalid_records = 0

            for row_number, row in enumerate(rows, start=2):
                try:
                    sessions = float(row["total_sessions"])
                    purchases = float(row["purchase_sessions"])
                    conversion = float(row["conversion_rate_pct"])
                    revenue = float(row["total_revenue_usd"])

                    if any(
                        value < 0
                        for value in [sessions, purchases, conversion, revenue]
                    ):
                        invalid_records += 1

                    if purchases > sessions:
                        invalid_records += 1

                    if conversion > 100:
                        invalid_records += 1

                except (TypeError, ValueError):
                    invalid_records += 1

            result = {
                "file": filename,
                "records": len(rows),
                "duplicate_records": duplicate_count,
                "invalid_records": invalid_records,
                "status": (
                    "PASS"
                    if duplicate_count == 0 and invalid_records == 0
                    else "FAIL"
                ),
            }

            results.append(result)
            total_records += len(rows)

            print(result)

        if any(result["status"] == "FAIL" for result in results):
            raise ValueError("One or more Gold datasets failed validation.")

        return {
            "overall_status": "PASS",
            "datasets_checked": len(results),
            "total_records": total_records,
            "results": results,
        }

    @task
    def generate_quality_report(summary):
        """Save the validation results as a JSON report."""

        REPORT_DIR.mkdir(parents=True, exist_ok=True)

        report = {
            "pipeline": "E-Commerce Data Quality Pipeline",
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            **summary,
        }

        report_path = REPORT_DIR / "airflow_data_quality_report.json"

        with open(report_path, "w", encoding="utf-8") as file:
            json.dump(report, file, indent=4)

        print(f"Quality report generated: {report_path}")
        print(json.dumps(report, indent=4))

    source_files = check_source_files()
    validation_results = validate_datasets(source_files)
    generate_quality_report(validation_results)


ecommerce_data_quality_pipeline()
