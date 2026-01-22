# Prometheus Security Alerts PoC

This project is a proof of concept showing Prometheus firing security-style
alerts from a simple service that emits alert metrics.

## What's inside

- `security-poc-service`: Flask app exposing Prometheus metrics and a webhook
  endpoint to receive alerts.
- `prometheus`: scrapes the service and evaluates alerting rules.
- `alertmanager`: forwards alerts to the service webhook.

## Run

```sh
docker compose up --build
```

## Observe

- Prometheus UI: `http://localhost:9090`
- Alertmanager UI: `http://localhost:9093`
- Service: `http://localhost:8000`
- Metrics: `http://localhost:8000/metrics`

## How it works

The service toggles a security alert on/off every 30 seconds and emits a burst
of alert events while active. Prometheus evaluates two rules:

- `SecurityAlertTriggered`: fires when the alert is active.
- `SecurityAlertSpike`: fires when a burst of events is detected.

Alertmanager sends the alert payload to the service webhook at `/alerts`.


