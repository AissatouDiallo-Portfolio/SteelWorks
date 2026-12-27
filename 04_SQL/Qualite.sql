-- Aissatou Diallo / SteelWorks
-- Les contrôles suivants doivent chacun renvoyer zéro.
SELECT 'Clés dupliquées' AS Controle, COUNT(*)-COUNT(DISTINCT ID) AS Ecarts FROM Faits
UNION ALL SELECT 'Observations', ABS(COUNT(*)-10368) FROM Faits
UNION ALL SELECT 'Domaines invalides', COUNT(*) FROM Faits
WHERE ID IS NULL OR ID<=0 OR Mois NOT BETWEEN '2022-01' AND '2025-12'
 OR Cible NOT IN (0,1) OR Alertes NOT BETWEEN 0 AND 200 OR Groupe IS NULL OR Famille IS NULL
UNION ALL SELECT 'Mois incomplets',COUNT(*) FROM
 (SELECT Mois FROM Faits GROUP BY Mois HAVING COUNT(*)<>216)
UNION ALL SELECT 'Totaux mensuels',COUNT(*) FROM
 (SELECT Mois,Groupe,Famille,COUNT(*) AS n,SUM(Cible) AS c FROM Faits GROUP BY Mois,Groupe,Famille) f
 LEFT JOIN Mensuel m USING(Mois,Groupe,Famille)
 WHERE m.Mois IS NULL OR m.Nombre<>f.n OR m.Cible<>f.c
UNION ALL SELECT 'Scores sans correspondance',COUNT(*) FROM Scores s
 LEFT JOIN Faits f ON s.ID=f.ID WHERE f.ID IS NULL OR s.Cible<>f.Cible OR s.Score NOT BETWEEN 0 AND 1
UNION ALL SELECT 'Écart sur le nombre de tests', ABS(2592-COUNT(DISTINCT ID)) FROM Scores
UNION ALL SELECT 'Identité métier',COUNT(*) FROM Faits WHERE Reel<>Standard+Prix+Rendement+MainOeuvre OR Reprise<>MAX(0,Rendement);
