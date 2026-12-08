#!/usr/bin/env bash

PROJECT_DIR="/mnt/d/smart-retail"
KAFKA_HOME="/mnt/d/kafka/kafka_2.12-3.9.2"
KAFKA_CONFIG="$KAFKA_HOME/config/kraft/server.properties"

PYTHON="/mnt/d/ecommerce-clickstream-analysis/venv/bin/python"
AIRFLOW_BIN="$PROJECT_DIR/airflow/.venv/bin/airflow"
AIRFLOW_HOME="$PROJECT_DIR/airflow"

LOG_DIR="$PROJECT_DIR/logs"
PID_DIR="$PROJECT_DIR/pids"

cd "$PROJECT_DIR" || exit 1
mkdir -p "$LOG_DIR" "$PID_DIR"

start_service() {
    name="$1"
    command="$2"
    pidfile="$PID_DIR/$name.pid"

    if [ -f "$pidfile" ] && kill -0 "$(cat "$pidfile")" 2>/dev/null; then
        echo "$name is already running."
        return
    fi

    rm -f "$pidfile"

    echo "Starting $name..."
    setsid bash -c "$command" </dev/null >"$LOG_DIR/$name.log" 2>&1 &
    echo $! > "$pidfile"

    sleep 2

    if kill -0 "$(cat "$pidfile")" 2>/dev/null; then
        echo "$name started. Log: logs/$name.log"
    else
        echo "Could not start $name. Check logs/$name.log"
        rm -f "$pidfile"
    fi
}

stop_service() {
    name="$1"
    pidfile="$PID_DIR/$name.pid"

    if [ ! -f "$pidfile" ]; then
        echo "$name has no launcher PID file."
        return
    fi

    pid=$(cat "$pidfile")

    if kill -0 "$pid" 2>/dev/null; then
        echo "Stopping $name..."
        kill -- "-$pid" 2>/dev/null || kill "$pid" 2>/dev/null
        sleep 2
    fi

    rm -f "$pidfile"
    echo "$name stopped."
}

show_status() {
    echo "===== SMART RETAIL SERVICE STATUS ====="

    for name in kafka spark producer airflow dashboard; do
        pidfile="$PID_DIR/$name.pid"

        if [ -f "$pidfile" ] && kill -0 "$(cat "$pidfile")" 2>/dev/null; then
            echo "$name: RUNNING"
        else
            echo "$name: STOPPED"
        fi
    done
}

wait_for_kafka() {
    echo "Waiting for Kafka broker to become ready..."
    for attempt in {1..60}; do
        if "$KAFKA_HOME/bin/kafka-topics.sh" --bootstrap-server localhost:9092 --list >/dev/null 2>&1; then
            echo "Kafka is ready!"
            return 0
        fi
        sleep 2
    done
    echo "ERROR: Kafka did not become ready within 120 seconds."
    return 1
}

case "$1" in
    start-kafka)
        start_service kafka \
        "$KAFKA_HOME/bin/kafka-server-start.sh $KAFKA_CONFIG"
        ;;

    start-producer)
        start_service producer \
        "$PYTHON kafka/producer.py"
        ;;

    start-spark)
        start_service spark \
        "$PYTHON spark/consumer_realtime.py"
        ;;

    start-airflow)
        start_service airflow \
        "export AIRFLOW_HOME='$AIRFLOW_HOME'; '$AIRFLOW_BIN' standalone"
        ;;

    start-dashboard)
        start_service dashboard \
        "'$PYTHON' -m streamlit run dashboard/app_pro.py --server.headless true"
        ;;

    start-all)
        "$0" start-kafka
        wait_for_kafka || exit 1
        "$0" start-spark
        sleep 10
        "$0" start-producer
        "$0" start-airflow
        "$0" start-dashboard
        ;;

    stop-all)
        stop_service producer
        stop_service spark
        stop_service dashboard
        stop_service airflow
        stop_service kafka
        ;;

    status)
        show_status
        ;;

    logs)
        if [ -z "$2" ]; then
            echo "Usage: $0 logs kafka|producer|spark|airflow|dashboard"
            exit 1
        fi
        tail -n 40 -f "$LOG_DIR/$2.log"
        ;;

    *)
        echo "Smart Retail Demo Launcher"
        echo ""
        echo "Usage: $0 {start-kafka|start-producer|start-spark|start-airflow|start-dashboard|start-all|stop-all|status|logs SERVICE}"
        ;;
esac
