select
    operator,
    cast(operation_count as bigint) as operation_count,
    cast(share_pct as double) as share_pct
from {{ ref('operator_usage') }}
