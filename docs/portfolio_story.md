# Portfolio story and interview preparation

## 60-second explanation

I built a reproducible analytics pipeline around a 1,000-program optimization portfolio
from Kaggle's Santa 2026 Elf Calculator challenge. The source arrived as a CSV of
serialized arithmetic programs and a JSON provenance ledger. I designed a Python
pipeline to parse the instruction programs, check their structural constraints, derive
per-program instruction and register metrics, normalize upstream credit metadata, and
write curated outputs. I loaded those outputs into DuckDB and added dbt staging models
and analytical marts. I also created dashboard-ready datasets, quality reports, tests,
and an optional Airflow DAG. One important data-quality decision was to avoid claiming
full puzzle correctness because the uploaded archive did not include the official
starting values, targets, and value limits; the code supports full replay when that
reference file is supplied.

## Likely interview questions

**Why did you use Pandas instead of Spark?**  
The input contains 1,000 rows and is only a few megabytes uncompressed. Pandas is
simpler and more cost-effective at this scale. Spark would add operational overhead
without a measurable benefit. I documented Spark as a scale-out option, not a current
requirement.

**How did you handle data quality?**  
I checked required columns and column order, nulls, duplicate IDs, complete expected
ID coverage, JSON parsing, four-field instruction shape, allowed operators, integer
register indexes, register bounds, instruction count, and serialized program size.
When `puzzles.csv` is provided, the replay engine additionally checks defined
register reads, legal positive results, exact division, value limits, and target coverage.

**How does register overwrite work?**  
The interpreter reads both source values into local variables before assigning the
result to the destination register. This preserves the competition's read-before-write
semantics when the destination aliases a source register.

**How did you prevent misleading lineage metrics?**  
The credits file can contain related datasets and checkpoints. I preserve source-reported
`steps_saved` values at the record level and explicitly do not present their sum as a
unique or additive portfolio improvement.

**How would you scale it?**  
I would store immutable raw snapshots in object storage, partition outputs by snapshot
or puzzle range, run orchestration through managed Airflow, move analytics to a cloud
warehouse, and add incremental lineage-aware models. I would only introduce distributed
processing after profiling showed a genuine scale bottleneck.

## Resume bullets (edit to reflect what you personally run/deploy)

- Built a Python data pipeline to ingest and profile 1,000 serialized optimization
  programs, deriving 124,457 instruction-level portfolio metrics and normalized
  provenance records.
- Implemented structural validation for serialized instruction arrays, arithmetic
  operators, register references, and program-size constraints, with an optional exact
  execution engine for puzzle-level validation.
- Modeled curated program-performance and operator-usage datasets in DuckDB and dbt,
  and produced dashboard-ready outputs for Power BI.
- Added automated tests, repeatable pipeline outputs, data-quality reporting, and an
  Airflow orchestration template.

These bullets describe the repository implementation. Do not claim production cloud
deployment, a live Power BI service, or full puzzle-level validation unless you complete
those activities yourself.
