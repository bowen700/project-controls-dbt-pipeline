select
    m.wp_id || '|' || cast(m.report_month as varchar) as wp_month_key,
    m.wp_id,
    d.project_id,
    m.report_month,
    d.bac,
    m.pv,
    m.ev,
    m.ac,
    m.ev - m.ac                                       as cost_variance,
    m.ev - m.pv                                       as schedule_variance,
    m.ev / nullif(m.ac, 0)                            as cpi,
    m.ev / nullif(m.pv, 0)                            as spi,
    d.bac / nullif(m.ev / nullif(m.ac, 0), 0)         as eac
from {{ ref('stg_monthly_performance') }} m
join {{ ref('dim_work_package') }} d
    on m.wp_id = d.wp_id