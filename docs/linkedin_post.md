# LinkedIn project announcement

I’m excited to share a Data Engineering portfolio project I built around the **Santa 2026 – The Elf Calculator** optimization challenge.

**Project: Santa 2026 Program Intelligence Platform**

The goal was to turn a collection of serialized arithmetic programs into a reproducible analytics pipeline—not just a one-off notebook.

What I built:

- Python ingestion and parsing for CSV + JSON source files
- Structural data-quality checks for instruction format, supported operators, register indexes, and program limits
- Per-program metrics covering instruction counts, operator usage, and register footprint
- A normalized provenance ledger for 80 upstream source records
- Curated datasets and an analytical DuckDB warehouse
- dbt staging models and analytical marts
- Dashboard-ready outputs and a Power BI dashboard blueprint
- Unit tests, documentation, and an optional Apache Airflow DAG

A few findings from the supplied snapshot: **1,000 programs, 124,457 total instructions, and an average of 124.46 instructions per program.** Addition, multiplication, and subtraction account for most operations in the portfolio.

I also made an important data-quality distinction: the uploaded archive did not include the official puzzle seeds and targets, so I report structural validation separately from full arithmetic replay. The project includes a semantic validator that can run once the official puzzle input file is supplied.

This project helped me practice building a complete data workflow—from raw ingestion and validation through transformation, warehousing, and analytics—while documenting assumptions and limitations clearly.

GitHub: [ADD YOUR REPOSITORY LINK]

#DataEngineering #Python #SQL #dbt #DuckDB #ApacheAirflow #DataQuality #AnalyticsEngineering #PortfolioProject
