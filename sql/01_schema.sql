DROP VIEW IF EXISTS vw_data_quality_summary;
DROP VIEW IF EXISTS vw_astreinte_kpis_service;
DROP VIEW IF EXISTS vw_absence_kpis_service;
DROP VIEW IF EXISTS vw_effectifs_service;

DROP TABLE IF EXISTS data_quality_results;
DROP TABLE IF EXISTS astreintes;
DROP TABLE IF EXISTS absences;
DROP TABLE IF EXISTS employes;
DROP TABLE IF EXISTS services;

CREATE TABLE services (
    service_id TEXT,
    service_name TEXT,
    region TEXT,
    site TEXT,
    manager TEXT
);

CREATE TABLE employes (
    employee_id TEXT,
    matricule TEXT,
    first_name TEXT,
    last_name TEXT,
    service_id TEXT,
    job_title TEXT,
    hire_date TEXT,
    contract_type TEXT,
    work_time_pct INTEGER,
    status TEXT
);

CREATE TABLE absences (
    absence_id TEXT,
    employee_id TEXT,
    start_date TEXT,
    end_date TEXT,
    absence_type TEXT,
    status TEXT
);

CREATE TABLE astreintes (
    astreinte_id TEXT,
    employee_id TEXT,
    start_datetime TEXT,
    end_datetime TEXT,
    astreinte_type TEXT,
    status TEXT
);

CREATE TABLE data_quality_results (
    check_name TEXT,
    severity TEXT,
    status TEXT,
    failed_rows INTEGER,
    description TEXT,
    generated_at TEXT
);

