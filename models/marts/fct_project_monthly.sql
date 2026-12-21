with rolled as (
    select
        project_id,
        report_month,
        sum(pv) as pv,
        sum(ev) as ev,
        sum(ac) as ac
    from {{ ref('fct_monthly_performance') }}
    group by 1, 2
)

select
    r.project_id,
    p.project_name,
    r.report_month,
    p.total_bac                                          as bac,
    r.pv,
    r.ev,
    r.ac,
    r.ev - r.ac                                          as cost_variance,
    r.ev - r.pv                                          as schedule_variance,
    r.ev / nullif(r.ac, 0)                               as cpi,
    r.ev / nullif(r.pv, 0)                               as spi,
    p.total_bac / nullif(r.ev / nullif(r.ac, 0), 0)      as eac
from rolled r
join {{ ref('dim_project') }} p
    on r.project_id = p.project_id
    
