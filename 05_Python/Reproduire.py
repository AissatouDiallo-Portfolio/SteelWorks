# Aissatou Diallo / SteelWorks
"""Réexécute la collecte par lots et les modèles dans un dossier temporaire."""
from Analyse import *
import sys
from pandas.testing import assert_frame_equal
from tempfile import TemporaryDirectory
def tester():
    with TemporaryDirectory() as t:
        rep=Path(t)
        brut=collecte(rep)
        assert_frame_equal(brut,pd.read_csv(OUT/'Extraction.csv.gz'),check_dtype=False)
        exporter(brut,rep)
        for nom in ['Evaluation.csv','Scores.csv.gz','Fraude.csv.gz','Rejets.csv','Mensuel.csv']:
            if (OUT/nom).exists():
                assert_frame_equal(pd.read_csv(rep/nom),pd.read_csv(OUT/nom),
                                 check_dtype=False,check_exact=False,rtol=1e-7,atol=1e-7)
        assert_frame_equal(pd.read_parquet(rep/'Observations.parquet'),pd.read_parquet(OUT/'Observations.parquet'),check_dtype=False)
        print('Collecte de 48 lots, nettoyage, scores, évaluations et agrégats reproduits.')
        net,rejets=nettoyer(brut)
        assert len(net)==10368 and len(rejets)==32
        line=net.head(1).copy()
        line['Alertes']=201
        assert len(nettoyer(pd.concat([brut,line]))[1])==33
        line['Alertes']=(net.iloc[0].Alertes+1)%201
        try: nettoyer(pd.concat([brut,line]))
        except ValueError: pass
        else: raise AssertionError("Doublon contradictoire non rejeté")
        with sqlite3.connect((OUT/'Etude.sqlite').as_uri()+'?mode=ro',uri=True) as db:
            tests=db.execute((SQL/'Qualite.sql').read_text(encoding='utf-8')).fetchall()
            assert len(tests)==8 and all(v==0 for _,v in tests)
        print('Rejet, doublon contradictoire et huit contrôles SQL conformes.')
if __name__=='__main__':tester()
