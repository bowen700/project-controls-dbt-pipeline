select * from {{ ref('fct_monthly_performance') }}
where ev > bac * 1.001
