{{ config(severity='warn') }}

select * from {{ ref('fct_monthly_performance') }}
where is_gap_filled