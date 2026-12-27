-- Aissatou Diallo / SteelWorks
-- D’où vient le surcoût de fabrication ?  |  Exécuter dans Etude.sqlite
-- Évolution annuelle par segment
SELECT *, Indicateur1-LAG(Indicateur1) OVER (PARTITION BY Groupe ORDER BY Annee) AS Variation FROM V_Pilotage ORDER BY Annee,Groupe;

-- Décomposition du coût
SELECT Groupe, SUM(Prix) AS Achats, SUM(Rendement) AS Matiere, SUM(MainOeuvre) AS Travail, SUM(Reel-Standard-Prix-Rendement-MainOeuvre) AS Controle_zero FROM Faits GROUP BY Groupe;

-- Moyenne mobile simple des trois derniers indicateurs mensuels
WITH serie AS (SELECT Mois, 1.0*(SUM(Reel)-SUM(Standard))/NULLIF(SUM(Standard),0) AS Valeur FROM Mensuel GROUP BY Mois) SELECT Mois,Valeur,AVG(Valeur) OVER(ORDER BY Mois ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS Tendance_3_mois FROM serie ORDER BY Mois;

-- Vingt premières lignes classées
SELECT ID, Groupe, Famille, ROUND(Score,4) AS Score, Cible FROM V_Revue ORDER BY Rang LIMIT 20;

-- Couverture du contrôle par segment
SELECT Groupe, COUNT(*) AS Cas, SUM(Cible) AS Positifs, SUM(CASE WHEN Rang<=260 THEN Cible ELSE 0 END) AS Trouves FROM V_Revue GROUP BY Groupe;