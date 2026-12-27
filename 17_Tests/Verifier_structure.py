# Aissatou Diallo / SteelWorks
"""Vérification locale et indépendante. Aucun moteur Power BI n'est démarré.
Usage : python 17_Tests/Verifier_structure.py
Python 3.10 ou plus récent, bibliothèque standard uniquement.
"""
import base64, csv, datetime, gzip, io, json, math, re, sqlite3, itertools
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BI=ROOT/'01_BI'
P=BI/'P'
SRC=ROOT/'07_Data'
def read(path):
    raw=path.read_bytes()
    assert not raw.startswith(b'\xef\xbb\xbf'), path
    return json.loads(raw.decode('utf-8'))
def csv_read(data):
    return list(csv.DictReader(io.StringIO(data.decode('utf-8-sig'))))
def check(test, msg):
    if not test: raise ValueError(msg)
def compare(x,y):
    check(math.isclose(x,y,abs_tol=1.e-5,rel_tol=1.e-11),f'{x} != {y}')
prj=read(P/'Aissatou_Diallo_SW.pbip')
report=P/prj['artifacts'][0]['report']['path']
sm=(report/read(report/'definition.pbir')['datasetReference']['byPath']['path']).resolve()
check(sm.parent==P.resolve(),'Référence hors projet')
read(sm/'definition.pbism')
model=read(sm/'model.bim')['model']
tables={t['name']:t for t in model['tables']}
cols={k:{v['name'] for v in t['columns']} for k,t in tables.items()}
measures={m['name']:m for t in tables.values() for m in t.get('measures',[])}
check(len(tables)==7 and len(measures)==48,'Schéma inattendu')
for t,table in tables.items():
    part=table['partitions'][0]
    check(part['mode']=='import',t)
    expr='\n'.join(part['source']['expression'])
    check(expr==(BI/'Requetes'/(t+'.pq')).read_text(encoding='utf-8').strip(),t)
    check(not re.search(r'(File\.Contents|Web\.Contents|Sql\.Database|Odbc\.|Folder\.Files)',expr,re.I),'Dépendance externe')
    if t in ('Operations','Revue'):
        packets=re.findall(r"Text.Combine\(\{([^}]+)\}\)",expr,re.S)
        archives=['Extraction'] if t=='Operations' else (['Scores','Fraude'] if (SRC/'Fraude.csv.gz').is_file() else ['Scores'])
        check(len(packets)==len(archives),'Nombre d’instantanés')
        for packet,nom in zip(packets,archives):
            data=gzip.decompress(base64.b64decode(''.join(re.findall(r'"([A-Za-z0-9+/=]+)"',packet))))
            check(data==gzip.decompress((SRC/(nom+'.csv.gz')).read_bytes()),'Instantané différent')
            if t=='Operations':raw=csv_read(data)
            else:check(len(csv_read(data))==2592,'Volume des scores')
for name,m in measures.items():
    expr=m['expression']
    check('ALL(' not in expr.upper().replace("ALLSELECTED(","(") and '2025' not in expr,'Contexte à revoir pour '+name)
    for tab,col in re.findall(r"(?:'([^']+)')?\[([^\]]+)\]",expr):
        check(col in (cols[tab] if tab else set(measures)|{'Value'}),'Référence '+m['name']+' : '+tab+' '+col)
    cleaned=re.sub(r'"[^"]*"|\[[^\]]+\]','',expr)
    stack=[]
    for ch in cleaned:
        if ch in '({':stack.append(ch)
        if ch in ')}':check(stack and stack.pop()=={')':'(','}':'{'}[ch],name)
    check(not stack,name)
def field_info(f):
    typ,e=next(iter(f.items()))
    table=e['Expression']['SourceRef']['Entity']
    prop=e['Property']
    check(table in tables and (prop in cols[table] if typ=='Column' else prop in {m['name'] for m in tables[table]['measures']}),prop)
    return table+'.'+prop
d=report/'definition'
for pkg in read(d/'report.json')['resourcePackages']:
    for itm in pkg['items']:check((report/'StaticResources'/pkg['name']/itm['path']).is_file(),itm['path'])
order=read(d/'pages/pages.json')['pageOrder']
bookmarks={t['name']:read(d/'bookmarks'/(t['name']+'.bookmark.json')) for t in read(d/'bookmarks/bookmarks.json')['items']}
check(len(order)==7 and len(bookmarks)==5,'Navigation')
nvis=0; nlinks=0; boxes=[]; fields=set()
for ix,page_name in enumerate(order):
    path=d/'pages'/page_name
    page=read(path/'page.json')
    check(page['name']==page_name,'Renvoi de page erroné')
    if page.get('pageBinding'):
        bind=page['pageBinding']['parameters'][0]
        check(bind['boundFilter']==page['filterConfig']['filters'][0]['name'] and field_info(bind['fieldExpr'])=='Entite.Groupe',page_name)
    boxes=[];slicers=set();links=set();bk=None
    for f in sorted(path.rglob('visual.json')):
        j=read(f);v=j['visual'];xy=j['position'];nvis+=1
        check(j['name']==f.parent.name,'Identifiant de visuel')
        l,t=xy['x'],xy['y'];r,b=l+xy['width'],t+xy['height']
        check(0<=l<r<=page['width'] and 0<=t<b<=page['height'],'Hors page')
        for x1,y1,x2,y2 in boxes:check(l>=x2 or x1>=r or t>=y2 or y1>=b,'Chevauchement')
        boxes.append((l,t,r,b))
        if v['visualType']=='slicer':slicers.add(j['name'])
        for spec in v.get('query',{}).get('queryState',{}).values():
            for obj in spec['projections']:
                key=field_info(obj['field']);fields.add(key)
                check(key==obj['queryRef'],'Projection incohérente')
        for orddef in v.get('query',{}).get('sortDefinition',{}).get('sort',[]):field_info(orddef['field'])
        vo=v['visualContainerObjects']
        if 'visualLink' in vo:
            nlinks+=1
            props=vo['visualLink'][0]['properties']
            dec=lambda k:props[k]['expr']['Literal']['Value'].strip("'")
            if dec('type')=='PageNavigation':
                links.add(dec('navigationSection'))
            if dec('type')=='Bookmark':
                bk=bookmarks[dec('bookmark')]
        if 'visualTooltip' in vo:check(vo['visualTooltip'][0]['properties']['section']['expr']['Literal']['Value'].strip("'")==order[6],'Infobulle')
    if ix<6:check(links==set(order[:5]),'Cibles de boutons')
    if ix<5:
        check(set(bk['options']['targetVisualNames'])==slicers,'Signet et segments')
        check(set(bk['explorationState']['sections'][page_name]['visualContainers'])==slicers,'Signet hors page')
print(len(order),'pages,',nvis,'visuels,',nlinks,'actions,',len(bookmarks),'signets. Cibles et géométrie cohérentes.')
print(len(tables),'tables,',len(measures),'mesures. Références, parenthèses et sources embarquées vérifiées.')
check(len(raw)==10400,'Volume brut')
facts={};invalid=0;dupes=0
for row in raw:
    row['Groupe']=row['Groupe'].strip()
    k=int(row['ID'])
    if k<=0 or not 0<=int(row['Alertes'])<=200:
        invalid+=1
        continue
    if k in facts:
        check(facts[k]==row,'Conflit de clé')
        dupes+=1
    else:facts[k]=row
check((len(facts),invalid,dupes)==(10368,9,23),'Nettoyage')
check(len(model['relationships'])==6,'Relations')
for rel in model['relationships']:
    check(rel['fromCardinality']=='many' and rel['toCardinality']=='one' and rel['isActive'] and rel['crossFilteringBehavior']=='oneDirection','Cardinalités')
    check(rel['fromColumn'] in cols[rel['fromTable']] and rel['toColumn'] in cols[rel['toTable']],'Clés')
for pair in ['Revue','Operations']:
    check({r['toTable'] for r in model['relationships'] if r['fromTable']==pair}=={'Calendrier','Entite','Categorie'},pair)
roles={r['name']:r for r in model['roles']}
att=list(csv.DictReader((ROOT/'17_Tests/Attendus_RLS.csv').read_text(encoding='utf-8-sig').splitlines(),delimiter=';'))
check(len(roles)==len(att)==4,'Rôles')
for row in att:
    name,group,n,cas,_,_=row.values()
    filterdef=roles[name]['tablePermissions'][0]
    check(filterdef['name']=='Entite' and filterdef['filterExpression'].endswith('"'+group+'"'),name)
    scope=[f for f in facts.values() if f['Mois'].startswith('2025') and f['Groupe']==group]
    check(len(scope)==int(n) and sum(int(f['Cible']) for f in scope)==int(cas),'Périmètre')
print('Les quatre références de sécurité concordent avec les sources. Aucun rôle exécuté dans Desktop.')
