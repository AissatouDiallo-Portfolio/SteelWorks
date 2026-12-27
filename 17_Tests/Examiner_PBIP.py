# Aissatou Diallo / SteelWorks
"""Analyse en lecture seule de la source PBIP sans moteur Power BI. Python 3.10 ou plus récent."""
from pathlib import Path
import json, re
from graphlib import TopologicalSorter
root=Path(__file__).resolve().parents[1]
bi=root/'01_BI'
src=bi/'P'
def read(f):
    return json.loads(f.read_text(encoding='utf-8-sig'))
def expr(x):
    return '\n'.join(x) if isinstance(x,list) else x
def walk(obj):
    if isinstance(obj,dict):
        yield obj
        for v in obj.values(): yield from walk(v)
    elif isinstance(obj,list):
        for v in obj: yield from walk(v)
p=next(src.glob('*.pbip'))
rp=src/read(p)['artifacts'][0]['report']['path']
sm=(rp/read(rp/'definition.pbir')['datasetReference']['byPath']['path']).resolve()
assert sm.parent==src.resolve()
read(sm/'definition.pbism')
mdl=read(sm/'model.bim')['model']
tabs={t['name']:t for t in mdl['tables']}
cols={n:{x['name'] for x in t['columns']} for n,t in tabs.items()}
mm={m['name']:m for t in tabs.values() for m in t.get('measures',[])}
assert sum(len(t.get('measures',[])) for t in tabs.values())==len(mm)
for t in tabs.values():
    for part in t['partitions']:
        assert part.get('mode','import')=='import'
        assert part['source']['type']=='m'
        q=bi/'Requetes'/(t['name']+'.pq')
        assert q.is_file() and expr(part['source']['expression']).strip()==q.read_text(encoding='utf-8-sig').strip(),q
for relation in mdl['relationships']:
    for side in ('from','to'):
        assert relation[side+'Column'] in cols[relation[side+'Table']]
for role in mdl['roles']:
    assert role.get('modelPermission','read')=='read'
    for perm in role['tablePermissions']:
        assert perm['name'] in tabs and perm['filterExpression']
dependencies={}
for n,obj in mm.items():
    fx=expr(obj['expression'])
    dependencies[n]={r for r in re.findall(r"(?<![a-zA-Z0-9_'])\[([^\]]+)\]",fx) if r in mm}
    for t,k in re.findall(r"'([A-Za-z0-9_]+)'\[([^\]]+)\]",fx):
        assert t in tabs and (k in cols[t] or k in mm),(n,t,k)
assert len(list(TopologicalSorter(dependencies).static_order()))==len(mm)
d=rp/'definition'
for package in read(d/'report.json').get('resourcePackages',[]):
    for item in package.get('items',[]):
        assert (rp/'StaticResources'/package['name']/item['path']).is_file(),item['path']
pages=read(d/'pages/pages.json')['pageOrder']
bookmarks={p['name'] for p in read(d/'bookmarks/bookmarks.json')['items']} if (d/'bookmarks/bookmarks.json').exists() else set()
nvis=0;refs=0
for key in pages:
    path=d/'pages'/key
    page=read(path/'page.json')
    assert page['name']==key
    for f in path.rglob('visual.json'):
        vis=read(f);pos=vis['position'];nvis+=1
        assert 0<=pos['x']<pos['x']+pos['width']<=page['width']+.001,(page['displayName'],pos)
        assert 0<=pos['y']<pos['y']+pos['height']<=page['height']+.001,(page['displayName'],pos)
        for item in walk(vis):
            for kind in ('Column','Measure'):
                field=item.get(kind,{})
                if not isinstance(field,dict) or 'Property' not in field: continue
                relation=field.get('Expression',{}).get('SourceRef',{}).get('Entity')
                if not relation:continue
                k=field['Property']
                assert relation in tabs and (k in cols[relation] if kind=='Column' else k in {q['name'] for q in tabs[relation].get('measures',[])}),(key,kind,relation,k)
                refs+=1
            for link,expected in [('bookmark',bookmarks),('navigationSection',pages)]:
                if link in item and isinstance(item[link],dict):
                    prop=item[link].get('expr',{}).get('Literal',{}).get('Value')
                    if prop:assert prop.strip("'") in expected,(key,link,prop)
for bm in bookmarks:
    bookmark=read(d/'bookmarks'/(bm+'.bookmark.json'))
    assert bookmark['name']==bm
    assert bookmark['explorationState']['activeSection'] in pages
print(p.name,len(tabs),'tables,',len(mdl['relationships']),'relations,',len(mm),'mesures,',len(mdl['roles']),'rôles.')
print(len(pages),'pages,',nvis,'objets,',len(bookmarks),'signets,',refs,'références visuelles examinées.')
print('Structure hors Desktop uniquement. Aucun calcul DAX ni contrôle de sécurité effectif.')

