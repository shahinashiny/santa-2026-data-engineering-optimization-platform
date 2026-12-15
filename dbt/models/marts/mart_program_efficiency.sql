with quartiled as (
    select
        *,
        ntile(4) over (order by instruction_count asc) as instruction_count_quartile
    from {{ ref('stg_program_metrics') }}
)
select
    *,
    case instruction_count_quartile
        when 1 then 'Q1 - shortest programs'
        when 2 then 'Q2'
        when 3 then 'Q3'
        else 'Q4 - longest programs'
    end as descriptive_length_band
from quartiled
