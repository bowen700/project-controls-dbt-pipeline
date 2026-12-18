select
    wp_id,
    project_id,
    wp_name,
    bac,
    status
from {{ ref('stg_work_packages') }}
