# dbt transformations (DuckDB)

The Python pipeline writes reproducible seed files into `dbt/seeds/`. From the
repository root, install the optional adapter and run:

```bash
pip install -e ".[dbt]"
cd dbt
dbt --profiles-dir . seed --full-refresh
dbt --profiles-dir . run
dbt --profiles-dir . test
```

The configured profile points at `../warehouse/santa_portfolio.duckdb`. Run the
Python pipeline first so the DuckDB file and CSV seeds exist. The models provide
staging views and analytical marts for program efficiency, operator mix, and portfolio
summary.
