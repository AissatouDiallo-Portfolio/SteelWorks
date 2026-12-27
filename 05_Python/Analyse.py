# Aissatou Diallo / SteelWorks
"""Chaîne locale de SteelWorks. Les données sont simulées, sans connexion externe."""
import argparse, gzip, json, sqlite3, tempfile
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import average_precision_score, roc_auc_score, brier_score_loss
from threadpoolctl import threadpool_limits

BASE = Path(__file__).resolve().parents[1]
OUT = BASE/'07_Data'
SQL = BASE/'04_SQL'
SEED = 3109
GROUPES = ['Forge', 'Presse', 'Usinage', 'Finition']
FAMILLES = ['Brides', 'Roulements', 'Axes']
SIGNAUX = ['Alertes', 'Anciennete', 'Complexite', 'PrixIndice']
CIBLE = 'Dépassement du coût standard de plus de 8 %'
DETAIL = ['Unites', 'Standard', 'Prix', 'Rendement', 'MainOeuvre', 'Reel', 'Reprise']
GRANULARITE = 'lot de production clôturé'

def serie_200(rng, frequence, partition, premiers):
    """200 observations passées par unité. Écriture puis lecture Parquet par bloc.
    Cycles hors tolérance sur les 200 derniers contrôles machine. La modélisation ne lit que le compte agrégé."""
    n = len(frequence)
    t = pa.table({'Ligne': np.repeat(premiers,200),
                  'Ordre':np.tile(np.arange(200,dtype='int16'),n),
                  'Alerte':(rng.random((n,200)) < frequence[:,None]).ravel().astype('int8')})
    pq.write_table(t,partition,compression='zstd')
    groupes=pq.read_table(partition, columns=['Ligne','Alerte']).group_by('Ligne').aggregate([('Alerte','sum')])
    return groupes.sort_by('Ligne')['Alerte_sum'].to_numpy()

def collecte(repertoire, copies=1):
    """Simule les exports mensuels et les flux d'événements. N'écrit pas de données privées."""
    rng=np.random.default_rng(SEED)
    morceaux=[]
    for t in range(48):
        n=len(GROUPES)*len(FAMILLES)*18*copies
        debut=t*n+1
        indice=np.arange(debut,debut+n,dtype='int32')
        a=np.arange(n)//(len(FAMILLES)*18*copies)
        b=np.arange(n)//(18*copies)%len(FAMILLES)
        mois=1+t%12
        saison=np.sin((mois-1)*np.pi/6)
        u,v,w,j=rng.random((4,n))
        frequence=np.clip(.008+.34*u**2+.05*(a==2)+.018*saison,.003,.68)
        path=repertoire/('lot_%02d.parquet'%t)
        signaux=serie_200(rng,frequence,path,indice)
        x=signaux/200
        def bern(z):
            return (rng.random(n)<1/(1+np.exp(-z))).astype(int)
        def eur(x):
            return np.rint(x).astype(int)
        d=dict(ID=indice,Mois='%d-%02d'%(2022+t//12,mois),Groupe=np.array(GROUPES)[a],
               Famille=np.array(FAMILLES)[b],Alertes=signaux)
        age=eur(1+16*v)
        complexite=eur(1+4*w)
        indice=eur(92+16*j+4*saison)
        q=eur(70+300*rng.random(n))
        std=q*np.array([22,44,30])[b]
        prix=eur(std*.55*(indice-100)/100)
        matiere=eur(std*(-.024+.22*x+.008*(complexite-1)+.022*(a==2)+rng.normal(0,.018,n)))
        mo=eur(std*(-.022+.003*age+.021*(mois==8)+rng.normal(0,.018,n)))
        reel=std+prix+matiere+mo
        d.update(Anciennete=age,Complexite=complexite,PrixIndice=indice,Cible=(reel>std*1.08).astype(int),Unites=q,Standard=std,Prix=prix,Rendement=matiere,MainOeuvre=mo,Reel=reel,Reprise=np.maximum(0,matiere))
        morceaux.append(pd.DataFrame(d))
    df=pd.concat(morceaux,ignore_index=True)
    # Réinjecter des défauts de collecte connus pour contrôler le nettoyage.
    df.loc[::47,'Groupe']=' '+df.loc[::47,'Groupe']+' '
    bad=df.iloc[:9].copy()
    bad.ID=-np.arange(1,10)
    bad['Alertes']=-5
    df=pd.concat((df,df.iloc[11:34],bad),ignore_index=True)
    return df

def nettoyer(df):
    df=df.copy()
    df['Groupe']=df.Groupe.str.strip()
    valide=(df.ID>0)&df.Groupe.isin(GROUPES)&df.Famille.isin(FAMILLES)&df.Alertes.between(0,200)&df.Cible.isin([0,1])&df.notna().all(axis=1)
    dates=pd.to_datetime(df.Mois,format="%Y-%m",errors="coerce")
    valide &= dates.between("2022-01-01","2025-12-01") & (dates.dt.strftime("%Y-%m")==df.Mois)
    valide &= ((df.Reel==df.Standard+df.Prix+df.Rendement+df.MainOeuvre)&(df.Reprise==df.Rendement.clip(lower=0))&(df.Unites>0)&(df.Standard>0)&(df.Cible==(df.Reel>1.08*df.Standard).astype(int)))
    if df.loc[valide].drop_duplicates().ID.duplicated().any():
        raise ValueError('Conflit sur un identifiant. Examiner les lignes divergentes.')
    doublon=df.duplicated()
    df['Motif']=np.where(~valide,'Hors domaine',np.where(doublon,'Doublon',''))
    rejet=df[df.Motif!=''].copy()
    net=df[df.Motif==''].drop(columns='Motif').copy()
    assert net.ID.is_unique and len(net)+len(rejet)==len(df) and net.Mois.nunique()==48
    return net,rejet

def estimer(net,cible='Cible'):
    """Découpage temporel avec 3 mois de battement, sans variable d'issue."""
    # Les modalités admises viennent des référentiels, avant la séparation temporelle.
    net=net.copy()
    net['Groupe']=pd.Categorical(net['Groupe'],categories=sorted(GROUPES))
    net['Famille']=pd.Categorical(net['Famille'],categories=sorted(FAMILLES))
    X=pd.get_dummies(net[SIGNAUX+['Groupe','Famille']],dtype=float)
    y=net[cible]
    train=net.Mois<'2023-10'
    val=net.Mois.between('2024-01','2024-09')
    test=net.Mois>='2025-01'
    scores=[]
    details=net.loc[test,['ID','Mois','Groupe','Famille',cible]].copy()
    details["Groupe"]=details["Groupe"].astype(str)
    details["Famille"]=details["Famille"].astype(str)
    for nom,model in [
        ('Logistique',make_pipeline(StandardScaler(),LogisticRegression(max_iter=500))),
        ('Gradient',HistGradientBoostingClassifier(max_iter=80,max_leaf_nodes=11,l2_regularization=1.5,random_state=SEED)),
        ('Neurones',make_pipeline(StandardScaler(),MLPClassifier(hidden_layer_sizes=(32,16,8),alpha=.1,early_stopping=True,
                       validation_fraction=.16,learning_rate_init=.003,max_iter=140,random_state=SEED)))]:
        model.fit(X.loc[train],y.loc[train])
        for periode,mask in [('Validation',val),('Test',test)]:
            pred=model.predict_proba(X.loc[mask])[:,1]
            vrai=y.loc[mask].to_numpy()
            k=int(np.ceil(len(pred)*.1))
            detectes=int(vrai[np.argsort(-pred,kind='stable')[:k]].sum())
            scores.append(dict(Jeu=periode,Modele=nom,Cible=cible,Population=len(pred),Positifs=int(vrai.sum()),Examines=k,
                       Detectes=detectes,Precision=detectes/k,Rappel=detectes/int(vrai.sum()),
                       AP=average_precision_score(vrai,pred),AUC=roc_auc_score(vrai,pred),Brier=brier_score_loss(vrai,pred)))
            if periode=='Test': details[nom]=pred
    scores=pd.DataFrame(scores)
    choix=scores.loc[scores.Jeu=='Validation'].sort_values('AP',ascending=False).iloc[0].Modele
    scores['Retenu']=(scores.Modele==choix).astype(int)
    details['Score']=details[choix]
    details['Rang']=details.Score.rank(ascending=False,method='first').astype(int)
    return scores,details.sort_values('Rang')

def exporter(brut,sortie):
    sortie.mkdir(exist_ok=True,parents=True)
    net,rejets=nettoyer(brut)
    rejets.to_csv(sortie/'Rejets.csv',index=False)
    net.to_parquet(sortie/'Observations.parquet',index=False,compression='zstd')
    with threadpool_limits(1):
        perf,risque=estimer(net)
    perf.to_csv(sortie/'Evaluation.csv',index=False,float_format='%.8f')
    risque.to_csv(sortie/'Scores.csv.gz',index=False,float_format='%.8f')
    agr=net.groupby(['Mois','Groupe','Famille'],as_index=False).agg(
        Nombre=('ID','count'),**{k:(k,'sum') for k in ['Cible','Alertes']+DETAIL})
    agr.to_csv(sortie/'Mensuel.csv',index=False)
    with sqlite3.connect(sortie/'Etude.sqlite') as db:
        for name,tab in [('Faits',net),('Mensuel',agr),('Scores',risque),('Evaluation',perf)]:
            tab.to_sql(name,db,index=False,if_exists='replace')
        db.executescript((SQL/'Preparation.sql').read_text(encoding='utf8'))
        assert db.execute('SELECT SUM(Nombre) FROM Mensuel').fetchone()[0]==len(net)
    print(len(net),'observations acceptées,',len(rejets),'rejets.')
    print(perf.round(4).to_string(index=False))
    return net,agr,perf,risque

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--collecte',action='store_true',help='Reconstruire les 48 partitions Parquet dans un répertoire temporaire.')
    ap.add_argument('--copies',type=int,default=1,help='Multiplier la taille du banc de test. Utiliser avec --collecte.')
    ap.add_argument('--sortie',type=Path,default=BASE/'Recalcul')
    ap.add_argument('--conserver',action='store_true',help='Garder les partitions du flux collecté.')
    args=ap.parse_args()
    if args.copies<1 or (args.copies>1 and not args.collecte):ap.error('Vérifier les paramètres de collecte.')
    if args.sortie.resolve()==OUT.resolve():
        ap.error("Choisir un répertoire de sortie distinct des données sources.")
    args.sortie.mkdir(exist_ok=True,parents=True)
    if args.collecte:
        with tempfile.TemporaryDirectory() as temp:
            rep=args.sortie/'Flux' if args.conserver else Path(temp)
            rep.mkdir(exist_ok=True)
            brut=collecte(rep,args.copies)
            brut.to_csv(args.sortie/'Extraction.csv.gz',index=False)
    else:brut=pd.read_csv(OUT/'Extraction.csv.gz')
    exporter(brut,args.sortie)

if __name__=='__main__':main()

