// Aissatou Diallo / SteelWorks
/* Node.js, Playwright et Chromium. Voir Tests_Web.md. Le dossier du projet reste en lecture seule.
 * Toutes les valeurs de référence sont relues dans 07_Data. Les CSV livrés ne contiennent
 * ni virgules dans les champs ni retours à la ligne internes. */
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path')
const {pathToFileURL}=require('node:url'),zlib=require('node:zlib'),{chromium}=require('playwright')
const base=path.resolve(__dirname,'..'),web=path.join(base,'02_Web')
const strict=process.argv.includes('--liens')
const rows=file=>{
 const bytes=fs.readFileSync(path.join(base,'07_Data',file))
 const text=(file.endsWith('.gz')?zlib.gunzipSync(bytes):bytes).toString('utf8').trim()
 const [cols,...lines]=text.split(/\r?\n/).map(line=>line.split(','))
 return lines.map(r=>{
  assert.equal(cols.length,r.length)
  return Object.fromEntries(cols.map((k,i)=>[k,Number.isFinite(Number(r[i]))?Number(r[i]):r[i]]))
 })
}
const source=rows('Mensuel.csv'),models=rows('Evaluation.csv')
const filt=(rr,y,g,b)=>rr.filter(r=>r.Mois.startsWith(String(y))&&(!g||r.Groupe===g)&&(!b||r.Famille===b))
const total=(rr,k)=>rr.reduce((s,r)=>s+r[k],0)
const scored=(f)=>rows(f).sort((a,b)=>b.Score-a.Score||a.ID-b.ID)
const temps=process.env.CHROMIUM_PATH
;(async()=>{
 const browser=await chromium.launch({executablePath:temps||undefined,args:process.env.CHROMIUM_SANDBOX==='0'?['--no-sandbox']:[]})
 try{
  const pg=await browser.newPage({viewport:{width:1440,height:810},acceptDownloads:true})
  pg.setDefaultTimeout(6000)
  const errors=[],external=[]
  pg.on('pageerror',e=>errors.push(e.message))
  pg.on('request',r=>{if(/^https?:/.test(r.url()))external.push(r.url())})
  await pg.goto(pathToFileURL(path.join(web,'index.html')).href)
  await pg.evaluate(()=>document.fonts.ready)
  const d=await pg.evaluate(()=>data)
  assert.equal(source.length,576)
  assert.deepEqual(d.rows,source)
  assert.deepEqual(d.perf,models)
  console.log(d.name,'· Chromium',browser.version())
  const bank=d.i===0
  const scores=[scored('Scores.csv.gz')]
  if(bank)scores.push(scored('Fraude.csv.gz'))
  const nav=async n=>{await pg.click('#p'+n);assert.equal(await pg.evaluate(()=>page),n)}
  const save=async ref=>{
    const [dl]=await Promise.all([pg.waitForEvent('download'),pg.click('#export')])
    const buffer=fs.readFileSync(await dl.path(),'utf8')
    assert.equal(buffer.charCodeAt(0),0xfeff)
    const table=buffer.slice(1).split('\r\n').map(l=>l.split(';').map(s=>s.slice(1,-1).replaceAll('""','"')))
    assert.deepEqual(table,[Object.keys(ref[0]),...ref.map(r=>Object.values(r).map(String))])
    console.log('Export',dl.suggestedFilename(),ref.length,'lignes validées')
  }
  // Relecture des scores arrondis livrés. Les égalités sont départagées par l’identifiant.
  for(const [n,ss] of scores.entries()){
   assert.equal(ss.length,2592)
   const target=n?'Fraude':'Cible'
   const stored=n?d.paiements:d.scores
   assert.deepEqual(stored,ss.map(r=>[r.ID,Number(r.Mois.slice(-2)),d.groups.indexOf(r.Groupe),d.families.indexOf(r.Famille),r[target],r.Score]))
  }
  // Interaction complète avec les commandes HTML.
  await pg.selectOption('#year','2022')
  assert.equal(await pg.locator('.trend h3 small').count(),0)
  if(d.i===5){await pg.locator('#map2').press('Enter')}
  else{await pg.click('#g2')}
  if(d.i===1)await pg.click('#ring1')
  else await pg.selectOption('#family',d.families[1])
  await pg.click('#k3')
  assert.equal(await pg.inputValue('#family'),d.families[1])
  assert.equal(await pg.inputValue('#group'),d.groups[2])
  assert.equal(await pg.evaluate(()=>sel),3)
  assert.equal(await pg.locator('.pt').count(),12)
  await nav(1)
  assert.equal(await pg.inputValue('#group'),d.groups[2])
  assert.equal(await pg.inputValue('#family'),d.families[1])
  if(bank){
   assert.equal(await pg.locator('#year').count(),0)
   assert.equal(await pg.evaluate(()=>scenario().year),'2025')
   await pg.click('#swap')
   assert.equal(await pg.evaluate(()=>fraud),true)
  }else{
   assert.equal(await pg.inputValue('#year'),'2022')
   await pg.selectOption('#year','2024')
   assert.equal(await pg.evaluate(()=>scenario().year),'2024')
  }
  await pg.locator('#r0').press('ArrowRight')
  await pg.locator('#r1').press('ArrowLeft')
  assert.deepEqual(await pg.evaluate(()=>inputs),[d.ranges[0][3]+d.ranges[0][2],d.ranges[1][3]-d.ranges[1][2]])
  await pg.click('#orig')
  assert.deepEqual(await pg.evaluate(()=>inputs),d.ranges.map(r=>r[3]))
  assert.equal(await pg.inputValue('#group'),d.groups[2])
  await nav(3)
  await save(filt(source,bank?2022:2024,d.groups[2],d.families[1]))
  await pg.click('#next')
  assert(await pg.locator('#next').isDisabled())
  assert.equal(await pg.locator('tbody tr').count(),3)
  await pg.click('#prev')
  assert(await pg.locator('#prev').isDisabled())
  await pg.click('#reset')
  await save(filt(source,2025))
  await nav(1)
  console.log('Scénario initial',await pg.locator('.result').innerText())
  // Chaque combinaison de filtres est contrôlée aux quatre coins et au point de départ.
  const combos=await pg.evaluate(()=>{
   const out=[]
   for(const y of i===0?['2025']:['2022','2023','2024','2025']){
    for(g of ['',...G])for(b of ['',...F])for(fraud of i===0?[false,true]:[false]){
     yr=y
     const [[minX,maxX,stepX,dx],[minY,maxY,stepY,dy]]=data.ranges
     for(inputs of [[minX,minY],[maxX,minY],[minX,maxY],[maxX,maxY],[dx,dy]]){
      const sc=scenario()
      out.push([yr,g,b,fraud,inputs,sc.value,sc.rows,sc.title])
     }
    }
   }
   reset()
   return out
  })
  for(const [year,g,b,fraud,[x,y],actual,lines,title] of combos){
   const rr=filt(source,year,g,b),s=k=>total(rr,k)
   let expected
   switch(d.i){
    case 0:{
      const batch=filt(scores[Number(fraud)],year,g,b).slice(0,x)
      expected=total(batch,fraud?'Fraude':'Cible')
      assert.equal(parseInt(lines[1][1].replace(/\s/g,''),10),batch.length)
      assert(Math.abs(parseFloat(lines[2][1].replace(/\s/g,'').replace(',','.'))-batch.length*y/60)<=.051)
      break}
    case 1:expected=6*.55*s('Perdu')*(x/100)-y*s('Nombre');break
    case 2:expected=s('Reprise')*x/100-y;break
    case 4:{
      const full=!g&&!b,capital=x/100,growth=y/100
      assert.equal(title,full?'valeur des titres':'valeur d’entreprise du segment')
      let prev=s('CA'),margin=s('EBITDA')/prev,free=0,dcf=0
      for(let n=1;n<=5;n++){
        const ca=prev*1.045
        free=(ca*margin-ca*.03)*.75+ca*.03-ca*.04-(ca-prev)*.12
        dcf+=free/Math.pow(1+capital,n)
        prev=ca
        assert.equal(lines[n-1][0],Number(year)+n)
      }
      const perpetuity=free*(1+growth)/(capital-growth)
      expected=dcf+perpetuity/Math.pow(1+capital,5)-(full?5500000:0)
      break}
    case 5:{
      assert.equal(s('Cible'),s('Tardif')+s('Incomplet')-s('Double'))
      const elig=s('Cible')-s('Incomplet'),repaired=Math.round(x*elig/100)
      expected=1-(s('Cible')-repaired)/s('Nombre')
      assert.equal(Number(lines[3][1]),repaired)
      assert.equal(parseFloat(lines[4][1].replace(/\s/g,'').replace(',','.')),repaired*y)
      break}
   }
   assert(Number.isFinite(actual)&&Math.abs(actual-expected)<1e-5,JSON.stringify({year,g,b,fraud,x,y,actual,expected}))
  }
  console.log(combos.length,'configurations de simulation concordantes')
  await nav(2)
  for(const [idx,list] of scores.entries()){
   if(idx)await pg.click('#swap')
   await pg.click('#annual')
   const target=idx?'Fraude':'Cible'
   const annual=total(list.slice(0,260),target),baseCount=total(list,target)
   const selected=models.find(m=>m.Jeu==='Test'&&m.Cible===target&&m.Retenu)
   assert.equal(annual,selected.Detectes)
   assert.equal(await pg.locator('.result').innerText(),annual+' / '+baseCount)
   await pg.click('#monthly')
   let count=0
   for(let t=1;t<=12;t++){
    const month=list.filter(r=>Number(r.Mois.slice(-2))===t)
    count+=total(month.slice(0,22),target)
    await pg.selectOption('#mois',String(t))
    const ids=await pg.locator('main>.panel tbody tr td:first-child').allTextContents()
    assert.deepEqual(ids.map(Number),month.slice(0,5).map(r=>r.ID))
   }
   assert.equal(await pg.locator('.result').innerText(),count+' / '+baseCount)
   console.log(target,'· annuel',annual,'· mensuel',count,'· cas',baseCount)
  }
  await nav(4)
  const hrefs=await pg.locator('main a').evaluateAll(els=>els.map(el=>el.getAttribute('href')))
  assert.equal(new Set(hrefs).size,10)
  for(const ref of hrefs){
   const file=path.resolve(web,ref)
   assert(file.startsWith(base+path.sep)&&!file.toLowerCase().endsWith('.pbix'))
   if(strict){
    const buf=fs.readFileSync(file)
    if(ref.endsWith('.ipynb')){assert(JSON.parse(buf.toString('utf8')).cells.length>0,ref);continue}
    const mark=ref.endsWith('.pdf')?'%PDF-':ref.endsWith('.mp4')?'ftyp':'PK'
    assert(buf.length>500&&buf.subarray(0,20).includes(mark),ref)
   }
  }
  if(strict)console.log(hrefs.length,'fichiers ressources reconnus')
  const medias=await pg.evaluate(async()=>{
   const read=async el=>{
     el.muted=true
     await el.play()
     el.pause()
     await new Promise((ok,ko)=>{
       el.addEventListener('seeked',ok,{once:true})
       el.addEventListener('error',ko,{once:true})
       el.currentTime=35
     })
     return [el.duration,el.videoWidth,el.videoHeight,el.currentTime]
   }
   return [await read(Q('video'))]
  })
  for(const info of medias){assert.deepEqual(info.slice(0,3),[54,1920,1080]);assert(Math.abs(info[3]-35)<.1)}
  console.log('Lecture vidéo',medias)
  const widths=[1440,1280,1150,1024,851,768,425,390,375,320]
  for(const width of widths){
   await pg.setViewportSize({width,height:810})
   const reviews=await pg.evaluate(()=>{
    const errors=[]
    for(let p=0;p<5;p++){
     go(p)
     if(document.documentElement.scrollWidth>innerWidth)errors.push([p,'largeur'])
     if(/NaN|Infinity|undefined/.test(document.body.innerText))errors.push([p,'valeur manquante'])
     for(const el of document.querySelectorAll('button,.stat b,.dark,.panel,h1,h2,h3')){
      if(el.clientWidth>0&&el.scrollWidth>el.clientWidth+3)errors.push([p,el.className,el.innerText])
     }
    }
    return errors
   })
   assert.deepEqual(reviews,[],'Largeur '+width+' · '+JSON.stringify(reviews))
  }
  assert.deepEqual(errors,[])
  assert.deepEqual(external,[])
  console.log('50 affichages validés, aucun appel HTTP, aucune erreur JavaScript.')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})

