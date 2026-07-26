# Architecture

The responsive dashboard calls a FastAPI service. The API validates bookings,
prevents provider double-booking, calculates utilization and revenue, and stores
providers, services, and appointments in relational SQLite tables.

```text
Booking dashboard → FastAPI → Scheduling rules → SQLite
```
