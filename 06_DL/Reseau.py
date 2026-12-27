# Aissatou Diallo / SteelWorks
"""Rejouer indépendamment le réseau 32 / 16 / 8 et comparer ses probabilités."""
from pathlib import Path
import sys
import pandas as pd
import numpy as np
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import average_precision_score
from threadpoolctl import threadpool_limits
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'05_Python'))
from Analyse import SEED, SIGNAUX
data=root/'07_Data'
d=pd.read_parquet(data/'Observations.parquet')
train=d.Mois<'2023-10'
test=d.Mois.between('2025-01','2025-12')
X=pd.get_dummies(d[SIGNAUX+['Groupe','Famille']],dtype=float)
for target,filename in [('Cible','Scores.csv.gz'),('Fraude','Fraude.csv.gz')]:
    if target not in d.columns: continue
    with threadpool_limits(1):
        net=make_pipeline(StandardScaler(),MLPClassifier(hidden_layer_sizes=(32,16,8),alpha=.1,
            early_stopping=True,validation_fraction=.16,learning_rate_init=.003,max_iter=140,random_state=SEED))
        net.fit(X.loc[train],d.loc[train,target])
        prob=net.predict_proba(X.loc[test])[:,1]
    ref=pd.read_csv(data/filename).set_index('ID').loc[d.loc[test,'ID'],'Neurones'].to_numpy()
    print(target,'AP',round(average_precision_score(d.loc[test,target],prob),5),
          'écart maximal',np.max(abs(prob-ref)))
    np.testing.assert_allclose(prob,ref,rtol=0,atol=1e-7)
