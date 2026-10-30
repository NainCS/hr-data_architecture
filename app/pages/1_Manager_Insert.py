
import streamlit as st
from datetime import date

from db import fetch_all, insert_record

def require_manager_login():
    if st.session_state.get("manager_logged_in"):
        if st.sidebar.button("Log out"):
            st.session_state.manager_logged_in = False
            st.rerun()
        return

    st.title("Manager login")

    with st.form("manager_login_form"):
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Log in")

    if submitted:
        if password == st.secrets["manager"]["password"]:
            st.session_state.manager_logged_in = True
            st.rerun()
        else:
            st.error("Incorrect password.")

    st.stop()

require_manager_login()

st.title("Manager")
st.write("Add new records to the HR database.")

# Load existing records for dropdown menus
try:
    countries = fetch_all(
        "SELECT country_id, name FROM countries ORDER BY name"
    )
    departments = fetch_all(
        "SELECT department_id, name FROM departments ORDER BY name"
    )
    job_levels = fetch_all(
        "SELECT level_id, title FROM job_levels ORDER BY level_rank"
    )
    clients = fetch_all(
        "SELECT client_id, name FROM clients ORDER BY name"
    )
    projects = fetch_all(
    "SELECT project_id, name FROM projects ORDER BY name"
    )
except Exception as e:
    st.error(f"Could not load database records: {e}")
    st.stop()


def show_insert_error(e):
    st.error(f"Could not save the record: {e}")


tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8, tab9 = st.tabs(
    ["Countries", "Departments", "Job Levels", "Clients", "Employees", "Projects", "Project Assignments", "Timesheets", "Client Feedback"]
)


# 1. Countries
with tab1:
    st.subheader("Add a Country")

    with st.form("country_form"):
        country_name = st.text_input("Country name")
        currency = st.text_input("Currency")
        region = st.text_input("Region")

        submitted = st.form_submit_button("Add Country")

    if submitted:
        if not country_name.strip() or not currency.strip() or not region.strip():
            st.warning("Please complete all fields.")
        else:
            try:
                insert_record(
                    """
                    INSERT INTO countries (name, currency, region)
                    VALUES (%s, %s, %s)
                    """,
                    (
                        country_name.strip(),
                        currency.strip(),
                        region.strip(),
                    ),
                )
                st.success("Country added successfully.")
            except Exception as e:
                show_insert_error(e)


# 2. Departments
with tab2:
    st.subheader("Add a Department")

    with st.form("department_form"):
        department_name = st.text_input("Department name")

        submitted = st.form_submit_button("Add Department")

    if submitted:
        if not department_name.strip():
            st.warning("Please enter a department name.")
        else:
            try:
                insert_record(
                    "INSERT INTO departments (name) VALUES (%s)",
                    (department_name.strip(),),
                )
                st.success("Department added successfully.")
            except Exception as e:
                show_insert_error(e)


# 3. Job Levels
with tab3:
    st.subheader("Add a Job Level")

    with st.form("job_level_form"):
        job_title = st.text_input("Job title")
        level_rank = st.number_input(
            "Level rank",
            min_value=1,
            step=1,
        )

        submitted = st.form_submit_button("Add Job Level")

    if submitted:
        if not job_title.strip():
            st.warning("Please enter a job title.")
        else:
            try:
                insert_record(
                    """
                    INSERT INTO job_levels (title, level_rank)
                    VALUES (%s, %s)
                    """,
                    (job_title.strip(), int(level_rank)),
                )
                st.success("Job level added successfully.")
            except Exception as e:
                show_insert_error(e)


# 4. Clients
with tab4:
    st.subheader("Add a Client")

    if not countries:
        st.warning("Please add a country before adding a client.")
    else:
        with st.form("client_form"):
            client_name = st.text_input("Client name")
            industry = st.text_input("Industry")

            selected_country = st.selectbox(
                "Country",
                countries,
                format_func=lambda row: row[1],
            )

            is_active = st.checkbox("Active client", value=True)

            submitted = st.form_submit_button("Add Client")

        if submitted:
            if not client_name.strip():
                st.warning("Please enter a client name.")
            else:
                try:
                    insert_record(
                        """
                        INSERT INTO clients
                            (name, industry, country_id, is_active)
                        VALUES (%s, %s, %s, %s)
                        """,
                        (
                            client_name.strip(),
                            industry.strip() or None,
                            selected_country[0],
                            is_active,
                        ),
                    )
                    st.success("Client added successfully.")
                except Exception as e:
                    show_insert_error(e)


# 5. Employees
with tab5:
    st.subheader("Add an Employee")

    if not countries or not departments or not job_levels:
        st.warning(
            "Please add at least one country, department and job level first."
        )
    else:
        with st.form("employee_form"):
            first_name = st.text_input("First name")
            last_name = st.text_input("Last name")
            email = st.text_input("Email")

            selected_country = st.selectbox(
                "Country",
                countries,
                format_func=lambda row: row[1],
            )

            selected_department = st.selectbox(
                "Department",
                departments,
                format_func=lambda row: row[1],
            )

            selected_level = st.selectbox(
                "Job level",
                job_levels,
                format_func=lambda row: row[1],
            )

            hire_date = st.date_input("Hire date", value=date.today())
            is_active = st.checkbox("Active employee", value=True)

            performance_review = st.selectbox(
                "Performance review (optional)",
                [None, 1, 2, 3, 4, 5],
                format_func=lambda value: (
                    "Not provided" if value is None else str(value)
                ),
            )

            submitted = st.form_submit_button("Add Employee")

        if submitted:
            if (
                not first_name.strip()
                or not last_name.strip()
                or not email.strip()
            ):
                st.warning("Please complete the name and email fields.")
            else:
                try:
                    insert_record(
                        """
                        INSERT INTO employees (
                            first_name,
                            last_name,
                            email,
                            country_id,
                            department_id,
                            level_id,
                            hire_date,
                            is_active,
                            performance_review
                        )
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                        """,
                        (
                            first_name.strip(),
                            last_name.strip(),
                            email.strip(),
                            selected_country[0],
                            selected_department[0],
                            selected_level[0],
                            hire_date,
                            is_active,
                            performance_review,
                        ),
                    )
                    st.success("Employee added successfully.")
                except Exception as e:
                    show_insert_error(e)

# Projects
with tab6:
    st.subheader("Add a Project")

    if not clients:
        st.warning("Please add a client before adding a project.")
    else:
        project_name = st.text_input("Project name")

        selected_client = st.selectbox(
            "Client",
            clients,
            format_func=lambda row: row[1],
            key="project_client",
        )

        status = st.selectbox(
            "Status",
            ["planned", "active", "completed", "cancelled"],
            key="project_status",
        )

        start_date = st.date_input(
            "Start date",
            value=date.today(),
            key="project_start_date",
        )

        has_end_date = st.checkbox("Add end date")

        end_date = None
        if has_end_date:
            end_date = st.date_input(
                "End date",
                value=start_date,
                key="project_end_date",
            )

            budget = st.number_input(
                "Budget (optional)",
                min_value=0.0,
                value=0.0,
                step=100.0,
                key="project_budget",
            )
            submitted = st.button("Add Project")

        if submitted:
            if not project_name.strip():
                st.warning("Please enter a project name.")
            elif end_date is not None and end_date < start_date:
                st.warning("End date cannot be before the start date.")
            else:
                try:
                    insert_record(
                        """
                        INSERT INTO projects
                            (client_id, name, status, start_date, end_date, budget)
                        VALUES (%s, %s, %s, %s, %s, %s)
                        """,
                        (
                            selected_client[0],
                            project_name.strip(),
                            status,
                            start_date,
                            end_date,
                            budget if budget > 0 else None,
                        ),
                    )
                    st.success("Project added successfully.")
                except Exception as e:
                    show_insert_error(e)

# Project Assignments
with tab7:
    st.subheader("Assign an Employee to a Project")

    employees = fetch_all(
        """
        SELECT employee_id, first_name, last_name
        FROM employees ORDER BY last_name, first_name
        """
    )

    if not employees or not projects:
        st.warning("Please add employees and projects first.")
    else:
        with st.form("assignment_form"):
            selected_employee = st.selectbox(
                "Employee",
                employees,
                format_func=lambda row: f"{row[1]} {row[2]} (ID: {row[0]})",
            )
            selected_project = st.selectbox(
                "Project", projects, format_func=lambda row: row[1]
            )
            project_role = st.text_input("Project role (optional)")
            assigned_from = st.date_input("Assigned from", value=date.today())
            has_assigned_to = st.checkbox("Add assignment end date")
            assigned_to = None
            if has_assigned_to:
                assigned_to = st.date_input(
                    "Assigned to", value=assigned_from
                )
            submitted = st.form_submit_button("Assign Employee")

        if submitted:
            if assigned_to is not None and assigned_to < assigned_from:
                st.warning("End date cannot be before start date.")
            else:
                try:
                    insert_record(
                        """
                        INSERT INTO project_assignments
                            (employee_id, project_id, project_role,
                             assigned_from, assigned_to)
                        VALUES (%s, %s, %s, %s, %s)
                        """,
                        (
                            selected_employee[0],
                            selected_project[0],
                            project_role.strip() or None,
                            assigned_from,
                            assigned_to,
                        ),
                    )
                    st.success("Employee assigned successfully.")
                except Exception as e:
                    show_insert_error(e)

# Timesheets
with tab8:
    st.subheader("Add a Timesheet")

    employees = fetch_all(
        """
        SELECT employee_id, first_name, last_name
        FROM employees ORDER BY last_name, first_name
        """
    )

    if not employees or not projects:
        st.warning("Please add employees and projects first.")
    else:
        with st.form("timesheet_form"):
            selected_employee = st.selectbox(
                "Employee",
                employees,
                format_func=lambda row: f"{row[1]} {row[2]} (ID: {row[0]})",
            )
            selected_project = st.selectbox(
                "Project", projects, format_func=lambda row: row[1]
            )
            work_date = st.date_input("Work date", value=date.today())
            hours = st.number_input(
                "Hours worked", min_value=0.25, max_value=24.0,
                value=8.0, step=0.25
            )
            is_chargeable = st.checkbox("Chargeable hours", value=True)
            submitted = st.form_submit_button("Add Timesheet")

        if submitted:
            try:
                insert_record(
                    """
                    INSERT INTO timesheets
                        (employee_id, project_id, work_date, hours, is_chargeable)
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (
                        selected_employee[0],
                        selected_project[0],
                        work_date,
                        hours,
                        is_chargeable,
                    ),
                )
                st.success("Timesheet added successfully.")
            except Exception as e:
                show_insert_error(e)

# Client Feedback
with tab9:
    st.subheader("Add Client Feedback")

    if not projects:
        st.warning("Please add a project before adding feedback.")
    else:
        with st.form("feedback_form"):
            selected_project = st.selectbox(
                "Project", projects, format_func=lambda row: row[1]
            )
            rating = st.selectbox("Rating (1–5)", [1, 2, 3, 4, 5])
            comment = st.text_area("Comment (optional)")
            submitted = st.form_submit_button("Add Feedback")

        if submitted:
            try:
                insert_record(
                    """
                    INSERT INTO client_feedback (project_id, rating, comment)
                    VALUES (%s, %s, %s)
                    """,
                    (
                        selected_project[0],
                        rating,
                        comment.strip() or None,
                    ),
                )
                st.success("Client feedback added successfully.")
            except Exception as e:
                show_insert_error(e)