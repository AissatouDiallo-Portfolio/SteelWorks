# Classeur de pilotage

Aissatou Diallo / SteelWorks

Commencer par Pilotage.xlsx. La feuille Synthèse et les segments historiques reprennent les agrégats de la version de référence. Modifier les hypothèses sur Simulation, puis vérifier C12 et comparer avec Scenario.sql. Le classeur source est un instantané. La V2 Power BI et la démonstration proposent des filtres de périmètre supplémentaires.

Pour tester le module VBA, importer ExportPDF.bas dans une **copie XLSM** de Pilotage, enregistrer puis exécuter ExporterLaSynthese après revue du code. L’export crée un PDF horodaté à côté du classeur. Aucune macro n’est incluse dans le XLSX.

La requête Excel PowerQuery.pq utilise une plage nommée CheminSource contenant le chemin du fichier Mensuel.csv. Elle est facultative pour consulter les résultats. Dans Excel, créer une requête vide, ouvrir l’éditeur avancé, copier le texte puis charger la table dans une feuille séparée. Les sources Power BI sont autonomes et distinctes.
