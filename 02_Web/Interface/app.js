// Aissatou Diallo / SteelWorks
'use strict';
const {i,name:N,kpi:K,groups:G,families:F,colors:C,rows:R,headers:H}=data;
let page=0, yr='2025',g='',b='',sel=0, fraud=false, inputs=data.ranges.map(z=>z[3]), rp=0;
const Q=s=>document.querySelector(s),num=(n,d=0)=>n.toLocaleString('fr-FR',{minimumFractionDigits:d,maximumFractionDigits:d}),
fmt=(v,u)=>!Number.isFinite(v)?'Sans objet':u=='%'?num(v*100,1)+' %':u=='€'?(Math.abs(v)>=1e6?num(v/1e6,2)+' M€':Math.abs(v)>=1e4?num(v/1000,1)+' k€':num(v,Math.abs(v)<150?2:0)+' €'):num(v,u=='d'?1:0),
sum=rr=>rr.reduce((s,r)=>{for(let k in r)if(typeof r[k]=='number')s[k]=(s[k]||0)+r[k];return s},{}),
val=(s,k)=>{let [,r,d]=k,[a,t]=r.split(/[-*]/);return (r.includes('-')?s[a]-s[t]:r.includes('*')?s[a]*60:s[a])/(d?s[d]:1)},
view=(s,k)=>fmt(val(s,k),k[3]),
button=(txt,fn,cl='',id='')=>`<button ${id?'id="'+id+'"':''} class="${cl}" onclick="${fn}">${txt}</button>`,
opt=(a,v,ph)=>a.map(x=>`<option ${x==v?'selected':''} value="${x}">${x||ph}</option>`).join(''),
mt=['Jan','Fév','Mar','Avr','Mai','Juin','Juil','Août','Sep','Oct','Nov','Déc'],
lab=txt=>`<span class="lab">${txt}</span>`, box=(t,x,cl='')=>`<section class="panel ${cl}"><h3>${t}</h3>${x}</section>`,
tbl=(head,body,cls='')=>`<div class="scroll"><table class="${cls}"><thead><tr>${head.map(x=>'<th>'+x+'</th>').join('')}</tr></thead><tbody>${body.map(row=>'<tr>'+row.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')}</tbody></table></div>`,
go=p=>{page=p;rp=0;draw();window.scrollTo(0,0)},group=h=>{g=h;rp=0;draw()},metric=h=>{sel=h;draw()},
reset=()=>{monthly=false;monthView=1;fraud=false;inputs=data.ranges.map(z=>z[3]);g=b='';yr='2025';sel=rp=0;draw()},
line=(rr,k=K[sel],bar=false)=>{
 let vv=mt.map((m,n)=>val(sum(rr.filter(r=>+r.Mois.slice(-2)==n+1)),k)),min=Math.min(...vv),max=Math.max(...vv);
 if(bar){min=Math.min(min,0);max=Math.max(max,0)}
 let range=max-min||.1,y=v=>169-132*(v-min)/range,x=n=>25+51*n,ticks=[min,min+range/2,max],pts=vv.map((v,n)=>x(n)+','+y(v)).join(' ');
 return `<svg class="plot" viewBox="0 0 626 225" role="img" aria-label="${k[0]} par mois"><defs><linearGradient id="t" x1="0" x2="0" y1="0" y2="1"><stop stop-color="var(--ac)" stop-opacity=".36"/><stop offset="1" stop-color="var(--ac)" stop-opacity=".02"/></linearGradient></defs>
 ${ticks.map(u=>`<path d="M15 ${y(u)}H606" stroke="var(--edge)" stroke-dasharray="3 4"/>`).join('')}
 ${bar&&min<0?`<path d="M15 ${y(0)}H606" stroke="currentColor" opacity=".55" />`:''}${bar?'':`<polygon points="25,178 ${pts} 586,178" fill="url(#t)"/><polyline fill="none" points="${pts}" stroke="var(--ac)" stroke-width="3.4" stroke-linejoin="round"/>`}
 ${vv.map((v,n)=>`<g class="pt" tabindex="0"><title>${mt[n]} · ${fmt(v,k[3])}</title>${bar?`<rect x="${x(n)-13}" y="${Math.min(y(v),y(0))}" width="26" height="${Math.max(1,Math.abs(y(0)-y(v)))}" rx="2" fill="${n==vv.indexOf(i===5&&sel===0?Math.min(...vv):Math.max(...vv))?'var(--hot)':'var(--ac)'}"/>`:`<circle cx="${x(n)}" cy="${y(v)}" r="5" stroke="var(--paper)" stroke-width="2" fill="var(--ac)"/>`}<text x="${x(n)}" y="208">${mt[n]}</text>${[true,false].map(isDefault=>{const ref=vv.indexOf(Math.max(...vv)),low=vv.indexOf(Math.min(...vv));if(isDefault&&!(n==ref||n==low&&Math.abs(n-ref)>2||n==11&&Math.abs(n-ref)>2&&Math.abs(n-low)>2))return '';return `<text class="v ${isDefault?'defaultValue':'detailValue'}" x="${Math.min(569,Math.max(57,x(n)))}" y="${bar&&v<0?y(v)+17:y(v)-13}">${fmt(v,k[3])}</text>`}).join('')}</g>`).join('')}</svg>`
},
bars=(a,k=K[sel])=>{
 let values=G.map(u=>val(sum(a.filter(r=>r.Groupe==u)),k)),mx=Math.max(...values.map(Math.abs))||1
 return `<div class="bars">${G.map((u,n)=>button(`<span>${u}</span><strong>${fmt(values[n],k[3])}</strong><em><i style="width:${Math.abs(values[n])*100/mx}%"></i></em>`,`group('${u==g?'':u}')`,u==g?'active':'','g'+n)).join('')}</div>`
},
filters=()=>`<div class="filters">${i===0&&page===1?choices():`<select id="year" aria-label="Année" onchange="yr=this.value;rp=0;draw()">${opt(['2025','2024','2023','2022'],yr)}</select>`}<select id="group" aria-label="${data.group}" onchange="group(this.value)">${opt(['',...G],g,data.group+(['Plateforme'].includes(data.group)?' · toutes':' · tous'))}</select><select id="family" aria-label="${data.family}" onchange="b=this.value;rp=0;draw()">${opt(['',...F],b,data.family+(['Offre','Gamme'].includes(data.family)?' · toutes':' · tous'))}</select>${button('↺','reset()','reset','reset')}</div>`,
choices=()=>'',
logo=()=>`<div class="brand"><svg viewBox="0 0 44 44" width="38" height="38" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="4"><path d="M3 10H41 M10 10V33 M4 34H42 M32 33V10 M18 22H26" stroke-width="6"/></svg>${N}</div>`;
function home(){
 const a=R.filter(r=>r.Mois.startsWith(yr)&&(!b||r.Famille==b)),rr=a.filter(r=>!g||r.Groupe==g),s=sum(rr),k=K[sel],
 stat=(n,cl='')=>button(lab(K[n][0])+`<b>${view(s,K[n])}</b>`,`metric(${n})`,`stat ${cl} ${n==sel?'sel':''}`,'k'+n),
 stats=(m=0)=>`<div class="stats">${K.slice(m).map((_,n)=>stat(m+n)).join('')}</div>`,
 hist=(bar=false)=>box(k[0]+' par mois'+comparison(s,k),line(rr,k,bar),'trend'),
 seg=()=>box(data.group+' · '+k[0],bars(a)+(g?'<span class="barinfo">Sélection · '+g+'. Cliquez de nouveau pour retirer le filtre.</span>':''),'grp'),
 details=(hdr,vs)=>box(hdr,vs.map(([l,v])=>`<div class="pair"><span>${l}</span><b>${v}</b></div>`).join(''),'detail'),
 art=()=>`<div class="art">${lab(data.sector)}<h2>${data.question}</h2>${button('Simuler','go(1)','light')}</div>`,
 note=t=>`<div class="note">${t}</div>`,
 rate=val(s,K[0]),aa=s.Cible,eur=x=>fmt(x,'€'),pct=x=>fmt(x,'%')
 switch(i){
 case 2:
   let dev=[['Prix matière',s.Prix],['Rendement matière',s.Rendement],['Main-d’œuvre',s.MainOeuvre]]
   return `<div class="factory">${stat(0,'prime')}${details('Du standard au réel',[['Coût standard',eur(s.Standard)],...dev.map(([l,v])=>[l,(v>0?'+ ':'')+eur(v)]),['Coût réel',eur(s.Reel)]])}${seg()}</div><div class="grid">${hist(true)}<div class="stack">${[1,2,3].map(n=>stat(n)).join('')}</div></div>`;
 }
}

// Chaque scénario se calcule sur douze mois. Seuls les classements nécessitent les scores du test de 2025.
const noteJS=t=>'<div class="note">'+t+'</div>'
function regRows(year=yr){return R.filter(r=>r.Mois.startsWith(year)&&(!g||r.Groupe===g)&&(!b||r.Famille===b))}
function scoreRows(filtered=false){
 const list=fraud ? data.paiements : data.scores
 return filtered ? list.filter(r=>(!g||G[r[2]]===g)&&(!b||F[r[3]]===b)) : list
}
function scope(){return [g,b].filter(Boolean).join(' · ')||'Ensemble'}
function scenario(){
 const [x,y]=inputs,year=i===0?'2025':yr,s=sum(regRows(year))
 const eu=n=>fmt(n,'€'),pct=n=>fmt(n,'%'),z=x/100,w=y/100
 let value,rows,head=['Poste','Valeur'],title=data.title,remarks
 switch(i){
 case 2:{
   const gain=s.Reprise*z
   value=gain-y
   rows=[['Coût standard',eu(s.Standard)],['Coût constaté',eu(s.Reel)],['Écart net de rendement',eu(s.Rendement)],['Écarts de rendement défavorables',eu(s.Reprise)],['Gain avant frais',eu(gain)],['Coût après pilote',eu(s.Reel-value)],['Réduction requise à l’équilibre',s.Reprise?pct(y/s.Reprise):'Sans objet']]
   remarks='Seuls les lots qui consomment plus de matière que prévu entrent dans le potentiel de réduction. Les économies sur les autres lots sont conservées. Le coût du pilote reste fixe pour le périmètre choisi.'
   break}
 }
 return {value,rows,head,title,remarks,year}
}
function sim(){
 const {value,rows,head,title,remarks,year}=scenario()
 return `<div class="sim"><div class="dark">${lab((i===0?(fraud?'Paiements':'Crédits'):'Simulation')+' · '+year)}<div class="result" aria-live="polite">${fmt(value,i===5?'%':i===0?'n':'€')}</div>${title}${data.ranges.map(([a,b,s],n)=>`<label for="r${n}">${data.inputs[n]} <b>${num(inputs[n],inputs[n]%1?1:0)}</b><input id="r${n}" type="range" min="${a}" max="${b}" step="${s}" value="${inputs[n]}" oninput="update(${n},this.value)" /></label>`).join('')}${button('Rétablir les hypothèses','inputs=data.ranges.map(z=>z[3]);draw()','light','orig')}</div>${box('Détail du calcul · '+scope(),tbl(head,rows))}</div>${noteJS(remarks)}`
}
function update(n,v){
 inputs[n]=Number(v)
 const el=document.createElement('div')
 el.innerHTML=sim()
 for(const q of ['.result','.sim .panel','.note'])Q(q).innerHTML=el.querySelector(q).innerHTML
 document.querySelectorAll('.dark label b')[n].textContent=num(+v,+v%1?1:0)
}
function models(){
 const target=fraud?'Fraude':'Cible',mf=data.perf.filter(h=>h.Jeu==='Test'&&h.Cible===target)
 const valid=data.perf.filter(h=>h.Jeu==='Validation'&&h.Cible===target)
 const m=mf.find(h=>h.Retenu),all=scoreRows()
 const month=mt.flatMap((l,n)=>all.filter(r=>r[1]===n+1).slice(0,22))
 const pool=monthly?month:all.slice(0,m.Examines),hit=pool.reduce((a,r)=>a+r[4],0)
 const modelName=m=>({'Gradient':'Boosting','Logistique':'Régression logistique','Neurones':'Réseau neuronal'}[m]||m)
 return `<div class="models">${box(fraud?'Fraude confirmée':data.cible,tbl(['Modèle','AP 2024','AP 2025','AUC 2025','Brier 2025'],mf.map(z=>[modelName(z.Modele)+(z.Retenu?' *':''),num(valid.find(v=>v.Modele===z.Modele).AP,3),num(z.AP,3),num(z.AUC,3),num(z.Brier,3)]))+'<p>* Meilleure précision moyenne (AP) en validation en 2024. Le test de 2025 porte sur '+num(m.Population)+' observations. Plus le score de Brier est faible, plus les probabilités sont proches des résultats observés.</p>')}<div class="dark">${lab('Test 2025 · '+modelName(m.Modele))}<div class="result" aria-live="polite">${hit} / ${m.Positifs}</div>cas retrouvés sur ${pool.length} contrôles<p>Précision ${fmt(hit/pool.length,'%')} · Rappel ${fmt(hit/m.Positifs,'%')}</p><div class="toggle">${button('260 sur l’année','monthly=false;draw()',!monthly?'active':'','annual')}${button('22 par mois','monthly=true;draw()',monthly?'active':'','monthly')}</div></div></div>${box(monthTitle(),tbl(['Identifiant','Mois',data.group,data.family,'Score','Cas avéré'],(monthly?pool.filter(r=>r[1]===monthView):pool).slice(0,5).map(([id,t,h,f,v,q])=>[id,mt[t-1],G[h],F[f],fmt(q,'%'),v?'Oui':'Non'])))}`
}
function csv(){
 const r=regRows(),quote=v=>'"'+String(v).replaceAll('"','""')+'"'
 const txt=[Object.keys(r[0]),...r.map(Object.values)].map(x=>x.map(quote).join(';')).join('\r\n')
 const a=document.createElement('a')
 a.href=URL.createObjectURL(new Blob(['\ufeff'+txt],{type:'text/csv;charset=utf-8;'}))
 a.download=[N,yr,g,b].filter(Boolean).join('-')+'.csv'
 a.click()
 setTimeout(()=>URL.revokeObjectURL(a.href),3000)
}
function register(){
 const r=regRows()
 return box('Agrégats mensuels · '+r.length+' lignes',tbl(['Mois',data.group,data.family,...K.map(k=>k[0])],r.slice(rp,rp+9).map(o=>[o.Mois,o.Groupe,o.Famille,...K.map(k=>view(o,k))])))+`<div class="pager">${button('←','rp=Math.max(0,rp-9);draw()','','prev')} ${rp/9+1} / ${Math.ceil(r.length/9)} ${button('→','if(rp+9<regRows().length)rp+=9;draw()','','next')} ${button('Exporter en CSV','csv()','primary','export')}</div>`
}
function docs(){
 const links=[
  ['Analyse métier','08_Analyse/Analyse.pdf'],
  ['Note de direction','09_Note/Synthese.pdf'],
  ['Méthodes et indicateurs','08_Analyse/Methodes.pdf'],
  ['Classeur de pilotage','03_Excel/Pilotage.xlsx'],
  ['Données sources','03_Excel/Sources.xlsx'],
  ['Projet source Power BI · PBIP','01_BI/SW_BI_Aissatou_Diallo.zip'],
  ['Guide Power BI Desktop','01_BI/Guide/Guide.pdf'],
  ['Présentation du comité','10_Slides/Comite.pptx'],
  ['Analyse Python','05_Python/Etude.ipynb'],
  ['Rapport de contrôle','17_Tests/Validation.pdf'],
 ]
 return `<div class="docs"><div><video aria-label="Simulation du rapport Power BI" preload="metadata" controls playsinline src="../14_Videos/SW_PowerBI_Aissatou_Diallo.mp4"></video>${lab('Aperçu simulé du rapport Power BI')}<h2>${data.question}</h2><p>${data.finding}</p><p>Le projet PBIP est à ouvrir et à vérifier dans Power BI Desktop. La création du PBIX reste à effectuer sur votre ordinateur.</p></div><div class="links">${links.map(([label,p])=>`<a href="../${p}" ${p.endsWith('pdf')?'target="_blank" rel="noopener"':'download'}>${label}<span>${p.split('.').pop().toUpperCase()}</span></a>`).join('')}</div></div>`
}
function comparison(current,k){
 if(yr==='2022')return ''
 const prev=val(sum(regRows(String(+yr-1))),k)
 const delta=val(current,k)-prev
 const diff=k[3]=='%'?num(100*delta,2)+' pt':fmt(delta,k[3])
 const signed=(delta>0?'+':'')+diff
 return `<small title="${yr-1} · ${fmt(prev,k[3])}">${signed} sur un an</small>`
}
let monthView=1
function monthTitle(){
 if(!monthly)return 'Premières lignes du classement annuel'
 return `Tri mensuel · Extrait <select id="mois" aria-label="Mois de l’extrait" onchange="monthView=+this.value;draw()">${mt.map((v,n)=>`<option value="${n+1}" ${n+1===monthView?'selected':''}>${v} 2025</option>`).join('')}</select>`
}

let monthly=false
function draw(){
 document.body.className='s'+i+' p'+page
 const nav=['Vue d’ensemble','Économies','Modèles','Données','Ressources'].map((l,n)=>button((i===0||i===2?'<small>0'+(n+1)+'</small>':'')+l,'go('+n+')',n===page?'current':'','p'+n)).join('')
 const scorePage=i===0&&page===1
 const descriptor=page===2?'Test 2025 · Périmètre complet':scorePage?'Scores 2025 · '+(fraud?'Paiements':'Crédits'):page===4?data.sector:data.sector+'  /  '+yr
 const h=page===4?'Dossier du projet':H[page]
 const focused=document.activeElement?.id
 Q('#app').innerHTML=`<header>${logo()}<nav aria-label="Pages">${nav}</nav><span class="initials">AD</span></header><main><div class="heading"><div>${lab(descriptor)}<h1>${h}</h1></div>${page===2?choices():page===4?'':filters()}</div>${[home,sim,models,register,docs][page]()}<footer><span>Aissatou Diallo</span><span>${N}   /   Démonstration web V2   /   Données simulées   2022 – 2025</span></footer></main>`
 document.title=N+' · '+h
 Q('nav .current').setAttribute('aria-current','page')
 for(const [id,name] of Object.entries({reset:'Réinitialiser les filtres et les hypothèses',next:'Page suivante',prev:'Page précédente'})){
   const el=Q('#'+id)
   if(el){el.title=name;el.setAttribute('aria-label',name)}
 }
 if(page===3){Q('#prev').disabled=!rp;Q('#next').disabled=rp+9>=regRows().length}
 if(focused)document.getElementById(focused)?.focus({preventScroll:true})
}
draw()

