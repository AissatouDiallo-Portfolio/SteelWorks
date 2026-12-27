-- Aissatou Diallo / SteelWorks
-- Plan de réduction | gain net potentiel
-- Régler les hypothèses dans la première ligne de paramètres.
WITH param(part,cout) AS (VALUES(0.20,10000)),
base AS (SELECT SUM(Reprise) AS defavorable,SUM(Reel) AS fab FROM V_Metier WHERE Annee='2025')
SELECT defavorable*part-cout AS Resultat,fab-defavorable*part+cout AS NouveauCout,
       1.0*cout/NULLIF(defavorable,0) AS Seuil FROM param,base;
