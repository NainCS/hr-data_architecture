--HR OLTP Schema


--Function that allow the update to get the timestamp

CREATE FUNCTION set_updated_at() RETURNS trigger AS $$
BEGIN
    NEW.updated_at = now();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
 
 
 
CREATE TABLE countries (
    country_id   SERIAL PRIMARY KEY,
    name         VARCHAR(120) NOT NULL,
    currency     VARCHAR(50)  NOT NULL,
    region       VARCHAR(50)  NOT NULL,
    created_at   TIMESTAMP    NOT NULL DEFAULT now(),
    updated_at   TIMESTAMP    NOT NULL DEFAULT now()
);
 
CREATE TABLE departments (
    department_id  SERIAL PRIMARY KEY,
    name           VARCHAR(120) NOT NULL UNIQUE,
    created_at     TIMESTAMP    NOT NULL DEFAULT now(),
    updated_at     TIMESTAMP    NOT NULL DEFAULT now()
);
 
CREATE TABLE job_levels (
    level_id    SERIAL PRIMARY KEY,
    title       VARCHAR(120) NOT NULL UNIQUE,
    level_rank  INT          NOT NULL,
    created_at  TIMESTAMP    NOT NULL DEFAULT now(),
    updated_at  TIMESTAMP    NOT NULL DEFAULT now()
);
 
 
CREATE TABLE clients (
    client_id   SERIAL PRIMARY KEY,
    name        VARCHAR(120) NOT NULL,
    industry    VARCHAR(150),
    country_id  INT          NOT NULL REFERENCES countries (country_id),
    is_active   BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at  TIMESTAMP    NOT NULL DEFAULT now(),
    updated_at  TIMESTAMP    NOT NULL DEFAULT now()
);
 
CREATE TABLE employees (
    employee_id         SERIAL PRIMARY KEY,
    first_name          VARCHAR(100) NOT NULL,
    last_name           VARCHAR(100) NOT NULL,
    email               VARCHAR(150) NOT NULL UNIQUE,
    country_id          INT          NOT NULL REFERENCES countries (country_id),
    department_id       INT          NOT NULL REFERENCES departments (department_id),
    level_id            INT          NOT NULL REFERENCES job_levels (level_id),
    hire_date           DATE         NOT NULL,
    is_active           BOOLEAN      NOT NULL DEFAULT TRUE,
    performance_review  SMALLINT     CHECK (performance_review BETWEEN 1 AND 5),  -- Conditioned to saved
    created_at          TIMESTAMP    NOT NULL DEFAULT now(),
    updated_at          TIMESTAMP    NOT NULL DEFAULT now()
);
 
CREATE TABLE projects (
    project_id  SERIAL PRIMARY KEY,
    client_id   INT           NOT NULL REFERENCES clients (client_id),
    name        VARCHAR(150)  NOT NULL,
    status      VARCHAR(20)   NOT NULL DEFAULT 'planned'
                CHECK (status IN ('planned', 'active', 'completed', 'cancelled')),
    start_date  DATE          NOT NULL,
    end_date    DATE,                                             -- NULL = still running
    budget      NUMERIC(12,2) CHECK (budget >= 0),
    created_at  TIMESTAMP     NOT NULL DEFAULT now(),
    updated_at  TIMESTAMP     NOT NULL DEFAULT now(),
    CHECK (end_date >= start_date)
);
 
 
CREATE TABLE project_assignments (
    assignment_id  SERIAL PRIMARY KEY,
    employee_id    INT         NOT NULL REFERENCES employees (employee_id),
    project_id     INT         NOT NULL REFERENCES projects (project_id),
    project_role   VARCHAR(50),
    assigned_from  DATE        NOT NULL,
    assigned_to    DATE,                                          -- NULL = still assigned
    created_at     TIMESTAMP   NOT NULL DEFAULT now(),
    updated_at     TIMESTAMP   NOT NULL DEFAULT now(),
    UNIQUE (employee_id, project_id),
    CHECK (assigned_to >= assigned_from)
);
 
CREATE TABLE timesheets (
    timesheet_id   SERIAL PRIMARY KEY,
    employee_id    INT          NOT NULL REFERENCES employees (employee_id),
    project_id     INT          NOT NULL REFERENCES projects (project_id),
    work_date      DATE         NOT NULL,
    hours          NUMERIC(4,2) NOT NULL CHECK (hours > 0 AND hours <= 24),
    is_chargeable  BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at     TIMESTAMP    NOT NULL DEFAULT now(),
    updated_at     TIMESTAMP    NOT NULL DEFAULT now(),
    UNIQUE (employee_id, project_id, work_date)   -- no double-logging the same day
);
 
CREATE TABLE client_feedback (
    feedback_id    SERIAL PRIMARY KEY,
    project_id     INT        NOT NULL REFERENCES projects (project_id),
    rating         INT        NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment        TEXT,
    feedback_date  TIMESTAMP  NOT NULL DEFAULT now(),
    created_at     TIMESTAMP  NOT NULL DEFAULT now(),
    updated_at     TIMESTAMP  NOT NULL DEFAULT now()
);
 
 
-- =====================================================================
-- Attach the updated_at trigger to every table
-- =====================================================================
 
CREATE TRIGGER trg_countries_updated_at           BEFORE UPDATE ON countries           FOR EACH ROW EXECUTE FUNCTION set_updated_at();
CREATE TRIGGER trg_departments_updated_at         BEFORE UPDATE ON departments         FOR EACH ROW EXECUTE FUNCTION set_updated_at();
CREATE TRIGGER trg_job_levels_updated_at          BEFORE UPDATE ON job_levels          FOR EACH ROW EXECUTE FUNCTION set_updated_at();
CREATE TRIGGER trg_clients_updated_at             BEFORE UPDATE ON clients             FOR EACH ROW EXECUTE FUNCTION set_updated_at();
CREATE TRIGGER trg_employees_updated_at           BEFORE UPDATE ON employees           FOR EACH ROW EXECUTE FUNCTION set_updated_at();
CREATE TRIGGER trg_projects_updated_at            BEFORE UPDATE ON projects            FOR EACH ROW EXECUTE FUNCTION set_updated_at();
CREATE TRIGGER trg_project_assignments_updated_at BEFORE UPDATE ON project_assignments FOR EACH ROW EXECUTE FUNCTION set_updated_at();
CREATE TRIGGER trg_timesheets_updated_at          BEFORE UPDATE ON timesheets          FOR EACH ROW EXECUTE FUNCTION set_updated_at();
CREATE TRIGGER trg_client_feedback_updated_at     BEFORE UPDATE ON client_feedback     FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE INDEX idx_timesheets_updated_at ON timesheets (updated_at);
