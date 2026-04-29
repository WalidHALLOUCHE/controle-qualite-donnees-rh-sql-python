-- check: duplicate_employee_matricules
-- severity: critical
-- description: Employee matricules must be unique.
SELECT COUNT(*) AS failed_rows
FROM (
    SELECT matricule
    FROM employes
    GROUP BY matricule
    HAVING COUNT(*) > 1
);

-- check: employees_without_valid_service
-- severity: critical
-- description: Every employee must be assigned to an existing service.
SELECT COUNT(*) AS failed_rows
FROM employes e
LEFT JOIN services s ON s.service_id = e.service_id
WHERE s.service_id IS NULL;

-- check: invalid_work_time_pct
-- severity: critical
-- description: Work time percentage must be between 1 and 100.
SELECT COUNT(*) AS failed_rows
FROM employes
WHERE work_time_pct IS NULL
   OR work_time_pct < 1
   OR work_time_pct > 100;

-- check: future_hire_dates
-- severity: warning
-- description: Hire date cannot be in the future.
SELECT COUNT(*) AS failed_rows
FROM employes
WHERE hire_date IS NOT NULL
  AND TRIM(hire_date) <> ''
  AND DATE(hire_date) > DATE('now');

-- check: absences_without_employee
-- severity: critical
-- description: Every absence must reference an existing employee.
SELECT COUNT(*) AS failed_rows
FROM absences a
LEFT JOIN employes e ON e.employee_id = a.employee_id
WHERE e.employee_id IS NULL;

-- check: invalid_absence_dates
-- severity: critical
-- description: Absence end date must be present and greater than or equal to start date.
SELECT COUNT(*) AS failed_rows
FROM absences
WHERE start_date IS NULL
   OR TRIM(start_date) = ''
   OR end_date IS NULL
   OR TRIM(end_date) = ''
   OR DATE(end_date) < DATE(start_date);

-- check: invalid_absence_type
-- severity: warning
-- description: Absence type must belong to the HR reference list.
SELECT COUNT(*) AS failed_rows
FROM absences
WHERE absence_type NOT IN ('maladie', 'conges', 'formation', 'accident_travail');

-- check: astreintes_without_employee
-- severity: critical
-- description: Every on-call duty must reference an existing employee.
SELECT COUNT(*) AS failed_rows
FROM astreintes a
LEFT JOIN employes e ON e.employee_id = a.employee_id
WHERE e.employee_id IS NULL;

-- check: invalid_astreinte_dates
-- severity: critical
-- description: On-call duty end datetime must be after start datetime.
SELECT COUNT(*) AS failed_rows
FROM astreintes
WHERE start_datetime IS NULL
   OR TRIM(start_datetime) = ''
   OR end_datetime IS NULL
   OR TRIM(end_datetime) = ''
   OR DATETIME(end_datetime) <= DATETIME(start_datetime);

-- check: invalid_astreinte_type
-- severity: warning
-- description: On-call duty type must belong to the operational reference list.
SELECT COUNT(*) AS failed_rows
FROM astreintes
WHERE astreinte_type NOT IN ('maintenance', 'exploitation', 'surete', 'relation_client');

