# Data sources and attribution

## Primary input

- **Dataset:** [Santa 2026 SOTA Portfolio Programs](https://www.kaggle.com/datasets/ozertuu/santa-2026-sota-portfolio-programs)
- **Kaggle owner:** `ozertuu`
- **Input files used in the analysis:** `best_programs.csv`, `credits.json` (downloaded from the Kaggle dataset)
- **Repository handling:** raw input files are not committed; see `data/raw/README.md` for setup instructions.
- **Dataset license shown in the Kaggle listing:** Apache 2.0
- **Snapshot used for this analysis:** the archive supplied for this project on 15 December 2026.

## What the credits file contains

The supplied `credits.json` contains 80 provenance records: 32 records categorized as
datasets and 48 categorized as kernels/notebooks. Each record can include author,
title, URL, license label, notebook URL, `steps_saved`, and a list of puzzle IDs
marked as improved. These records are preserved in `reports/processed/credit_ledger.csv`.

`steps_saved` is retained exactly as source metadata. Totals across source records are
**not interpreted as unique or additive portfolio improvements**, because source
entries may overlap, describe lineage, or refer to different checkpoints. Likewise,
counts of `puzzles_improved` across entries are record-level counts and can overlap.

## Competition specification

The official competition format and rules are documented on the [Kaggle competition
page](https://www.kaggle.com/competitions/santa-2026/overview) and [Data page](https://www.kaggle.com/competitions/santa-2026/data). The submitted programs use
instructions shaped as `[operator, source_register_a, source_register_b, destination_register]`.

The uploaded ZIP does **not** contain the competition's `puzzles.csv` file, which has
starting values, targets, value limits, and register counts. For that reason, the
committed results validate file shape, instruction JSON, operators, register-index
ranges, and program limits. They do not claim full arithmetic replay or target coverage.
The pipeline supports full validation when the official `puzzles.csv` is supplied.

## Competition data and rules

Competition input files are not copied from Kaggle in this repository. Download them
from Kaggle only after reviewing the competition's current access and usage rules.
