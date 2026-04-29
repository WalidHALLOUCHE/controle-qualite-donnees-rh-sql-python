# Export Power BI

Le pipeline genere des CSV dans `powerbi/export/` a partir des vues SQL:

- `vw_effectifs_service.csv`
- `vw_absence_kpis_service.csv`
- `vw_astreinte_kpis_service.csv`
- `vw_data_quality_summary.csv`

Dans Power BI Desktop:

1. choisir **Obtenir les donnees > Texte/CSV**;
2. importer les fichiers du dossier `powerbi/export`;
3. verifier les types de colonnes;
4. relier les tables via `service_id` si besoin.

