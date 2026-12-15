# Power BI dashboard guide

## Data to import

Import these generated files from `reports/processed/`:
- `program_metrics.csv`
- `operator_usage.csv`
- `credit_ledger.csv`

Use `id` as the unique program key. Keep the credit ledger separate; its metadata is
provenance, not a direct fact table that should be summed into program performance.

## Recommended report pages

### 1. Portfolio overview
- KPI cards: program count, total instructions, average instructions, median instructions, structurally valid programs.
- Histogram: `instruction_count` distribution.
- Bar chart: top 10 and bottom 10 program instruction counts.

### 2. Operator analysis
- Column chart: `operator` by `operation_count`.
- Donut chart: `operator` by `share_pct`.
- Matrix: `id` with add/subtract/multiply/divide counts.

### 3. Register usage
- Histogram: `registers_touched`.
- Scatter: `instruction_count` vs `registers_touched`, tooltip `id`.
- Table: highest register pressure programs.

### 4. Provenance
- Bar chart: count of source records by `kind`.
- Table: author, title, URL, license, source-reported steps saved, and improved puzzle count.
- Do not sum source-reported `steps_saved` as a de-duplicated portfolio improvement.

## Suggested DAX measures

```DAX
Program Count = DISTINCTCOUNT(program_metrics[id])
Total Instructions = SUM(program_metrics[instruction_count])
Average Instructions = AVERAGE(program_metrics[instruction_count])
Median Instructions = MEDIAN(program_metrics[instruction_count])
Structurally Valid Programs =
    CALCULATE(COUNTROWS(program_metrics), program_metrics[structural_valid] = TRUE())
Average Registers Touched = AVERAGE(program_metrics[registers_touched])
Programs Using All 48 Registers =
    CALCULATE(COUNTROWS(program_metrics), program_metrics[registers_touched] = 48)
```

## Important caveat

The current uploaded archive does not include the official puzzle seeds, target arrays,
or per-puzzle value limits. Label validation as **structural validation** until the
full semantic validator has been run with official `puzzles.csv`.
