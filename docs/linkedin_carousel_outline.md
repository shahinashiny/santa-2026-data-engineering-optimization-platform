# LinkedIn carousel outline (6 slides)

Use these as slide headlines and concise copy. Add the generated charts from `reports/figures/` on slides 4–5.

## Slide 1 — Project introduction
**Santa 2026 Program Intelligence Platform**  
Building a repeatable Data Engineering pipeline around an optimization-program portfolio.

## Slide 2 — The data challenge
- 1,000 puzzle program records.
- Each record contains a serialized list of arithmetic instructions.
- A JSON provenance file tracks 80 upstream dataset/notebook sources.
- The task: turn raw program strings and lineage metadata into reliable analytical tables.

## Slide 3 — Architecture
Kaggle CSV/JSON → Python ingestion & validation → curated metrics and lineage → DuckDB → dbt marts → Streamlit / Power BI analytics.  
Airflow DAG template provided for scheduling.

## Slide 4 — What the data shows
- 124,457 total instructions.
- 124.46 average instructions per program.
- Median: 113; range: 2–265.
- 42,666 additions, 39,599 multiplications, 39,017 subtractions, 3,175 divisions.

Use `instruction_count_distribution.png` and `operator_usage.png`.

## Slide 5 — Data quality matters
- 1,000 unique IDs, complete scored ID sequence.
- 1,000 programs passed structural validation.
- Structural validity is not the same as proof of puzzle correctness.
- The project supports full replay when official `puzzles.csv` is supplied.

Use `register_footprint.png` and disclose the validation scope.

## Slide 6 — What I learned
- Match the processing engine to data scale.
- Preserve raw inputs and provenance.
- Use explicit validation gates and reproducible transformations.
- Avoid presenting overlapping lineage metadata as additive performance gains.

Close with the GitHub repository URL after publishing.
