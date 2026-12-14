with source as (
    select * from {{ source('raw', 'monthly_performance') }}
),

cleaned as (
    select
        upper(trim(project_id))          as project_id,
        upper(trim(wp_id))               as wp_id,
        try_cast(report_month as date)   as report_month,
        try_cast(pv as decimal(18, 2))   as pv,
        try_cast(ev as decimal(18, 2))   as ev,
        try_cast(ac as decimal(18, 2))   as ac
    from source
)

select * from cleaned
qualify row_number() over (partition by wp_id, report_month order by ac desc) = 1