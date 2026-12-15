"""Command-line entry point for the reproducible portfolio pipeline."""
from __future__ import annotations
import argparse
import json
import shutil
from pathlib import Path
import sqlite3
from .analysis import load_inputs, build_program_metrics, build_credit_ledger, profile_dataset, create_figures, write_analysis_markdown
from .validation import load_puzzles


def run_pipeline(programs_path: str | Path, credits_path: str | Path, output_dir: str | Path, figures_dir: str | Path, warehouse_path: str | Path, puzzles_path: str | Path | None = None, dbt_seed_dir: str | Path | None = None):
    output = Path(output_dir); output.mkdir(parents=True, exist_ok=True)
    figures = Path(figures_dir); figures.mkdir(parents=True, exist_ok=True)
    df, raw_credits, sources = load_inputs(programs_path, credits_path)
    puzzles = load_puzzles(puzzles_path) if puzzles_path else None
    metrics, operator_usage, validation_df = build_program_metrics(df, puzzles)
    credit_ledger = build_credit_ledger(sources)
    summary = profile_dataset(df, metrics, operator_usage, credit_ledger, validation_df, puzzles is not None)

    try:
        import duckdb  # type: ignore
        has_duckdb = True
    except ImportError:
        duckdb = None
        has_duckdb = False
    warehouse = Path(warehouse_path)
    if not has_duckdb and warehouse.suffix.lower() == ".duckdb":
        warehouse = warehouse.with_suffix(".sqlite")
    summary["warehouse_backend"] = "DuckDB" if has_duckdb else "SQLite fallback (install the warehouse extra for DuckDB)"
    summary["warehouse_file"] = str(warehouse)

    metrics.to_csv(output / "program_metrics.csv", index=False)
    operator_usage.to_csv(output / "operator_usage.csv", index=False)
    credit_ledger.to_csv(output / "credit_ledger.csv", index=False)
    validation_df.to_csv(output / "validation_results.csv", index=False)
    (output / "pipeline_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    (output / "validation_report.json").write_text(json.dumps({
        "validation_scope": "full_semantic" if puzzles is not None else "structural_only",
        "structurally_valid": summary["structurally_valid_programs"],
        "structurally_invalid": summary["structurally_invalid_programs"],
        "semantic_validation_performed": summary["semantic_validation_performed"],
        "semantically_valid": summary["semantically_valid_programs"],
        "note": "Structural checks do not prove puzzle correctness. Full replay requires official puzzles.csv."
    }, indent=2), encoding="utf-8")

    create_figures(metrics, operator_usage, credit_ledger, figures)
    write_analysis_markdown(summary, metrics, operator_usage, credit_ledger, output / "analysis_report.md")

    warehouse.parent.mkdir(parents=True, exist_ok=True)
    if has_duckdb:
        connection = duckdb.connect(str(warehouse))
        try:
            connection.register("metrics_df", metrics)
            connection.register("operator_df", operator_usage)
            connection.register("credits_df", credit_ledger)
            connection.register("validation_df", validation_df)
            connection.execute("CREATE OR REPLACE TABLE program_metrics AS SELECT * FROM metrics_df")
            connection.execute("CREATE OR REPLACE TABLE operator_usage AS SELECT * FROM operator_df")
            connection.execute("CREATE OR REPLACE TABLE credit_ledger AS SELECT * FROM credits_df")
            connection.execute("CREATE OR REPLACE TABLE validation_results AS SELECT * FROM validation_df")
            connection.execute("CREATE OR REPLACE TABLE portfolio_summary AS SELECT COUNT(*) AS program_count, SUM(instruction_count) AS total_instructions, AVG(instruction_count) AS avg_instructions, MEDIAN(instruction_count) AS median_instructions, MIN(instruction_count) AS min_instructions, MAX(instruction_count) AS max_instructions FROM program_metrics")
        finally:
            connection.close()
    else:
        # SQLite is part of the Python standard library and keeps the project runnable
        # in constrained environments; installing the warehouse extra switches to DuckDB.
        connection = sqlite3.connect(warehouse)
        try:
            metrics.to_sql("program_metrics", connection, if_exists="replace", index=False)
            operator_usage.to_sql("operator_usage", connection, if_exists="replace", index=False)
            credit_ledger.to_sql("credit_ledger", connection, if_exists="replace", index=False)
            validation_df.to_sql("validation_results", connection, if_exists="replace", index=False)
            connection.execute("DROP TABLE IF EXISTS portfolio_summary")
            connection.execute("CREATE TABLE portfolio_summary (program_count INTEGER, total_instructions INTEGER, avg_instructions REAL, median_instructions REAL, min_instructions INTEGER, max_instructions INTEGER)")
            connection.execute("INSERT INTO portfolio_summary VALUES (?, ?, ?, ?, ?, ?)", (len(metrics), int(metrics.instruction_count.sum()), float(metrics.instruction_count.mean()), float(metrics.instruction_count.median()), int(metrics.instruction_count.min()), int(metrics.instruction_count.max())))
            connection.commit()
        finally:
            connection.close()

    if dbt_seed_dir:
        seed_dir = Path(dbt_seed_dir); seed_dir.mkdir(parents=True, exist_ok=True)
        for name in ["program_metrics.csv", "operator_usage.csv", "credit_ledger.csv"]:
            shutil.copy2(output / name, seed_dir / name)

    return summary


def main():
    parser = argparse.ArgumentParser(description="Analyze and validate the Santa 2026 program portfolio")
    parser.add_argument("--programs", default="data/raw/best_programs.csv")
    parser.add_argument("--credits", default="data/raw/credits.json")
    parser.add_argument("--puzzles", default=None, help="Optional official puzzles.csv for full semantic replay")
    parser.add_argument("--output-dir", default="reports/processed")
    parser.add_argument("--figures-dir", default="reports/figures")
    parser.add_argument("--warehouse", default="warehouse/santa_portfolio.duckdb")
    parser.add_argument("--dbt-seed-dir", default="dbt/seeds")
    args = parser.parse_args()
    summary = run_pipeline(args.programs, args.credits, args.output_dir, args.figures_dir, args.warehouse, args.puzzles, args.dbt_seed_dir)
    print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    main()
