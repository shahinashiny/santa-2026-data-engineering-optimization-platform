# Santa 2026 Program Intelligence Platform

A reproducible, local-first **Data Engineering and optimization analytics project** built from the Kaggle dataset [Santa 2026 SOTA Portfolio Programs](https://www.kaggle.com/datasets/ozertuu/santa-2026-sota-portfolio-programs). The project ingests serialized arithmetic programs and a source-provenance ledger, validates the program structure, derives portfolio metrics, stores curated tables in DuckDB, and provides dbt models, dashboard-ready files, tests, and an optional Airflow DAG.

> **Validation transparency:** The uploaded archive contains `best_programs.csv` and `credits.json`, but not the official competition `puzzles.csv`. Therefore, the committed run performs structural validation only. The code includes full arithmetic replay and target-coverage validation when the official `puzzles.csv` is supplied. Structural validity must not be interpreted as proof that every program solves its puzzle.

## Dataset snapshot

| Metric | Result |
|---|---:|
| Program rows | 1,000 |
| Unique puzzle IDs | 1,000 |
| Total instructions | 124,457 |
| Average instructions / program | 124.457 |
| Median instructions / program | 113 |
| Minimum / maximum instructions | 2 / 265 |
| Structurally valid programs | 1,000 / 1,000 |
| Upstream provenance records | 80 (32 datasets, 48 kernels/notebooks) |

### Operator mix

| Operator | Count | Share |
|---|---:|---:|
| `+` | 42,666 | 34.28% |
| `*` | 39,599 | 31.82% |
| `-` | 39,017 | 31.35% |
| `/` | 3,175 | 2.55% |

The pipeline generates figures under `reports/figures/`. The detailed report is [`reports/processed/analysis_report.md`](reports/processed/analysis_report.md).

## Architecture

```mermaid
flowchart TD
    A[Kaggle archive] --> B[Raw CSV + JSON]
    B --> C[Python ingestion and structural validation]
    C --> D[Curated program metrics and provenance ledger]
    D --> E[(DuckDB warehouse)]
    D --> F[dbt seeds]
    F --> G[dbt staging models and marts]
    G --> H[Power BI-ready analytics]
    I[Optional Airflow DAG] -. orchestration .-> C
```

The implementation is intentionally local-first. Pandas is appropriate for the 1,000-row dataset; PySpark is not necessary at this scale. DuckDB provides a lightweight analytical warehouse. The included Airflow DAG is an example, not a deployed Airflow service. AWS S3 and Snowflake are possible production extensions, not provisioned components of this repository. The original Kaggle input files are kept out of Git; download them into `data/raw/` as described in `data/raw/README.md`.

## Repository structure

```text
.
├── data/raw/                 # Place downloaded Kaggle CSV and JSON here
├── src/santa_portfolio/      # Ingestion, parsing, validation, metrics, pipeline
├── reports/processed/        # Curated CSVs, JSON reports, markdown analysis
├── reports/figures/          # Generated charts
├── warehouse/                # DuckDB database (generated locally)
├── dbt/                      # DuckDB dbt project, seeds, models, tests
├── dags/                     # Optional Airflow DAG template
├── dashboard/                # Streamlit portfolio dashboard
├── notebooks/                # Exploration notebook
├── docs/                     # Architecture, BI, LinkedIn and interview guides
└── tests/                    # Automated unit and dataset checks
```

## Quick start

### 1. Create an environment

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e ".[dev,warehouse]"
```

### 2. Run the pipeline

```bash
python -m santa_portfolio.pipeline
```

The command reads `data/raw/best_programs.csv` and `data/raw/credits.json`, then writes:
- `reports/processed/program_metrics.csv`
- `reports/processed/operator_usage.csv`
- `reports/processed/credit_ledger.csv`
- `reports/processed/validation_results.csv`
- `reports/processed/pipeline_summary.json`
- `reports/processed/validation_report.json`
- `reports/processed/analysis_report.md`
- `reports/figures/*.png`
- `warehouse/santa_portfolio.duckdb` when the optional DuckDB package is installed, otherwise `warehouse/santa_portfolio.sqlite` (standard-library fallback)
- dbt seed files under `dbt/seeds/`

### 3. Run tests

```bash
pytest -q
```

### 4. Run dbt (optional)

```bash
pip install -e ".[dbt]"
cd dbt
dbt --profiles-dir . seed --full-refresh
dbt --profiles-dir . run
dbt --profiles-dir . test
```

### 5. Run the interactive dashboard (optional)

```bash
pip install -r requirements-dashboard.txt
streamlit run dashboard/app.py
```

### 6. Run full puzzle validation (optional)

Download `puzzles.csv` from the official [Kaggle competition data page](https://www.kaggle.com/competitions/santa-2026/data), subject to its access and competition rules. Place it somewhere outside the committed raw folder (for example `data/external/puzzles.csv`) and run:

```bash
python -m santa_portfolio.pipeline --puzzles data/external/puzzles.csv
```

The semantic validator replays each instruction using read-before-write register semantics and checks defined source registers, positive integer results, exact division, per-puzzle value limits, and complete target coverage. The resulting validation status is written to `validation_results.csv` and the JSON reports.

## Data quality checks

Structural checks include:
- Required CSV fields and exact column order (`id`, `program`)
- Missing values and duplicate/missing puzzle identifiers in the dataset profile
- Valid JSON instruction arrays
- Exactly four values per instruction
- Operators restricted to `+`, `-`, `*`, `/`
- Integer source and destination register indexes in the range 0–47
- At most 4,096 instructions per program
- At most 131,072 UTF-8 bytes per serialized program

Semantic checks require official puzzle context and are deliberately not inferred from the uploaded program file alone.

## Key engineering decisions

- Kept source inputs separate from curated outputs; raw Kaggle files are downloaded locally and are not committed to Git.
- Used pandas because the supplied input is small; avoided unnecessary distributed compute.
- Used DuckDB as the preferred portable analytical warehouse, with a SQLite standard-library fallback when DuckDB is unavailable.
- Added dbt models for repeatable SQL transformations and tests.
- Kept source-level contribution metadata without treating overlapping `steps_saved` values as additive.
- Reported validation limitations explicitly rather than overstating correctness.

## Dashboard and storytelling

Run the Streamlit dashboard with the command above, or use the Power BI instructions in [`docs/power_bi_dashboard_guide.md`](docs/power_bi_dashboard_guide.md). See [`docs/portfolio_story.md`](docs/portfolio_story.md), [`docs/linkedin_post.md`](docs/linkedin_post.md), and [`docs/linkedin_carousel_outline.md`](docs/linkedin_carousel_outline.md). For Airflow setup notes, see [`docs/airflow_setup.md`](docs/airflow_setup.md).

## Attribution and license

Dataset and source attribution are documented in [`DATA_SOURCES.md`](DATA_SOURCES.md) and [`NOTICE`](NOTICE). The original dataset listing identifies Apache 2.0. The MIT license in this repository applies to the newly authored project code and documentation only; it does not replace source-data licenses or Kaggle competition rules.

## Publishing

See [`docs/github_setup.md`](docs/github_setup.md) for the GitHub repository creation and publishing steps.
