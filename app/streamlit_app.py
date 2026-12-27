"""Project Performance Dashboard (Streamlit in Snowflake).

Reads ONLY from the dbt mart tables (fct_project_monthly, fct_monthly_performance, 
dim_work_package). Nothing here touches the RAW or staging layers.
"""
import pandas as pd
import streamlit as st

# ----------------------------------------------------------------------------
# 1. Connection. Inside snowflake the session already exists and is logged in 
#   as me. The fallback covers the container runtime.
# ----------------------------------------------------------------------------
try:
    from snowflake.snowpark.context import get_active_session
    session = get_active_session()
except Exception:
    session = st.connection("snowflake").session()

SCHEMA = "PROJECT_CONTROLS.ANALYTICS"


def run_query(sql: str) -> pd.DataFrame:
    """Send SQL to Snowflake, return a table with lowercase column names."""
    return session.sql(sql).to_pandas().rename(columns=str.lower)


def money(x: float) -> str:
    """Format dollars with the minus sign in front: -$5,002,001."""
    return f"-${abs(x):,.0f}" if x < 0 else f"${x:,.0f}"


def health(value: float) -> str:
    """Traffic-light label for an index (CPI or SPI)."""
    if pd.isna(value):
        return "n/a"
    if value >= 1.0:
        return "🟢 on track"
    return "🟡 watch" if value >= 0.9 else "🔴 trouble"


# -----------------------------------------------------------------------------
# 2. Page header and project picker
# -----------------------------------------------------------------------------
st.title("Project Performance Dashboard")

projects = run_query(
    f"select distinct project_id, project_name from {SCHEMA}.fct_project_monthly "
    "order by project_name"
)
name = st.sidebar.selectbox("Project", projects["project_name"])
pid = projects.loc[projects["project_name"] == name, "project_id"].iloc[0]

# -----------------------------------------------------------------------------
# 3. Project-level numbers (the rollup table: sums first, then divides)
# -----------------------------------------------------------------------------
months = run_query(
    f"select * from {SCHEMA}.fct_project_monthly where project_id = '{pid}' "
    "order by report_month"
)
#Snowflake returns decimals; plain floats are what charts and formatting expect.
num_cols = ["pv", "ev", "ac", "cpi", "spi", "cost_variance", "schedule_variance", "eac", "bac"]
months[num_cols] = months[num_cols].astype(float)
latest = months.iloc[-1]

st.caption(
    f"Data as of {pd.to_datetime(latest['report_month']):%B %Y}. "
    "PV, EV, and AC are cumulative to date"
)

# ----------------------------------------------------------------------------
# 4. KPI cards
# ----------------------------------------------------------------------------
c1, c2, c3, c4 = st.columns(4)
c1.metric("CPI (cost)", f"{latest['cpi']:.2f}", health(latest["cpi"]),
          delta_color="off", help="EV / PV. Below 1.0 means over budget")
c2.metric("SPI (schedule)", f"{latest['spi']:.2f}", health(latest["spi"]),
          delta_color="off", help="EV / PV. Below 1.0 means behind schedule.")
c3.metric("Cost variance", money(latest["cost_variance"]),
          help="EV - AC, Negative means spent more than the work earned.")
c4.metric("Estimate at completion", money(latest["eac"]),
            f"{money(latest['eac'] - latest['bac'])} vs budget", delta_color="inverse",
            help="BAC / CPI. Forecast final cost if current cost efficiency continues.")

# -----------------------------------------------------------------------------
# 5. Planned vs earned vs actual over time
# -----------------------------------------------------------------------------
st.subheader("Planned vs earned vs actual")
chart = months.set_index("report_month")[["pv", "ev", "ac"]].rename(
    columns={"pv": "Planned (PV)", "ev": "Earned (EV)", "ac": "Actual (AC)"}
)
st.line_chart(chart)

# ------------------------------------------------------------------------------
# 6. Work packages needing attention (latest month, worst first)
# ------------------------------------------------------------------------------
wp = run_query(f"""
    select f.wp_id, w.wp_name, f.cpi, f.spi, f.cost_variance, f.schedule_variance
    from {SCHEMA}.fct_monthly_performance f
    join {SCHEMA}.dim_work_package w on f.wp_id = w.wp_id
    where f.project_id = '{pid}'
        and f.report_month = (select max(report_month) from {SCHEMA}.fct_monthly_performance)
""")
for col in ["cpi", "spi", "cost_variance", "schedule_variance"]:
    wp[col] = wp[col].astype(float)

bad = wp[(wp["cpi"] <.9) | (wp["spi"] < 0.9)].copy()
bad["worst_index"] = bad[["cpi", "spi"]].min(axis=1)
bad = bad.sort_values("worst_index")

st.subheader("Work packages needing attention (CPI or SPI below 0.9)")
if bad.empty:
    st.success("No work packages below 0.9")
else:
    st.dataframe(
        bad[["wp_id", "wp_name", "cpi", "spi", "cost_variance", "schedule_variance"]],
        hide_index=True,
        column_config={
            "cpi": st.column_config.NumberColumn("CPI", format="%.2f"),
            "spi": st.column_config.NumberColumn("SPI", format="%.2f"),
            "cost_variance": st.column_config.NumberColumn("Cost var", format="$%d"),
            "schedule_variance": st.column_config.NumberColumn("Sched var", format="$%d"),
        },
    )