-- These examples work in DuckDB and SQLite (where supported by the dialect).

-- 1. Portfolio-level KPI summary
SELECT
    COUNT(*) AS program_count,
    SUM(instruction_count) AS total_instructions,
    ROUND(AVG(instruction_count), 2) AS avg_instructions,
    MIN(instruction_count) AS min_instructions,
    MAX(instruction_count) AS max_instructions
FROM program_metrics;

-- 2. Operator mix
SELECT operator, operation_count, ROUND(share_pct, 2) AS share_pct
FROM operator_usage
ORDER BY operation_count DESC;

-- 3. Programs with the highest instruction counts
SELECT id, instruction_count, registers_touched,
       add_count, subtract_count, multiply_count, divide_count
FROM program_metrics
ORDER BY instruction_count DESC
LIMIT 20;

-- 4. Register footprint distribution
SELECT registers_touched, COUNT(*) AS program_count
FROM program_metrics
GROUP BY registers_touched
ORDER BY registers_touched;

-- 5. Structural validation summary
SELECT structural_valid, COUNT(*) AS program_count
FROM program_metrics
GROUP BY structural_valid;

-- 6. Register reuse indicators
SELECT
    SUM(in_place_write_instructions) AS in_place_write_instructions,
    SUM(same_source_operand_instructions) AS same_source_operand_instructions,
    ROUND(AVG(registers_touched), 2) AS avg_registers_touched
FROM program_metrics;
