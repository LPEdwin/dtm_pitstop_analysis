for(const link of all('a[href="#findings"]'))link.addEventListener('click',()=>{$('findings').open=true})
const preview=$('preview'),excerpt=$('excerpt')
let previewClip,previewTime
for(const button of all('[data-watch]')){
 const c=clip(button.dataset.watch),at=Number(button.dataset.at)
 if(button.classList.contains('poster')){
  button.innerHTML='<img loading="lazy" src="'+c.poster+'" alt=""><span>'+icon('play')+button.textContent+'<small>'+time(at,1)+'</small></span>'
 }else if(button.closest('.source-links'))button.insertAdjacentHTML('afterbegin',icon('play'))
 button.onclick=()=>{
  main.pause()
  pausePair()
  previewClip=c
  previewTime=at
  $('preview-title').textContent=c.car?'#'+c.car+' · '+c.track+' R'+c.race+' · '+notes[c.id].short:'Pit stop debrief'
  excerpt.src=c.src
  excerpt.poster=c.poster
  excerpt.currentTime=at
  excerpt.playbackRate=1
  $('slow').setAttribute('aria-pressed','false')
  preview.showModal()
  excerpt.play().catch(()=>{})
 }
}
$('dismiss').onclick=()=>preview.close()
preview.addEventListener('click',event=>{
 if(event.target===preview)preview.close()
})
preview.addEventListener('close',()=>{
 excerpt.pause()
 excerpt.removeAttribute('src')
 excerpt.load()
})
$('restart').onclick=()=>{
 excerpt.currentTime=previewTime
 excerpt.play().catch(()=>{})
}
$('slow').onclick=()=>{
 excerpt.playbackRate=excerpt.playbackRate===1 ? .5 : 1
 $('slow').setAttribute('aria-pressed',String(excerpt.playbackRate===.5))
}
$('inspect').onclick=()=>{
 const position=excerpt.currentTime
 preview.close()
 selectVideo(previewClip.id,position)
 $('play').focus({preventScroll:true})
}
for(const car of ['25','16']){
 const rows=data.times.filter(x=>x.gap!==null&&x.car===car).sort((a,b)=>a.n-b.n||Number(a.stop)-Number(b.stop))
 const line=document.createElement('div')
 line.className='match-row'
 const cells=rows.map(x=>{
  const label='#'+car+' · '+x.track+' R'+x.race+' · Stop '+x.stop+' · '+sign(x.gap)+' s'
  return '<button data-proof="'+x.id+'" class="'+cls(x.gap)+'" title="'+label+'" aria-label="'+label+'"></button>'
 }).join('')
 line.innerHTML='<b>#'+car+'</b><div>'+cells+'</div><strong>'+rows.filter(x=>x.gap>0).length+' / '+rows.length+'</strong>'
 $('distribution').append(line)
}
