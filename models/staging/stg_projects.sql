with source as (
    select * from {{ source('raw', 'projects') }}
),

cleaned as (
    select
        upper(trim(project_id))        as project_id,
        trim(project_name)             as project_name,
        try_cast(start_date as date)   as start_date,
        trim(status)                   as status
    from source
)

select * from cleaned
qualify row_number() over (partition by project_id order by project_name) = 1