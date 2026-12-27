# Contrôles | SteelWorks

Aissatou Diallo / SteelWorks

Le [rapport](Validation.pdf) fait le point sur les vérifications. Pour la validation sous Windows, utiliser la [fiche interactive](Recette_Desktop.html). Elle permet de copier le texte de la requête puis de conserver les résultats manuels. Une fiche vide ne constitue pas une preuve.

| Fichier | Périmètre |
|---|---|
| Verifier_structure.py | Contrôle des entrées embarquées, des champs, de la géométrie, des signets, des cardinalités et des quatre périmètres. |
| Examiner_PBIP.py | Relecture des références PBIR et BIM, des exports Power Query et du graphe des mesures. |
| Scenarios.py | 240 scénarios SQL concordants avec le détail, quatre cas invalides sans résultat. |
| Tests_calculs.txt | Journal de la collecte, de l’entraînement, de la vérification des scores et du rapprochement avec Excel. |
| Attendus_DAX.csv | 110 résultats à reproduire dans la vue Requête DAX avec le fichier Verification.dax du dossier 01. |
| Attendus_RLS.csv | Références pour chaque rôle. Vérifier les accès effectifs dans Desktop. |
| Attendus_mensuels.csv | Sélection à capacité mensuelle fixe. |
| Tests_Web.md | Contrôles indépendants du support web. |

Le fichier Controles_sources/Schemas.json liste les schémas Microsoft employés. La lecture TOM reconstruit le modèle en mémoire puis le relit au format TMDL. Le parseur Microsoft vérifie la syntaxe M. Ces essais ont été réalisés hors moteur Desktop. Ils ne prouvent pas l’exécution des calculs, le rendu ou la sécurité effective.
