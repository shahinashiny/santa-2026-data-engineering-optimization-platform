# Optional Airflow orchestration

The repository contains `dags/santa_portfolio_pipeline.py`, an Airflow DAG template.
It runs the existing Python CLI; the transformation logic stays in the package rather
than being duplicated inside the DAG.

## Configure

1. Install Apache Airflow using the official installation instructions and the
   constraints file appropriate for your Python version. Airflow has stricter
   dependency constraints than a typical application library.
2. Install this project into the same Python environment used by the Airflow worker:
   `pip install -e .`.
3. Make the repository available to the scheduler and workers at a consistent path.
4. Set `SANTA_PROJECT_HOME` to that path in the Airflow environment. The DAG defaults
   to `/opt/airflow/santa-portfolio`.
5. Copy or link `dags/santa_portfolio_pipeline.py` into the Airflow DAG folder.
6. Enable `santa_2026_portfolio_pipeline` in the Airflow UI and trigger it manually.

The DAG is configured with `schedule=None` because the supplied source is a static
portfolio snapshot. A production schedule should be chosen only when a repeatable
new source snapshot or refresh policy exists.

## Scope

The DAG template has not been run against a live Airflow deployment in this project.
The local Python pipeline and its tests are validated independently. Do not describe
the DAG as a production Airflow deployment until it has been installed, triggered,
and monitored in your own environment.
