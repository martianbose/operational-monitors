# Sales Pipeline Monitor

A portfolio-ready CRM and sales-operations system for tracking opportunities,
forecasting revenue, and protecting customer follow-ups.

## Features

- Customer, company, contact, owner, and opportunity records
- Lead-to-close sales stages
- Probability-weighted revenue forecasting
- Overdue and upcoming follow-up detection
- Pipeline value by stage and sales representative
- Win-rate and won-revenue reporting
- Search, filtering, and CSV export
- Responsive dashboard and documented REST API

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[test]"
sales-pipeline serve
```

Open http://127.0.0.1:8000 for the dashboard and
http://127.0.0.1:8000/docs for the API documentation. Seven realistic
opportunities are created on the first start.

## API

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/opportunities` | View the sales pipeline |
| `POST` | `/opportunities` | Create an opportunity |
| `PATCH` | `/opportunities/{id}/stage` | Advance or close a deal |
| `GET` | `/summary` | Forecast and conversion metrics |
| `GET` | `/opportunities/export.csv` | Export the pipeline |
| `GET` | `/health` | Service health check |

The included `render.yaml` deploys the application as a public Render service.
The free demonstration configuration uses temporary SQLite storage. Production
use should add PostgreSQL, authentication, role permissions, and backups.
