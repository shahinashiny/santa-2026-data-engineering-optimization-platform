# Santa 2026 Program Intelligence Platform

A reproducible Data Engineering project built around the Kaggle dataset [Santa 2026 SOTA Portfolio Programs](https://www.kaggle.com/datasets/ozertuu/santa-2026-sota-portfolio-programs).

The pipeline loads the portfolio of arithmetic programs and its source-provenance records, checks the structure of each program, derives portfolio and operator metrics, and publishes analytical outputs for SQL, dbt, and a Streamlit dashboard.

## Project snapshot

- 1,000 program records
- 124,457 arithmetic instructions
- 124.457 instructions per program on average
- 80 source-provenance records
- 9 automated tests passing

The available archive does not include the official competition `puzzles.csv`. The committed validation results are therefore structural; they do not claim that every program has been replayed against its puzzle targets. The validator supports full replay when the official puzzle file is supplied.

## Run locally

```bash
python -m venv .venv
# Windows: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e ".[dev,warehouse]"
python -m santa_portfolio.pipeline
pytest -q
```

Optional tools include dbt, Streamlit, and Airflow. Setup notes are in the `docs/` and `dbt/` folders.

## Repository contents

- `src/`: ingestion, profiling, transformations, and validation
- `data/raw/`: source dataset files
- `reports/`: processed metrics, validation results, and figures
- `warehouse/`: local analytical database output
- `dbt/`: seeds, staging models, marts, and tests
- `dashboard/`: Streamlit dashboard
- `dags/`: Airflow orchestration example
- `tests/`: automated checks
- `docs/`: architecture, setup, reporting, and project notes

See [DATA_SOURCES.md](DATA_SOURCES.md) and [NOTICE](NOTICE) for source attribution and licensing details.

## Maintainer

Shahina Shaik
