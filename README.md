# HR Data Architecture (International Business HR)

A mixed OLTP/OLAP data platform that brings HR, client and project data together.
Managers insert and update records through a web page, a nightly batch pipeline
moves the data into a data warehouse, and everyone can read a dashboard about
employee productivity, client engagement and bonus/promotion eligibility.

```
Manager ──► Streamlit "Manager Insert" page ──► PostgreSQL 17 in Docker (OLTP, normalised)
                                                   │
                                                   │  pipeline/extractor.py  (incremental, watermark on updated_at)
                                                   ▼
                                 DuckDB  data/hr.duckdb
                                   bronze        raw copies, append-only (every version of a row)
                                   main_silver   cleaned, latest version of each row        ┐
                                   main_snapshots SCD2 history (employees, projects)        ├ dbt build
                                   main_gold     star schema: 4 dimensions + 2 facts        ┘ (models + tests)
                                                   │
All staff ◄── Streamlit "Dashboard" page (read-only) ◄┘
```

---

## 1. What you need to install (once)

| Tool | Why | Link |
|---|---|---|
| **Docker Desktop** | Runs the PostgreSQL database | https://www.docker.com/products/docker-desktop/ |
| **uv** | Installs Python 3.12 and every library for you | https://docs.astral.sh/uv/getting-started/installation/ |
| Git *(optional)* | Only needed to clone the repo from GitHub instead of using the zip (see step 0) | https://git-scm.com/downloads |

You do **not** need to install Python or any library yourself. `uv sync` (step 3)
reads `pyproject.toml` / `uv.lock` and installs the exact versions used:
dbt-duckdb, duckdb, pandas, SQLAlchemy, psycopg, Faker, Streamlit, matplotlib, python-dotenv.

Make sure **Docker Desktop is open and running** before step 4.

---

## 2. Project structure

```
hr-data_architecture/
├── README.md
├── pyproject.toml, uv.lock, .python-version   Python environment (managed by uv)
├── docker-compose.yml                         PostgreSQL 17 container (runs database/schema.sql on first start)
├── .env.example                               Template for the database settings  → copy to .env
├── .streamlit/                                Put secrets.toml here (manager password) → see step 2
├── .github/workflows/ci.yml                   CI: on every PR, builds everything from zero and runs all dbt tests
├── database/
│   ├── schema.sql                             OLTP tables, constraints, updated_at triggers
│   └── constraints_test.sql                   Bad inserts that must be rejected + index EXPLAIN ANALYZE test
├── pipeline/
│   ├── generator.py                           Fills PostgreSQL with fake (Faker) data
│   ├── extractor.py                           PostgreSQL → DuckDB bronze (first run full, then incremental)
│   └── run_pipeline.py                        Runs extractor + dbt build and prints the timings
├── hr_dbt/                                    dbt project (silver, snapshots, gold, tests); profiles.yml included
├── app/
│   ├── app.py                                 Streamlit home page
│   ├── db.py                                  Database helpers (Postgres writes, DuckDB read-only queries)
│   └── pages/1_Manager_Insert.py, 2_Dashboard.py
├── measurements/                              Pipeline timings (CSV), plot script and graph
└── ERDs/                                      Architecture diagram, OLTP ERD, star schema ERD
```

The `data/` folder (where `hr.duckdb` lives) is **not** included: the pipeline creates it.

---

## 3. How to run it

### Step 0 – Get the code and open a terminal in it

You can use **either** option. The steps after this are the same for both.

**Option A – From the submission zip**

Unzip it and open a terminal inside the `code` folder (the folder that contains this README):

```bash
cd path/to/hrproject/code
```

**Option B – Clone it from GitHub**

The same code, with the full commit history, is public at
**https://github.com/NainCS/hr-data_architecture** (default branch: `master`).

```bash
git clone https://github.com/NainCS/hr-data_architecture.git
cd hr-data_architecture
```

From here on, run every command from this folder, the one that contains this README.
All paths in the project are relative to it, so it doesn't matter where you place the folder.

### Step 1 – Database settings (`.env`)

Make a copy of `.env.example` called `.env`:

```bash
cp .env.example .env
```

You can keep the values as they are, or change the password.
If port **5432** is already used on your computer (for example by a local PostgreSQL),
change `POSTGRES_PORT` to `5433` in `.env`.

### Step 2 – Manager password (`.streamlit/secrets.toml`)

The manager page asks for a password. Create the file `.streamlit/secrets.toml` with:

```toml
[manager]
password = "choose_a_password"
```

### Step 3 – Install the Python environment

```bash
uv sync
```

### Step 4 – Start PostgreSQL

```bash
docker compose up -d
```

The first time, Docker downloads the `postgres:17` image and runs `database/schema.sql`,
which creates all the tables. Wait about 10 seconds before the next step.

### Step 5 – Generate sample data

```bash
uv run python pipeline/generator.py
```

This fills the empty database (10 countries, 7 departments, 5 job levels, 30 clients,
200 employees, 60 projects with teams, timesheets and client feedback). It refuses to run
if the database already has data.

### Step 6 – Run the pipeline

```bash
uv run python pipeline/run_pipeline.py
```

This does two things and prints how long each took:
1. **Extract:** copies PostgreSQL into the DuckDB `bronze` schema (`data/hr.duckdb`).
2. **`dbt build`:** builds silver, snapshots and gold, and runs **all dbt tests**.

In a real company this would run every night. Here you run it by hand.
Run it again at any time: the extractor only copies new or changed rows.

### Step 7 – Open the web app

```bash
uv run streamlit run app/app.py
```

Your browser opens at http://localhost:8501.
- **Manager Insert:** log in with the password from step 2, then add/update records (writes to PostgreSQL).
- **Dashboard:** read-only charts on the gold star schema (DuckDB).

New records from the manager page appear on the dashboard **after the next pipeline run** (step 6).

---

## 4. Optional: tests and measurements

**See history (SCD2) working**
1. Change a row in PostgreSQL, e.g. promote an employee from the manager page
   (or in SQL: `UPDATE employees SET level_id = level_id + 1 WHERE employee_id = 1 AND level_id < 5;`).
2. Run step 6 again. The extractor reports `1 new/changed rows` for that table, and
   `main_gold.dim_employee` now has two versions of that employee.

**OLTP constraint tests** – every statement in the first part should fail with an error
(that is the expected result):

```bash
docker exec -i hr_postgres psql -U hr_admin -d hr < database/constraints_test.sql
```

(Use the user and database names from your `.env` if you changed them.)

**Add more data (scalability measurements)**

```bash
uv run python pipeline/generator.py --add
uv run python pipeline/run_pipeline.py
```

Each `--add` adds new clients, employees and projects (sizes set by `ADD_*` at the top of
`generator.py`) with their timesheets and feedback. Our timings are in
`measurements/pipeline_times.csv`; redraw the graph with:

```bash
uv run python measurements/plot_pipeline_times.py
```

**Only dbt** (from inside `hr_dbt/`):

```bash
cd hr_dbt
uv run dbt build      # models + snapshots + tests
uv run dbt test       # tests only
```

---

## 5. Troubleshooting

| Problem | Fix |
|---|---|
| `IO Error: Could not set lock on file ... hr.duckdb` | DuckDB allows only one writer. Close/disconnect any other program that has `hr.duckdb` open (DataGrip, a notebook, a second pipeline run), then try again. |
| `port is already allocated` when starting Docker | Change `POSTGRES_PORT` in `.env` (e.g. to `5433`) and run `docker compose up -d` again. |
| Tables missing in PostgreSQL / want to start from zero | `schema.sql` only runs on a new, empty volume. Reset with `docker compose down -v` then `docker compose up -d`, and delete `data/hr.duckdb` (this also resets the SCD2 history). |
| `connection refused` from the generator or extractor | Docker Desktop is not running, or PostgreSQL is still starting. Check with `docker ps`. |
| Home page says "Warehouse not built yet" | Run step 6. |

To stop the database: `docker compose down` (your data is kept). `docker compose down -v` also deletes the data.
