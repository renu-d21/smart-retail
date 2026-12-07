# 🛒 Smart Retail

### End-to-End E-Commerce Data Engineering & Analytics Platform

Smart Retail is a Big Data Engineering project that combines historical e-commerce clickstream analytics with simulated real-time event streaming.

It processes customer session data to explore browsing behaviour, shopping patterns, product engagement, conversions and revenue. The platform uses Apache Kafka, Apache Spark, Delta Lake and Apache Airflow, with an interactive Streamlit dashboard for business and operational insights.

## 🚀 Project Highlights

- Historical analysis of a balanced 100,000-session sample spanning January–December 2024.
- Source dataset containing approximately 2.89 million sessions from 2024.
- Simulated real-time event ingestion through Apache Kafka.
- Stream processing using Spark Structured Streaming.
- Delta Lake and Parquet storage for processed streaming events.
- Historical Silver and Gold data processing using Apache Spark.
- Airflow data-quality workflow validating five analytical datasets.
- Interactive dashboard with business analytics and pipeline monitoring.

## 🏗️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data generation, processing and pipeline logic |
| Apache Kafka | Event streaming and message ingestion |
| Apache Spark | Historical and streaming data processing |
| Delta Lake | Reliable analytical and streaming storage |
| Apache Airflow | Workflow orchestration and data-quality validation |
| Streamlit | Interactive analytics dashboard |
| Plotly | Interactive charts and visualisations |
| SQL | Data querying and analysis |
| Git & GitHub | Version control |

## 🔄 Project Architecture

### Historical Analytics Pipeline

Historical Clickstream Data
→ Data Sampling
→ Spark Silver Processing
→ Spark Gold Aggregations
→ Analytical CSV Datasets
→ Streamlit Dashboard

### Simulated Real-Time Pipeline

Historical Session Records
→ Python Kafka Producer
→ Apache Kafka
→ Spark Structured Streaming
→ Delta Lake and Parquet
→ Live Operations Dashboard

### Data Quality Workflow

Gold Analytical Datasets
→ Apache Airflow
→ File and Schema Checks
→ Data Validation
→ JSON Quality Report

## 📊 Analytics Dashboard

The Streamlit dashboard contains three main pages:

1. **Executive Overview** — Business KPIs, revenue, orders, sessions and monthly trends.
2. **Retail Intelligence** — Platform, customer, product and traffic analytics.
3. **Live Operations** — Incoming Kafka events, Spark-processed events, streaming metrics and pipeline health.

## 📁 Project Structure

```text
smart-retail/
├── airflow/
│   └── dags/
│       └── ecommerce_data_quality_pipeline.py
├── dashboard/
│   ├── app_pro.py
│   └── data/
├── data/
│   ├── historical/
│   │   ├── raw_2024_100k.csv
│   │   ├── silver_sessions_2024/
│   │   └── gold/
│   └── realtime/
│       ├── events_delta/
│       └── events_parquet/
├── docs/
├── kafka/
│   └── producer.py
├── reports/
│   └── airflow_data_quality_report.json
├── scripts/
│   └── smart-retail.sh
├── spark/
│   ├── consumer_realtime.py
│   ├── build_historical_silver.py
│   └── build_historical_gold.py
├── requirements.txt
└── README.md
```

## ✅ Data Quality

The Airflow data-quality workflow checks five Gold analytical datasets:

- Monthly performance
- Platform performance
- Customer performance
- Product performance
- Traffic performance

The latest successful validation checked **223 aggregate records** across all five datasets, with zero duplicate or invalid records.

The generated report is available at:

`reports/airflow_data_quality_report.json`

## ⚠️ Data and Streaming Note

The real-time pipeline replays historical 2024 clickstream records to simulate incoming customer activity. It demonstrates event ingestion and stream processing; it does not ingest actual live customer transactions.

The historical dashboard analytics use a balanced 100,000-session sample drawn from 2,885,525 available 2024 sessions.

## 🎯 Project Objectives

- Analyse customer browsing and shopping behaviour.
- Understand conversion and revenue patterns.
- Demonstrate event-driven data ingestion.
- Process streaming events using Spark Structured Streaming.
- Store processed data using Delta Lake and Parquet.
- Automate data-quality validation using Airflow.
- Present business and operational insights through a dashboard.

## 📌 Project Status

The historical analytics pipeline, simulated Kafka streaming pipeline, Spark processing, interactive dashboard and Airflow data-quality workflow have been implemented and locally validated.

Public dashboard deployment and final project documentation remain as finishing tasks.
