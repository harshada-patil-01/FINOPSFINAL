# FinOpsFlow: Cloud Cost Intelligence & Unit Economics Engine

**Author:** Harshada Patil (individual submission)

Turns AWS and Azure billing data into one FOCUS-style schema and shows cost per premium user.

## Flow
Mock billing (Parquet) -> FOCUS normalization (DuckDB) -> dbt models -> Streamlit dashboard

## Run
    pip install -r requirements.txt
    python src/ingest.py
    python src/normalize.py
    cd dbt
    dbt run --profiles-dir .
    cd ..
    python src/audit.py
    streamlit run src/dashboard.py

On a low-memory laptop use `python src/ingest.py 1000000`.

## Files
- `src/ingest.py`: 10M mock rows (AWS CUR and Azure style)
- `src/normalize.py`: column mapping and mock telemetry
- `dbt/models`: daily costs and unit economics
- `src/audit.py`: EC2 vs Azure VM audit, total reconciliation, query timing
- `src/dashboard.py`: KPIs, anomalies, Sankey, waterfall

## Limitations
- All data is synthetic. The cost jump on 15 Nov 2026 is injected on purpose.
- Implements a core subset of FOCUS 1.0 columns, not the full specification.
- EffectiveCost equals BilledCost because the mock data has no reservations or savings plans.
- Uses DuckDB (not ClickHouse) and Streamlit (not Superset/React).
