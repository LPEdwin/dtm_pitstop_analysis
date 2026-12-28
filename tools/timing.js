const tracks=[...new Set(data.broadcasts.map(r=>r.circuit))]
const pairs=data.times.filter(x=>x.car==='16'&&x.race===2&&x.stop==='2').map(x=>[timing('r'+x.n+'-16-1'),x]).filter(p=>p[0])
$('pairs').innerHTML=pairs.map(([a,b])=>{
 const gap=Math.round((b.value-a.value)*10)/10
 const times=[a,b].map(row=>'<button class="text-btn" data-proof="'+row.id+'" aria-label="'+row.track+' stop '+row.stop+' at '+sec(row.value)+' seconds">'+sec(row.value)+'</button>').join(' → ')
 return '<div><strong>'+a.track+'</strong><span>'+times+'</span><b class="'+cls(gap)+'">'+sign(gap)+' s</b></div>'
}).join('')
// Restrict this comparison to races with field times in BOTH windows.
const completePairs=pairs.filter(([a,b])=>a.gap!==null&&b.gap!==null&&b.id!=='r4-16-2')
$('relative').innerHTML=completePairs.map(([a,b])=>{
 const change=Math.round((b.gap-a.gap)*100)/100
 const gaps=[a,b].map(row=>'<button class="text-btn" data-proof="'+row.id+'" aria-label="'+row.track+' stop '+row.stop+', '+sec(row.gap)+' seconds slower than the field median">'+sign(row.gap)+'</button>').join(' → ')
 return '<div><strong>'+a.track+'</strong><span>'+gaps+'</span><b class="'+cls(change)+'">'+sign(change)+' s</b></div>'
}).join('')
for(const t of tracks)$('choose-track').add(new Option(t,t))
function carName(x){return x.car==='16'?'Glock':'Dörr'}
function gapBar(g){
 if(g===null)return ''
 const width=Math.min(80,Math.abs(g)*20),left=g>=0?20:20-width
 return `<div class="bar ${cls(g)}" title="${sign(g)} s${g>4?' (bar capped at 4 s)':''}" aria-hidden="true"><i style="width:${width}%;left:${left}%"></i></div>`
}
function drawLog(){
 const car=$('choose-car').value,circuit=$('choose-track').value,order=$('order').value
 const list=data.times.filter(x=>(!car||x.car===car)&&(!circuit||x.track===circuit)&&(!$('matched').checked||x.gap!==null))
 const calendar=(a,b)=>a.n-b.n||a.stop.localeCompare(b.stop)||Number(b.car)-Number(a.car)
 const orders={calendar,gap:(a,b)=>(b.gap??-999)-(a.gap??-999)||calendar(a,b),time:(a,b)=>b.value-a.value||calendar(a,b),quick:(a,b)=>a.value-b.value||calendar(a,b)}
 list.sort(orders[order])
 const deltas=list.filter(x=>x.gap!==null).map(x=>Math.round(x.gap*100)).sort((a,b)=>a-b)
 const n=deltas.length
 if(n){
  const mid=(deltas[Math.floor((n-1)/2)]+deltas[Math.floor(n/2)])/200
  const rounded=Math.round(Math.abs(mid)*10+1e-8)/10*Math.sign(mid)
  $('selection').innerHTML=`<span><b>${n}</b> compared</span><span><b>${deltas.filter(x=>x>0).length}</b> longer</span><span><b>${deltas.filter(x=>x<0).length}</b> quicker</span><span><b>${deltas.filter(x=>x===0).length}</b> equal</span><span>Middle difference <b>${sign(rounded)} s</b></span>`
 }else $('selection').textContent='No field times for the same pit window in this selection.'
 if(car||circuit||$('matched').checked){
  const reset=document.createElement('button')
  reset.textContent='Reset filters'
  reset.onclick=()=>{$('choose-car').value='';$('choose-track').value='';$('matched').checked=false;allRows=false;drawLog()}
  $('selection').append(reset)
 }
 const shown=allRows?list:list.slice(0,8)
 $('results').innerHTML=shown.map(x=>{
  const has=x.gap!==null,ctx=x.kind==='context',estimate=x.kind==='estimate'
  const title=`${x.track} R${x.race}, #${x.car}, ${ctx?'context':'stop '+x.stop}`
  const scene=x.clips.length?`<button data-clip="${x.clips[0]}" class="film-btn" aria-label="View ${title}">${icon('film')}<span>${x.clips.length>1?'2 cuts':'View'}</span></button>`:'<span class="none" title="No useful shot retained">—</span>'
  return `<tr><td>${x.track}<small>R${x.race}${ctx?' · Context':estimate?' · Estimate':''}</small></td>
   <td>#${x.car} <small>${carName(x)}</small></td>
   <td>${ctx?'—':x.stop}</td>
   <td><button data-proof="${x.id}" aria-label="${title}, ${estimate?'estimated ':''}${sec(x.value)} seconds. Inspect evidence">${estimate?'≈':''}${sec(x.value)} s</button></td>
   <td class="extra">${has?sec(x.median)+' s':'—'}</td>
   <td class="${has?cls(x.gap):''}">${has?sign(x.gap)+' s':'<span class="none">—</span>'}</td>
   <td class="extra">${gapBar(x.gap)}</td><td>${scene}</td></tr>`
 }).join('')||'<tr><td colspan="8" class="empty">No readings for this selection. Try another circuit or include stops without a comparison.</td></tr>'
 $('row-count').textContent=`${shown.length} OF ${list.length} ENTRIES`
 $('more').style.display=list.length<=8?'none':'inline-block'
 $('more').textContent=allRows?'Show first 8':`Show all ${list.length} entries`
 $('more').setAttribute('aria-expanded',String(allRows))
}
for(const id of ['choose-car','choose-track','order','matched'])$(id).onchange=()=>{allRows=false;drawLog()}
$('more').onclick=()=>{
 allRows=!allRows
 drawLog()
 if(!allRows)document.querySelector('.table-head').scrollIntoView()
}
function proofImage(src,title,url,at){
 return `<div><a href="${src}" target="_blank" rel="noopener" title="Open full-size frame"><img src="${src}" alt="${title} from the DTM broadcast"></a><div class="caption">${title} &nbsp; ${ext(url,'DTM · '+at)}</div></div>`
}
function openProof(id){
 const x=timing(id),g=data.fields[x.grid]
 main.pause();pausePair()
 const estimate=x.kind==='estimate'
 $('dialog-title').textContent=`${x.track} · R${x.race} · #${x.car} ${carName(x)}${x.stop!=='X'?' · Stop '+x.stop:' · Context'}`
 let explain='No comparable field table was retained for this window. This entry is excluded from the gap statistics.'
 if(g)explain=`The Dörr car took ${sec(x.value)} s. The median for the other ${x.count} cars was ${sec(x.median)} s. The difference was ${sec(x.value)} − ${sec(x.median)} = ${sign(x.gap)} s. Select a picture for full resolution.`
 if(x.id==='r4-16-2')explain+=' The team reported a gun change. The failure itself is off camera.'
 if(x.id==='r4-25-1')explain+=' Dörr reported a sticking right-rear nut. The camera cuts away before departure.'
 if(x.id==='r12-25-1')explain+=' The live DRR clock shows 8.9 s. The later field graphic has no usable #25 time, so only the other cars are taken from it.'
 if(x.id==='r6-25-2'||x.id==='r6-16-2')explain+=' Both Dörr cars were slower than the median. The TV clock gives no cause.'
 if(x.id==='r3-16-X')explain='A puncture disrupted Glock’s opening lap. This clock is kept for context, outside the standard-stop comparison.'
 if(x.id==='r5-16-X')explain='This #16 service preceded retirement. It is unclear whether the work was comparable with a routine stop. Kept for context only.'
 if(x.id==='r1-16-1')explain+=' A separate raised-wheel rotation penalty was reported. This elapsed reading does not measure the penalty.'
 if(estimate)explain='About 8.4 s elapsed from apparent standstill to visible movement. The DRR clock continued to run after departure. The frame below shows the car leaving. This row is excluded from all comparisons.'
 const ref={'r4-16-2':'gun','r4-25-1':'nut','r12-25-1':'wheel','r3-16-X':'puncture','r5-16-X':'retirement','r1-16-1':'spinning'}[id]
 const stat=(l,v)=>`<span>${l} <b>${v}</b></span>`
 const summary=stat(estimate?'Video estimate':'TV reading',sec(x.value)+' s')+(g?stat('Other cars',x.count)+stat('Their median',sec(x.median)+' s')+stat('Difference',sign(x.gap)+' s'):'')
 const contacts=x.clips.map(i=>linked(i,notes[i].short)).join('')+(ref?credit(ref):'')
 const stack=proofImage(x.img,estimate?'Departure frame':'Car clock · '+(x.car==='16'?'GLO':'DRR'),x.url,x.at)+(g?proofImage(g.img,'Field graphic',g.url,g.at):'')
 const crop=`<div class="enlarged" aria-label="Enlargement of the timing row"><img src="${x.img}" style="top:${(20-x.y)/40*100}%" alt="Enlarged ${carName(x)} timing row"></div>`
 $('proof-body').innerHTML=`<div class="proof-values">${summary}</div><p>${explain}</p>
 <div class="proofs ${g?'':'single'}">${stack}</div>
 <div class="proof-tail"><div><p>${estimate?'Timer at departure · excluded':'Enlarged timing row'}</p>${crop}</div>${g?`<div><p>${x.count} other readings in graphic order · seconds</p><div class="evidence-data">${g.values.map(sec).join(' · ')}</div></div>`:''}</div>
 <div class="source-links">${contacts}</div>`
 modal.showModal()
 modal.scrollTop=0
}
$('close').onclick=()=>modal.close()
modal.addEventListener('click',e=>{
 if(e.target!==modal)return
 const b=modal.getBoundingClientRect()
 if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)modal.close()
})
$('broadcasts').innerHTML=tracks.map(t=>`<div><strong>${t}</strong><span>${data.broadcasts.filter(b=>b.circuit===t).map(b=>ext(b.broadcast,'R'+b.race)).join('')}</span></div>`).join('')
window.addEventListener('beforeprint',()=>{window.prePrint=allRows;allRows=true;drawLog()})
window.addEventListener('afterprint',()=>{allRows=window.prePrint;drawLog()})
drawRail()
drawLog()
selectVideo('debrief',0,false)
useSpeed(1)
