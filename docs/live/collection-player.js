'use strict';
const $=s=>document.getElementById(s), v=$('movie'),film=$('film'), guide=$('guide'),menu=$('chapters'),seek=$('seek');
const list=[[0,"The west square"],[11,"Above the market"],[25,"The circular roof"],[34,"The south street"],[41,"The full tower"],[48,"The stair canopy"],[54,"Through the arches"],[65,"A glance back"],[76,"The ring of stalls"],[100,"Through the oculus"]];
let current=0, timer,dragging=false;
const time=t=>String(Math.floor(t/60)).padStart(2,'0')+':'+String(Math.floor(t%60)).padStart(2,'0');
v.controls=false;
const tabs=list.map(([s,title],i)=>{
  const b=document.createElement('button');
  b.innerHTML='<b>'+i+'</b><span>'+title+'</span><time>'+time(s)+'</time>';
  b.onclick=()=>jump(s);
  $('chapterList').append(b);
  if(i){const mark=document.createElement('i');mark.style.left=s/1.2+'%';$('ticks').append(mark)}
  return b;
});
function number(t){return Math.max(0,list.filter(a=>a[0]<=t+.0001).length-1)}
function sync(){
  const t=v.currentTime;
  current=number(t);
  if(!dragging)seek.value=t;
  $('progress').style.width=t/1.2+'%';
  $('now').textContent=time(t);
  $('active').textContent=film.classList.contains('started')?current+' · '+list[current][1]:'Chapters';
  $('contents').setAttribute('aria-label','Select chapter. '+list[current][1]);
  seek.setAttribute('aria-valuetext',time(t)+' of 02:00');
  tabs.forEach((b,i)=>b.setAttribute('aria-current',i===current?'true':'false'));
  $('toggle').querySelector('use').setAttribute('href',v.paused?'#playglyph':'#pauseglyph');
  $('toggle').setAttribute('aria-label',v.paused?'Play':'Pause');
  $('sound').querySelector('use').setAttribute('href',v.muted?'#muteglyph':'#soundglyph');
  $('sound').setAttribute('aria-label',v.muted?'Unmute':'Mute');
}
function wake(){
  clearTimeout(timer);film.classList.remove('quiet');
  if(!v.paused&&guide.hidden&&menu.hidden&&!dragging)timer=setTimeout(()=>{
    if(!v.paused&&!$('transport').matches(':hover')&&!film.querySelector(':focus-visible'))film.classList.add('quiet');
  },2600);
}
function panels(which){
  menu.hidden=which!==menu;guide.hidden=which!==guide;
  $('contents').setAttribute('aria-expanded',String(!menu.hidden));
  $('keys').setAttribute('aria-expanded',String(!guide.hidden));wake();
}
function togglePanel(a){panels(a.hidden?a:null)}
function bringBack(){
  const rect=film.getBoundingClientRect();
  if(rect.top<-2||rect.bottom>innerHeight+5)film.scrollIntoView({behavior:'instant',block:'start'});
}
function start(){
  panels();film.classList.add('started');bringBack();
  if(document.activeElement!==seek)film.focus({preventScroll:true});
  $('error').hidden=true;
  v.play().catch(e=>{if(e.name!=='AbortError')$('error').hidden=false});
  sync();wake();
}
function jump(t){v.currentTime=t;start()}
function toggle(){if(v.paused)start();else v.pause()}
async function full(){
  try{
    if(document.fullscreenElement)await document.exitFullscreen();
    else if(document.webkitFullscreenElement)document.webkitExitFullscreen();
    else if(film.requestFullscreen)await film.requestFullscreen();
    else if(film.webkitRequestFullscreen)film.webkitRequestFullscreen();
    else if(v.webkitEnterFullscreen){start();v.webkitEnterFullscreen()}
  }catch(e){if(v.webkitEnterFullscreen)v.webkitEnterFullscreen()}
  wake();
}
$('play').onclick=()=>jump(0);$('reset').onclick=()=>jump(0);$('toggle').onclick=toggle;
v.onclick=()=>{if(!menu.hidden||!guide.hidden){panels();return}
 if(film.classList.contains('quiet')&&matchMedia('(pointer: coarse)').matches){wake();return}toggle()};
$('contents').onclick=()=>{togglePanel(menu);if(!menu.hidden)tabs[current].scrollIntoView({block:'nearest',behavior:'instant'})};
$('keys').onclick=()=>togglePanel(guide);
$('sound').onclick=()=>{v.muted=!v.muted;sync();wake()};
$('full').onclick=full;
film.querySelectorAll('aside .small button').forEach(b=>b.onclick=()=>panels());
document.querySelectorAll('[data-at]').forEach(b=>b.onclick=()=>jump(Number(b.dataset.at)));
seek.oninput=()=>{film.classList.add('started');v.currentTime=Number(seek.value);sync();wake()};
seek.onpointerdown=()=>{dragging=true;wake()};
window.addEventListener('pointerup',()=>{if(dragging){dragging=false;sync();wake()}});
seek.onpointermove=e=>{
 const w=seek.clientWidth,r=Math.max(0,Math.min(1,(e.clientX-seek.getBoundingClientRect().left)/w));
 const b=$('tooltip'); b.hidden=false;b.textContent=time(120*r)+'   ·   '+list[number(120*r)][1];
 b.style.left=Math.max(124,Math.min(w-124,w*r))+'px';
};
seek.onpointerleave=()=>$('tooltip').hidden=true;
film.addEventListener('pointermove',wake);film.addEventListener('focusin',wake);
for(const ev of ['timeupdate','loadedmetadata','volumechange','seeking'])v.addEventListener(ev,sync);
for(const ev of ['play','pause'])v.addEventListener(ev,()=>{sync();wake()});
v.addEventListener('ended',()=>{film.classList.remove('started');panels();sync()});
document.addEventListener('fullscreenchange',()=>{$('full').setAttribute('aria-label',document.fullscreenElement?'Exit full screen':'Full screen');wake()});
document.addEventListener('click',e=>{if(!film.contains(e.target))panels()});
const box=$('lightbox'), sets=['a.photo','#collection [data-plate]'].map(q=>Array.from(document.querySelectorAll(q)));
let photos=sets[0];
let at=0;
function show(n){
  at=(n+photos.length)%photos.length;
  const a=photos[at],title=a.querySelector('img').alt;
  $('count').textContent=(at+1)+' / '+photos.length;
  $('plate').src=$('original').href=a.href;
  $('plate').alt=title;$('caption').textContent=title;
  if(!box.open){v.pause();box.showModal()}
}
sets.forEach(set=>set.forEach((a,i)=>a.onclick=e=>{if(!box.showModal||e.metaKey||e.ctrlKey||e.shiftKey)return;e.preventDefault();photos=set;show(i)}));
$('prev').onclick=()=>show(at-1);$('next').onclick=()=>show(at+1);
$('close').onclick=()=>box.close();box.onclick=e=>{if(e.target===box)box.close()};
document.addEventListener('keydown',e=>{
  if(e.ctrlKey||e.metaKey||e.altKey||e.target.closest?.('.atlas'))return;
  const key=e.key.toLowerCase();
  if(box.open){if(key==='escape'){e.preventDefault();box.close();return}if(key==='arrowleft'||key==='arrowright'){e.preventDefault();show(at+(key==='arrowright'?1:-1))}return}
  if($('market-edition').hidden||$('r-view').open)return;
  if(e.target===seek&&key.startsWith('arrow'))return;
  if(e.repeat&&[' ','r','m','f'].includes(key)){e.preventDefault();return}
  if(key===' '&&e.target.closest('button,a')&&e.target.matches(':focus-visible')&&e.target.offsetWidth>0&&!['toggle','play','reset'].includes(e.target.id))return;
  if(key===' '&&film.getBoundingClientRect().bottom<innerHeight*.3&&v.paused)return;
  if(/^[0-9]$/.test(key))jump(list[Number(key)][0]);
  else if(key==='r')jump(0);
  else if(key===' ')toggle();
  else if(key==='arrowleft'||key==='arrowright')jump(list[Math.min(9,Math.max(0,current+(key==='arrowright'?1:-1)))][0]);
  else if(key==='m')$('sound').click();
  else if(key==='f')full();
  else if(key==='escape')panels();
  else if(key==='?')togglePanel(guide);
  else return;
  e.preventDefault();wake();
});
sync();
let touchOrigin;
box.addEventListener('touchstart',e=>{touchOrigin=e.touches.length===1?e.touches[0]:null},{passive:true});
box.addEventListener('touchend',e=>{
  if(!touchOrigin||e.changedTouches.length!==1)return;
  const dx=e.changedTouches[0].clientX-touchOrigin.clientX,dy=e.changedTouches[0].clientY-touchOrigin.clientY;touchOrigin=null;
  if(Math.abs(dx)>60&&Math.abs(dx)>2*Math.abs(dy)&&(!window.visualViewport||window.visualViewport.scale<=1))show(at+(dx<0?1:-1));
},{passive:true});
