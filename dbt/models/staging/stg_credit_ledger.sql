select
    source_key, kind, author, title, license, url, notebook_url,
    cast(steps_saved_source_metadata as bigint) as steps_saved_source_metadata,
    cast(puzzles_improved_count_source_metadata as integer) as puzzles_improved_count_source_metadata
from {{ ref('credit_ledger') }}
