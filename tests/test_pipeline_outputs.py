from pathlib import Path

import pytest

from santa_portfolio.analysis import (
    build_credit_ledger,
    build_program_metrics,
    load_inputs,
    profile_dataset,
)

ROOT = Path(__file__).resolve().parents[1]


def test_uploaded_dataset_profile():
    programs_path = ROOT / "data/raw/best_programs.csv"
    credits_path = ROOT / "data/raw/credits.json"
    if not programs_path.exists() or not credits_path.exists():
        pytest.skip(
            "Download the Kaggle source files into data/raw/ to run the full "
            "1,000-program dataset profile. The CI suite uses a small fixture."
        )

    df, _, sources = load_inputs(programs_path, credits_path)
    metrics, operators, validation = build_program_metrics(df)
    credits = build_credit_ledger(sources)
    summary = profile_dataset(df, metrics, operators, credits, validation, False)

    assert summary["input_rows"] == 1000
    assert summary["unique_ids"] == 1000
    assert summary["total_instructions"] == 124457
    assert summary["structurally_invalid_programs"] == 0
    assert summary["credit_source_records"] == 80
    assert summary["semantic_validation_performed"] is False
