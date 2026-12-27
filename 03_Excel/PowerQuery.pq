// Aissatou Diallo / SteelWorks
// Créer une plage nommée CheminSource contenant le chemin absolu de Mensuel.csv.
// Dans Excel, coller cette requête dans l’éditeur avancé. Charger dans une feuille séparée.
let
    Source = Excel.CurrentWorkbook(){[Name="CheminSource"]}[Content]{0}[Column1],
    Lignes = Csv.Document(File.Contents(Source), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Titres = Table.PromoteHeaders(Lignes, [PromoteAllScalars=true]),
    Types = Table.TransformColumnTypes(Titres, List.Transform(List.Skip(Table.ColumnNames(Titres),3), each {_,Int64.Type}))
in
    Types