# Project Performance Pipeline (Snowflake + dbt)

A portfolio project: fake construction and cleanup project data loaded into Snowflake,
cleaned with dbt, and (in progress) modeled for earned value management (EVM) reporting.

All data is synthetic. No real employer data is used.

## Data flow
raw CSV loads (RAW schema) -> dbt staging models (typed, trimmed, deduplicated) -> dbt tests
![Dashboard](dashboard.png)

## Stack
Snowflake, dbt Core, SQL, Git/GitHub

## Status
- [x] Marts: dimension tables and EVM fact tables (CPI, SPI, cost and schedule variance, EAC)
- [x] 20 dbt tests: unique and not-null keys, relationships between tables, accepted values, and custom checks
- [x] Missing source months filled forward and flagged
- [x] dbt docs with lineage graph and a data dictionary
- [x] Streamlit in Snowflake dashboard

## Data quality issues handled
Duplicate rows, a misspelled project name and a missing month were seeded into the data on
purpose, so the cleaning and tests have something real to catch.

## How to run
1. Load the CSVs into a `RAW` schema in Snowflake.
2. Configure a Snowflake connection in your own `~/.dbt/profiles.yml`.
3. Run `dbt run` and then `dbt test`.