// The two readers share this lens. Fractions are positions in the 26-second move.
;(() => {
'use strict'
const geo = window.PortolagoGeography
const {places, islands, local, labels} = geo
const {points: p} = local
const root = new URL('.', document.currentScript.src)
const ink = '#17383a', paper = '#f5efdd', sea = '#b7d2ce', oxide = '#a1361c', dark = '#2c5c61'
const book = 'Book, Georgia, serif', sign = 'Sign, "Trebuchet MS", sans-serif'
const duration = 26
const stops = [0, 10/duration, 1]
const scenes = [
  ['The eastern Mediterranean', 'A fleet at Leros could reach the sea lanes north to the Black Sea and south to Egypt and Haifa. In 1938 Haifa was in Palestine under British mandate. Today it is in Israel.'],
  ['The Dodecanese', 'Italy took Leros in 1912. Follow the chain of islands down the coast of Turkey to Rhodes, the governor’s seat.'],
  ['A bay like a lake', 'A ship slips through a narrow opening. The headlands close behind her. She still has 2.9 km to go before she reaches the quay.'],
]
function look(t) { return +(t*duration>=7.8) + +(t*duration>=14.7) }
function clamp(t) { return Math.max(0,Math.min(1,t)) }
function between(t,a,b) {
  const f=clamp((t-a)/(b-a))
  return f*f*(3-2*f)
}
// Ease into a steady change of scale, then coast to rest. A cosine ramp
// either side keeps the speed and acceleration continuous at the holds.
function glide(t,a,b) {
  const f=clamp((t-a)/(b-a)), ramp=.24
  const edge=x=>(x-ramp*Math.sin(Math.PI*x/ramp)/Math.PI)/(2*(1-ramp))
  if(f<ramp) return edge(f)
  if(f>1-ramp) return 1-edge(1-f)
  return (f-ramp/2)/(1-ramp)
}
function mix(a,b,t) { return a+(b-a)*t }
// Tangent scale about the bay. All distance labels use the supplied measurements.
const xM=88855, yM=110980
function xy(at) { return [(at[0]-geo.bay[0])*xM,(geo.bay[1]-at[1])*yM] }
function path(lines, close=true) {
  const g=new Path2D()
  for(const line of lines) {
    line.forEach((v,i)=>i?g.lineTo(...xy(v)):g.moveTo(...xy(v)))
    if(close) g.closePath()
  }
  return g
}
const coast=path(geo.land.filter(([name])=>!name).flatMap(([,lines])=>lines))
const chain=path(geo.land.filter(([name])=>name && name!=='Leros').flatMap(([,lines])=>lines))
const leros=path([local.outline])
const routes=path(Object.values(geo.lanes),false)
function create(canvas) {
  const c=canvas.getContext('2d',{alpha:false})
  let position=0, W=1,H=1,ratio=1,last=-1
  const size=()=>{
    const w=canvas.clientWidth,h=canvas.clientHeight
    if(!w || !h) return
    W=w; H=h; ratio=Math.min(2,window.devicePixelRatio||1)
    canvas.width=Math.round(W*ratio)
    canvas.height=Math.round(H*ratio)
    last=-1
    seek(position)
  }
  function seek(f) {
    position=clamp(f)
    const t=position*duration
    if (!canvas.clientWidth || !canvas.clientHeight) return
    if(W!==canvas.clientWidth || H!==canvas.clientHeight) { size();return }
    if(t===last) return
    last=t
    const compact=W<550, tiny=H<280, tall=H>W, tight=compact || tiny
    const fs=Math.max(tiny?10:13, Math.min(21, W/53,H/28))
    const margin=Math.max(7,Math.min(W,H)*.036)
    const gap=Math.max(2,fs/5)
    const fit=(w,h)=>Math.min((W-2*margin)/w,(H-2*margin)/h)
    const slate=(a,w,h,u=.5,v=.5,k=fit(w,h))=>({q:xy(a),k,u,v})
    const frames=[
      slate([tall?29:26.6,37.01],tall?1420000:1930000,1840000),
      slate([tall?27.22:27.62,36.59],tall?220000:398000,269000),
      slate([26.841,37.151],14600,14500),
      slate([26.8427,37.122],4650,3540),
    ]
    let [x,y]=frames[0].q, z=frames[0].k, u=frames[0].u, v=frames[0].v
    const turns=[[3.4,8.8],[10.6,18.8],[19.8,24.4]]
    turns.forEach(([a,b],i)=>{
      const f=glide(t,a,b)
      if(f===0) return
      const g=frames[i+1], end=g.k
      // Interpolate the world point in screen space, so the bay never races off screen.
      const scale=z*Math.pow(end/z,f)
      const pan=end===z?f:(1-z/scale)/(1-z/end)
      x=mix(x,g.q[0],pan); y=mix(y,g.q[1],pan)
      z=scale; u=mix(u,g.u,f); v=mix(v,g.v,f)
    })
    const ax=W*u-x*z, ay=H*v-y*z
    function at(ll){const [mx,my]=xy(ll);return [ax+mx*z,ay+my*z]}
    c.setTransform(ratio,0,0,ratio,0,0)
    c.globalAlpha=1
    c.fillStyle=sea
    c.fillRect(0,0,W,H)
    const scaleSet=(g,fill,stroke,width=1)=>{
      if(fill){c.fillStyle=fill;c.fill(g,'evenodd')}
      if(stroke){c.lineWidth=width/z;c.strokeStyle=stroke;c.stroke(g)}
    }
    c.save()
    c.translate(ax,ay); c.scale(z,z)
    c.lineCap='round';c.lineJoin='round'
    if(t<18) {
      c.globalAlpha=1-between(t,15,18)
      scaleSet(coast,paper,'#637872',.72)
      scaleSet(chain,'#d58a61','#774c34',.8)
      c.globalAlpha=1
    }
    scaleSet(leros,paper,ink,1.15)
    if(t<18) {
      c.globalAlpha=1-between(t,15,18)
      scaleSet(leros,'#edbf94')
      c.globalAlpha=1
    }
    if(t<6.3) {
      c.globalAlpha=1-between(t,4,6.3)
      scaleSet(routes,null,oxide,Math.max(1.1,fs*.098))
      c.globalAlpha=1
    }
    c.restore()
    function stroke(a,b,col,width=1) {
      c.beginPath();c.moveTo(...a);c.lineTo(...b)
      c.strokeStyle=col;c.lineWidth=width;c.stroke()
    }
    // Fine ruling, aligned to geographical coordinates at every scale.
    function grid(deg,alpha) {
      if(alpha<=0) return
      c.save()
      c.globalAlpha=.15*alpha
      const dx=deg*xM*z,dy=deg*yM*z
      for(let i=((ax-geo.bay[0]*xM*z)%dx+dx)%dx;i<W;i+=dx)stroke([i,0],[i,H],dark,.64)
      for(let j=((ay+geo.bay[1]*yM*z)%dy+dy)%dy;j<H;j+=dy)stroke([0,j],[W,j],dark,.64)
      c.restore()
    }
    const g1=between(t,5,8), g2=between(t,12,17)
    grid(2,1-g1); grid(.5,g1-g2); grid(.02,g2)
    const used=[]
    function dot(x,y,r=2.4,col=ink) {
      c.beginPath(); c.arc(x,y,r,0,Math.PI*2)
      c.fillStyle=col;c.fill()
    }
    function type(text,x,y,font,col,align='center',halo=0) {
      c.font=font;c.textBaseline='middle';c.textAlign=align
      if(halo) {
        c.lineJoin='round'; c.lineWidth=halo;c.strokeStyle='#f7f2e1ef'; c.strokeText(text,x,y)
      }
      c.fillStyle=col;c.fillText(text,x,y)
    }
    function box(x,y,w,h) { return [x-w/2,y-h/2,x+w/2,y+h/2] }
    function clear(b) {
      return b[0]>margin && b[1]>margin && b[2]<W-margin && b[3]<H-margin &&
        !used.some(r=>b[0]<r[2]+gap && b[2]>r[0]-gap && b[1]<r[3]+gap && b[3]>r[1]-gap)
    }
    function tag(text,point,dirs='rltb',opts={}) {
      const [px,py]=point,s=fs*(opts.size||1), d=opts.offset??(s*.48)
      const font=(opts.italic?'italic ':'')+s+'px '+(opts.sans?sign:book)
      c.font=font
      const w=c.measureText(text).width,h=s*1.13
      const shift=w/2+d, lift=h/2+d
      const offsets={r:[shift,0],l:[-shift,0],b:[0,lift],t:[0,-lift],m:[0,0],
        e:[shift,-lift],w:[-shift,-lift],s:[shift,lift],a:[-shift,lift]}
      for(const dir of dirs) {
        const [dx,dy]=offsets[dir], x=px+dx,y=py+dy
        const b=box(x,y,w+3,h+1)
        if(!clear(b)) continue
        used.push(b)
        if(opts.pin) dot(px,py,opts.pin,opts.col||ink)
        type(text,x,y,font,opts.col||ink,'center',opts.clean?0:Math.max(2.8,s*.24))
        return true
      }
      return false
    }
    const label=(key,opts={})=>tag(labels[key].name,at(labels[key].at),'m',opts)
    const seaLabel={italic:true,size:1.1,col:dark,clean:true}
    const country={sans:true,size:.9,col:'#765236',clean:true}
    const place=(key,dirs,opts={})=>tag(places[key].name,at(places[key].at),dirs,{pin:2.3,...opts})
    const major={sans:true,col:oxide,size:1.32,pin:3.5}
    function keyLabel() {
      const [x,y]=at(p.bay)
      tag('LEROS',[x,y],'lrtb',{...major,size:tight?1.28:1.6,offset:fs*.7})
    }
    function fade(opacity,paint){
      if(opacity<=0) return
      c.save();c.globalAlpha*=opacity;paint();c.restore()
    }
    // Register the frame and fixed marks before fitting the place names.
    const frame=margin*.48
    c.strokeStyle='#496460';c.lineWidth=.7;c.strokeRect(frame,frame,W-2*frame,H-2*frame)
    if(!tiny) {
      const h=fs*1.8, x=margin+fs, y=margin+fs*2.25
      used.push(box(x,y-fs*.5,fs*2.6,h*2.75))
      type('N',x,y-h-fs*.15,'bold '+.8*fs+'px '+sign,ink)
      stroke([x,y-h*.79],[x,y+h*.5],ink,1)
      stroke([x-h*.37,y],[x+h*.37,y],ink,.85)
      c.beginPath();c.moveTo(x,y-h*.81);c.lineTo(x-h*.175,y+h*.15);c.lineTo(x,y);c.lineTo(x+h*.175,y+h*.15);c.closePath()
      c.fillStyle=oxide;c.fill()
    }
    const stamp=geo.distanceNote
    const footSize=Math.max(10,Math.min(15,fs*.87))
    if(t<6.3) {
      c.font=footSize+'px '+sign
      const lines=c.measureText(stamp).width>W-2*margin-8?stamp.split(/(?<=\.) /):[stamp]
      lines.forEach((line,i)=>{
        const y=H-margin-(.45+(lines.length-1-i)*1.2)*footSize
        used.push([margin,y-.78*footSize,margin+8+c.measureText(line).width,y+.5*footSize])
        fade(1-between(t,4,6.3),()=>type(line,margin+4,y,c.font,dark,'left',3))
      })
    }
    fade(1-between(t,3.9,5.5),()=>{
      keyLabel()
      place('dardanelles','lwat')
      place('haifa','retwl')
      place('alexandria','lwatb')
      const canal=at(places.portSaid.at)
      tag('Suez Canal',canal,'sbrat',{pin:2.2})
      place('constanta','lrwb')
      label('blackSea',seaLabel)
      label('egypt',country)
      label('palestine',country)
      label('turkey',country)
      label('greece',country)
      place('istanbul','rets')
      place('taranto','ler')
      label('mediterranean',seaLabel)
      label('italy',country)
      if(!tiny) {
        place('piraeus','lt')
        place('portSaid','re')
        label('crete',country)
        label('cyprus',country)
        label('romania',country)
        place('rome','lr')
        label('ionian',seaLabel)
      }
    })
    fade(between(t,6.9,8.4)*(1-between(t,12.2,14)),()=>{
      keyLabel()
      fade(between(t,8.8,9.5)*(1-between(t,11.6,12.6)),()=>{
        const from=at(p.bay),to=at(places.bodrum.at)
        stroke(from,to,oxide,1.3)
        dot(...to,2.5,oxide)
        tag(places.bodrum.km+' km',[(from[0]+to[0])/2,(from[1]+to[1])/2],'ebtsr',{col:oxide,sans:true})
      })
      tag('Turkey',at([27.93,37.18]),'mt',country)
      tag('Dodecanese',at([26.15,36.23]),'mtb',{size:1.22,italic:true,col:dark,clean:true})
      for(const key of ['rhodes','patmos','kos','kalymnos','lipsi','karpathos','astypalaia','castellorizo','symi','nisyros','tilos','kasos','chalki']) {
        const o=islands[key], pos=at(o.at)
        if(o.pointOnly) dot(...pos,2,oxide)
        tag(o.name,pos,key==='patmos'?'lwtr':key==='rhodes'?'rbs':'rlbtew',{size:key==='rhodes'?1.16:.96})
      }
      tag('Aegean Sea',at([25.85,36.9]),'m',seaLabel)
    })
    fade(between(t,14,16.4)*(1-between(t,20,21.8)),()=>{
      tag('Leros',at([26.816,37.175]),'m',{italic:true,size:1.4})
      tag('Aegean Sea',at([26.78,37.135]),'m',seaLabel)
    })
    fade(between(t,18,19.2),()=>{
      tag('Portolago',at(p.quay),'retwl',major)
    })
    // The span is measured on the original coast. Leave the number off
    // the film until the fairly different width in the brief is settled.
    fade(between(t,21,22.3),()=>{
      const [a,b]=local.entrance.ends.map(at)
      stroke(a,b,oxide,Math.max(1.7,fs*.12))
      for(const pt of [a,b]) dot(...pt,Math.max(2.2,fs*.15),oxide)
    })
    fade(between(t,22.2,23.2),()=>{
      tag('Baia di Portolago',at([26.841,37.119]),'m',{...seaLabel,size:.97})
    })
    fade(between(t,23.7,24.6),()=>{
      const [x,y]=at(p.mouth),[u,v]=at(p.quay)
      tag('2.9 km to the quay',[mix(x,u,.55),(y+v)/2],'mtbre',{size:1.04,col:oxide,sans:true})
    })
  }
  function redraw() { last=-1; seek(position) }

  document.fonts.ready.then(redraw)
  const watcher=new ResizeObserver(size)
  watcher.observe(canvas)
  size()
  return {seek,resize:size}
}
window.PortolagoChart={create,stops,scenes,look,root}
})()
