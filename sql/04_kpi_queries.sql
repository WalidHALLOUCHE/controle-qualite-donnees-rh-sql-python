-- KPI RH 1: Effectifs et ETP par service.
SELECT *
FROM vw_effectifs_service
ORDER BY headcount DESC;

-- KPI RH 2: Jours d'absence par agent et par service.
SELECT *
FROM vw_absence_kpis_service
ORDER BY absence_days_per_employee DESC;

-- KPI RH 3: Heures d'astreinte par service.
SELECT *
FROM vw_astreinte_kpis_service
ORDER BY astreinte_hours DESC;

-- KPI RH 4: Synthese des anomalies Data Quality.
SELECT *
FROM vw_data_quality_summary
ORDER BY severity, status;

