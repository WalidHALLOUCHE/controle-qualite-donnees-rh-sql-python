# Projet RH/SNCF fictif - SQL, Python et Data Quality

Ce projet est un mini pipeline Data Quality inspire d'un contexte RH ferroviaire de type SNCF. Les donnees sont entierement fictives.

Il montre comment construire un flux simple et presentable sur GitHub:

- creation de tables SQL: `services`, `employes`, `absences`, `astreintes`;
- ingestion de fichiers CSV avec Python;
- controles de qualite de donnees ecrits en SQL;
- vues SQL pour KPI RH;
- nettoyage et detection d'anomalies;
- exports CSV prets a importer dans Power BI;
- tests automatises avec `pytest`;
- CI GitHub Actions.

## Cas d'usage

Une equipe RH veut suivre les effectifs, absences et astreintes par service ferroviaire.

Le projet permet de detecter des anomalies comme:

- matricules employes en double;
- employes rattaches a un service inexistant;
- quotite de travail invalide;
- dates d'embauche futures;
- absences sans employe;
- dates d'absence incoherentes;
- types d'absence non autorises;
- astreintes sans employe;
- astreintes avec date de fin avant date de debut.

## Structure

```text
data-quality-sql-python/
|-- data/raw/                  # Donnees RH fictives en CSV
|-- powerbi/export/            # Exports CSV generes pour Power BI
|-- reports/                   # Rapports Data Quality generes
|-- sql/                       # Schema, controles, vues et KPI
|-- src/dq_pipeline/           # Pipeline Python
|-- tests/                     # Tests pytest
|-- pyproject.toml
`-- README.md
```

## Tables

Le schema SQL est dans `sql/01_schema.sql`.

- `services`: referentiel des services et sites ferroviaires;
- `employes`: agents, matricules, poste, contrat et service;
- `absences`: absences RH par agent;
- `astreintes`: astreintes operationnelles par agent;
- `data_quality_results`: resultats des controles DQ.

## Vues SQL et KPI RH

Les vues sont dans `sql/03_views.sql`.

- `vw_effectifs_service`: effectif, ETP, repartition CDI/CDD/alternance;
- `vw_absence_kpis_service`: nombre d'absences, jours d'absence, jours par agent;
- `vw_astreinte_kpis_service`: nombre d'astreintes et volume horaire;
- `vw_data_quality_summary`: synthese des anomalies par criticite.

Des exemples de requetes KPI sont disponibles dans `sql/04_kpi_queries.sql`.

## Installation

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
```

Sur macOS/Linux:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Lancer le pipeline

```bash
python -m dq_pipeline
```

Le pipeline:

1. cree la base SQLite `data/warehouse.db`;
2. charge les CSV du dossier `data/raw`;
3. execute les controles Data Quality SQL;
4. stocke les resultats dans `data_quality_results`;
5. cree les vues SQL de KPI;
6. genere les rapports;
7. exporte les vues en CSV pour Power BI.

Sorties generees:

- `reports/data_quality_report.md`
- `reports/data_quality_report.json`
- `powerbi/export/vw_effectifs_service.csv`
- `powerbi/export/vw_absence_kpis_service.csv`
- `powerbi/export/vw_astreinte_kpis_service.csv`
- `powerbi/export/vw_data_quality_summary.csv`

Pour faire echouer une execution CI en cas d'anomalie critique:

```bash
python -m dq_pipeline --fail-on-critical
```

## Lancer les tests

```bash
pytest
```

## Export vers Power BI

Apres execution du pipeline, importer les fichiers du dossier `powerbi/export/` dans Power BI Desktop avec **Obtenir les donnees > Texte/CSV**.

Idees de visuels:

- carte KPI: effectif total, ETP total, nombre d'absences, heures d'astreinte;
- histogramme: jours d'absence par service;
- tableau: anomalies Data Quality par criticite;
- graphique: astreintes par region ou service.

## Description courte pour GitHub

> Pipeline Data Quality RH inspire SNCF: ingestion CSV, modelisation SQL, controles qualite, vues KPI RH et exports Power BI.

