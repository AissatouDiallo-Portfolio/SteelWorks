-- Aissatou Diallo / SteelWorks
-- Le classement annuel de 260 dossiers et les douze classements de 22 dossiers ont des capacités distinctes.
WITH classement AS (
 SELECT ID,Mois,Groupe,Cible,
   ROW_NUMBER() OVER(PARTITION BY Mois ORDER BY ROUND(Score,8) DESC,ID) AS rang_mois
 FROM Scores
)
SELECT Mois,COUNT(*) AS Controle,SUM(Cible) AS Retrouves
FROM classement WHERE rang_mois<=22 GROUP BY Mois ORDER BY Mois;
