
import os
import random
from datetime import date, timedelta
import sys

import pandas as pd
from dotenv import load_dotenv
from faker import Faker
from sqlalchemy import URL, create_engine

#Size for the first run
SEED = 42
NUM_CLIENTS = 30
NUM_EMPLOYEES = 200
NUM_PROJECTS = 60

#Size for add run 
ADD_CLIENTS = 700
ADD_EMPLOYEES = 1550
ADD_PROJECTS = 1600

Faker.seed(SEED)
random.seed(SEED)
fake = Faker()

def get_engine():
    """Connect to Postgres using the settings in .env (no password in the code)."""
    load_dotenv()
    url = URL.create(
        "postgresql+psycopg",
        username=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        host=os.environ["POSTGRES_HOST"],
        port=int(os.environ["POSTGRES_PORT"]),
        database=os.environ["POSTGRES_DB"],
    )
    return create_engine(url)


def read(query, engine, date_columns=()):
    """Run a SELECT and return a DataFrame. Date columns are turned into real dates."""
    df = pd.read_sql(query, engine)
    for column in date_columns:
        df[column] = pd.to_datetime(df[column]).dt.date
    return df


def insert(df, table, engine):
    """Add the DataFrame's rows to an existing table."""
    df.to_sql(table, engine, if_exists="append", index=False)
    print(f"{table}: {len(df)} rows")

def last_id(table, id_column, engine):
    return read(f"SELECT COALESCE(MAX({id_column}), 0) AS n FROM {table}", engine)["n"][0]

#Lookups tables, by hand for simplicity
def create_lookup_tables(engine):
    countries = pd.DataFrame(
        [
            ("France", "EUR", "Europe"),
            ("Ireland", "EUR", "Europe"),
            ("Spain", "EUR", "Europe"),
            ("United States", "USD", "North America"),
            ("Germany", "EUR", "Europe"),
            ("Canada", "CAD", "North America"),
            ("Australia", "AUD", "Oceania"),
            ("United Kingdom", "GBP", "Europe"),
            ("Brazil", "BRL", "Latin America"),
            ("India", "INR", "Asia Pacific"),
        ],
        columns=["name", "currency", "region"],
    )

    departments = pd.DataFrame(
        {"name": ["Data & Analytics", "Software Engineering", "Consulting",
                  "Design", "Sales", "Finance", "Human Resources"]}
    )

    job_levels = pd.DataFrame(
        [("Junior Analyst", 1), ("Analyst", 2), ("Senior Analyst", 3),
         ("Manager", 4), ("Director", 5)],
        columns=["title", "level_rank"],
    )

    insert(countries, "countries", engine)
    insert(departments, "departments", engine)
    insert(job_levels, "job_levels", engine)


# ============================================================
# 2. Clients
# ============================================================
INDUSTRIES = ["Retail", "Banking", "Healthcare", "Technology",
              "Energy", "Telecommunications", "Manufacturing", "Logistics"]


def create_clients(engine, how_many=NUM_CLIENTS):
    country_ids = read("SELECT country_id FROM countries", engine)["country_id"].tolist()

    rows = []
    for _ in range(how_many):
        rows.append({
            "name": fake.company(),
            "industry": random.choice(INDUSTRIES),
            "country_id": random.choice(country_ids),
            "is_active": random.random() < 0.90,
        })

    insert(pd.DataFrame(rows), "clients", engine)


# ============================================================
# 3. Employees
# ============================================================
LOCALES = {
    "France": "fr_FR",
    "Ireland": "en_IE",
    "Spain": "es_ES",
    "United States": "en_US",
    "Germany": "de_DE",
    "Canada": "en_CA",
    "Australia": "en_AU",
    "United Kingdom": "en_GB",
    "Brazil": "pt_BR",
    "India": "en_IN",
}


def make_email(first_name, last_name, used_emails):
    name_parts = f"{first_name}.{last_name}".lower().replace(" ", "").replace("'", "")
    email = f"{name_parts}@globalhr.com"

    number = 2
    while email in used_emails:
        email = f"{name_parts}{number}@globalhr.com"
        number += 1

    used_emails.add(email)
    return email


def create_employees(engine, how_many=NUM_EMPLOYEES):
    countries_db = read("SELECT country_id, name FROM countries", engine)
    department_ids = read("SELECT department_id FROM departments", engine)["department_id"].tolist()
    level_ids = read("SELECT level_id FROM job_levels", engine)["level_id"].tolist()

    # One Faker per country, so names match the country
    fakers = {}
    for _, row in countries_db.iterrows():
        fakers[row["country_id"]] = Faker(LOCALES.get(row["name"], "en_US"))
    country_ids = list(fakers.keys())

    used_emails = set(read("SELECT email FROM employees", engine)["email"])
    rows = []
    for _ in range(how_many):
        country_id = random.choice(country_ids)
        fake_local = fakers[country_id]

        first_name = fake_local.first_name()
        last_name = fake_local.last_name()
        hire_date = fake_local.date_between(start_date="-6y", end_date="today")

        if hire_date > date.today() - timedelta(days=180):
            performance_review = None          # hired recently: not reviewed yet
        else:
            performance_review = random.choices([1, 2, 3, 4, 5], weights=[5, 10, 35, 35, 15])[0]

        rows.append({
            "first_name": first_name,
            "last_name": last_name,
            "email": make_email(first_name, last_name, used_emails),
            "country_id": country_id,
            "department_id": random.choice(department_ids),
            "level_id": random.choice(level_ids),
            "hire_date": hire_date,
            "is_active": random.random() < 0.90,
            "performance_review": performance_review,
        })

    employees = pd.DataFrame(rows)
    employees["performance_review"] = employees["performance_review"].astype("Int64")
    insert(employees, "employees", engine)


# ============================================================
# 4. Projects
# ============================================================
PROJECT_TYPES = ["Migration", "Platform", "Audit", "Dashboard",
                 "Integration", "Optimisation", "Rollout", "Redesign"]


def create_projects(engine, how_many=NUM_PROJECTS):
    client_ids = read("SELECT client_id FROM clients", engine)["client_id"].tolist()
    today = date.today()

    rows = []
    for _ in range(how_many):
        start_date = fake.date_between(start_date="-2y", end_date="+60d")
        end_date = start_date + timedelta(days=random.randint(30, 365))

        # Status follows from the dates
        if start_date > today:
            status = "planned"
        elif end_date < today:
            status = "cancelled" if random.random() < 0.10 else "completed"
        else:
            status = "active"

        rows.append({
            "client_id": random.choice(client_ids),
            "name": f"{fake.word().title()} {random.choice(PROJECT_TYPES)}",
            "status": status,
            "start_date": start_date,
            "end_date": end_date,
            "budget": round(random.uniform(20_000, 500_000), 2),
        })

    insert(pd.DataFrame(rows), "projects", engine)


# ============================================================
# 5. Project assignments
# ============================================================
ROLES = ["Analyst", "Developer", "Consultant", "Designer", "Project Lead"]


def create_project_assignments(engine, after_project_id=0):
    projects_db = read(f"SELECT project_id, start_date, end_date FROM projects WHERE project_id > {after_project_id}",
                       engine, date_columns=["start_date", "end_date"])
    employees_db = read("SELECT employee_id, hire_date FROM employees",
                        engine, date_columns=["hire_date"])

    rows = []
    for _, project in projects_db.iterrows():
        # Only people who already worked here when the project started
        available = employees_db[employees_db["hire_date"] <= project["start_date"]]["employee_id"].tolist()
        if not available:
            continue

        # A random team of 3 to 6 people (fewer if not enough people are available)
        team_size = min(random.randint(3, 6), len(available))
        team = random.sample(available, team_size)

        for employee_id in team:
            rows.append({
                "employee_id": employee_id,
                "project_id": project["project_id"],
                "project_role": random.choice(ROLES),
                "assigned_from": project["start_date"],
                "assigned_to": project["end_date"],
            })

    insert(pd.DataFrame(rows), "project_assignments", engine)


# ============================================================
# 6. Timesheets
# ============================================================
def create_timesheets(engine, after_assignment_id=0):
    assignments_db = read(
        f"SELECT employee_id, project_id, assigned_from, assigned_to FROM project_assignments "
        f"WHERE assignment_id > {after_assignment_id}",
        engine, date_columns=["assigned_from", "assigned_to"],
    )
    today = date.today()

    rows = []
    for _, assignment in assignments_db.iterrows():
        last_day = min(assignment["assigned_to"], today)        # no hours in the future

        # freq="B" = business days, so weekdays only
        for work_date in pd.date_range(assignment["assigned_from"], last_day, freq="B"):
            if random.random() < 0.8:                            # not on this project every single day
                rows.append({
                    "employee_id": assignment["employee_id"],
                    "project_id": assignment["project_id"],
                    "work_date": work_date.date(),
                    "hours": random.choice([2, 3, 4, 5, 6, 7, 7.5, 8]),
                    "is_chargeable": random.random() < 0.85,
                })

    insert(pd.DataFrame(rows), "timesheets", engine)


# ============================================================
# 7. Client feedback
# ============================================================
def create_client_feedback(engine, after_project_id=0):
    rated_projects = read(
        f"SELECT project_id, start_date, end_date FROM projects "
        f"WHERE status IN ('active', 'completed') AND project_id > {after_project_id}",
        engine, date_columns=["start_date", "end_date"],
    )
    today = date.today()

    rows = []
    for _, project in rated_projects.iterrows():
        last_day = min(project["end_date"], today)

        for _ in range(random.randint(1, 3)):                     # 1 to 3 ratings per project
            rows.append({
                "project_id": project["project_id"],
                "rating": random.choices([1, 2, 3, 4, 5], weights=[5, 10, 25, 35, 25])[0],
                "comment": fake.sentence() if random.random() < 0.6 else None,
                "feedback_date": fake.date_between(start_date=project["start_date"], end_date=last_day),
            })

    insert(pd.DataFrame(rows), "client_feedback", engine)


def build_full_history(engine):
    """First run: the whole company history, in orderd"""
    create_lookup_tables(engine)
    create_clients(engine)
    create_employees(engine)
    create_projects(engine)
    create_project_assignments(engine)
    create_timesheets(engine)
    create_client_feedback(engine)

def add_more_data(engine):
    """Later runs: new data on top of what is there"""
    random.seed()
    Faker.seed(random.randint(0, 1_000_000))

    last_project = last_id("projects", "project_id", engine)
    last_assignment = last_id("project_assignments", "assignment_id", engine)

    create_clients(engine, how_many=ADD_CLIENTS)
    create_employees(engine, how_many=ADD_EMPLOYEES)
    create_projects(engine, how_many=ADD_PROJECTS)
    create_project_assignments(engine, after_project_id=last_project)
    create_timesheets(engine, after_assignment_id=last_assignment)
    create_client_feedback(engine, after_project_id=last_project)


def main():
    engine = get_engine()
    has_data = last_id("countries", "country_id", engine) > 0

    if "--add" in sys.argv:
        if not has_data:
            print("The database is empty, Run without --add first.")
            return
        add_more_data(engine)
    else:
        if has_data:
            print("The database already has data. to ADD more, run:")
            print("    uv run python pipeline/generator.py --add")
            print("To start fresh, run:")
            print("    docker compose down -v")
            print("    docker compose up -d")
            return
        build_full_history(engine)

    print("Done")

if __name__ == "__main__":
    main()