with source as (
    select * from {{ source('raw', 'work_packages') }}
),

cleaned as (
    select
        upper(trim(wp_id))              as wp_id,
        upper(trim(project_id))         as project_id,
        trim(wp_name)                   as wp_name,
        try_cast(bac as decimal(18, 2)) as bac,
        trim(status)                    as status
    from source
)

select * from cleaned
qualify row_number() over (partition by wp_id order by bac desc) = 1