# Building Energy Monitor

A Python application that simulates commercial-building electricity use,
calculates energy cost, identifies peak demand, and flags abnormal consumption.

## Current milestone

- Simulate normal, after-hours waste, and demand-spike scenarios
- Load interval meter readings from CSV
- Calculate total energy consumption and estimated cost
- Identify the building's peak electrical demand
- Detect abnormal readings using configurable operating rules
- Produce a command-line energy report
- Store interval readings persistently in SQLite
- Submit readings and retrieve energy summaries through FastAPI
- Verify calculations with automated tests

## Quick start

Requires Python 3.10 or newer.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[test]"
building-energy simulate --scenario after-hours-waste
building-energy analyze data/sample_readings.csv
```

Start the API:

```bash
building-energy serve
```

Then open <http://127.0.0.1:8000/docs> to test the endpoints interactively.

Open <http://127.0.0.1:8000> for the visual energy-management dashboard.

## Public deployment

`render.yaml` defines a public Render web service. Connect this GitHub
repository to Render using **New → Blueprint** to deploy the dashboard and API.
The free demonstration service uses temporary SQLite storage, which can reset
when the service restarts. Use managed PostgreSQL for durable production data.

Run the tests:

```bash
python -m unittest discover -s tests -v
```

## Initial rules

- Readings are captured every 15 minutes.
- Energy is calculated from demand multiplied by interval duration.
- Peak demand is the highest measured kilowatt value.
- Occupied-hour consumption above 120 kW is flagged as a demand spike.
- Unoccupied-hour consumption above 45 kW is flagged as after-hours waste.

These demonstration thresholds are configurable and would be calibrated for a
real building using its size, equipment, schedule, tariff, and historical data.

## Roadmap

1. Interactive energy, cost, and carbon dashboard
2. Tariff schedules and peak-demand charges
3. Baseline forecasting and anomaly detection
4. Equipment scheduling recommendations and cloud deployment
