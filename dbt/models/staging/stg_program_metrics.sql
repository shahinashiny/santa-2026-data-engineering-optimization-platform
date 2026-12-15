select
    id,
    cast(instruction_count as integer) as instruction_count,
    cast(program_bytes_utf8 as integer) as program_bytes_utf8,
    cast(registers_touched as integer) as registers_touched,
    cast(max_register_index_used as integer) as max_register_index_used,
    cast(distinct_destination_registers as integer) as distinct_destination_registers,
    cast(add_count as integer) as add_count,
    cast(subtract_count as integer) as subtract_count,
    cast(multiply_count as integer) as multiply_count,
    cast(divide_count as integer) as divide_count,
    cast(structural_valid as boolean) as structural_valid
from {{ ref('program_metrics') }}
