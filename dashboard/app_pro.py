from pathlib import Path
from datetime import datetime, timezone
import json
import socket
import uuid

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# =========================================================
# SMART RETAIL | E-COMMERCE BIG DATA INTELLIGENCE
# =========================================================

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "dashboard" / "data"

st.set_page_config(
    page_title="Smart Retail | E-commerce Intelligence",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Streamlit Cloud mode is enabled through app Secrets.
try:
    IS_CLOUD = str(st.secrets.get("SMART_RETAIL_CLOUD", "false")).lower() == "true"
except Exception:
    IS_CLOUD = False

# ---------------- DESIGN ----------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@500;600;700;800&display=swap');

:root {
    --navy:#14283F;
    --blue:#3268D5;
    --teal:#159A91;
    --ink:#1C2E43;
    --muted:#475569;
    --bg:#F3F6FA;
    --line:#E2E8F0;
}

html, body, [class*="css"] {
    font-family:'DM Sans',sans-serif;
    color:var(--ink);
}
.stApp {background:var(--bg);}
.block-container {
    max-width:1550px;
    padding-top:1.6rem;
    padding-bottom:3rem;
}
[data-testid="stSidebar"] {
    background:#14283F;
    border-right:1px solid #263D55;
}
[data-testid="stSidebar"] * {color:#EAF1F8 !important;}
[data-testid="stSidebar"] [data-testid="stRadio"] label {
    padding:11px 12px;
    border-radius:8px;
    font-weight:600;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background:#29425D;
}
[data-testid="stSidebar"] hr {border-color:#344B63;}

h1,h2,h3,h4 {
    font-family:'Manrope',sans-serif !important;
    color:#1C2E43 !important;
    font-weight:800 !important;
}
[data-testid="stMetric"] {
    background:white;
    border:1px solid #E2E8F0;
    border-radius:13px;
    padding:17px 18px;
    box-shadow:0 3px 12px rgba(20,40,63,.035);
}
[data-testid="stMetricLabel"] {
    color:#475569 !important;
    font-size:14px !important;
    font-weight:700 !important;
}
[data-testid="stMetricValue"] {
    color:#14283F !important;
    font-weight:800 !important;
}
div[data-testid="stPlotlyChart"] {
    background:white;
    border:1px solid #E2E8F0;
    border-radius:13px;
    padding:7px;
}
[data-testid="stDataFrame"] {
    border:1px solid #E2E8F0;
    border-radius:12px;
}
div.stButton > button {
    background:#3268D5;
    color:white;
    border:0;
    border-radius:8px;
    font-weight:700;
}
div.stButton > button:hover {
    background:#244FA9;
    color:white;
}
.hero {
    background:linear-gradient(110deg,#14283F,#1C4668);
    padding:29px 30px;
    border-radius:16px;
    margin-bottom:23px;
    box-shadow:0 8px 25px rgba(20,40,63,.12);
}
.eyebrow {
    color:#8BC8E7;
    font-size:11px;
    font-weight:800;
    letter-spacing:2px;
}
.hero-title {
    color:white;
    font-family:'Manrope',sans-serif;
    font-size:29px;
    font-weight:800;
    margin-top:8px;
}
.hero-sub {
    color:#D5E1EC;
    font-size:14px;
    margin-top:7px;
}
.section {
    font-family:'Manrope',sans-serif;
    font-size:18px;
    font-weight:800;
    color:#14283F;
    margin:23px 0 12px;
}
.small-note {
    color:#475569;
    font-size:13px;
}
</style>
""", unsafe_allow_html=True)


def hero(tag, title, subtitle):
    st.markdown(f"""
    <div class="hero">
      <div class="eyebrow">{tag}</div>
      <div class="hero-title">{title}</div>
      <div class="hero-sub">{subtitle}</div>
    </div>
    """, unsafe_allow_html=True)


def section(title):
    st.markdown(f'<div class="section">{title}</div>', unsafe_allow_html=True)


def csv_file(name):
    path = DATA / name
    if not path.exists():
        return pd.DataFrame()
    try:
        return pd.read_csv(path)
    except Exception:
        return pd.DataFrame()


def num(df, col):
    if col not in df.columns:
        return pd.Series([0] * len(df))
    return pd.to_numeric(df[col], errors="coerce").fillna(0)


def money(value):
    return f"${float(value):,.2f}"


def percent(value):
    return f"{float(value):.2f}%"


def chart(fig, height=350):
    fig.update_layout(
        height=height,
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(family="DM Sans", color="#334155", size=12),
        title=dict(font=dict(size=15, color="#1C2E43")),
        margin=dict(l=25, r=20, t=55, b=30),
        xaxis=dict(showgrid=False, linecolor="#E2E8F0"),
        yaxis=dict(gridcolor="#EDF1F6", zeroline=False),
        hoverlabel=dict(bgcolor="#14283F", font_color="white")
    )
    return fig


def metric_cards(items):
    cols = st.columns(len(items))
    for col, (label, value, help_text) in zip(cols, items):
        with col:
            st.metric(label, value, help=help_text)


# ---------------- DATA ----------------

monthly = csv_file("gold_monthly_performance.csv")
platform = csv_file("gold_platform_performance.csv")
customer = csv_file("gold_customer_performance.csv")
product = csv_file("gold_product_performance.csv")
traffic = csv_file("gold_traffic_performance.csv")


# ---------------- NAVIGATION ----------------

with st.sidebar:
    st.markdown("""
    <div style="padding:12px 4px 22px;">
      <div style="font-size:10px;letter-spacing:2px;color:#8BC8E7;
      font-weight:800;">DATA ENGINEERING PLATFORM</div>
      <div style="font-family:Manrope;font-size:30px;font-weight:800;
      color:white;margin-top:6px;">SMART RETAIL<span style="color:#53B8C3">.</span></div>
      <div style="font-size:10px;color:#B8C8D8;letter-spacing:1px;">
      E-COMMERCE INTELLIGENCE
      </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    page = st.radio(
        "WORKSPACE",
        [
            "Overview",
            "Live Dashboard",
            "Business Insights",
            "Pipeline Monitoring"
        ],
        label_visibility="visible",
        index=1
    )

    st.divider()
    st.markdown("**DATA PIPELINE**")

    pipeline = [
        ("01  KAFKA", "Event ingestion"),
        ("02  SPARK", "Structured Streaming"),
        ("03  DELTA LAKE", "Processed storage"),
        ("04  SMART RETAIL", "Analytics dashboard"),
        ("05  AIRFLOW", "Data quality DAG active")
    ]

    for name, detail in pipeline:
        st.markdown(
            f"<div style='padding:8px 0;border-bottom:1px solid #344B63;'>"
            f"<div style='font-weight:800;font-size:11px;'>{name}</div>"
            f"<div style='font-size:10px;color:#B8C8D8;'>{detail}</div></div>",
            unsafe_allow_html=True
        )

    st.markdown("""
    <div style="font-size:10px;color:#91A7BC;margin-top:22px;">
    E-COMMERCE CLICKSTREAM ANALYTICS<br>
    BIG DATA PORTFOLIO PROJECT
    </div>
    """, unsafe_allow_html=True)


# =========================================================
# EXECUTIVE OVERVIEW
# =========================================================

if page == "Overview":

    hero(
        "EXECUTIVE DASHBOARD / 01",
        "E-commerce Intelligence Overview",
        "Historical clickstream analytics and a real-time Big Data processing platform."
    )

    if not monthly.empty:
        r = monthly.iloc[0]
        metric_cards([
            ("Analysed sessions", f"{int(float(r.get('total_sessions',0))):,}", "Historical analytical sample"),
            ("Purchase sessions", f"{int(float(r.get('purchase_sessions',0))):,}", "Sessions with purchases"),
            ("Conversion rate", percent(r.get("conversion_rate_pct",0)), "Historical sample conversion"),
            ("Revenue", money(r.get("total_revenue_usd",0)), "Historical sample revenue")
        ])
    else:
        st.warning("Historical monthly performance data is unavailable.")

    section("E-COMMERCE PLATFORM PERFORMANCE")

    if not platform.empty:
        left, right = st.columns(2)

        p = platform.copy()
        p["Sessions"] = num(p, "total_sessions")
        p["Revenue"] = num(p, "total_revenue_usd")

        with left:
            fig = px.bar(
                p.sort_values("Sessions"),
                x="Sessions", y="platform",
                orientation="h",
                color="Sessions",
                color_continuous_scale="Blues",
                title="Session volume by platform"
            )
            st.plotly_chart(chart(fig), width="stretch")

        with right:
            fig = px.pie(
                p, names="platform", values="Revenue",
                hole=.62,
                title="Revenue contribution",
                color_discrete_sequence=[
                    "#3268D5","#159A91","#D99018","#7589A5","#947DB9"
                ]
            )
            st.plotly_chart(chart(fig), width="stretch")

        st.dataframe(platform, width="stretch", hide_index=True)

    section("BIG DATA PROCESSING ARCHITECTURE")

    st.markdown("""
    <div style="background:white;border:1px solid #E2E8F0;
    border-radius:14px;padding:25px 12px;">
    <div style="display:flex;justify-content:space-around;
    align-items:center;flex-wrap:wrap;gap:15px;text-align:center;">
      <div><b style="color:#3268D5;">KAFKA</b><br><small>Ingestion</small></div>
      <b style="color:#94A3B8;font-size:22px;">→</b>
      <div><b style="color:#159A91;">SPARK</b><br><small>Stream processing</small></div>
      <b style="color:#94A3B8;font-size:22px;">→</b>
      <div><b style="color:#16845B;">DELTA LAKE</b><br><small>Data storage</small></div>
      <b style="color:#94A3B8;font-size:22px;">→</b>
      <div><b style="color:#D99018;">SMART RETAIL</b><br><small>Intelligence</small></div>
    </div></div>
    """, unsafe_allow_html=True)

    st.caption(
        "Historical dashboard metrics use a balanced 100,000-session sample "
        "spanning January–December 2024, drawn from 2,885,525 available 2024 sessions."
    )


# =========================================================
# HISTORICAL ANALYTICS PAGES
# =========================================================

def dimension_dashboard(title, description, df, category):
    hero("HISTORICAL ANALYTICS", title, description)

    if df.empty:
        st.warning("The required Gold CSV file is missing.")
        return

    sessions = num(df, "total_sessions").sum()
    purchases = num(df, "purchase_sessions").sum()
    revenue = num(df, "total_revenue_usd").sum()

    metric_cards([
        ("Sessions", f"{sessions:,.0f}", "Displayed categories"),
        ("Purchase sessions", f"{purchases:,.0f}", "Displayed categories"),
        ("Revenue", money(revenue), "Displayed categories")
    ])

    work = df.copy()
    work["Sessions"] = num(work, "total_sessions")
    work["Revenue"] = num(work, "total_revenue_usd")
    work["Conversion"] = num(work, "conversion_rate_pct")

    left, right = st.columns(2)

    with left:
        fig = px.bar(
            work.sort_values("Sessions"),
            x="Sessions", y=category, orientation="h",
            color="Sessions", color_continuous_scale="Blues",
            title="Sessions by category"
        )
        st.plotly_chart(chart(fig), width="stretch")

    with right:
        fig = px.bar(
            work.sort_values("Revenue"),
            x="Revenue", y=category, orientation="h",
            color="Revenue", color_continuous_scale="Teal",
            title="Revenue by category"
        )
        st.plotly_chart(chart(fig), width="stretch")

    fig = px.bar(
        work.sort_values("Conversion", ascending=False),
        x=category, y="Conversion",
        color="Conversion", color_continuous_scale="Blues",
        title="Conversion rate comparison"
    )
    st.plotly_chart(chart(fig), width="stretch")

    section("DETAILED DATA")
    st.dataframe(df, width="stretch", hide_index=True)


if page == "Platform Analytics":
    dimension_dashboard(
        "Platform Performance",
        "Compare engagement, purchase outcomes and revenue across e-commerce platforms.",
        platform, "platform"
    )

if page == "Customer Analytics":
    dimension_dashboard(
        "Customer Behaviour",
        "Explore customer segments, archetypes and purchasing patterns.",
        customer, "customer_segment"
    )

if page == "Product Analytics":
    dimension_dashboard(
        "Product Performance",
        "Analyse category performance and product revenue contribution.",
        product, "product_category_l1"
    )

if page == "Traffic Analytics":
    dimension_dashboard(
        "Acquisition Channel Analytics",
        "Understand how acquisition sources contribute to engagement and purchases.",
        traffic, "traffic_source"
    )



# =========================================================

# =========================================================
# PIPELINE HEALTH MONITOR
# =========================================================

if page == "Pipeline Monitoring":

    hero(
        "SYSTEM OPERATIONS / 08",
        "Pipeline Health Monitor",
        "Monitor service availability, streaming processes and storage health."
    )

    def check_port(port):
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=1.5):
                return True
        except OSError:
            return False

    def check_process(script_name):
        proc_dir = Path("/proc")

        for cmdline in proc_dir.glob("[0-9]*/cmdline"):
            try:
                command = cmdline.read_bytes().replace(b"\x00", b" ").decode(
                    "utf-8", errors="ignore"
                )
                if script_name in command:
                    return True
            except (OSError, PermissionError):
                continue

        return False

    @st.fragment(run_every="10s")
    def render_pipeline_health():

        kafka_ok = check_port(9092)
        producer_ok = check_process("kafka/producer.py")
        spark_ok = check_process("spark/consumer_realtime.py")
        airflow_ok = check_port(8080)

        dashboard_port = next(
            (port for port in [8501, 8503, 8502] if check_port(port)),
            None
        )
        dashboard_ok = dashboard_port is not None

        delta_dir = ROOT / "data" / "realtime" / "events_delta"
        parquet_files = list(delta_dir.glob("*.parquet")) if delta_dir.exists() else []
        delta_ok = len(parquet_files) > 0

        last_write = "No Parquet files found"

        if parquet_files:
            latest_file = max(parquet_files, key=lambda p: p.stat().st_mtime)
            modified = datetime.fromtimestamp(
                latest_file.stat().st_mtime, timezone.utc
            )
            last_write = modified.strftime("%Y-%m-%d %H:%M:%S UTC")

        report_path = ROOT / "reports" / "airflow_data_quality_report.json"
        report_ok = report_path.exists()

        checks = [
            ("Kafka Broker", kafka_ok, "Port 9092 reachable" if kafka_ok else "Port 9092 unavailable"),
            ("Kafka Producer", producer_ok, "Producer process detected" if producer_ok else "Producer process not detected"),
            ("Spark Streaming", spark_ok, "Spark consumer process detected" if spark_ok else "Spark consumer process not detected"),
            ("Delta Lake", delta_ok, f"{len(parquet_files)} Parquet data files available" if delta_ok else "No Parquet data files found"),
            ("Airflow", airflow_ok, "Web interface reachable on port 8080" if airflow_ok else "Airflow web interface unavailable"),
            ("Streamlit Dashboard", dashboard_ok, f"Dashboard reachable on port {dashboard_port}" if dashboard_ok else "Dashboard port unavailable"),
            ("Airflow Quality Report", report_ok, "Quality report available" if report_ok else "Quality report not generated"),
        ]

        online_count = sum(1 for _, ok, _ in checks if ok)
        total_count = len(checks)

        st.markdown("### Infrastructure status")

        a, b, c = st.columns(3)
        a.metric("Components Available", f"{online_count}/{total_count}")
        b.metric("Components Unavailable", total_count - online_count)
        c.metric("Delta Parquet Files", len(parquet_files))

        st.progress(online_count / total_count)

        if online_count == total_count:
            st.success("All monitored components are available.")
        else:
            st.warning(
                f"{total_count - online_count} component(s) need attention. "
                "Check the details below."
            )

        st.divider()
        st.markdown("### Component health checks")

        health_df = pd.DataFrame([
            {
                "Component": name,
                "Status": "ONLINE" if ok else "OFFLINE",
                "Details": details
            }
            for name, ok, details in checks
        ])

        st.dataframe(
            health_df,
            width="stretch",
            hide_index=True
        )

        st.markdown("### Streaming storage")

        left, right = st.columns(2)

        left.metric("Parquet Files", len(parquet_files))
        right.metric("Latest Delta Write", last_write)

        st.caption(
            "Checks refresh automatically every 10 seconds. "
            "Delta availability indicates stored data, not proof of active writes."
        )

    if IS_CLOUD:
        st.info(
            "This is the public cloud dashboard. Kafka, Spark, Delta Lake, "
            "and Airflow run in the local demonstration environment and are "
            "not connected to this hosted instance."
        )
        st.metric("Hosted dashboard", "ONLINE")
        st.caption(
            "Historical Gold datasets are available here. "
            "Run the local environment to demonstrate infrastructure health."
        )
    else:
        render_pipeline_health()


# AIRFLOW DATA QUALITY MONITOR
# =========================================================

if page == "Pipeline Monitoring":

    hero(
        "PIPELINE OPERATIONS / 07",
        "Data Quality & Pipeline Monitoring",
        "Monitor Airflow orchestration and validate the historical Gold datasets."
    )

    report_path = "reports/airflow_data_quality_report.json"

    try:
        with open(report_path, "r", encoding="utf-8") as report_file:
            quality_report = json.load(report_file)

        results_df = pd.DataFrame(quality_report["results"])

        total_datasets = quality_report["datasets_checked"]
        total_records = quality_report["total_records"]
        duplicate_records = int(results_df["duplicate_records"].sum())
        invalid_records = int(results_df["invalid_records"].sum())

        status = quality_report["overall_status"]

        st.markdown("### Pipeline execution summary")

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Pipeline Status", status)
        c2.metric("Datasets Validated", total_datasets)
        c3.metric("Records Checked", f"{total_records:,}")
        c4.metric("Quality Issues", duplicate_records + invalid_records)

        st.caption(
            "Last report generated (UTC): "
            + quality_report.get("generated_at_utc", "Not available")
        )

        st.divider()

        st.markdown("### Dataset validation results")

        display_df = results_df.rename(columns={
            "file": "Dataset",
            "records": "Records",
            "duplicate_records": "Duplicates",
            "invalid_records": "Invalid Records",
            "status": "Validation Status"
        })

        st.dataframe(
            display_df,
            width="stretch",
            hide_index=True
        )

        st.markdown("### Records processed by dataset")

        records_fig = px.bar(
            results_df,
            x="file",
            y="records",
            color="status",
            text="records",
            title="Gold Dataset Record Counts",
            color_discrete_map={
                "PASS": "#16845B",
                "FAIL": "#D64545"
            }
        )

        records_fig.update_layout(
            template="plotly_white",
            height=380,
            xaxis_title="Gold Dataset",
            yaxis_title="Records",
            font=dict(color="#172B43"),
            margin=dict(l=20, r=20, t=60, b=100)
        )

        st.plotly_chart(records_fig, width="stretch")

        st.markdown("### Data quality issue analysis")

        issues_df = results_df.melt(
            id_vars=["file"],
            value_vars=["duplicate_records", "invalid_records"],
            var_name="Issue Type",
            value_name="Issue Count"
        )

        issues_fig = px.bar(
            issues_df,
            x="file",
            y="Issue Count",
            color="Issue Type",
            barmode="group",
            title="Duplicate and Invalid Records"
        )

        issues_fig.update_layout(
            template="plotly_white",
            height=350,
            font=dict(color="#172B43"),
            margin=dict(l=20, r=20, t=60, b=100)
        )

        st.plotly_chart(issues_fig, width="stretch")

        st.success(
            f"Airflow report loaded successfully. "
            f"{total_datasets} datasets and {total_records:,} records checked."
        )

    except FileNotFoundError:
        st.info(
            "The Airflow quality report is generated by the local pipeline "
            "and is not included in the public dashboard deployment. "
            "Run the Airflow DAG locally to generate and view this report."
        )

    except Exception as exc:
        st.error("Unable to load the Airflow quality report.")
        st.exception(exc)


# =========================================================
# LIVE KAFKA MONITOR
# =========================================================

if page == "Live Dashboard":

    hero(
        "REAL-TIME OPERATIONS / 06",
        "Live Streaming Monitor",
        "Continuous Kafka events, real-time retail analytics and Spark processing."
    )

    # Each browser session gets its own Kafka consumer.
    import uuid

    if "smart_retail_events" not in st.session_state:
        st.session_state.smart_retail_events = []

    if "smart_retail_total" not in st.session_state:
        st.session_state.smart_retail_total = 0

    if "smart_retail_start" not in st.session_state:
        st.session_state.smart_retail_start = datetime.now(timezone.utc)

    if "smart_retail_last_received" not in st.session_state:
        st.session_state.smart_retail_last_received = None

    if "smart_retail_consumer" not in st.session_state:
        st.session_state.smart_retail_consumer = None

    if "smart_retail_new_count" not in st.session_state:
        st.session_state.smart_retail_new_count = 0

    def get_kafka_consumer():
        consumer = st.session_state.smart_retail_consumer

        if consumer is None:
            from kafka import KafkaConsumer
            consumer = KafkaConsumer(
                "ecommerce-sessions-realtime",
                bootstrap_servers=["localhost:9092"],
                group_id="smart-retail-dashboard-" + uuid.uuid4().hex[:10],
                auto_offset_reset="latest",
                enable_auto_commit=False,
                request_timeout_ms=5000,
                bootstrap_timeout_ms=5000,
                value_deserializer=lambda x: json.loads(x.decode("utf-8"))
            )
            st.session_state.smart_retail_consumer = consumer

        return consumer

    @st.fragment(run_every="1s")
    def live_monitor():
        incoming = []

        try:
            consumer = get_kafka_consumer()
            batches = consumer.poll(timeout_ms=300, max_records=500)

            for records in batches.values():
                for record in records:
                    event = record.value
                    if not isinstance(event, dict):
                        continue

                    event["_received_at"] = datetime.now(timezone.utc)
                    event["_partition"] = record.partition
                    event["_offset"] = record.offset
                    incoming.append(event)

        except Exception as exc:
            consumer = st.session_state.get("smart_retail_consumer")
            if consumer is not None:
                try:
                    consumer.close(autocommit=False)
                except Exception:
                    pass

            st.session_state.smart_retail_consumer = None
            st.error("Kafka connection or message-reading error.")
            st.code(str(exc))
            st.info("Check that the Kafka broker is running on localhost:9092.")
            return

        if incoming:
            st.session_state.smart_retail_events = (
                incoming + st.session_state.smart_retail_events
            )[:1000]
            st.session_state.smart_retail_total += len(incoming)
            st.session_state.smart_retail_last_received = datetime.now(timezone.utc)

        st.session_state.smart_retail_new_count = len(incoming)

        events = st.session_state.smart_retail_events
        if not events:
            st.markdown("### Waiting for the first Kafka events")
            st.info("The monitor is connected and polling the Kafka topic.")
            metric_cards([
                ("Events received", "0", "This dashboard session"),
                ("Events in last 60 sec", "0", "Rolling activity"),
                ("Purchases", "0", "Current retained event window"),
                ("Revenue", "$0.00", "Current retained event window")
            ])
            return

        df = pd.DataFrame(events)
        df["_received_at"] = pd.to_datetime(
            df["_received_at"], utc=True, errors="coerce"
        )
        df = df.dropna(subset=["_received_at"])

        now = datetime.now(timezone.utc)
        recent = df[df["_received_at"] >= pd.Timestamp(now) - pd.Timedelta(seconds=60)]
        recent_5m = df[df["_received_at"] >= pd.Timestamp(now) - pd.Timedelta(minutes=5)]

        last = st.session_state.smart_retail_last_received
        seconds_old = (now - last).total_seconds() if last else None
        live = seconds_old is not None and seconds_old < 10

        status = "LIVE · RECEIVING EVENTS" if live else "CONNECTED · WAITING"
        status_color = "#16845B" if live else "#D99018"

        st.markdown(
            f"""
            <div style="background:white;border:1px solid #E2E8F0;
            border-radius:13px;padding:17px 20px;margin-bottom:17px;
            display:flex;justify-content:space-between;align-items:center;
            flex-wrap:wrap;gap:10px;">
              <div>
                <div style="font-size:10px;color:#64748B;font-weight:800;
                letter-spacing:1.4px;">LIVE KAFKA TOPIC</div>
                <div style="font-size:17px;font-weight:800;color:#14283F;
                margin-top:4px;">ecommerce-sessions-realtime</div>
                <div style="font-size:11px;color:#64748B;">
                Broker · localhost:9092 · Refresh · 1 second</div>
              </div>
              <div style="background:{status_color};color:white;
              padding:10px 15px;border-radius:30px;font-size:11px;
              font-weight:800;">● {status}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

        types = df.get("event_type", pd.Series("", index=df.index)).astype(str)
        recent_types = recent.get(
            "event_type", pd.Series("", index=recent.index)
        ).astype(str)

        views = int((types == "product_view").sum())
        carts = int((types == "add_to_cart").sum())
        purchases = int((types == "purchase").sum())

        recent_views = int((recent_types == "product_view").sum())
        recent_carts = int((recent_types == "add_to_cart").sum())
        recent_purchases = int((recent_types == "purchase").sum())

        revenue_values = pd.to_numeric(
            df.get("revenue", pd.Series(0, index=df.index)),
            errors="coerce"
        ).fillna(0)

        purchase_mask = types == "purchase"
        revenue = float(revenue_values[purchase_mask].sum())

        recent_purchase_mask = recent_types == "purchase"
        recent_revenue_values = pd.to_numeric(
            recent.get("revenue", pd.Series(0, index=recent.index)),
            errors="coerce"
        ).fillna(0)
        recent_revenue = float(
            recent_revenue_values[recent_purchase_mask].sum()
        )

        sessions = (
            int(df["session_id"].nunique())
            if "session_id" in df.columns else 0
        )

        rolling_rate = len(recent)
        average_rate = (
            st.session_state.smart_retail_total
            / max((now - st.session_state.smart_retail_start).total_seconds(), 1)
            * 60
        )

        st.markdown("### Live performance")
        metric_cards([
            ("Total events received", f"{st.session_state.smart_retail_total:,}",
             "All events received in this dashboard session"),
            ("Events / minute", f"{rolling_rate:,}",
             "Rolling 60-second event count"),
            ("Purchases", f"{recent_purchases:,}",
             "Purchase events in the last 60 seconds"),
            ("Revenue", money(recent_revenue),
             "Purchase revenue in the last 60 seconds")
        ])

        with st.expander("Additional live metrics", expanded=False):
            metric_cards([
                ("Product views", f"{recent_views:,}", "Last 60 seconds"),
                ("Add to cart", f"{recent_carts:,}", "Last 60 seconds"),
                ("Unique sessions", f"{sessions:,}", "Retained event window"),
                ("Average events / min", f"{average_rate:.1f}",
                 "Average since this monitor started")
            ])

        if incoming:
            st.success(f"{len(incoming)} new event(s) received in this refresh.")
        else:
            st.caption("No new message in this polling cycle. The monitor continues refreshing.")

        # Rolling event velocity
        section("LIVE EVENT VELOCITY · LAST 60 SECONDS")

        timeline = df.copy()
        timeline["_bucket"] = timeline["_received_at"].dt.floor("5s")
        velocity = timeline.groupby("_bucket").size().rename("Events")

        bucket_end = pd.Timestamp(now).floor("5s")
        bucket_index = pd.date_range(
            end=bucket_end, periods=12, freq="5s", tz="UTC"
        )
        velocity = velocity.reindex(bucket_index, fill_value=0)
        velocity_df = velocity.rename_axis("Time").reset_index()

        fig = px.area(
            velocity_df, x="Time", y="Events",
            title="Incoming events · refreshed every second"
        )
        fig.update_traces(
            line_color="#3268D5",
            fillcolor="rgba(50,104,213,0.13)"
        )
        st.plotly_chart(chart(fig, 330), width="stretch")

        with st.expander("Detailed live analytics and business insights", expanded=False):
            # Event and platform mix
            section("CUSTOMER ACTIVITY & PLATFORM MIX")
            left, right = st.columns(2)

            with left:
                event_counts = (
                    recent_types.value_counts()
                    .rename_axis("Event type")
                    .reset_index(name="Events")
                )
                if not event_counts.empty:
                    fig = px.bar(
                        event_counts, x="Event type", y="Events",
                        color="Event type",
                        color_discrete_map={
                            "product_view": "#3268D5",
                            "add_to_cart": "#D99018",
                            "purchase": "#159A91"
                        },
                        title="Event mix · last 60 seconds"
                    )
                    fig.update_layout(showlegend=False)
                    st.plotly_chart(chart(fig, 320), width="stretch")
                else:
                    st.info("Event activity will appear here.")

            with right:
                if "platform" in recent.columns and not recent.empty:
                    platform_counts = (
                        recent["platform"].fillna("Unknown").value_counts()
                        .rename_axis("Platform")
                        .reset_index(name="Events")
                    )
                    fig = px.pie(
                        platform_counts, names="Platform", values="Events",
                        hole=0.58, title="Platform traffic · last 60 seconds",
                        color_discrete_sequence=[
                            "#3268D5", "#159A91", "#D99018", "#7589A5", "#947DB9"
                        ]
                    )
                    st.plotly_chart(chart(fig, 320), width="stretch")

            # Revenue by time interval
            section("LIVE REVENUE TREND")

            purchase_events = df[types == "purchase"].copy()
            if not purchase_events.empty and "revenue" in purchase_events.columns:
                purchase_events["revenue"] = pd.to_numeric(
                    purchase_events["revenue"], errors="coerce"
                ).fillna(0)
                purchase_events["_interval"] = (
                    purchase_events["_received_at"].dt.floor("10s")
                )
                revenue_trend = (
                    purchase_events.groupby("_interval")["revenue"]
                    .sum().reset_index()
                )
                fig = px.bar(
                    revenue_trend, x="_interval", y="revenue",
                    title="Purchase revenue · 10-second intervals"
                )
                fig.update_traces(marker_color="#159A91")
                fig.update_layout(yaxis_title="Revenue")
                st.plotly_chart(chart(fig, 320), width="stretch")
            else:
                st.info("Revenue activity will appear when purchase events arrive.")

            # Dynamic business interpretation
            section("LIVE BUSINESS ANALYSIS")

            insight_left, insight_right = st.columns(2)

            with insight_left:
                if recent_views:
                    cart_view = recent_carts / recent_views * 100
                    st.metric("Cart events vs view events", f"{cart_view:.1f}%")
                    st.caption(
                        f"{recent_carts:,} cart events compared with "
                        f"{recent_views:,} product views in the last minute. "
                        "This is an event-count ratio, not session conversion."
                    )
                else:
                    st.metric("Cart events vs view events", "N/A")
                    st.caption("Waiting for product-view activity.")

            with insight_right:
                if recent_purchases:
                    avg_value = recent_revenue / recent_purchases
                    st.metric("Average revenue per purchase event", money(avg_value))
                    st.caption(
                        f"Based on {recent_purchases:,} purchase events "
                        "received during the last minute."
                    )
                else:
                    st.metric("Average revenue per purchase event", "N/A")
                    st.caption("No purchase events received in the last minute.")

            if not recent.empty:
                if "platform" in recent.columns:
                    top_platform = recent["platform"].fillna("Unknown").value_counts()
                    if not top_platform.empty:
                        st.info(
                            f"**Traffic leader:** {top_platform.index[0]} currently "
                            f"has the most events in the last minute "
                            f"({int(top_platform.iloc[0]):,}). This measures event "
                            "volume, not platform conversion or profitability."
                        )

                if recent_purchases:
                    st.success(
                        f"**Sales activity:** {recent_purchases:,} purchase event(s) "
                        f"and {money(recent_revenue)} in purchase revenue were "
                        "received in the last 60 seconds."
                    )
                elif recent_carts:
                    st.warning(
                        "**Checkout watch:** Cart activity is present, but no "
                        "purchase event was received in the last 60 seconds."
                    )
                else:
                    st.info(
                        "**Engagement watch:** The current window has no cart or "
                        "purchase events yet. Continue monitoring as traffic arrives."
                    )

        # Latest records
        section("LATEST KAFKA EVENTS")

        columns = [
            "_received_at", "event_type", "session_id", "user_id",
            "platform", "device_type", "traffic_source", "revenue",
            "_partition", "_offset"
        ]
        columns = [c for c in columns if c in df.columns]
        display = df[columns].head(30).copy()

        if "_received_at" in display.columns:
            display["_received_at"] = display["_received_at"].dt.strftime(
                "%H:%M:%S UTC"
            )

        st.dataframe(
            display, width="stretch", hide_index=True, height=390
        )

        st.caption(
            "Live figures use events received during this dashboard session. "
            "The producer continuously replays simulated historical clickstream "
            "records; this is not actual live customer traffic."
        )

    if IS_CLOUD:
        st.info(
            "Live Kafka streaming is available in the local demonstration "
            "environment. This public dashboard displays historical "
            "clickstream analytics; it is not connected to your local Kafka broker."
        )
        st.markdown("### Local streaming architecture")
        st.code(
            "Kafka Producer → Kafka Broker → Spark Structured Streaming "
            "→ Delta Lake",
            language="text"
        )
        st.caption(
            "The producer replays simulated historical clickstream events. "
            "Start the local pipeline to demonstrate incoming events."
        )
    else:
        live_monitor()

        # SPARK-PROCESSED RETAIL ANALYTICS
        @st.fragment(run_every="10s")
        def spark_processed_analytics():
            import pyarrow.parquet as pq

            section("SPARK PROCESSING & RETAIL INSIGHTS")
            st.caption(
                "Processed streaming events from Spark Structured Streaming. "
                "Metrics below use the latest 60 committed Delta Lake data files."
            )

            parquet_dir = ROOT / "data" / "realtime" / "events_delta"
            files = (
                sorted(
                    parquet_dir.glob("*.parquet"),
                    key=lambda path: path.stat().st_mtime,
                    reverse=True
                )[:60]
                if parquet_dir.exists() else []
            )

            if not files:
                st.warning("No Spark-processed Parquet files are available yet.")
                return

            try:
                processed = pq.read_table(
                    [str(path) for path in files]
                ).to_pandas()

                if processed.empty:
                    st.info("Waiting for Spark to process incoming events.")
                    return

                if "processed_at" in processed.columns:
                    processed["processed_at"] = pd.to_datetime(
                        processed["processed_at"], errors="coerce", utc=True
                    )
                    processed = processed.sort_values(
                        "processed_at", ascending=False
                    )

                event_types = processed.get(
                    "event_type", pd.Series(dtype=str)
                ).astype(str)

                views = int((event_types == "product_view").sum())
                carts = int((event_types == "add_to_cart").sum())
                purchases = int((event_types == "purchase").sum())

                purchase_rows = processed[event_types == "purchase"].copy()
                revenue = (
                    pd.to_numeric(
                        purchase_rows["revenue"], errors="coerce"
                    ).fillna(0).sum()
                    if "revenue" in purchase_rows.columns else 0
                )

                sessions = (
                    processed["session_id"].nunique()
                    if "session_id" in processed.columns else 0
                )

                conversion = purchases / sessions * 100 if sessions else 0

                metric_cards([
                    ("Spark-processed events", f"{len(processed):,}", "Latest 60 output files"),
                    ("Product views", f"{views:,}", "Processed events"),
                    ("Add to cart", f"{carts:,}", "Processed events"),
                    ("Purchases", f"{purchases:,}", "Processed events")
                ])

                metric_cards([
                    ("Purchase revenue", money(revenue), "Processed purchase events"),
                    ("Unique sessions", f"{sessions:,}", "Recent processed window"),
                    ("Purchase/session ratio", percent(conversion), "Indicative event-window ratio"),
                    ("Delta data files read", f"{len(files):,}", "Most recent committed files")
                ])

                st.caption(
                    "Conversion is an indicative event-window ratio, not a "
                    "session-level funnel conversion rate."
                )

                # Dynamic business insights from the processed event window
                section("BUSINESS INSIGHTS & RECOMMENDATIONS")

                insights = []

                if purchases:
                    avg_order_value = revenue / purchases
                    insights.append(
                        f"**Purchase value:** {purchases:,} purchase events "
                        f"generated {money(revenue)} in recorded revenue. "
                        f"Average revenue per purchase event: "
                        f"{money(avg_order_value)}."
                    )
                else:
                    insights.append(
                        "**Purchase activity:** No purchase events appear in "
                        "this processed window. Continue monitoring before "
                        "drawing conclusions about sales performance."
                    )

                if views:
                    cart_view_ratio = carts / views * 100
                    insights.append(
                        f"**Shopping engagement:** Cart events equal "
                        f"{cart_view_ratio:.1f}% of product-view events "
                        f"({carts:,} cart events vs {views:,} views). "
                        "This is an event-count comparison, not a "
                        "session-level conversion rate."
                    )

                if not purchase_rows.empty and "platform" in purchase_rows.columns:
                    platform_sales = (
                        purchase_rows["platform"].fillna("Unknown")
                        .value_counts()
                    )
                    top_platform = platform_sales.index[0]
                    insights.append(
                        f"**Platform activity:** {top_platform} has the "
                        f"highest purchase-event count in this window "
                        f"({int(platform_sales.iloc[0]):,}). Compare this "
                        "with platform traffic volume before judging "
                        "relative performance."
                    )

                if carts and not purchases:
                    insights.append(
                        "**Suggested action:** Review checkout performance "
                        "and continue observing incoming purchase events. "
                        "The current event window alone cannot establish "
                        "cart abandonment."
                    )
                elif purchases and views:
                    insights.append(
                        "**Suggested action:** Compare platform-level "
                        "purchase activity with traffic and cart events "
                        "to identify where deeper investigation may help."
                    )

                for insight in insights:
                    st.markdown(f"- {insight}")

                left, right = st.columns(2)

                with left:
                    counts = (
                        event_types.value_counts()
                        .rename_axis("Event type")
                        .reset_index(name="Processed events")
                    )
                    fig = px.bar(
                        counts,
                        x="Event type",
                        y="Processed events",
                        color="Event type",
                        title="Spark-processed event distribution",
                        color_discrete_map={
                            "product_view": "#3268D5",
                            "add_to_cart": "#D99018",
                            "purchase": "#159A91"
                        }
                    )
                    fig.update_layout(showlegend=False)
                    st.plotly_chart(chart(fig, 320), width="stretch")

                with right:
                    if "platform" in processed.columns:
                        platform_counts = (
                            processed["platform"].fillna("Unknown")
                            .value_counts()
                            .rename_axis("Platform")
                            .reset_index(name="Processed events")
                        )
                        fig = px.pie(
                            platform_counts,
                            names="Platform",
                            values="Processed events",
                            hole=0.58,
                            title="Processed events by platform"
                        )
                        st.plotly_chart(chart(fig, 320), width="stretch")

                if "processed_at" in processed.columns:
                    timeline = processed.dropna(
                        subset=["processed_at"]
                    ).copy()

                    if not timeline.empty:
                        timeline["_minute"] = timeline[
                            "processed_at"
                        ].dt.floor("min")

                        timeline = (
                            timeline.groupby("_minute")
                            .size()
                            .reset_index(name="Processed events")
                        )

                        fig = px.line(
                            timeline,
                            x="_minute",
                            y="Processed events",
                            markers=True,
                            title="Spark processing activity by minute"
                        )
                        st.plotly_chart(chart(fig, 320), width="stretch")

                        latest_time = processed["processed_at"].max()
                        if pd.notna(latest_time):
                            st.caption(
                                "Latest Spark processing timestamp (UTC): "
                                + latest_time.strftime("%Y-%m-%d %H:%M:%S")
                            )

                section("LATEST SPARK-PROCESSED RECORDS")
                display_columns = [
                    "processed_at", "event_type", "session_id",
                    "platform", "device_type", "traffic_source", "revenue"
                ]
                display_columns = [
                    col for col in display_columns if col in processed.columns
                ]
                st.dataframe(
                    processed[display_columns].head(25),
                    width="stretch",
                    hide_index=True
                )

                st.caption(
                    "The producer replays simulated historical 2024 clickstream "
                    "data. These are processed demonstration events, not actual "
                    "live customer transactions."
                )

            except Exception as exc:
                st.error("Unable to read Spark-processed Delta Lake data.")
                st.code(str(exc))

        spark_processed_analytics()



# =========================================================
# BUSINESS INSIGHTS
# =========================================================

if page == "Business Insights":

    hero(
        "BUSINESS INTELLIGENCE / 04",
        "Business Insights",
        "Key findings and business opportunities identified from historical e-commerce data."
    )

    if platform.empty:
        st.warning("Historical platform data is unavailable.")
    else:
        p = platform.copy()
        p["Sessions"] = num(p, "total_sessions")
        p["Purchases"] = num(p, "purchase_sessions")
        p["Revenue"] = num(p, "total_revenue_usd")
        p["Conversion"] = num(p, "conversion_rate_pct")

        total_sessions = p["Sessions"].sum()
        total_purchases = p["Purchases"].sum()
        total_revenue = p["Revenue"].sum()

        overall_conversion = (
            total_purchases / total_sessions * 100
            if total_sessions else 0
        )

        metric_cards([
            ("Total sessions", f"{total_sessions:,.0f}", "Historical dataset"),
            ("Purchase sessions", f"{total_purchases:,.0f}", "Historical dataset"),
            ("Revenue", money(total_revenue), "Recorded revenue"),
            ("Overall conversion", f"{overall_conversion:.2f}%", "Purchase sessions / sessions")
        ])

        st.divider()
        st.markdown("### Business Performance Intelligence")
        st.caption("Revenue distribution, platform efficiency and customer purchasing behaviour.")

        navy = "#14283F"
        blue = "#3268D5"
        teal = "#159A91"
        muted = "#64748B"

        col1, col2 = st.columns(2)

        with col1:
            revenue_fig = px.pie(
                p[p["Revenue"] > 0],
                names="platform",
                values="Revenue",
                hole=0.70,
                title="Revenue Contribution by Platform",
                color_discrete_sequence=[navy, blue, teal, "#7C91B8", "#B5C5D8"]
            )
            revenue_fig.update_traces(
                textposition="inside",
                textinfo="percent",
                hole=0.70,
                marker=dict(line=dict(color="white", width=3)),
                hovertemplate="<b>%{label}</b><br>Revenue: $%{value:,.2f}<br>Share: %{percent}<extra></extra>"
            )
            revenue_fig.update_layout(
                height=360,
                showlegend=True,
                legend=dict(orientation="h", y=-0.12),
                margin=dict(t=55, b=35, l=15, r=15)
            )
            st.plotly_chart(chart(revenue_fig, 360), width="stretch")

        with col2:
            bubble_fig = px.scatter(
                p,
                x="Conversion",
                y="Sessions",
                size="Revenue",
                color="platform",
                text="platform",
                title="Platform Efficiency Map",
                labels={
                    "Conversion": "Conversion Rate (%)",
                    "Sessions": "Total Sessions",
                    "Revenue": "Revenue (USD)"
                },
                color_discrete_sequence=[navy, blue, teal, "#7C91B8", "#B5C5D8"]
            )
            bubble_fig.update_traces(
                textposition="top center",
                marker=dict(opacity=0.82, line=dict(width=1, color="white")),
                hovertemplate="<b>%{text}</b><br>Conversion: %{x:.2f}%<br>Sessions: %{y:,.0f}<br>Revenue: $%{marker.size:,.2f}<extra></extra>"
            )
            bubble_fig.update_layout(
                height=360,
                showlegend=False,
                margin=dict(t=55, b=45, l=15, r=15)
            )
            st.plotly_chart(chart(bubble_fig, 360), width="stretch")

        journey_fig = go.Figure()
        journey_fig.add_trace(go.Scatter(
            x=p["platform"],
            y=p["Sessions"],
            name="Sessions",
            mode="lines+markers",
            line=dict(color=blue, width=3, shape="spline"),
            marker=dict(size=10),
            hovertemplate="%{x}<br>Sessions: %{y:,.0f}<extra></extra>"
        ))
        journey_fig.add_trace(go.Scatter(
            x=p["platform"],
            y=p["Purchases"],
            name="Purchases",
            mode="lines+markers",
            yaxis="y2",
            line=dict(color=teal, width=3, shape="spline"),
            marker=dict(size=10),
            hovertemplate="%{x}<br>Purchases: %{y:,.0f}<extra></extra>"
        ))
        journey_fig.update_layout(
            title="Customer Journey: Sessions to Purchases",
            height=370,
            template="plotly_white",
            hovermode="x unified",
            yaxis=dict(title="Sessions", showgrid=True, gridcolor="#E8EDF4"),
            yaxis2=dict(title="Purchases", overlaying="y", side="right", showgrid=False),
            legend=dict(orientation="h", y=1.12),
            margin=dict(t=75, b=45, l=55, r=55)
        )
        st.plotly_chart(chart(journey_fig, 370), width="stretch")

        gauge_col, note_col = st.columns([1, 2])

        with gauge_col:
            gauge_fig = go.Figure(go.Indicator(
                mode="gauge+number",
                value=overall_conversion,
                number=dict(suffix="%", font=dict(size=34, color=navy)),
                title=dict(text="Overall Conversion Rate", font=dict(size=15, color=navy)),
                gauge=dict(
                    axis=dict(range=[0, 100], ticksuffix="%"),
                    bar=dict(color=teal),
                    bgcolor="#EDF2F7",
                    borderwidth=0,
                    steps=[
                        dict(range=[0, 25], color="#F1F5F9"),
                        dict(range=[25, 50], color="#E2EAF4"),
                        dict(range=[50, 100], color="#D5EAE7")
                    ]
                )
            ))
            gauge_fig.update_layout(
                height=260,
                margin=dict(t=55, b=20, l=25, r=25)
            )
            st.plotly_chart(chart(gauge_fig, 260), width="stretch")

        with note_col:
            st.markdown("#### What the metrics tell us")
            st.markdown(
                f"- **{top_sessions['platform']}** leads in customer session volume."
            )
            st.markdown(
                f"- **{top_revenue['platform']}** generates the highest recorded revenue."
            )
            st.markdown(
                f"- **{top_conversion['platform']}** has the strongest conversion rate."
            )
            st.caption(
                "Bubble size represents revenue. The customer journey chart "
                "uses separate axes so sessions and purchases remain readable."
            )

        st.divider()
        st.markdown("### Key findings")

        top_sessions = p.loc[p["Sessions"].idxmax()]
        top_revenue = p.loc[p["Revenue"].idxmax()]
        top_conversion = p.loc[p["Conversion"].idxmax()]

        st.markdown(
            f"**Traffic leader:** {top_sessions['platform']} "
            f"has the highest session volume "
            f"({top_sessions['Sessions']:,.0f} sessions)."
        )

        st.markdown(
            f"**Revenue leader:** {top_revenue['platform']} "
            f"contributes the highest recorded revenue "
            f"({money(top_revenue['Revenue'])})."
        )

        st.markdown(
            f"**Conversion leader:** {top_conversion['platform']} "
            f"has the highest platform conversion rate "
            f"({top_conversion['Conversion']:.2f}%)."
        )

        st.divider()
        st.markdown("### Business opportunities")

        if top_sessions["platform"] != top_revenue["platform"]:
            st.info(
                "Investigate why the platform attracting the most sessions "
                "is different from the revenue leader. Compare purchase "
                "behaviour and average order value."
            )
        else:
            st.info(
                "The traffic and revenue leaders are the same platform. "
                "Study its successful engagement and purchasing patterns."
            )

        if not customer.empty and "customer_segment" in customer.columns:
            c = customer.copy()
            c["Sessions"] = num(c, "total_sessions")
            if not c.empty:
                best = c.loc[c["Sessions"].idxmax()]
                st.markdown(
                    f"**Customer segment:** {best['customer_segment']} "
                    f"has the highest session volume "
                    f"({best['Sessions']:,.0f})."
                )

        if not traffic.empty and "traffic_source" in traffic.columns:
            t = traffic.copy()
            t["Sessions"] = num(t, "total_sessions")
            if not t.empty:
                best = t.loc[t["Sessions"].idxmax()]
                st.markdown(
                    f"**Acquisition:** {best['traffic_source']} "
                    f"is the leading traffic source by sessions "
                    f"({best['Sessions']:,.0f})."
                )

        st.caption(
            "Insights are calculated from historical Gold datasets. "
            "They represent observed patterns, not causal conclusions. "
            "The historical dashboard uses a 100,000-session sample."
        )


# ---------------- FOOTER ----------------

st.markdown("---")
st.markdown(
    "<div style='text-align:center;color:#718096;font-size:11px;padding:10px;'>"
    "SMART RETAIL E-COMMERCE INTELLIGENCE · BIG DATA ENGINEERING<br>"
    "KAFKA · SPARK STRUCTURED STREAMING · DELTA LAKE · PLOTLY"
    "</div>",
    unsafe_allow_html=True
)
