# Architecture

```text
sensor simulator or CSV
          |
          v
 vibration / temperature / current models
          |
          v
 explainable health-rule engine
          |
          v
 health score, condition, priority, RUL range
```

The first milestone is deliberately explainable. Each threshold crossing
creates a fault event and applies a documented health penalty. This establishes
a tested baseline that a later machine-learning model must outperform.

The remaining-useful-life output is a broad rule-based range, not a trained
failure prediction. Production estimates require labeled run-to-failure data,
equipment context, feature engineering, and evaluation against unseen assets.

## Data service

```text
sensor or simulator -> FastAPI -> SQLite -> health engine -> JSON assessment
```

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/health` | Service health |
| `POST` | `/readings` | Store one equipment sensor reading |
| `GET` | `/equipment` | List monitored equipment |
| `GET` | `/equipment/{id}/readings` | Retrieve sensor history |
| `GET` | `/equipment/{id}/assessment` | Calculate health and maintenance priority |
| `POST` | `/demo/{scenario}` | Generate demonstration sensor data |
