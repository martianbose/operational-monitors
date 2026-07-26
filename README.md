# Appointment Operations Monitor

A portfolio-ready appointment system for managing customers, providers,
services, schedules, cancellations, no-shows, utilization, and revenue.

## Features

- Customer appointment booking
- Provider and service records
- Schedule conflict prevention
- Booking, confirmation, completion, cancellation, and no-show statuses
- Provider utilization and service-revenue reporting
- Daily schedule, search, filters, and CSV export
- Responsive dashboard and documented REST API

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[test]"
appointment-monitor serve
```

Open http://127.0.0.1:8000 and API documentation at
http://127.0.0.1:8000/docs. Demonstration providers, services, and appointments
are created on the first start.

The included `render.yaml` creates a public Render service. The portfolio
configuration uses temporary SQLite storage. Production use should add
PostgreSQL, authentication, reminders, payments, audit logging, and backups.
