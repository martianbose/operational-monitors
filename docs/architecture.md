# Architecture

```text
meter simulator or CSV
          |
          v
   EnergyReading models
          |
          v
energy and demand analysis
          |
          v
 cost, peak, and anomaly report
```

The first milestone keeps the domain calculations separate from input and
presentation. A future database, API, or dashboard can call the same analysis
functions without duplicating the energy rules.

Energy in kilowatt-hours is calculated as:

```text
energy (kWh) = demand (kW) × interval duration (hours)
```

For 15-minute readings, each interval represents 0.25 hours.

## Data service

```text
meter or simulator -> FastAPI -> SQLite -> analysis engine -> JSON summary
```

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/health` | Service health |
| `POST` | `/readings` | Store an interval reading |
| `GET` | `/buildings` | List known buildings |
| `GET` | `/buildings/{id}/readings` | Retrieve a demand timeline |
| `GET` | `/buildings/{id}/summary` | Calculate energy, cost, peak, and anomalies |
| `POST` | `/demo/{scenario}` | Generate one day of demonstration data |
