-- Aissatou Diallo / SteelWorks
-- SQLite. Valeurs de test en première ligne, NULL autorise tous les groupes ou toutes les familles.
-- A = Réduction (%). B = Frais du pilote (€). Entrer les taux en points de pourcentage.
-- La réduction porte sur les seuls écarts matière positifs. Les frais fixes sont déduits une fois pour chaque simulation. Éviter de sommer les scénarios.
WITH RECURSIVE
param(exercice,groupe_vise,famille_visee,a,b) AS (VALUES(2025,NULL,NULL,20,10000)),
base AS (
 SELECT * FROM Mensuel JOIN param ON SUBSTR(Mois,1,4)=CAST(exercice AS TEXT)
 WHERE (groupe_vise IS NULL OR Groupe=groupe_vise) AND (famille_visee IS NULL OR Famille=famille_visee)
 AND a BETWEEN 0 AND 60 AND b BETWEEN 0 AND 50000
)
SELECT SUM(Reprise)*MAX(a)/100.0-MAX(b) AS Resultat,
       SUM(Reel)-SUM(Reprise)*MAX(a)/100.0+MAX(b) AS CoutApres,
       1.0*MAX(b)/NULLIF(SUM(Reprise),0) AS Seuil FROM base;
