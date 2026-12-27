// Aissatou Diallo / SteelWorks
let
    Debut = #date(2022, 1, 1),
    Fin = #date(2025, 12, 31),
    Serie = List.Dates(Debut, Duration.Days(Fin - Debut) + 1, #duration(1,0,0,0)),
    Jours = Table.FromColumns({Serie}, type table [Date = date]),
    Annees = Table.AddColumn(Jours, "Exercice", each Date.Year([Date]), Int64.Type),
    Trimestres = Table.AddColumn(Annees, "Trimestre", each "T" & Text.From(Date.QuarterOfYear([Date])), type text),
    MoisNo = Table.AddColumn(Trimestres, "MoisNo", each Date.Month([Date]), Int64.Type),
    Libelles = Table.AddColumn(MoisNo, "Mois", each Date.ToText([Date], "MMM", "fr-FR"), type text),
    Periodes = Table.AddColumn(Libelles, "Periode", each Date.ToText([Date],"yyyy-MM","fr-FR"), type text),
    Semestres = Table.AddColumn(Periodes, "Semestre", each if [MoisNo] <= 6 then "S1" else "S2", type text)
in
    Semestres
