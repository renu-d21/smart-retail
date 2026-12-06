# 🛒 Smart Retail

### Real-Time E-Commerce Data Engineering & Analytics Platform

Smart Retail is an end-to-end Big Data Engineering project that analyses e-commerce customer behaviour using historical data processing and simulated real-time event streaming.

The platform processes customer interactions across multiple e-commerce platforms and transforms raw clickstream events into meaningful business insights through a data engineering pipeline and interactive analytics dashboard.

## 🚀 Project Overview

Smart Retail demonstrates how modern data engineering technologies can work together to build a data processing and analytics platform.

The project combines historical clickstream analysis with simulated real-time event ingestion to study customer browsing behaviour, shopping patterns, product engagement, conversions and revenue.

## 🏗️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data generation and processing |
| Apache Kafka | Event streaming and message ingestion |
| Apache Spark | Distributed stream processing |
| Delta Lake | Reliable data storage |
| Databricks | Historical data processing and analytics |
| Apache Airflow | Workflow orchestration and data quality checks |
| Streamlit | Interactive web dashboard |
| Plotly | Interactive charts and visualisations |
| SQL | Data querying and analysis |
| Git & GitHub | Version control |

## 🔄 Project Architecture

Historical E-Commerce Data → Kafka Producer → Kafka Broker → Spark Structured Streaming → Delta Lake → Analytics Dashboard

Apache Airflow supports workflow orchestration and automated data quality validation.

## ✨ Key Features

- Historical e-commerce clickstream analysis.
- Simulated real-time event generation using Apache Kafka.
- Stream processing using Spark Structured Streaming.
- Delta Lake storage for processed events.
- Interactive analytics dashboard built with Streamlit and Plotly.
- Platform, customer, product and traffic analytics.
- Real-time event monitoring.
- Data quality checks and Airflow workflow orchestration.
- Pipeline health monitoring.

## 📊 Analytics Dashboard

The dashboard provides:

- Executive Overview
- Platform Analytics
- Customer Intelligence
- Product Intelligence
- Traffic Intelligence
- Live Streaming Monitor
- Data Quality & Pipeline Monitoring
- Pipeline Health Monitor

## 📁 Project Structure

```text
smart-retail/
│
├── airflow/          # Airflow DAGs and workflows
├── dashboard/        # Streamlit and Plotly dashboard
├── data/             # Data storage and documentation
├── docs/             # Project documentation
├── kafka/            # Kafka producer
├── spark/             # Spark streaming consumer
├── reports/          # Data quality reports
├── requirements.txt  # Python dependencies
├── .gitignore
└── README.md
```

## 🎯 Project Objectives

- Understand customer shopping and browsing behaviour.
- Analyse e-commerce conversion and revenue patterns.
- Demonstrate simulated real-time data ingestion.
- Process streaming events using Apache Spark.
- Store processed events using Delta Lake.
- Automate data quality validation using Apache Airflow.
- Present business insights through an interactive dashboard.

## ⚠️ Data Note

The real-time pipeline replays historical e-commerce session records to simulate incoming customer activity. It demonstrates streaming architecture and processing; it does not ingest actual live customer transactions.

## 👩‍💻 Project Status

The core streaming pipeline, historical analytics, interactive dashboard and Airflow data quality workflow have been implemented. Further work focuses on project refinement, documentation, validation and GitHub deployment.
