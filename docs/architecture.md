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

