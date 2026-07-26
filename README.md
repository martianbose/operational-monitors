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
- Verify the core logic with automated tests

## Quick start

Requires Python 3.10 or newer.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
maintenance-monitor simulate --scenario bearing-wear
maintenance-monitor analyze data/sample_readings.csv
python -m unittest discover -s tests -v
```

## Demonstration thresholds

- Vibration above 4.5 mm/s is a warning; above 7.0 mm/s is critical.
- Temperature above 80°C is a warning; above 95°C is critical.
- Motor current above 16 A is a warning; above 20 A is critical.

The health score and remaining-life estimate are transparent rule-based
baselines. A later milestone will train and evaluate a predictive model using
historical failure data.

## Roadmap

1. SQLite persistence and FastAPI sensor ingestion
2. Equipment health and maintenance dashboard
3. Feature extraction and trend analysis
4. ML-based fault classification and remaining useful life
5. Alerting, work-order integration, and cloud deployment

