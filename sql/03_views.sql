CREATE VIEW vw_effectifs_service AS
SELECT
    s.service_id,
    s.service_name,
    s.region,
    s.site,
    COUNT(e.employee_id) AS headcount,
    ROUND(SUM(COALESCE(e.work_time_pct, 0)) / 100.0, 2) AS fte,
    SUM(CASE WHEN e.contract_type = 'CDI' THEN 1 ELSE 0 END) AS cdi_count,
    SUM(CASE WHEN e.contract_type = 'CDD' THEN 1 ELSE 0 END) AS cdd_count,
    SUM(CASE WHEN e.contract_type = 'Alternance' THEN 1 ELSE 0 END) AS alternance_count
FROM services s
LEFT JOIN employes e ON e.service_id = s.service_id
GROUP BY s.service_id, s.service_name, s.region, s.site;

CREATE VIEW vw_absence_kpis_service AS
SELECT
    s.service_id,
    s.service_name,
    s.region,
    COUNT(a.absence_id) AS absence_count,
    COALESCE(
        SUM(
            CASE
                WHEN DATE(a.end_date) >= DATE(a.start_date)
                THEN JULIANDAY(a.end_date) - JULIANDAY(a.start_date) + 1
                ELSE 0
            END
        ),
        0
    ) AS absence_days,
    ROUND(
        COALESCE(
            SUM(
                CASE
                    WHEN DATE(a.end_date) >= DATE(a.start_date)
                    THEN JULIANDAY(a.end_date) - JULIANDAY(a.start_date) + 1
                    ELSE 0
                END
            ),
            0
        ) / NULLIF(COUNT(DISTINCT e.employee_id), 0),
        2
    ) AS absence_days_per_employee
FROM services s
LEFT JOIN employes e ON e.service_id = s.service_id
LEFT JOIN absences a ON a.employee_id = e.employee_id
GROUP BY s.service_id, s.service_name, s.region;

CREATE VIEW vw_astreinte_kpis_service AS
SELECT
    s.service_id,
    s.service_name,
    s.region,
    COUNT(a.astreinte_id) AS astreinte_count,
    ROUND(
        COALESCE(
            SUM(
                CASE
                    WHEN DATETIME(a.end_datetime) > DATETIME(a.start_datetime)
                    THEN (JULIANDAY(a.end_datetime) - JULIANDAY(a.start_datetime)) * 24
                    ELSE 0
                END
            ),
            0
        ),
        2
    ) AS astreinte_hours
FROM services s
LEFT JOIN employes e ON e.service_id = s.service_id
LEFT JOIN astreintes a ON a.employee_id = e.employee_id
GROUP BY s.service_id, s.service_name, s.region;

CREATE VIEW vw_data_quality_summary AS
SELECT
    severity,
    status,
    COUNT(*) AS checks,
    SUM(failed_rows) AS failed_rows
FROM data_quality_results
GROUP BY severity, status;

