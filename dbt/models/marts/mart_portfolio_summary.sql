select
    count(*) as program_count,
    sum(instruction_count) as total_instructions,
    round(avg(instruction_count), 3) as avg_instructions,
    median(instruction_count) as median_instructions,
    min(instruction_count) as min_instructions,
    max(instruction_count) as max_instructions,
    round(avg(registers_touched), 3) as avg_registers_touched,
    sum(case when structural_valid then 1 else 0 end) as structurally_valid_programs
from {{ ref('stg_program_metrics') }}
