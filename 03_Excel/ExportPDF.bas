Attribute VB_Name = "ExportDirection"
' Aissatou Diallo / SteelWorks
Option Explicit

' Importer dans une copie .xlsm du classeur Pilotage.
' Seule la feuille de synthèse est exportée, sans changer les données.
Public Sub ExporterLaSynthese()
    Dim cible As String
    Dim tabSynthese As Worksheet
    If Len(ThisWorkbook.Path) = 0 Then
        MsgBox "Enregistrez le classeur avant son export."
        Exit Sub
    End If
    Set tabSynthese = ThisWorkbook.Worksheets("Synthèse")
    cible = ThisWorkbook.Path & Application.PathSeparator & "Note_SteelWorks_" & Format(Now, "yyyymmdd_hhnnss") & ".pdf"
    If Len(Dir(cible)) > 0 Then Exit Sub
    tabSynthese.Calculate
    tabSynthese.Range("B2:F27").ExportAsFixedFormat Type:=xlTypePDF, Filename:=cible, IgnorePrintAreas:=True
    MsgBox "PDF enregistré dans le dossier du classeur."
End Sub
