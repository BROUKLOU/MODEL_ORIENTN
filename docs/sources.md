# Sources de données — Pluto 2026

## Sources officielles (prioritaires)

| Source | Usage | Confiance |
| --- | --- | --- |
| https://www.orientation.tn/orient/fr.jsp | Portail officiel | official |
| https://www.orientation.tn/orient/pdf/guide_bm_tp_2026.pdf | Guide 2026, choix et filières | official |
| https://www.orientation.tn/orient/pdf/guide_bm_2025.pdf | Comparaison annuelle | official |
| https://www.mes.tn/annuaire.php?code_menu=22&langue=fr | Annuaire des établissements | official |
| https://catalog.data.gov.tn/fr/dataset/etablissements-publics-d-enseignement-superieur-en-tunisie | Données ouvertes | official |
| http://www.annuaire.rnu.tn/universite.php?iduniv=8 | Annuaire universitaire | official |

## Sources tierces (à vérifier avant usage)

| Source | Usage | Confiance |
| --- | --- | --- |
| https://calculi.tn/bac/orientation/2026 | Chiffres indicatifs (709 choix, 160 branches, 188 établissements, majoration 7 %) | third_party_unverified |

## Procédure de mise à jour

1. Télécharger le nouveau guide dans `data/raw`.
2. Extraire le texte avec `ops/scripts/extract_pdf.py`.
3. Insérer dans `docs_<année>_staging`.
4. Valider les coefficients dans `data/curated/score_config_<année>.csv`.
5. Comparer avec l'année précédente.
6. Promouvoir `*_staging` vers `*_<année>`.

Aucune URL générée par le modèle. Tout lien doit être vérifié et enregistré dans `data/catalog/resources.csv`.
