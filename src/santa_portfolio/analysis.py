"""Dataset loading, metrics, provenance normalization, and visual reporting."""
from __future__ import annotations
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any
import pandas as pd
import matplotlib.pyplot as plt
from .validation import parse_program, validate_program_structure, load_puzzles, replay_program

EXPECTED_IDS = [f"scored_{i:04d}" for i in range(1, 1001)]
OPERATORS = ["+", "-", "*", "/"]


def load_inputs(programs_path: str | Path, credits_path: str | Path):
    df = pd.read_csv(programs_path, dtype={"id": "string", "program": "string"})
    required = {"id", "program"}
    if not required.issubset(df.columns):
        raise ValueError(f"program CSV must contain {sorted(required)}")
    if list(df.columns) != ["id", "program"]:
        raise ValueError("program CSV must contain exactly two columns in this order: id, program")
    with Path(credits_path).open("r", encoding="utf-8") as handle:
        credits = json.load(handle)
    sources = credits.get("sources")
    if not isinstance(sources, dict):
        raise ValueError("credits JSON must contain a 'sources' object")
    return df, credits, sources


def build_program_metrics(df: pd.DataFrame, puzzles: dict | None = None):
    rows = []
    all_ops = Counter()
    validation_rows = []
    for row in df.itertuples(index=False):
        puzzle_id, program_text = str(row.id), str(row.program)
        parse_error = None
        try:
            program = parse_program(program_text)
        except ValueError as exc:
            program = []
            parse_error = str(exc)
        errors = [parse_error] if parse_error else validate_program_structure(program, program_text)
        counts = Counter()
        registers = set()
        destinations = Counter()
        same_source_count = 0
        in_place_writes = 0
        for instruction in program:
            if not isinstance(instruction, list) or len(instruction) != 4:
                continue
            operator, a, b, dest = instruction
            if operator in OPERATORS:
                counts[operator] += 1
                all_ops[operator] += 1
            if all(type(x) is int for x in (a, b, dest)):
                registers.update((a, b, dest))
                destinations[dest] += 1
                same_source_count += int(a == b)
                in_place_writes += int(dest in (a, b))
        semantic_result = None
        if puzzles is not None:
            puzzle = puzzles.get(puzzle_id)
            if puzzle is None:
                semantic_result = {"valid": False, "errors": ["puzzle ID missing from puzzles.csv"]}
            elif not errors:
                semantic_result = replay_program(program, puzzle)
            else:
                semantic_result = {"valid": False, "errors": errors}
        structural_valid = len(errors) == 0
        row_metrics = {
            "id": puzzle_id,
            "instruction_count": len(program),
            "program_bytes_utf8": len(program_text.encode("utf-8")),
            "registers_touched": len(registers),
            "max_register_index_used": max(registers) if registers else None,
            "distinct_destination_registers": len(destinations),
            "repeated_destination_writes": sum(max(0, c - 1) for c in destinations.values()),
            "same_source_operand_instructions": same_source_count,
            "in_place_write_instructions": in_place_writes,
            "add_count": counts["+"],
            "subtract_count": counts["-"],
            "multiply_count": counts["*"],
            "divide_count": counts["/"],
            "structural_valid": structural_valid,
            "structural_error_count": len(errors),
            "semantic_validation_available": puzzles is not None,
            "semantic_valid": semantic_result.get("valid") if semantic_result is not None else None,
            "semantic_error_count": len(semantic_result.get("errors", [])) if semantic_result is not None else None,
            "targets_covered": semantic_result.get("targets_covered") if semantic_result is not None else None,
            "target_count": semantic_result.get("target_count") if semantic_result is not None else None,
        }
        rows.append(row_metrics)
        validation_rows.append({
            "id": puzzle_id,
            "structural_valid": structural_valid,
            "structural_errors": " | ".join(errors),
            "semantic_valid": semantic_result.get("valid") if semantic_result is not None else None,
            "semantic_errors": " | ".join(semantic_result.get("errors", [])) if semantic_result is not None else "",
        })
    metrics = pd.DataFrame(rows)
    validation_df = pd.DataFrame(validation_rows)
    op_rows = []
    total = sum(all_ops.values())
    for op in OPERATORS:
        count = all_ops[op]
        op_rows.append({"operator": op, "operation_count": count, "share_pct": (count / total * 100) if total else 0.0})
    operator_usage = pd.DataFrame(op_rows)
    return metrics, operator_usage, validation_df


def build_credit_ledger(sources: dict[str, Any]) -> pd.DataFrame:
    rows = []
    for key, record in sources.items():
        improved = record.get("puzzles_improved", []) or []
        rows.append({
            "source_key": key,
            "kind": record.get("kind"),
            "author": record.get("author"),
            "title": record.get("title"),
            "license": record.get("license"),
            "url": record.get("url"),
            "notebook_ref": record.get("notebook_ref"),
            "notebook_title": record.get("notebook_title"),
            "notebook_url": record.get("notebook_url"),
            "steps_saved_source_metadata": record.get("steps_saved"),
            "puzzles_improved_count_source_metadata": len(improved),
            "puzzles_improved_ids": ";".join(improved),
            "first_used_utc": record.get("first_used_utc"),
            "last_used_utc": record.get("last_used_utc"),
        })
    return pd.DataFrame(rows).sort_values(["kind", "author", "title"], na_position="last").reset_index(drop=True)


def profile_dataset(df: pd.DataFrame, metrics: pd.DataFrame, operator_usage: pd.DataFrame, credit_ledger: pd.DataFrame, validation_df: pd.DataFrame, puzzles_available: bool) -> dict:
    instruction_total = int(metrics["instruction_count"].sum())
    ids = df["id"].astype(str).tolist()
    id_set = set(ids)
    complete_expected_ids = id_set == set(EXPECTED_IDS) and len(ids) == 1000
    counts = metrics["instruction_count"]
    source_kinds = credit_ledger["kind"].value_counts(dropna=False).to_dict()
    summary = {
        "dataset_name": "Santa 2026 SOTA Portfolio Programs",
        "snapshot_date": "2026-12-15",
        "input_rows": int(len(df)),
        "input_columns": list(df.columns),
        "unique_ids": int(df["id"].nunique(dropna=False)),
        "duplicate_id_rows": int(df["id"].duplicated().sum()),
        "missing_id_values": int(df["id"].isna().sum()),
        "missing_program_values": int(df["program"].isna().sum()),
        "id_set_matches_scored_0001_to_1000": bool(complete_expected_ids),
        "total_instructions": instruction_total,
        "mean_instructions_per_program": round(float(counts.mean()), 3),
        "median_instructions_per_program": float(counts.median()),
        "std_instructions_per_program_population": round(float(counts.std(ddof=0)), 3),
        "min_instructions_per_program": int(counts.min()),
        "max_instructions_per_program": int(counts.max()),
        "p25_instructions": float(counts.quantile(0.25)),
        "p75_instructions": float(counts.quantile(0.75)),
        "structurally_valid_programs": int(metrics["structural_valid"].sum()),
        "structurally_invalid_programs": int((~metrics["structural_valid"]).sum()),
        "semantic_validation_performed": bool(puzzles_available),
        "semantically_valid_programs": int(metrics["semantic_valid"].fillna(False).sum()) if puzzles_available else None,
        "total_operator_instructions": int(operator_usage["operation_count"].sum()),
        "operator_counts": {str(r.operator): int(r.operation_count) for r in operator_usage.itertuples(index=False)},
        "operator_shares_pct": {str(r.operator): round(float(r.share_pct), 3) for r in operator_usage.itertuples(index=False)},
        "mean_registers_touched": round(float(metrics["registers_touched"].mean()), 3),
        "median_registers_touched": float(metrics["registers_touched"].median()),
        "programs_using_all_48_registers": int((metrics["registers_touched"] == 48).sum()),
        "in_place_write_instructions": int(metrics["in_place_write_instructions"].sum()),
        "same_source_operand_instructions": int(metrics["same_source_operand_instructions"].sum()),
        "credit_source_records": int(len(credit_ledger)),
        "credit_source_kinds": {str(k): int(v) for k, v in source_kinds.items()},
        "credit_license_labels": sorted(str(v) for v in credit_ledger["license"].dropna().unique()),
        "credit_steps_saved_field_sum_non_additive": int(pd.to_numeric(credit_ledger["steps_saved_source_metadata"], errors="coerce").fillna(0).sum()),
        "credit_steps_saved_sum_note": "Descriptive sum of source metadata only; not a unique or additive portfolio improvement total.",
    }
    return summary


def create_figures(metrics: pd.DataFrame, operator_usage: pd.DataFrame, credit_ledger: pd.DataFrame, output_dir: str | Path):
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(10, 6))
    plt.hist(metrics["instruction_count"], bins=25, edgecolor="black")
    plt.title("Instructions per Program")
    plt.xlabel("Instruction count")
    plt.ylabel("Number of programs")
    plt.tight_layout()
    plt.savefig(out / "instruction_count_distribution.png", dpi=180)
    plt.close()

    plt.figure(figsize=(8, 5))
    plt.bar(operator_usage["operator"], operator_usage["operation_count"], edgecolor="black")
    plt.title("Operator Usage Across the Portfolio")
    plt.xlabel("Arithmetic operator")
    plt.ylabel("Instruction count")
    plt.tight_layout()
    plt.savefig(out / "operator_usage.png", dpi=180)
    plt.close()

    plt.figure(figsize=(9, 5))
    plt.hist(metrics["registers_touched"], bins=range(0, 51, 2), edgecolor="black", align="left")
    plt.title("Register Footprint per Program")
    plt.xlabel("Distinct registers touched")
    plt.ylabel("Number of programs")
    plt.tight_layout()
    plt.savefig(out / "register_footprint.png", dpi=180)
    plt.close()

    top = metrics.nlargest(15, "instruction_count").sort_values("instruction_count")
    plt.figure(figsize=(10, 7))
    plt.barh(top["id"], top["instruction_count"], edgecolor="black")
    plt.title("15 Programs with the Highest Instruction Counts")
    plt.xlabel("Instruction count")
    plt.ylabel("Puzzle ID")
    plt.tight_layout()
    plt.savefig(out / "highest_instruction_counts.png", dpi=180)
    plt.close()

    kind_counts = credit_ledger["kind"].fillna("unknown").value_counts()
    plt.figure(figsize=(8, 5))
    plt.bar(kind_counts.index.astype(str), kind_counts.values, edgecolor="black")
    plt.title("Upstream Credit Records by Source Type")
    plt.xlabel("Source type")
    plt.ylabel("Number of records")
    plt.tight_layout()
    plt.savefig(out / "credit_sources_by_type.png", dpi=180)
    plt.close()


def write_analysis_markdown(summary: dict, metrics: pd.DataFrame, operator_usage: pd.DataFrame, credit_ledger: pd.DataFrame, path: str | Path):
    operator_table = operator_usage.to_markdown(index=False, floatfmt=".2f") if hasattr(operator_usage, "to_markdown") else operator_usage.to_string(index=False)
    shortest = metrics.nsmallest(5, "instruction_count")[["id", "instruction_count"]].to_markdown(index=False)
    longest = metrics.nlargest(5, "instruction_count")[["id", "instruction_count"]].to_markdown(index=False)
    text = f"""# Dataset analysis report\n\n**Snapshot:** {summary['snapshot_date']}  \n**Rows:** {summary['input_rows']:,}  \n**Programs:** {summary['unique_ids']:,} unique IDs  \n**Total instructions:** {summary['total_instructions']:,}\n\n## Profile\n\n| Metric | Result |\n|---|---:|\n| Mean instructions per program | {summary['mean_instructions_per_program']:.3f} |\n| Median instructions per program | {summary['median_instructions_per_program']:.0f} |\n| Minimum instructions | {summary['min_instructions_per_program']} |\n| Maximum instructions | {summary['max_instructions_per_program']} |\n| Population standard deviation | {summary['std_instructions_per_program_population']:.3f} |\n| Structurally valid programs | {summary['structurally_valid_programs']:,} |\n| Structurally invalid programs | {summary['structurally_invalid_programs']:,} |\n| Mean distinct registers touched | {summary['mean_registers_touched']:.3f} |\n| Programs touching all 48 registers | {summary['programs_using_all_48_registers']:,} |\n| Upstream credit records | {summary['credit_source_records']:,} |\n\n## Operator usage\n\n{operator_table}\n\n## Shortest programs by instruction count\n\n{shortest}\n\n## Longest programs by instruction count\n\n{longest}\n\n## Provenance\n\nThe supplied credits file contains {summary['credit_source_records']} source records: {summary['credit_source_kinds']}. The source metadata `steps_saved` values sum to {summary['credit_steps_saved_field_sum_non_additive']:,}; this is **not** treated as a unique or additive performance improvement because records can overlap or represent different versions/lineage checkpoints.\n\n## Validation scope and limitations\n\nAll {summary['structurally_valid_programs']:,} programs passed the checks that can be performed from the uploaded files: JSON structure, instruction tuple shape, supported operators, integer register indexes, 0–47 index bounds, 4,096-instruction limit, and 128 KiB serialized-program limit.\n\nFull arithmetic replay, undefined-register checks, `value_limit` checks, exact-division checks, and target-coverage checks require the official competition `puzzles.csv`. That file was not included in the uploaded ZIP. `semantic_validation_performed` is `{str(summary['semantic_validation_performed']).lower()}`. Do not interpret structural validity as proof that a program solves its puzzle.\n\n## Interpretation\n\nThe portfolio is dominated by addition, multiplication, and subtraction, with exact division used less often. Register reuse is prominent: the metrics record instructions that write back into one of their source registers, an allowed behavior under the competition's read-before-write rule. Program length varies substantially across puzzles, so portfolio-level averages should not be mistaken for per-puzzle difficulty or a leaderboard score.\n"""
    Path(path).write_text(text, encoding="utf-8")
