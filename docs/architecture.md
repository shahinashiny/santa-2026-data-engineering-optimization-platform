# Architecture and engineering decisions

```mermaid
flowchart TD
    A[Uploaded Kaggle archive] --> B[Raw CSV + JSON]
    B --> C[Python ingestion and schema checks]
    C --> D[Program parsing and structural validation]
    D --> E[Program metrics + operator facts + lineage ledger]
    E --> F[Processed CSV / JSON outputs]
    E --> G[(DuckDB analytical warehouse)]
    F --> H[dbt staging models]
    H --> I[dbt analytical marts]
    I --> J[Power BI dashboard]
    K[Airflow DAG template] -. orchestrates .-> C
```

## Design choices

- **Small-input-appropriate processing:** the delivered raw archive is under 0.5 MB
  compressed and the CSV contains 1,000 rows. Pandas is appropriate; Spark is not
  justified by this dataset's scale.
- **Repeatable processing:** the CLI creates deterministic CSV/JSON outputs, charts,
  and a DuckDB file from the raw inputs.
- **Layering:** `data/raw` is the immutable source area; `reports/processed` is the
  curated output layer; DuckDB and dbt marts serve analytics.
- **Data quality:** structural checks run without puzzle inputs. Full semantic replay
  is enabled when `puzzles.csv` is added.
- **Orchestration:** an Airflow DAG template is provided but is not represented as a
  deployed Airflow service in this repository.
- **BI:** Power BI consumes the generated CSV marts or connects to DuckDB via a
  supported connector/ODBC setup. A dashboard build guide and DAX measures are in
  `docs/power_bi_dashboard_guide.md`.

## Production extensions

For larger portfolios, raw files can be moved to object storage (for example S3),
DuckDB can be replaced by a governed cloud warehouse, and the Airflow DAG can be
operated on a managed scheduler. Those cloud services are future deployment options,
not services provisioned by this portfolio implementation.
