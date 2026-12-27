# Aissatou Diallo / SteelWorks
"""Rejoue les requêtes et compare les résultats avec le classeur livré."""
from pathlib import Path
from zipfile import ZipFile
import math
import sqlite3
from xml.etree import ElementTree as ET

base=Path(__file__).resolve().parents[1]
with sqlite3.connect((base/'07_Data/Etude.sqlite').as_uri()+'?mode=ro',uri=True) as db:
    assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
    assert db.execute('SELECT COUNT(*), COUNT(DISTINCT ID), COUNT(DISTINCT Mois) FROM Faits').fetchone()==(10368,10368,48)
    assert db.execute('SELECT SUM(Nombre) FROM Mensuel').fetchone()[0]==10368
    sql=(base/'04_SQL/Scenario.sql').read_text(encoding='utf8')
    resultat=db.execute(sql).fetchone()[0]
    print('Scénario de référence, valeur brute',resultat)
    for requete in (base/'04_SQL/Analyses.sql').read_text(encoding='utf8').split(';'):
        if requete.strip():
            assert db.execute(requete).fetchall()
f=base/'03_Excel/Pilotage.xlsx'
if f.is_file():
    with ZipFile(f) as z:
        sheet=ET.fromstring(z.read('xl/worksheets/sheet3.xml'))
        cache=float(sheet.find(".//{*}c[@r='C12']/{*}v").text)
        assert math.isclose(cache,resultat,rel_tol=1e-7,abs_tol=.00001),(cache,resultat)
    print('Concordance du scénario SQL avec le résultat enregistré du classeur.')
print('Contrôles terminés.')
