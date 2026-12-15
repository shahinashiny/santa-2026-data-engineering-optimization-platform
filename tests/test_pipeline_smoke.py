from pathlib import Path

from santa_portfolio.pipeline import run_pipeline


ROOT = Path(__file__).resolve().parents[1]


def test_pipeline_builds_outputs_from_small_fixture(tmp_path):
    output = tmp_path / "processed"
    figures = tmp_path / "figures"
    warehouse = tmp_path / "warehouse" / "santa.sqlite"
    seeds = tmp_path / "dbt" / "seeds"

    summary = run_pipeline(
        programs_path=ROOT / "tests/fixtures/programs.csv",
        credits_path=ROOT / "tests/fixtures/credits.json",
        output_dir=output,
        figures_dir=figures,
        warehouse_path=warehouse,
        dbt_seed_dir=seeds,
    )

    assert summary["input_rows"] == 1
    assert summary["total_instructions"] == 2
    assert summary["structurally_valid_programs"] == 1
    assert (output / "program_metrics.csv").exists()
    assert (output / "analysis_report.md").exists()
    assert (figures / "instruction_count_distribution.png").exists()
    assert (warehouse).exists()
    assert (seeds / "program_metrics.csv").exists()
