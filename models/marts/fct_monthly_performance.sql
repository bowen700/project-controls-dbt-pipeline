with months as (
    select distinct report_month
    from {{ ref('stg_monthly_performance') }}
),

first_report as (
    select wp_id, min(report_month) as first_month
    from {{ ref('stg_monthly_performance') }}
    group by 1
),

spine as (
    select f.wp_id, m.report_month
    from first_report f
    join months m on m.report_month >= f.first_month
),

joined as (
    select
        s.wp_id,
        s.report_month,
        a.report_month is null as is_gap_filled,
        a.pv, a.ev, a.ac
    from spine s
    left join {{ ref('stg_monthly_performance') }} a
        on a.wp_id = s.wp_id and a.report_month = s.report_month
),

filled as (
    select
        wp_id,
        report_month,
        is_gap_filled,
        max(pv) over (partition by wp_id order by report_month
                      rows between unbounded preceding and current row) as pv,
        max(ev) over (partition by wp_id order by report_month
                      rows between unbounded preceding and current row) as ev,
        max(ac) over (partition by wp_id order by report_month
                      rows between unbounded preceding and current row) as ac
    from joined
)

select
    f.wp_id || '|' || cast(f.report_month as varchar) as wp_month_key,
    f.wp_id,
    d.project_id,
    f.report_month,
    d.bac,
    f.pv,
    f.ev,
    f.ac,
    f.ev - f.ac                                       as cost_variance,
    f.ev - f.pv                                       as schedule_variance,
    f.ev / nullif(f.ac, 0)                            as cpi,
    f.ev / nullif(f.pv, 0)                            as spi,
    d.bac / nullif(f.ev / nullif(f.ac, 0), 0)         as eac,
    f.is_gap_filled
from filled f
join {{ ref('dim_work_package') }} d
    on f.wp_id = d.wp_id