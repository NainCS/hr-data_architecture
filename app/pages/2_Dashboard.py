## Top: KPI Cards
#Include total hours worked this month, Billable % (%), average customer rating, and number of employees. 
#Indicate the statistical period next to each card to avoid confusion between "this month" and other time ranges.

# First Row: Productivity
# - Monthly hours worked by department: Retain the line chart from the plan; if there are many departments, the chart will appear crowded. Add a department filter or display key departments first.
# - Billable % (%) by country: Use a bar chart sorted proportionally. This is better than a map for comparing billable percentages between countries and easily shows differences. 
# Note that both employee numbers and hours should be displayed to avoid misinterpretations due to the proportions of small sample countries.
# 
# Second Row: Customer Engagement
# - Customers with the highest hours worked: Horizontal bar chart showing the top 10.
# - Average customer rating: Bar chart, sorted by rating.
# - Customer hours and average rating: Scatter plot, horizontal axis: total hours worked; vertical axis: average rating; used to observe the rating situation of large customers. 
# Ideally, only display customers with both hours and ratings, and summarize the two types of data separately before merging them. Third Row: Qualifications and Actions
# 
# - Bonus Qualifications: A table listing employees, semi-annual billable hours, performance ratings, departments, and eligibility; 
# a bar chart can be used to summarize the number of eligible employees in each department.
# 
# - Promotion Qualifications: A filterable table listing eligible employees and 
# their current job levels is more convenient for practical viewing than a single chart.
# 
# Should a Country Map be Included?
# It can serve as a supplementary overview: Map coloring indicates the percentage of employees from each country, with hovering to display the number and percentage. 
# However, the country metric in this plan is Billable % by employee country, which measures the billable percentage of employee hours from each country, not the percentage of employees from that country. 
# If you want to answer "Which countries do employees come from?", you can create a separate bar chart with numbers by country; if the data in "country" actually refers to office location, the title should also be "Employee Office Location Distribution" to avoid implying employee nationality.

import streamlit as st

from db import query_warehouse


st.title("HR Dashboard")
st.caption("Employee productivity and client engagement")


def load_data(sql, params=None):
    """A message will be displayed if the query fails. The query_warehouse will close the connection after each query."""
    try:
        return query_warehouse(sql, params)
    except Exception:
        st.warning("Data is updating, please try again in a minute.")
        return None


# ── Filters ──────────────────────────────────────────────────────────────

year = st.selectbox("Year", [2026, 2025])


# ── KPI cards ────────────────────────────────────────────────────────────

kpi = load_data(
    """
    SELECT
        COALESCE(SUM(f.hours), 0) AS total_hours,
        COALESCE(
            SUM(CASE WHEN f.is_chargeable THEN f.hours ELSE 0 END),
            0
        ) AS billable_hours
    FROM main_gold.fact_timesheet f
    JOIN main_gold.dim_date d ON f.date_key = d.date_key
    WHERE d.year = ?
    """,
    [year],
)

employee_count = load_data(
    """
    SELECT COUNT(*) AS active_employees
    FROM main_gold.dim_employee
    WHERE valid_to = TIMESTAMP '9999-12-31'
      AND is_active
    """
)

rating = load_data(
    """
    SELECT AVG(rating) AS average_rating
    FROM main_gold.fact_client_feedback f
    JOIN main_gold.dim_date d ON f.date_key = d.date_key
    WHERE d.year = ?
    """,
    [year],
)

if kpi is not None and employee_count is not None and rating is not None:
    total_hours = kpi.loc[0, "total_hours"]
    billable_hours = kpi.loc[0, "billable_hours"]
    billable_pct = billable_hours / total_hours if total_hours else 0
    average_rating = rating.loc[0, "average_rating"]

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total hours", f"{total_hours:,.0f}")
    col2.metric("Billable hours %", f"{billable_pct:.1%}")
    col3.metric(
        "Average client rating",
        "—" if average_rating is None else f"{average_rating:.2f}",
    )
    col4.metric(
        "Active employees",
        f"{int(employee_count.loc[0, 'active_employees']):,}",
    )


# ── Productivity: hours by department and month ──────────────────────────

st.subheader("Hours by department")

department_hours = load_data(
    """
    SELECT
        d.month,
        e.department_name,
        SUM(f.hours) AS total_hours
    FROM main_gold.fact_timesheet f
    JOIN main_gold.dim_employee e ON f.employee_sk = e.employee_sk
    JOIN main_gold.dim_date d ON f.date_key = d.date_key
    WHERE d.year = ?
    GROUP BY d.month, e.department_name
    ORDER BY d.month
    """,
    [year],
)

if department_hours is not None and not department_hours.empty:
    chart = department_hours.pivot(
        index="month",
        columns="department_name",
        values="total_hours",
    ).fillna(0)

    st.line_chart(chart)


# ── Workforce: employees by country ──────────────────────────────────────

st.subheader("Employees by country")

country_counts = load_data(
    """
    SELECT
        country_name,
        COUNT(*) AS employees
    FROM main_gold.dim_employee
    WHERE valid_to = TIMESTAMP '9999-12-31'
      AND is_active
    GROUP BY country_name
    ORDER BY employees DESC
    """
)

if country_counts is not None and not country_counts.empty:
    st.bar_chart(
        country_counts.set_index("country_name")[["employees"]]
    )


# ── Workforce: employees by department ───────────────────────────────────

st.subheader("Employees by department")

department_counts = load_data(
    """
    SELECT
        department_name,
        COUNT(*) AS employees
    FROM main_gold.dim_employee
    WHERE valid_to = TIMESTAMP '9999-12-31'
      AND is_active
    GROUP BY department_name
    ORDER BY employees DESC
    """
)

if department_counts is not None and not department_counts.empty:
    st.bar_chart(
        department_counts.set_index("department_name")[["employees"]]
    )


# ── Client engagement: top 10 clients ────────────────────────────────────

st.subheader("Top 10 clients by hours")

top_clients = load_data(
    """
    SELECT
        c.client_name,
        SUM(f.hours) AS total_hours
    FROM main_gold.fact_timesheet f
    JOIN main_gold.dim_client c ON f.client_id = c.client_id
    JOIN main_gold.dim_date d ON f.date_key = d.date_key
    WHERE d.year = ?
    GROUP BY c.client_name
    ORDER BY total_hours DESC
    LIMIT 10
    """,
    [year],
)

if top_clients is not None and not top_clients.empty:
    st.bar_chart(
        top_clients.set_index("client_name")[["total_hours"]]
    )


# ── Bonus eligibility ────────────────────────────────────────────────────

st.subheader("Bonus eligibility — first half of 2026")

bonus = load_data(
    """
    WITH billable AS (
        SELECT
            e.employee_id,
            SUM(f.hours) AS billable_hours
        FROM main_gold.fact_timesheet f
        JOIN main_gold.dim_employee e ON f.employee_sk = e.employee_sk
        JOIN main_gold.dim_date d ON f.date_key = d.date_key
        WHERE f.is_chargeable
          AND d.year = 2026
          AND d.month <= 6
        GROUP BY e.employee_id
    )
    SELECT
        cur.employee_id,
        cur.first_name,
        cur.last_name,
        cur.department_name,
        b.billable_hours,
        cur.performance_review,
        b.billable_hours >= 400
            AND cur.performance_review >= 4 AS bonus_eligible
    FROM billable b
    JOIN main_gold.dim_employee cur
      ON b.employee_id = cur.employee_id
     AND cur.valid_to = TIMESTAMP '9999-12-31'
    WHERE cur.is_active
    ORDER BY b.billable_hours DESC
    """
)

if bonus is not None:
    st.dataframe(bonus, use_container_width=True, hide_index=True)


# ── Promotion eligibility ────────────────────────────────────────────────

st.subheader("Promotion eligibility")

promotion = load_data(
    """
    SELECT
        employee_id,
        first_name,
        last_name,
        department_name,
        level_title,
        performance_review
    FROM main_gold.dim_employee
    WHERE valid_to = TIMESTAMP '9999-12-31'
      AND is_active
      AND performance_review >= 4
      AND level_rank < (
          SELECT MAX(level_rank)
          FROM main_gold.dim_employee
          WHERE valid_to = TIMESTAMP '9999-12-31'
      )
    ORDER BY department_name, last_name
    """
)

if promotion is not None:
    st.dataframe(promotion, use_container_width=True, hide_index=True)