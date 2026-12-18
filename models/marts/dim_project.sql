select
    p.project_id,
    p.project_name,
    p.start_date,
    p.status,
    count(w.wp_id) as work_package_count,
    sum(w.bac) as total_bac
from {{ ref('stg_projects') }} p
left join {{ ref('stg_work_packages') }} w
    on p.project_id = w.project_id
group by 1, 2, 3, 4