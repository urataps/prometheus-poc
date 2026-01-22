import os
import threading
import random
import time

from flask import Flask, jsonify, request
from prometheus_client import Counter, Gauge, Histogram, generate_latest

app = Flask(__name__)

ALERT_TOGGLE_SECONDS = int(os.getenv("ALERT_TOGGLE_SECONDS", "30"))
ALERT_SPIKES = int(os.getenv("ALERT_SPIKES", "5"))

SECURITY_ALERT_TOTAL = Counter(
    "security_alert_total",
    "Total number of security alert events emitted by the PoC service.",
)
SECURITY_ALERT_TYPE_TOTAL = Counter(
    "security_alert_type_total",
    "Total number of security alert events emitted by type.",
    ["type"],
)
SECURITY_ALERT_ACTIVE = Gauge(
    "security_alert_active",
    "Whether a security alert is currently active (1) or not (0).",
)
TEST_REQUESTS_TOTAL = Counter(
    "test_requests_total",
    "Mock request counter for PoC testing.",
)
TEST_REQUEST_LATENCY_SECONDS = Histogram(
    "test_request_latency_seconds",
    "Mock request latency histogram for PoC testing.",
    buckets=(0.05, 0.1, 0.2, 0.5, 1, 2, 5),
)


def simulate_alerts() -> None:
    active = False
    while True:
        time.sleep(ALERT_TOGGLE_SECONDS)
        active = not active
        SECURITY_ALERT_ACTIVE.set(1 if active else 0)
        if active:
            for _ in range(ALERT_SPIKES):
                SECURITY_ALERT_TOTAL.inc()
                SECURITY_ALERT_TYPE_TOTAL.labels(type="auth_failure").inc()
                time.sleep(1)
            SECURITY_ALERT_TYPE_TOTAL.labels(type="port_scan").inc(ALERT_SPIKES // 2)


def simulate_test_metrics() -> None:
    while True:
        time.sleep(2)
        latency = random.uniform(0.05, 1.5)
        TEST_REQUEST_LATENCY_SECONDS.observe(latency)
        TEST_REQUESTS_TOTAL.inc()


@app.get("/metrics")
def metrics() -> tuple[bytes, int, dict]:
    return generate_latest(), 200, {"Content-Type": "text/plain; version=0.0.4"}


@app.post("/alerts")
def alerts() -> tuple[dict, int]:
    payload = request.get_json(silent=True) or {}
    app.logger.warning("Received alert webhook: %s", payload)
    return jsonify({"status": "received"}), 200


@app.get("/")
def index() -> tuple[dict, int]:
    return jsonify(
        {
            "service": "security-poc-service",
            "alert_toggle_seconds": ALERT_TOGGLE_SECONDS,
            "alert_spikes": ALERT_SPIKES,
        }
    ), 200


if __name__ == "__main__":
    threading.Thread(target=simulate_alerts, daemon=True).start()
    threading.Thread(target=simulate_test_metrics, daemon=True).start()
    app.run(host="0.0.0.0", port=8000)


