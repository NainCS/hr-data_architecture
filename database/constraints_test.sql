-- 1. CHECK: hours must be > 0 and <= 24
INSERT INTO timesheets (employee_id, project_id, work_date, hours)
VALUES (1, 1, '2026-01-05', 30);

-- 2. CHECK: rating must be 1-5
INSERT INTO client_feedback (project_id, rating) VALUES (1, 6);

-- 3. CHECK: status must be planned/active/completed/cancelled
INSERT INTO projects (client_id, name, status, start_date)
VALUES (1, 'Test', 'paused', '2026-01-01');

-- 4. CHECK: end_date can't be before start_date
INSERT INTO projects (client_id, name, start_date, end_date)
VALUES (1, 'Test', '2026-06-01', '2026-01-01');

-- 5. UNIQUE: email already used
INSERT INTO employees (first_name, last_name, email, country_id, department_id, level_id, hire_date)
SELECT 'Test', 'User', email, 1, 1, 1, '2026-01-01' FROM employees LIMIT 1;

-- 6. UNIQUE: same employee + project + day logged twice
INSERT INTO timesheets (employee_id, project_id, work_date, hours)
SELECT employee_id, project_id, work_date, 8 FROM timesheets LIMIT 1;

-- 7. FOREIGN KEY: employee that doesn't exist
INSERT INTO timesheets (employee_id, project_id, work_date, hours)
VALUES (99999999, 1, '2026-01-05', 8);

-- 8. FOREIGN KEY: delete a department that still has employees
DELETE FROM departments WHERE department_id = 1;

-- 9. NOT NULL: employee without a first name
INSERT INTO employees (first_name, last_name, email, country_id, department_id, level_id, hire_date)
VALUES (NULL, 'User', 'nobody@test.com', 1, 1, 1, '2026-01-01');



-- 1. BEFORE: run 3 times, note the "Execution Time" each time
EXPLAIN ANALYZE
SELECT SUM(hours) FROM timesheets WHERE project_id = 42;


-- 2. Create the index (takes a few seconds on 1.25M rows)
CREATE INDEX idx_timesheets_project ON timesheets (project_id);

-- 3. AFTER: run 3 times again
EXPLAIN ANALYZE
SELECT SUM(hours) FROM timesheets WHERE project_id = 42;