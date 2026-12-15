select
    operator,
    operation_count,
    share_pct,
    rank() over (order by operation_count desc) as usage_rank
from {{ ref('stg_operator_usage') }}
