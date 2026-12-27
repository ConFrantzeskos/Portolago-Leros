'use strict'
const $=id=>document.getElementById(id)
const tabs=[...document.querySelectorAll('nav button')]
const marker='#a3391e'
const stopButtons=Array.from({length:5},(_,i)=>{
  const b=document.createElement('button')
  b.textContent='0'+(i+1)
  $('stops').append(b)
  b.onclick=()=>seek(plan.stops[i][0])
  return b
})
let plan,render,map,section,position=0,running=false,start=0,raf,last=-1
const bar=document.querySelector('input')
function board(id){
  const canvas=$(id),w=canvas.clientWidth,h=canvas.clientHeight
  const ratio=2
  canvas.width=w*ratio;canvas.height=h*ratio
  const c=canvas.getContext('2d')
  c.scale(ratio,ratio)
  const line=(points,col,width=1,fill=false)=>{
    c.beginPath()
    for(const [x,y] of points)c.lineTo(x,y)
    c.lineWidth=width
    if(fill){c.closePath();c.fillStyle=col;c.fill()}
    else{c.strokeStyle=col;c.stroke()}
  }
  return {w,h,c,line}
}
function drawings(){
  const {w,h,c,line}=board('plan')
  const pts=plan.solids.flatMap(i=>i.poly).concat(plan.path)
  const xs=pts.map(p=>p[0]),ys=pts.map(p=>p[1])
  const x0=Math.min(...xs),x1=Math.max(...xs),y0=Math.min(...ys),y1=Math.max(...ys)
  const s=Math.min((w-14)/(x1-x0),(h-19)/(y1-y0))
  const transform=([x,y])=>[(x-(x0+x1)/2)*s+w/2,h/2-(y-(y0+y1)/2)*s]
  for(const onGround of [false,true])for(const {poly,z} of plan.solids){
    if(onGround!==(z===0))continue
    const p=poly.map(transform)
    const col=z===0?'#384442':'#dbe1dc'
    line(p,col,1,true);line(p.concat([p[0]]),col,.64)
  }
  line(plan.path.map(transform),marker,1.4)
  function dot(x,y,r,col){
    c.beginPath();c.arc(x,y,r,0,tau);c.fillStyle=col;c.fill()
  }
  const steps=plan.stops.map(([f])=>transform(plan.walk.at(f)))
  steps.forEach(([x,y])=>dot(x,y,2.8,marker))
  const backdrop=c.getImageData(0,0,w*2,h*2)
  map=t=>{
    c.putImageData(backdrop,0,0)
    const {x,y,a}=plan.camera(t)
    const [u,v]=transform([x,y])
    line([[u,v],...Array.from({length:13},(_,i)=>polar(25,-a-.58+i*.097,u,v))],'#a3391e42',1,true)
    dot(u,v,6,'white');dot(u,v,4.5,marker)
  }
  $('plan').onclick=e=>{
    let best=Infinity,at=0
    for(let i=0;i<=400;i++){
      const [x,y]=transform(plan.walk.at(i/400)),d=hypot(x-e.offsetX,y-e.offsetY)
      if(d<best){best=d;at=i/400}
    }
    seek(at)
  }
  const sc=board('cut'),k=(sc.w-12)/plan.walk.total
  const floor=sc.h*.77,bottom=floor-1.62*k
  const left=t=>6+(sc.w-12)*t
  sc.line([[0,floor],[sc.w,floor]],'#354943',2)
  sc.c.setLineDash([3,3]);sc.line([[0,bottom],[sc.w,bottom]],'#82918d',.75);sc.c.setLineDash([])
  for(let i=0;i<=400;i++){
    const p=plan.walk.at(i/400)
    for(const {poly,z,h} of plan.solids){
      if(!contains(poly,p))continue
      if(z<1.9)throw Error('Path enters a solid at '+i)
      sc.c.fillStyle='#384442'
      sc.c.fillRect(left(i/400),floor-h*k,sc.w/400+.6,(h-z)*k)
    }
  }
  for(const [t] of plan.stops)sc.line([[left(t),floor],[left(t),floor+5]],marker)
  const back=sc.c.getImageData(0,0,sc.w*2,sc.h*2)
  section=t=>{
    sc.c.putImageData(back,0,0)
    sc.line([[left(t),floor],[left(t),bottom]],marker,2)
    sc.c.beginPath();sc.c.arc(left(t),bottom,3,0,tau);sc.c.fillStyle=marker;sc.c.fill()
  }
  $('cut').onclick=e=>seek((e.offsetX-6)/(sc.w-12))
}
function draw(t){
  position=Math.max(0,Math.min(1,t))
  map(position);section(position);render(position,running)
  bar.value=position*1000
  document.querySelector('output').textContent=(position*plan.walk.total).toFixed(1)+' m'
  const i=plan.stops.findLastIndex(s=>s[0]<=position+.0001)
  if(i!==last){
    last=i
    const [,title,text]=plan.stops[i]
    document.querySelector('h1').textContent=title
    $('caption').textContent=text
    stopButtons.forEach((b,j)=>j===i?b.setAttribute('aria-current','step'):b.removeAttribute('aria-current'))
  }
  $('play').textContent=running?'Pause':position>=1?'Replay':'Walk'
}
function seek(t){running=false;cancelAnimationFrame(raf);draw(t)}
function tick(now){
  const t=(now-start)*.001*1.28/plan.walk.total
  if(t>=1)return seek(1)
  draw(t);raf=requestAnimationFrame(tick)
}
function toggle(){
  if(running)return seek(position)
  running=true
  if(position===1)position=0
  start=performance.now()-position*plan.walk.total*1000/1.28
  $('play').textContent='Pause'
  raf=requestAnimationFrame(tick)
}
function show(i){
  tabs.forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j)))
  last=-1
  plan=house(i);render=model(plan,$('room'))
  stopButtons.forEach((b,j)=>b.setAttribute('aria-label',b.textContent+' · '+plan.stops[j][1]))
  drawings();seek(0)
}
tabs.forEach((b,i)=>b.onclick=()=>{history.replaceState(null,'','#'+(i+1));show(i)})
$('play').onclick=toggle
bar.oninput=()=>seek(bar.value/1000)
document.onkeydown=e=>{
  if(e.altKey||e.ctrlKey||e.metaKey||e.target.closest('a'))return
  if(e.code==='Space' && !e.target.closest('button'))toggle()
  else if(e.key==='ArrowRight')seek(Math.min(1,position+.025))
  else if(e.key==='ArrowLeft')seek(Math.max(0,position-.025))
  else if(e.key==='Home')seek(0)
  else if(e.key==='End')seek(1)
  else return
  e.preventDefault()
}
document.addEventListener('visibilitychange',()=>{if(document.hidden&&running)seek(position)})
show(['#1','#2','#3'].indexOf(location.hash)<0?0:Number(location.hash[1])-1)
const resize=new ResizeObserver(()=>{drawings();draw(position)})
for(const name of ['plan','cut','room'])resize.observe($(name))
