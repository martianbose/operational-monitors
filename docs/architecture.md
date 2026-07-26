# Architecture

The responsive dashboard calls a FastAPI service that validates opportunities,
calculates probability-weighted forecasts, detects overdue follow-ups, and
stores the sales pipeline in SQLite.

```text
Sales dashboard → FastAPI → Forecast rules → SQLite opportunities
```

Default stage probabilities are 10% for leads, 30% for qualified opportunities,
60% for proposals, 80% for negotiations, 100% for won, and 0% for lost.
