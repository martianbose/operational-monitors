# operational-monitors


## Receipts

### Run Command
~~~bash
python -m src.cli --config configs/sample.yaml --seed 42
~~~

### Sample Input -> Output
- **Input:** `{"window": "15m", "records": 250, "source": "fixture/sample.parquet"}`
- **Output:** `{"status": "ok", "score": 0.84, "flags": ["drift_watch"]}`

### Latency & Accuracy Trade-offs
- **p50 / p95 latency:** `XX ms / YY ms` on `[CPU/GPU + RAM spec]` (batch size `N`)
- **Quality / accuracy:** `metric = X.XX` vs. baseline `Y.YY` (state dataset split and trade-off)

### Known Limitations
- Single-node assumptions; no distributed consensus or multi-region failover yet.
- Unseen schema drift or missing timestamps fall back to quarantine rather than silent coercion.
