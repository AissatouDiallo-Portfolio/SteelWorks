// Aissatou Diallo / SteelWorks
let
    Serie = List.Numbers(0,61,1),
    Choix = Table.FromList(Serie,Splitter.SplitByNothing(),{"Valeur"}),
    Sortie = Table.TransformColumnTypes(Choix,{{"Valeur",Int64.Type}})
in
    Sortie
