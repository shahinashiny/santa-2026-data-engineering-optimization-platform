"""Optional Apache Airflow DAG. Configure SANTA_PROJECT_HOME in the Airflow environment."""
from datetime import datetime
import os
from airflow import DAG
from airflow.operators.bash import BashOperator

PROJECT_HOME = os.environ.get("SANTA_PROJECT_HOME", "/opt/airflow/santa-portfolio")

with DAG(
    dag_id="santa_2026_portfolio_pipeline",
    description="Ingest, profile, validate, and warehouse the Santa 2026 program portfolio",
    start_date=datetime(2026, 12, 1),
    schedule=None,
    catchup=False,
    tags=["data-engineering", "optimization", "portfolio"],
) as dag:
    run_portfolio_pipeline = BashOperator(
        task_id="run_portfolio_pipeline",
        bash_command=(
            f"cd {PROJECT_HOME} && "
            "python -m santa_portfolio.pipeline "
            "--programs data/raw/best_programs.csv "
            "--credits data/raw/credits.json "
            "--output-dir reports/processed "
            "--figures-dir reports/figures "
            "--warehouse warehouse/santa_portfolio.duckdb "
            "--dbt-seed-dir dbt/seeds"
        ),
    )
