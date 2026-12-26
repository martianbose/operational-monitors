# Predictive Maintenance Monitor

A Python application that simulates industrial equipment sensors, evaluates
machine health, detects fault conditions, and prioritizes maintenance.

## Current milestone

- Simulate normal, bearing-wear, and overheating scenarios
- Analyze vibration, temperature, and motor-current readings
- Calculate an explainable equipment health score
- Classify normal, warning, and critical conditions
- Estimate a rule-based remaining-useful-life range
- Recommend a maintenance priority
- Analyze CSV sensor data
- Store readings persistently in SQLite
- Submit sensor data and retrieve health assessments through FastAPI
- Verify the core logic with automated tests

## Quick start

Requires Python 3.10 or newer.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[test]"
maintenance-monitor simulate --scenario bearing-wear
maintenance-monitor analyze data/sample_readings.csv
python -m unittest discover -s tests -v
```

Start the API:

```bash
maintenance-monitor serve
```

Then open <http://127.0.0.1:8000/docs> to test every endpoint interactively.

Open <http://127.0.0.1:8000> for the visual equipment-health dashboard.

## Public deployment

`render.yaml` defines a public Render web service. Connect this GitHub
repository through **New → Blueprint** to deploy the dashboard and API. The
free demo uses temporary SQLite storage, which can reset after a service
restart. Use managed PostgreSQL for durable production data.

## Demonstration thresholds

- Vibration above 4.5 mm/s is a warning; above 7.0 mm/s is critical.
- Temperature above 80°C is a warning; above 95°C is critical.
- Motor current above 16 A is a warning; above 20 A is critical.

The health score and remaining-life estimate are transparent rule-based
baselines. A later milestone will train and evaluate a predictive model using
historical failure data.

## Roadmap

1. Equipment health and maintenance dashboard
2. Feature extraction and trend analysis
3. ML-based fault classification and remaining useful life
4. Alerting, work-order integration, and cloud deployment
