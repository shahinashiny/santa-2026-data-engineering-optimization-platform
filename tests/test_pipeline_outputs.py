from pathlib import Path
import json
import pandas as pd
from santa_portfolio.analysis import load_inputs, build_program_metrics, build_credit_ledger, profile_dataset

ROOT = Path(__file__).resolve().parents[1]


def test_uploaded_dataset_profile():
    df, _, sources = load_inputs(ROOT / "data/raw/best_programs.csv", ROOT / "data/raw/credits.json")
    metrics, operators, validation = build_program_metrics(df)
    credits = build_credit_ledger(sources)
    summary = profile_dataset(df, metrics, operators, credits, validation, False)
    assert summary["input_rows"] == 1000
    assert summary["unique_ids"] == 1000
    assert summary["total_instructions"] == 124457
    assert summary["structurally_invalid_programs"] == 0
    assert summary["credit_source_records"] == 80
    assert summary["semantic_validation_performed"] is False
