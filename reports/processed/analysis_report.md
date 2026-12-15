# Dataset analysis report

**Snapshot:** 2026-12-15  
**Rows:** 1,000  
**Programs:** 1,000 unique IDs  
**Total instructions:** 124,457

## Profile

| Metric | Result |
|---|---:|
| Mean instructions per program | 124.457 |
| Median instructions per program | 113 |
| Minimum instructions | 2 |
| Maximum instructions | 265 |
| Population standard deviation | 59.527 |
| Structurally valid programs | 1,000 |
| Structurally invalid programs | 0 |
| Mean distinct registers touched | 36.296 |
| Programs touching all 48 registers | 265 |
| Upstream credit records | 80 |

## Operator usage

| operator   |   operation_count |   share_pct |
|:-----------|------------------:|------------:|
| +          |             42666 |       34.28 |
| -          |             39017 |       31.35 |
| *          |             39599 |       31.82 |
| /          |              3175 |        2.55 |

## Shortest programs by instruction count

| id          |   instruction_count |
|:------------|--------------------:|
| scored_0485 |                   2 |
| scored_0537 |                   2 |
| scored_0798 |                   2 |
| scored_0931 |                   2 |
| scored_0348 |                   3 |

## Longest programs by instruction count

| id          |   instruction_count |
|:------------|--------------------:|
| scored_0183 |                 265 |
| scored_0069 |                 262 |
| scored_0218 |                 262 |
| scored_0051 |                 260 |
| scored_0744 |                 260 |

## Provenance

The supplied credits file contains 80 source records: {'kernel': 48, 'dataset': 32}. The source metadata `steps_saved` values sum to 2,839; this is **not** treated as a unique or additive performance improvement because records can overlap or represent different versions/lineage checkpoints.

## Validation scope and limitations

All 1,000 programs passed the checks that can be performed from the uploaded files: JSON structure, instruction tuple shape, supported operators, integer register indexes, 0–47 index bounds, 4,096-instruction limit, and 128 KiB serialized-program limit.

Full arithmetic replay, undefined-register checks, `value_limit` checks, exact-division checks, and target-coverage checks require the official competition `puzzles.csv`. That file was not included in the uploaded ZIP. `semantic_validation_performed` is `false`. Do not interpret structural validity as proof that a program solves its puzzle.

## Interpretation

The portfolio is dominated by addition, multiplication, and subtraction, with exact division used less often. Register reuse is prominent: the metrics record instructions that write back into one of their source registers, an allowed behavior under the competition's read-before-write rule. Program length varies substantially across puzzles, so portfolio-level averages should not be mistaken for per-puzzle difficulty or a leaderboard score.
