-- Aissatou Diallo / SteelWorks
CREATE INDEX IF NOT EXISTS i_date ON Faits(Mois,Groupe,Famille);
CREATE UNIQUE INDEX IF NOT EXISTS i_faits ON Faits(ID);
DROP VIEW IF EXISTS V_Metier;
CREATE VIEW V_Metier AS
 SELECT substr(Mois,1,4) AS Annee, Mois,Groupe,Famille, Nombre, Cible, Alertes, Unites,Standard,Prix,Rendement,MainOeuvre,Reel,Reprise FROM Mensuel;
DROP VIEW IF EXISTS V_Revue;
CREATE VIEW V_Revue AS SELECT f.*,s.Score,s.Rang FROM Faits f JOIN Scores s ON f.ID=s.ID;
DROP VIEW IF EXISTS V_Pilotage;
CREATE VIEW V_Pilotage AS
 SELECT Annee,Groupe,
    1.0*(SUM(Reel)-SUM(Standard))/NULLIF(SUM(Standard),0) AS Indicateur1  -- Surcoût
,
    SUM(Reel) AS Indicateur2  -- Coût réel
,
    SUM(Reel)-SUM(Standard) AS Indicateur3  -- Écart total
,
    1.0*(SUM(Cible))/NULLIF(SUM(Nombre),0) AS Indicateur4  -- Lots au-delà de 8 %
 FROM V_Metier GROUP BY Annee,Groupe;
