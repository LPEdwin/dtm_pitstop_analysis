"use strict"
const $=id=>document.getElementById(id)
const all=selector=>Array.from(document.querySelectorAll(selector))
const icon=id=>`<svg aria-hidden="true"><use href="#i-${id}"/></svg>`
const ext=(url,text)=>`<a href="${url}" target="_blank" rel="noopener noreferrer">${text} ${icon('external')}</a>`
const credit=k=>ext(references[k][1],references[k][0])
const linked=(id,label,at=0)=>`<button data-clip="${id}" data-at="${at}">${icon('play')} ${label}</button>`
const proof=(id,label)=>`<button data-proof="${id}">${icon('stop')} ${label}</button>`
const zero=n=>String(n).padStart(2,'0')
function time(t,d=0){
 const ticks=Math.round(Math.max(0,t)*10**d)
 const s=Math.floor(ticks/10**d)
 return zero(Math.floor(s/60))+':'+zero(s%60)+(d?'.'+String(ticks%10**d).padStart(d,'0'):'')
}
const sec=n=>n.toFixed(2).replace(/(\.\d)0$/,'$1')
const sign=n=>n>0?'+'+sec(n):n<0?'−'+sec(-n):'0.0'
const cls=n=>n>0?'positive':n<0?'negative':''
const clip=id=>data.clips.find(x=>x.id===id)
const timing=id=>data.times.find(x=>x.id===id)
const main=$('main-video')
const modal=$('evidence')
const rail=$('rail')
let current=data.clips[0],carFilter='',expanded=false,allRows=false,activeCue=-2,lastVideoSeek=0
let selectionToken=0
let loopSegment=null
const seek=$('seek')
main.controls=false
function setLabel(id,symbol,label){
 const b=$(id)
 b.innerHTML=icon(symbol)
 b.title=label
 b.setAttribute('aria-label',label)
}
function setAudio(){
 $('sound').disabled=!current.car
 setLabel('sound',main.muted||!current.car?'mute':'sound',!current.car?'Silent film':main.muted?'Unmute':'Mute')
}
function playback(){
 setLabel('play',main.paused?'play':'pause',main.paused?'Play':'Pause')
 $('first-play').hidden=!main.paused||main.currentTime>.001
}
async function playOrPause(){
 if(!main.paused){main.pause();return}
 if(loopSegment&&(main.currentTime>=loopSegment.end||main.currentTime<loopSegment.start))main.currentTime=loopSegment.start
 try{await main.play()}catch(e){if(e.name!=='AbortError')console.warn(e.message)}
}
function loopAt(t){
 let start=0,end=current.duration
 for(const [stamp] of notes[current.id].cues){
  if(stamp<=t+.001)start=stamp
  else{end=stamp;break}
 }
 loopSegment={start,end}
 $('loop').setAttribute('aria-pressed','true')
 $('loop').title='Looping '+time(start,2)+' to '+time(end,2)
}
function noLoop(){
 loopSegment=null
 $('loop').setAttribute('aria-pressed','false')
 $('loop').title='Loop this chapter or cue until the next marker'
}
$('loop').onclick=()=>loopSegment?noLoop():loopAt(main.currentTime)
$('sound').onclick=()=>{main.muted=!main.muted;setAudio()}
$('play').onclick=playOrPause
document.querySelector('.screen').onclick=playOrPause
$('full').onclick=async()=>{
 if(document.fullscreenElement){await document.exitFullscreen();return}
 if($('viewer').requestFullscreen)await $('viewer').requestFullscreen()
 else if(main.webkitEnterFullscreen)main.webkitEnterFullscreen()
}
document.addEventListener('fullscreenchange',()=>setLabel('full','full',document.fullscreenElement?'Exit full screen':'Full screen'))
for(const name of ['play','pause','seeked','ended','loadedmetadata'])main.addEventListener(name,playback)
main.addEventListener('ended',()=>{if(loopSegment){main.currentTime=loopSegment.start;playOrPause()}})
seek.oninput=()=>goTo(Number(seek.value))
function showChoice(container,active){
 for(const el of container.querySelectorAll('button')){
  el.classList.toggle('on',active(el))
  el.setAttribute('aria-pressed',String(active(el)))
 }
}
function drawRail(){
 const choices=data.clips.filter(c=>!c.car||!carFilter||carFilter===c.car)
 rail.innerHTML=choices.map(c=>{
  const n=notes[c.id],label=c.car?`${c.track} · R${c.race} · S${c.stop}`:'Both cars · Eight chapters'
  return `<button type="button" class="tile" data-clip="${c.id}" aria-current="${current.id===c.id}" title="${n.title}"><span class="cover"><img src="${c.poster}" alt=""><span class="badge">${c.car?'#'+c.car:'FILM'}</span><span class="length">${time(c.duration)}</span></span><strong>${n.short}</strong><small>${label}</small></button>`
 }).join('')
 $('library-count').textContent=`${choices.length-1} CUTS + FILM`
 showChoice($('car-filter'),b=>b.dataset.car===carFilter)
 rail.classList.toggle('expanded',expanded)
 $('expand').textContent=expanded?'Collapse':'Show all'
 $('expand').setAttribute('aria-expanded',String(expanded))
 $('left').style.display=$('right').style.display=expanded?'none':''
 rail.scrollLeft=0
 requestAnimationFrame(railButtons)
}
function railButtons(){
 $('left').disabled=rail.scrollLeft<2
 $('right').disabled=rail.scrollLeft+rail.clientWidth>=rail.scrollWidth-2
}
function highlight(){
 const active=rail.querySelector('[aria-current=true]')
 if(active&&!expanded){
  const area=rail.getBoundingClientRect(),box=active.getBoundingClientRect()
  if(box.left<area.left||box.right>area.right)rail.scrollLeft+=box.left-area.left
 }
}
rail.addEventListener('scroll',railButtons,{passive:true})
window.addEventListener('resize',railButtons)
$('expand').onclick=()=>{expanded=!expanded;drawRail();highlight()}
for(const id of ['left','right'])$(id).onclick=()=>rail.scrollBy({left:(id==='left'?-1:1)*rail.clientWidth*.87,behavior:'smooth'})
for(const b of all('[data-car]'))b.onclick=()=>{carFilter=b.dataset.car;drawRail()}
function selectVideo(id,at=0,scroll=true){
 const c=clip(id)
 if(!c)return
 if(modal.open)modal.close()
 if(scroll)pausePair()
 const n=notes[id],changed=current.id!==id,token=++selectionToken
 main.pause()
 if(changed){
  main.poster=c.poster
  main.src=c.src
  main.load()
 }
 current=c
 noLoop()
 setAudio()
 seek.max=c.duration
 $('length').textContent='/ '+time(c.duration)
 $('marks').innerHTML=n.cues.map(([s])=>'<i style="left:'+s/c.duration*100+'%"></i>').join('')
 playback()
 activeCue=-2
 if(c.car&&carFilter&&carFilter!==c.car){carFilter='';drawRail()}
 for(const t of rail.children)t.setAttribute('aria-current',String(t.dataset.clip===id))
 highlight()
 const row=timing(c.timing)
 const meta=c.car?`#${c.car} &nbsp; / &nbsp; ${c.track} &nbsp; · &nbsp; R${c.race} &nbsp; · &nbsp; Stop ${c.stop}`:'Engineering film &nbsp; / &nbsp; 02:00 &nbsp; / &nbsp; Silent'
 $('meta').innerHTML=meta
 $('title').textContent=n.title
 $('view').textContent=n.view
 main.setAttribute('aria-label',n.title)
 $('cues').innerHTML=n.cues.map(([s,label])=>`<button data-jump="${s}" title="Pause at ${time(s,2)}"><span class="cue-time">${time(s,id==='debrief'&&s%1===0?0:(Math.round(s*10)===s*10?1:2))}</span><span>${label}</span>${icon('next')}</button>`).join('')
 if(!c.car){
  $('player-links').innerHTML=`<a href="#compare">Linked comparison ↓</a>${linked('NUR-R2-25-live','Live cut & radio',51.8)}`
 }else{
  $('player-links').innerHTML=proof(row.id,`${row.kind==='estimate'?'≈ ':''}${sec(row.value)} s ${row.kind==='estimate'?'estimate':'on TV'}`)+ext(c.url,'DTM · '+c.start)+(n.related?linked(n.related,n.relatedAt?'Magnified view':notes[n.related].short,n.relatedAt||0):'')
 }
 $('under').innerHTML=`<div><p><b>${c.car?'Evidence limit':'Playback'}</b> ${n.limit}</p>${n.check?`<p><b>Check</b> ${n.check}</p>`:''}</div>`+(n.sources?`<div class="source-links">${n.sources.map(credit).join('')}</div>`:'')
 if(id.startsWith('OSC-')&&c.stop==='2')$('player-links').insertAdjacentHTML('beforeend','<a href="#oschersleben">Compare both cars ↓</a>')
 $('format').textContent=c.car?'1080p · 60 fps':'1080p · 30 fps'
 $('save').href=c.src
 $('save').download=c.src.split('/').pop()
 if(scroll||at>0){
  useSpeed(1)
  if(at>0||!changed){
   if(main.readyState>=1)goTo(at)
   else main.addEventListener('loadedmetadata',()=>{if(token===selectionToken)goTo(at)},{once:true})
  }
 }
 refresh()
 if(scroll)$('film').scrollIntoView({block:'start'})
}
function refresh(){
 const t=main.currentTime||0
 if(!main.paused&&!main.seeking&&loopSegment&&t>=loopSegment.end-.003){main.currentTime=loopSegment.start;return}
 $('clock').textContent=time(t,2)
 seek.value=String(t)
 $('progress').style.width=Math.min(100,t/current.duration*100)+'%'
 const cues=notes[current.id].cues
 let now=-1
 for(let i=0;i<cues.length;i++)if(t+.002>=cues[i][0])now=i
 if(activeCue!==now){
  activeCue=now
  Array.from($('cues').children).forEach((el,i)=>el.classList.toggle('active',i===now))
 }
}
function goTo(t){
 main.pause()
 if(loopSegment)loopAt(t)
 const limit=Number.isFinite(main.duration)?main.duration:current.duration
 lastVideoSeek=Math.max(0,Math.min(t,limit-.002))
 main.currentTime=lastVideoSeek
 playback()
 refresh()
}
function step(n){
 const fps=current.car?60:30
 const base=main.seeking?lastVideoSeek:main.currentTime
 goTo((Math.floor(base*fps+.0005)+n+.001)/fps)
}
function useSpeed(rate){
 main.defaultPlaybackRate=rate
 main.playbackRate=rate
 showChoice(document.querySelector('.rates'),b=>Number(b.dataset.rate)===rate)
}
$('backward').onclick=()=>step(-1)
$('forward').onclick=()=>step(1)
for(const b of all('[data-rate]'))b.onclick=()=>useSpeed(Number(b.dataset.rate))
for(const event of ['timeupdate','seeked','loadedmetadata','pause'])main.addEventListener(event,refresh)
main.addEventListener('play',()=>{pausePair();function tick(){refresh();if(!main.paused)requestAnimationFrame(tick)}tick()})
main.addEventListener('error',()=>{$('view').textContent='Video unavailable. Extract the full folder from the ZIP and open index.html beside the clips folder.'})
document.addEventListener('keydown',e=>{
 if(e.ctrlKey||e.altKey||e.metaKey||modal.open||e.target.matches('input,select,textarea'))return
 if(e.code==='Space'&&e.target===document.body&&main.getBoundingClientRect().top<innerHeight&&main.getBoundingClientRect().bottom>0){e.preventDefault();playOrPause();return}
 if(e.key===','||e.key==='.'){
  const pos=main.getBoundingClientRect()
  if(pos.bottom>0&&pos.top<window.innerHeight){e.preventDefault();step(e.key===','?-1:1)}
 }
})
document.addEventListener('click',e=>{
 const b=e.target.closest('button')
 if(!b)return
 if(b.dataset.clip)selectVideo(b.dataset.clip,Number(b.dataset.at||0))
 else if(b.dataset.proof)openProof(b.dataset.proof)
 else if(b.dataset.jump!==undefined)goTo(Number(b.dataset.jump))
})
for(const el of all('[data-ref]'))el.innerHTML=credit(el.dataset.ref)

// Both views use live feed time. The replay has no place in this timebase.
const sat=$('sat'),sun=$('sun'),slider=$('slider')
let running=false,animation=0,pairToken=0
const origins=[8,12.5],pair=[sat,sun]
function showElapsed(t){
 slider.value=t.toFixed(2)
 $('elapsed').textContent=(t<-.004?'−':'+')+Math.abs(t).toFixed(2)+' s'
 for(const b of all('[data-seek]'))b.classList.toggle('on',Math.abs(Number(b.dataset.seek)-t)<.02)
}
function pausePair(){
 ++pairToken
 running=false
 cancelAnimationFrame(animation)
 pair.forEach(v=>v.pause())
 $('pair-play').textContent='Play ½×'
}
function setPair(t){
 pausePair()
 t=Math.max(-1.5,Math.min(8.5,t))
 showElapsed(t)
 const token=pairToken
 pair.forEach((v,i)=>{
  const move=()=>{if(token===pairToken||v.readyState===1)v.currentTime=origins[i]+t}
  if(v.readyState>=1)move()
  else v.addEventListener('loadedmetadata',move,{once:true})
 })
}
function loopPair(){
 if(!running)return
 const t=sat.currentTime-origins[0]
 if(t>=8.5){setPair(8.5);return}
 const drift=sun.currentTime-origins[1]-t
 if(!sun.seeking&&Math.abs(drift)>.1)sun.currentTime=origins[1]+t
 showElapsed(t)
 animation=requestAnimationFrame(loopPair)
}
$('pair-play').onclick=async()=>{
 if(running){setPair(Number(slider.value));return}
 main.pause()
 if(Number(slider.value)>=8.48)setPair(-1.5)
 const token=++pairToken
 running=true
 $('pair-play').textContent='Pause'
 try{
  await Promise.all(pair.map((v,i)=>{
   v.muted=true
   v.playbackRate=.5
   v.currentTime=origins[i]+Number(slider.value)
   return v.play()
  }))
  if(token===pairToken)loopPair()
 }catch(err){
  if(token===pairToken)pausePair()
 }
}
slider.oninput=()=>setPair(Number(slider.value))
$('pair-prev').onclick=()=>setPair(Number(slider.value)-.1)
$('pair-next').onclick=()=>setPair(Number(slider.value)+.1)
for(const b of all('[data-seek]'))b.onclick=()=>setPair(Number(b.dataset.seek))
setPair(5)
const osNotes=[
 'Both crews are at the front. A pink car is alongside #25 in the fast lane.',
 'On both cars, the group on screen left is upright while work continues on screen right.',
 'At 7.5 s the front crews on #25 are upright. A mechanic is still crouched at #16’s left front.',
 'The #16 mechanic has risen and the clock now reads 8.7 s. On #25 the display remains at 7.5 s.'
]
function stillPair(index){
 showChoice(document.querySelector('.os-switch .toggle'),b=>Number(b.dataset.os)===index)
 $('os-observation').textContent=osNotes[index]
 for(const car of [25,16]){
  const c=$('still'+car)
  c.dataset.at=([5.5,6.5,7.5,8.7][index]+(car===25?1.4:3.9)).toFixed(1)
  c.querySelector('.os-play').textContent='Clip '+time(Number(c.dataset.at),1)+' ↗'
  $('crop'+car).src='stills/osc-'+car+'-'+index+'.jpg'
 }
}
for(const b of all('[data-os]'))b.onclick=()=>stillPair(Number(b.dataset.os))
stillPair(2)
