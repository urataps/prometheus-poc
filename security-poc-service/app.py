import os
import threading
import time

from flask import Flask, jsonify, request
from prometheus_client import Counter, Gauge, generate_latest

app = Flask(__name__)

ALERT_TOGGLE_SECONDS = int(os.getenv("ALERT_TOGGLE_SECONDS", "30"))
ALERT_SPIKES = int(os.getenv("ALERT_SPIKES", "5"))

SECURITY_ALERT_TOTAL = Counter(
    "security_alert_total",
    "Total number of security alert events emitted by the PoC service.",
)
SECURITY_ALERT_ACTIVE = Gauge(
    "security_alert_active",
    "Whether a security alert is currently active (1) or not (0).",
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
                time.sleep(1)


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
    app.run(host="0.0.0.0", port=8000)


