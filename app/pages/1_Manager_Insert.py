
import streamlit as st
from datetime import date

from db import fetch_all, insert_record, update_record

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
if "flash" in st.session_state:
    st.success(st.session_state.pop("flash"))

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

    st.divider()
    st.subheader("Edit a Country")

    countries_to_edit = fetch_all(
        """
        SELECT country_id, name, currency, region
        FROM countries
        ORDER BY name
        """
    )

    if countries_to_edit:
        selected_country = st.selectbox(
            "Choose a country",
            countries_to_edit,
            format_func=lambda row: f"{row[1]} (ID: {row[0]})",
            key="edit_country_select",
        )

        with st.form("edit_country_form"):
            edit_name = st.text_input(
                "Country name",
                value=selected_country[1],
            )
            edit_currency = st.text_input(
                "Currency",
                value=selected_country[2],
            )
            edit_region = st.text_input(
                "Region",
                value=selected_country[3],
            )

            save_changes = st.form_submit_button("Save changes")

        if save_changes:
            if (
                not edit_name.strip()
                or not edit_currency.strip()
                or not edit_region.strip()
            ):
                st.warning("Please complete all fields.")
            else:
                try:
                    rows = update_record(
                        """
                        UPDATE countries
                        SET name = %s, currency = %s, region = %s
                        WHERE country_id = %s
                        """,
                        (
                            edit_name.strip(),
                            edit_currency.strip(),
                            edit_region.strip(),
                            selected_country[0],
                        ),
                    )

                    if rows:
                        st.session_state["flash"] = "Country updated successfully."
                        st.rerun()
                    else:
                        st.warning("Country was not found.")
                except Exception as e:
                    st.error(f"Could not update country: {e}")
    else:
        st.info("There are no countries to edit yet.")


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

    st.divider()
    st.subheader("Edit a Department")

    departments_to_edit = fetch_all(
        """
        SELECT department_id, name
        FROM departments
        ORDER BY name
        """
    )

    if departments_to_edit:
        selected_department = st.selectbox(
            "Choose a department",
            departments_to_edit,
            format_func=lambda row: f"{row[1]} (ID: {row[0]})",
            key="edit_department_select",
        )

        with st.form("edit_department_form"):
            edit_department_name = st.text_input(
                "Department name",
                value=selected_department[1],
            )
            save_department = st.form_submit_button("Save changes")

        if save_department:
            if not edit_department_name.strip():
                st.warning("Please enter a department name.")
            else:
                try:
                    rows = update_record(
                        """
                        UPDATE departments
                        SET name = %s
                        WHERE department_id = %s
                        """,
                        (
                            edit_department_name.strip(),
                            selected_department[0],
                        ),
                    )

                    if rows:
                        st.session_state["flash"] = "Department updated successfully."
                        st.rerun()
                    else:
                        st.warning("Department was not found.")
                except Exception as e:
                    st.error(f"Could not update department: {e}")
    else:
        st.info("There are no departments to edit yet.")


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

    st.divider()
    st.subheader("Edit a Job Level")

    levels_to_edit = fetch_all(
        """
        SELECT level_id, title, level_rank
        FROM job_levels
        ORDER BY level_rank
        """
    )

    if levels_to_edit:
        selected_level = st.selectbox(
            "Choose a job level",
            levels_to_edit,
            format_func=lambda row: (
                f"{row[1]} (Rank: {row[2]})"
            ),
            key="edit_level_select",
        )

        with st.form("edit_level_form"):
            edit_level_title = st.text_input(
                "Job level title",
                value=selected_level[1],
            )
            edit_level_rank = st.number_input(
                "Level rank",
                min_value=1,
                step=1,
                value=int(selected_level[2]),
            )
            save_level = st.form_submit_button("Save changes")

        if save_level:
            if not edit_level_title.strip():
                st.warning("Please enter a job level title.")
            else:
                try:
                    rows = update_record(
                        """
                        UPDATE job_levels
                        SET title = %s, level_rank = %s
                        WHERE level_id = %s
                        """,
                        (
                            edit_level_title.strip(),
                            int(edit_level_rank),
                            selected_level[0],
                        ),
                    )

                    if rows:
                        st.session_state["flash"] = "Job level updated successfully."
                        st.rerun()
                    else:
                        st.warning("Job level was not found.")
                except Exception as e:
                    st.error(f"Could not update job level: {e}")
    else:
        st.info("There are no job levels to edit yet.")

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

    st.divider()
    st.subheader("Edit a Client")

    clients_to_edit = fetch_all(
        """
        SELECT client_id, name, industry, country_id, is_active
        FROM clients
        ORDER BY name
        """
    )

    if clients_to_edit and countries:
        selected_client_edit = st.selectbox(
            "Choose a client",
            clients_to_edit,
            format_func=lambda row: f"{row[1]} (ID: {row[0]})",
            key="edit_client_select",
        )

        with st.form(f"edit_client_form_{selected_client_edit[0]}"):
            edit_client_name = st.text_input(
                "Client name",
                value=selected_client_edit[1],
            )
            edit_client_industry = st.text_input(
                "Industry",
                value=selected_client_edit[2] or "",
            )

            country_ids = [row[0] for row in countries]
            country_index = country_ids.index(selected_client_edit[3])

            edit_client_country = st.selectbox(
                "Country",
                countries,
                index=country_index,
                format_func=lambda row: row[1],
            )

            edit_client_active = st.checkbox(
                "Active client",
                value=selected_client_edit[4],
            )

            save_client = st.form_submit_button("Save changes")

        if save_client:
            if not edit_client_name.strip():
                st.warning("Please enter a client name.")
            else:
                try:
                    rows = update_record(
                        """
                        UPDATE clients
                        SET name = %s,
                            industry = %s,
                            country_id = %s,
                            is_active = %s
                        WHERE client_id = %s
                        """,
                        (
                            edit_client_name.strip(),
                            edit_client_industry.strip() or None,
                            edit_client_country[0],
                            edit_client_active,
                            selected_client_edit[0],
                        ),
                    )

                    if rows:
                        st.session_state["flash"] = "Client updated successfully."
                        st.rerun()
                    else:
                        st.warning("Client was not found.")
                except Exception as e:
                    st.error(f"Could not update client: {e}")
    elif not clients_to_edit:
        st.info("There are no clients to edit yet.")
    else:
        st.warning("Please add a country before editing clients.")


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
    st.divider()
    st.subheader("Edit an Employee")

    employees_to_edit = fetch_all(
        """
        SELECT employee_id, first_name, last_name, email,
               country_id, department_id, level_id, hire_date,
               is_active, performance_review
        FROM employees
        ORDER BY last_name, first_name
        """
    )

    if employees_to_edit:
        selected_employee_edit = st.selectbox(
            "Choose an employee",
            employees_to_edit,
            format_func=lambda row: (
                f"{row[1]} {row[2]} (ID: {row[0]})"
            ),
            key="edit_employee_select",
        )

        with st.form(f"edit_employee_form_{selected_employee_edit[0]}"):
            edit_first_name = st.text_input(
                "First name", value=selected_employee_edit[1]
            )
            edit_last_name = st.text_input(
                "Last name", value=selected_employee_edit[2]
            )
            edit_email = st.text_input(
                "Email", value=selected_employee_edit[3]
            )

            country_ids = [row[0] for row in countries]
            country_index = country_ids.index(selected_employee_edit[4])
            edit_country = st.selectbox(
                "Country",
                countries,
                index=country_index,
                format_func=lambda row: row[1],
            )

            department_ids = [row[0] for row in departments]
            department_index = department_ids.index(selected_employee_edit[5])
            edit_department = st.selectbox(
                "Department",
                departments,
                index=department_index,
                format_func=lambda row: row[1],
            )

            level_ids = [row[0] for row in job_levels]
            level_index = level_ids.index(selected_employee_edit[6])
            edit_level = st.selectbox(
                "Job level",
                job_levels,
                index=level_index,
                format_func=lambda row: row[1],
            )

            edit_hire_date = st.date_input(
                "Hire date", value=selected_employee_edit[7]
            )
            edit_is_active = st.checkbox(
                "Active employee",
                value=selected_employee_edit[8],
            )

            review_options = [None, 1, 2, 3, 4, 5]
            current_review_index = review_options.index(
                selected_employee_edit[9]
            )
            edit_review = st.selectbox(
                "Performance review",
                review_options,
                index=current_review_index,
                format_func=lambda value: (
                    "Not provided" if value is None else str(value)
                ),
            )

            save_employee = st.form_submit_button("Save employee changes")

        if save_employee:
            if (
                not edit_first_name.strip()
                or not edit_last_name.strip()
                or not edit_email.strip()
            ):
                st.warning("Please complete the name and email fields.")
            else:
                try:
                    rows = update_record(
                        """
                        UPDATE employees
                        SET first_name = %s,
                            last_name = %s,
                            email = %s,
                            country_id = %s,
                            department_id = %s,
                            level_id = %s,
                            hire_date = %s,
                            is_active = %s,
                            performance_review = %s
                        WHERE employee_id = %s
                        """,
                        (
                            edit_first_name.strip(),
                            edit_last_name.strip(),
                            edit_email.strip(),
                            edit_country[0],
                            edit_department[0],
                            edit_level[0],
                            edit_hire_date,
                            edit_is_active,
                            edit_review,
                            selected_employee_edit[0],
                        ),
                    )

                    if rows:
                        st.session_state["flash"] = "Employee updated successfully."
                        st.rerun()
                    else:
                        st.warning("Employee was not found.")
                except Exception as e:
                    st.error(f"Could not update employee: {e}")
    else:
        st.info("There are no employees to edit yet.")

# 6. Projects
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

    st.divider()
    st.subheader("Edit a Project")

    projects_to_edit = fetch_all(
        """
        SELECT project_id, client_id, name, status,
               start_date, end_date, budget
        FROM projects
        ORDER BY name
        """
    )

    if projects_to_edit:
        selected_project_edit = st.selectbox(
            "Choose a project",
            projects_to_edit,
            format_func=lambda row: f"{row[2]} (ID: {row[0]})",
            key="edit_project_select",
        )

        project_id = selected_project_edit[0]

        has_project_end_date = st.checkbox(
            "Project has an end date",
            value=selected_project_edit[5] is not None,
            key=f"edit_project_has_end_{project_id}",
        )

        edit_project_end_date = None
        if has_project_end_date:
            edit_project_end_date = st.date_input(
                "End date",
                value=(
                    selected_project_edit[5]
                    if selected_project_edit[5] is not None
                    else selected_project_edit[4]
                ),
                key=f"edit_project_end_date_{project_id}",
            )

        with st.form(f"edit_project_form_{project_id}"):
            client_ids = [row[0] for row in clients]
            client_index = client_ids.index(selected_project_edit[1])
            edit_project_client = st.selectbox(
                "Client",
                clients,
                index=client_index,
                format_func=lambda row: row[1],
            )

            edit_project_name = st.text_input(
                "Project name", value=selected_project_edit[2]
            )

            project_statuses = [
                "planned", "active", "completed", "cancelled"
            ]
            status_index = project_statuses.index(selected_project_edit[3])
            edit_project_status = st.selectbox(
                "Status",
                project_statuses,
                index=status_index,
            )

            edit_project_start = st.date_input(
                "Start date", value=selected_project_edit[4]
            )

            current_budget = (
                float(selected_project_edit[6])
                if selected_project_edit[6] is not None
                else 0.0
            )
            edit_project_budget = st.number_input(
                "Budget (0 means no budget)",
                min_value=0.0,
                value=current_budget,
                step=100.0,
            )

            save_project = st.form_submit_button("Save project changes")

        if save_project:
            if not edit_project_name.strip():
                st.warning("Please enter a project name.")
            elif (
                edit_project_end_date is not None
                and edit_project_end_date < edit_project_start
            ):
                st.warning("End date cannot be before the start date.")
            else:
                try:
                    rows = update_record(
                        """
                        UPDATE projects
                        SET client_id = %s,
                            name = %s,
                            status = %s,
                            start_date = %s,
                            end_date = %s,
                            budget = %s
                        WHERE project_id = %s
                        """,
                        (
                            edit_project_client[0],
                            edit_project_name.strip(),
                            edit_project_status,
                            edit_project_start,
                            edit_project_end_date,
                            (
                                edit_project_budget
                                if edit_project_budget > 0
                                else None
                            ),
                            project_id,
                        ),
                    )

                    if rows:
                        st.session_state["flash"] = "Project updated successfully."
                        st.rerun()
                    else:
                        st.warning("Project was not found.")
                except Exception as e:
                    st.error(f"Could not update project: {e}")
    else:
        st.info("There are no projects to edit yet.")

# 7. Project Assignments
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
        selected_employee = st.selectbox(
            "Employee",
            employees,
            format_func=lambda row: f"{row[1]} {row[2]} (ID: {row[0]})",
            key="assign_employee",
        )
        selected_project = st.selectbox(
            "Project",
            projects,
            format_func=lambda row: row[1],
            key="assign_project",
        )
        project_role = st.text_input("Project role (optional)", key="assign_role")
        assigned_from = st.date_input("Assigned from", value=date.today(), key="assign_from")

        has_assigned_to = st.checkbox("Add assignment end date")
        assigned_to = None
        if has_assigned_to:
            assigned_to = st.date_input("Assigned to", value=assigned_from, key="assign_to")

        submitted = st.button("Assign Employee")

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

    st.divider()
    st.subheader("Edit a Project Assignment")

    assignments_to_edit = fetch_all(
        """
        SELECT assignment_id, employee_id, project_id, project_role,
               assigned_from, assigned_to
        FROM project_assignments
        ORDER BY assigned_from DESC
        LIMIT 200
        """
    )

    if assignments_to_edit and employees and projects:
        selected_assignment = st.selectbox(
            "Choose an assignment",
            assignments_to_edit,
            format_func=lambda row: (
                f"Assignment {row[0]} — Employee {row[1]}, Project {row[2]}"
            ),
            key="edit_assignment_select",
        )

        assignment_id = selected_assignment[0]

        has_assignment_end = st.checkbox(
            "Assignment has an end date",
            value=selected_assignment[5] is not None,
            key=f"edit_assignment_has_end_{assignment_id}",
        )

        edit_assigned_to = None
        if has_assignment_end:
            edit_assigned_to = st.date_input(
                "Assigned to",
                value=(
                    selected_assignment[5]
                    if selected_assignment[5] is not None
                    else selected_assignment[4]
                ),
                key=f"edit_assignment_end_date_{assignment_id}",
            )

        with st.form(f"edit_assignment_form_{assignment_id}"):
            employee_ids = [row[0] for row in employees]
            employee_index = employee_ids.index(selected_assignment[1])
            edit_assignment_employee = st.selectbox(
                "Employee",
                employees,
                index=employee_index,
                format_func=lambda row: f"{row[1]} {row[2]} (ID: {row[0]})",
            )

            project_ids = [row[0] for row in projects]
            project_index = project_ids.index(selected_assignment[2])
            edit_assignment_project = st.selectbox(
                "Project",
                projects,
                index=project_index,
                format_func=lambda row: row[1],
            )

            edit_project_role = st.text_input(
                "Project role",
                value=selected_assignment[3] or "",
            )

            edit_assigned_from = st.date_input(
                "Assigned from",
                value=selected_assignment[4],
            )

            save_assignment = st.form_submit_button(
                "Save assignment changes"
            )

        if save_assignment:
            if (
                edit_assigned_to is not None
                and edit_assigned_to < edit_assigned_from
            ):
                st.warning("End date cannot be before start date.")
            else:
                try:
                    rows = update_record(
                        """
                        UPDATE project_assignments
                        SET employee_id = %s,
                            project_id = %s,
                            project_role = %s,
                            assigned_from = %s,
                            assigned_to = %s
                        WHERE assignment_id = %s
                        """,
                        (
                            edit_assignment_employee[0],
                            edit_assignment_project[0],
                            edit_project_role.strip() or None,
                            edit_assigned_from,
                            edit_assigned_to,
                            assignment_id,
                        ),
                    )

                    if rows:
                        st.session_state["flash"] = "Assignment updated successfully."
                        st.rerun()
                    else:
                        st.warning("Assignment was not found.")
                except Exception as e:
                    st.error(f"Could not update assignment: {e}")
    else:
        st.info("Add employees and projects before editing assignments.")

# 8. Timesheets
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

    st.divider()
    st.subheader("Edit a Timesheet")

    timesheets_to_edit = fetch_all(
        """
        SELECT timesheet_id, employee_id, project_id,
               work_date, hours, is_chargeable
        FROM timesheets
        ORDER BY work_date DESC
        LIMIT 200
        """
    )

    if timesheets_to_edit and employees and projects:
        selected_timesheet = st.selectbox(
            "Choose a timesheet",
            timesheets_to_edit,
            format_func=lambda row: (
                f"Timesheet {row[0]} — {row[3]}, "
                f"Employee {row[1]}, Project {row[2]}"
            ),
            key="edit_timesheet_select",
        )

        with st.form(f"edit_timesheet_form_{selected_timesheet[0]}"):
            employee_ids = [row[0] for row in employees]
            employee_index = employee_ids.index(selected_timesheet[1])
            edit_timesheet_employee = st.selectbox(
                "Employee",
                employees,
                index=employee_index,
                format_func=lambda row: f"{row[1]} {row[2]} (ID: {row[0]})",
            )

            project_ids = [row[0] for row in projects]
            project_index = project_ids.index(selected_timesheet[2])
            edit_timesheet_project = st.selectbox(
                "Project",
                projects,
                index=project_index,
                format_func=lambda row: row[1],
            )

            edit_work_date = st.date_input(
                "Work date",
                value=selected_timesheet[3],
            )

            edit_hours = st.number_input(
                "Hours worked",
                min_value=0.25,
                max_value=24.0,
                value=float(selected_timesheet[4]),
                step=0.25,
            )

            edit_is_chargeable = st.checkbox(
                "Chargeable hours",
                value=selected_timesheet[5],
            )

            save_timesheet = st.form_submit_button(
                "Save timesheet changes"
            )

        if save_timesheet:
            try:
                rows = update_record(
                    """
                    UPDATE timesheets
                    SET employee_id = %s,
                        project_id = %s,
                        work_date = %s,
                        hours = %s,
                        is_chargeable = %s
                    WHERE timesheet_id = %s
                    """,
                    (
                        edit_timesheet_employee[0],
                        edit_timesheet_project[0],
                        edit_work_date,
                        edit_hours,
                        edit_is_chargeable,
                        selected_timesheet[0],
                    ),
                )

                if rows:
                    st.session_state["flash"] = "Timesheet updated successfully."
                    st.rerun()
                else:
                    st.warning("Timesheet was not found.")
            except Exception as e:
                st.error(f"Could not update timesheet: {e}")
    else:
        st.info("Add employees and projects before editing timesheets.")


# 9. Client Feedback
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

    st.divider()
    st.subheader("Edit Client Feedback")

    feedback_to_edit = fetch_all(
        """
        SELECT feedback_id, project_id, rating, comment
        FROM client_feedback
        ORDER BY feedback_date DESC
        LIMIT 200
        """
    )

    if feedback_to_edit and projects:
        selected_feedback = st.selectbox(
            "Choose feedback",
            feedback_to_edit,
            format_func=lambda row: (
                f"Feedback {row[0]} — Project {row[1]}, "
                f"rating {row[2]}"
            ),
            key="edit_feedback_select",
        )

        with st.form(f"edit_feedback_form_{selected_feedback[0]}"):
            project_ids = [row[0] for row in projects]
            project_index = project_ids.index(selected_feedback[1])
            edit_feedback_project = st.selectbox(
                "Project",
                projects,
                index=project_index,
                format_func=lambda row: row[1],
            )

            rating_options = [1, 2, 3, 4, 5]
            rating_index = rating_options.index(selected_feedback[2])
            edit_feedback_rating = st.selectbox(
                "Rating (1–5)",
                rating_options,
                index=rating_index,
            )

            edit_feedback_comment = st.text_area(
                "Comment",
                value=selected_feedback[3] or "",
            )

            save_feedback = st.form_submit_button(
                "Save feedback changes"
            )

        if save_feedback:
            try:
                rows = update_record(
                    """
                    UPDATE client_feedback
                    SET project_id = %s,
                        rating = %s,
                        comment = %s
                    WHERE feedback_id = %s
                    """,
                    (
                        edit_feedback_project[0],
                        edit_feedback_rating,
                        edit_feedback_comment.strip() or None,
                        selected_feedback[0],
                    ),
                )

                if rows:
                    st.session_state["flash"] = "Feedback updated successfully."
                    st.rerun()
                else:
                    st.warning("Feedback was not found.")
            except Exception as e:
                st.error(f"Could not update feedback: {e}")
    else:
        st.info("There is no feedback to edit yet.")