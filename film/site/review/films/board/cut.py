"""Make a local, silent timing viewer from the Sunday cutting notes."""
from pathlib import Path
import re, json

folder=Path(__file__).parent/'sunday'
src=(folder/'README.md').read_text().split('\n---')[0]
beats=[]
for block in re.split(r'^## ',src,flags=re.M)[1:]:
    part,*entries=block.split('\n### ')
    for entry in entries:
        head,rest=entry.strip().split('\n',1)
        pics,glass,note=rest.strip().split('\n\n')
        number,t,title=head.split(' · ')
        mm,ss=map(int,t.split(':'))
        shots=re.findall(r'!\[(.*?)\]\((.*?)\)',pics)
        assert shots and all((folder/f).exists() for _,f in shots)
        beats.append(dict(start=mm*60+ss,part=part.strip(),number=number,title=title,
                          shots=shots,glass=glass,note=re.sub(r'\[(.*?)\]\(.*?\)',r'\1',note)))
assert len(beats)==24 and all(a['start']<b['start'] for a,b in zip(beats,beats[1:]))
page="""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>What the water sounded like · Lakki</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#101e27;color:#efe9db;font:15px/1.4 system-ui}
main{max-width:1200px;margin:auto;padding:clamp(13px,3vw,38px)}
header,footer,nav{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
header{justify-content:space-between;border-bottom:1px solid #52626a;padding-bottom:13px}
a,small,#part,#lens{color:#b1c7cc}header a{font:22px Georgia;text-decoration:none}
article{display:grid;align-items:center;grid-template-columns:minmax(0,2fr) minmax(250px,1fr);gap:4%;margin:5vh 0}
img{width:100%;aspect-ratio:16/9;background:#0a1016;object-fit:contain}
h1{font:normal clamp(28px,3vw,48px)/1.04 Georgia;margin:12px 0}
p{font:19px/1.4 Georgia;margin:16px 0}
button,select{color:inherit;border:1px solid #6c7b80;background:#182d39;border-radius:3px;font:inherit;padding:8px 12px;min-height:44px;max-width:100%}
button{cursor:pointer}button:hover{background:#284653}
#play{min-width:82px;color:#0a202b;background:#efe9db}
input{width:100%;accent-color:#d5a16a;margin:0 0 20px}time{font-variant-numeric:tabular-nums}
footer{margin:16px 0 0;justify-content:space-between}
@media(max-width:760px){article{display:flex;align-items:stretch;flex-direction:column;gap:16px;margin:20px 0}p{font-size:17px;margin:10px 0}header a{font-size:19px}select{width:100%}nav{gap:6px}button{padding:6px 9px}}
</style>
<main>
<header><a href="README.md">What the water sounded like</a><small>Lakki · Silent storyboard · 24 beats</small></header>
<article><img id="frame" alt=""><section><span id="part"></span><h1></h1><small id="lens"></small><p id="note"></p></section></article>
<input type="range" min="0" max="510" value="0" step="0.1" aria-label="Time in seconds">
<nav><button id="prev" aria-label="Previous beat">←</button><button id="play">Play</button><button id="next" aria-label="Next beat">→</button><time></time><select aria-label="Go to beat"></select></nav>
<footer><small>Reconstruction studies · space to play or pause · arrows to step</small><a href="../thursday/README.md">The earlier Thursday</a></footer>
</main>
<script>
const beats=DATA, $=q=>document.querySelector(q), menu=$('select'), bar=$('input')
let pos=0,index=0,previous='',running=false,epoch
for(const b of beats)menu.add(new Option(b.number+' · '+b.title,b.start))
const clock=t=>[Math.floor(t/60),Math.floor(t%60)].map(a=>String(a).padStart(2,'0')).join(':')
function seek(t){
  pos=Math.max(0,Math.min(510,t))
  epoch=performance.now()-pos*1000
  index=beats.findLastIndex(b=>b.start<=pos)
  const b=beats[index],end=beats[index+1]?.start??510
  const phase=(pos-b.start)/(end-b.start)
  const j=index===15?Number(pos-b.start>=8):Math.min(b.shots.length-1,Math.floor(b.shots.length*phase))
  const [alt,src]=b.shots[j]
  if(src!==previous){
    $('#frame').src=src
    $('#frame').alt=alt
    previous=src
    $('h1').textContent=b.title
    $('#part').textContent=b.part
    $('#note').textContent=b.note
    $('#lens').textContent=b.glass
    menu.selectedIndex=index
  }
  bar.value=pos
  $('time').textContent=clock(pos)+' / 08:30'
  if(pos===510)play(false)
}
let handle
function tick(){
  if(!running)return
  seek((performance.now()-epoch)/1000)
  if(running)handle=requestAnimationFrame(tick)
}
function play(on){
  cancelAnimationFrame(handle)
  running=on
  $('#play').textContent=on?'Pause':'Play'
  if(on){seek(pos===510?0:pos);handle=requestAnimationFrame(tick)}
}
const step=delta=>seek(beats[Math.max(0,Math.min(index+delta,23))].start)
$('#play').onclick=()=>play(!running)
$('#prev').onclick=()=>step(-1)
$('#next').onclick=()=>step(1)
menu.onchange=()=>seek(+menu.value)
bar.oninput=()=>seek(+bar.value)
document.onkeydown=e=>{
  if(e.target.matches('select,input')||e.altKey||e.metaKey||e.ctrlKey)return
  if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();step(e.key==='ArrowLeft'?-1:1)}
  if(e.key===' '&&!e.target.matches('button')){e.preventDefault();play(!running)}
}
seek(0)
</script>
</html>
"""
(folder/'index.html').write_text(page.replace('DATA',json.dumps(beats,ensure_ascii=False,indent=1).replace('</','<\\/')))
