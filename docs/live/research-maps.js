'use strict';
(()=>{
// WGS84. Local equirectangular projection at the latitude of Lakki. Distances in metres.
const places={
 bay:[
 ['Lakki market',26.853059,37.132046,'town','The town and the market grew up on the northern shore of the bay.','harbour','above'],
 ['Lepida',26.860278,37.118611,'base','The Italian seaplane station occupied this stretch of the southern shore. Its position is approximate.','lepida','below'],
 ['Harbour mouth',26.829405,37.112595,'entry','The passage between the two headlands leads south-west into the Aegean.',null,'above']
 ],
 centre:[
 ['Market',26.853232,37.132131,'market','Four entrances link the shopping streets to a palm garden at the centre of the block.','overhead','above'],
 ['Clock tower',26.8530593,37.1320456,'tower','The tower stands at the south-west corner, above the brick arcade.','tower','left'],
 ['Hotel Roma',26.8532645,37.131756,'hotel','The former hotel stands between the waterfront and the market.','harbour','left'],
 ['Cinema',26.8536483,37.1316403,'cinema','The rounded entrance faces the waterfront at the eastern end of the old hotel.','cinema','right'],
 ['Agios Nikolaos',26.8548036,37.1328527,'church','The former church of San Francesco stands uphill from the market.','church','above']
 ]};
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
for(const root of document.querySelectorAll('.atlas')){
 const id=root.dataset.map, bay=id==='bay',data=lakkiAtlas[id],points=places[id], el=s=>root.querySelector(s);
 const area=el('.mapfield'), drawing=el('.geography'), pins=el('.mapplaces'), note=el('.mapnote'), g=el('.geography g'), txt=el('.watername');
 const state={x:0,y:0,z:1}, dist=bay?1000:100;
 const pos=([name,lon,lat])=>[(lon-data.origin[0])*88860,(data.origin[1]-lat)*111000];
 const draw=(key,fill,stroke='none',w=0)=>data[key]?'<path d="'+data[key]+'" fill="'+fill+'" stroke="'+stroke+'" stroke-width="'+w+'" stroke-linecap="round" stroke-linejoin="round"/>':'';
 g.innerHTML=draw('land','#ede7d5','#91c7c6',bay?56:6)+draw('land','#f2ebd9','#558d8e',bay?5:.6)+
  draw('contour','none','#dacdb5',3.1)+draw('main','none','#c7b9a1',bay?16:10)+draw('lanes','none','#d2c6b1',bay?9:7)+draw('minor','none','#d8cbb5',3.3)+
  draw('main','none','#fffdfa',bay?10:8.2)+draw('lanes','none','#fffdfa',bay?5:5.7)+draw('minor','none','#fffdfa',2.5)+
  draw('blocks','#d3c3a6','#c7b290',.46)+draw('feature','#be7652','#97533c',.7);
 // Footprint and central court from the project plan, aligned on the tower.
 if(!bay)g.insertAdjacentHTML('beforeend','<g transform="translate(-28.26 -9.0) rotate(-10.54)"><path d="M-22.84 -14.53 L-4.48 -14.28 2.14 -14.56 10.95 -14.56 Q13.3 -14.5 13.58 -12.10 L15.62 13.12 Q15.6 15.8 13.2 15.64 L2 14.80 -1.94 14.66 -7.05 14.24 -8.61 12.42 -12.6 15.6 -24.2 15.6Z" fill="#b76a4d" stroke="#84442e" stroke-width=".65"/><circle r="13.9" fill="#d19973" stroke="#985436" stroke-width=".7"/><circle r="8.8" fill="#f1dfa4"/><circle r="6" fill="#88a68a" stroke="#82563d" stroke-width=".6"/><rect x="-20.1" y="1.8" width="6.6" height="9.5" fill="#934934"/></g>');
 if(bay)el('.miniland').setAttribute('d',data.locator);
 const btns=points.map((pt,i)=>{
   let b=document.createElement('button');
   b.type='button';b.className='maplabel '+pt[6]+' '+pt[3];
   b.innerHTML='<i></i><span>'+pt[0]+'</span>';
   b.setAttribute('aria-label',pt[0]);b.setAttribute('aria-expanded','false');
   b.onclick=()=>show(i);pins.append(b);return b;
 });
 let active=-1,s=1,w,h;
 function layout(){
  w=area.clientWidth;h=area.clientHeight;
  if(!w||!h)return;
  let compact=w<600;
  s=Math.min(w/(bay?(compact?4320:4620):(compact?348:399)),h/(bay?3080:298))*state.z;
  const xx=w/2-state.x*s,yy=h/2-state.y*s;
  drawing.setAttribute('viewBox','0 0 '+w+' '+h);
  g.setAttribute('transform','translate('+xx+' '+yy+') scale('+s+')');
  for(let [i,node] of btns.entries()){
    const [u,v]=pos(points[i]),x=xx+s*u,y=yy+s*v;
    node.style.left=x+'px';node.style.top=y+'px';
    node.hidden=x<0||x>w||y<0||y>h;
    node.classList.toggle('edgeright',x>w-69);
    node.classList.toggle('edgetop',y<42);
  }
  txt.style.left=(xx+s*(bay?-40:-55))+'px';txt.style.top=(yy+s*(bay?145:125))+'px';
  let units=dist;while(units*s>Math.min(140,w*.23))units/=2;
  if(!bay&&units<25)units=25;
  el('.ruler').style.width=(units*s)+'px';
  el('.ruler').textContent=units>=1000?(units/1000)+' km':units+' m';
  el('[data-step="-1"]').disabled=state.z<=1;
  el('[data-step="1"]').disabled=state.z>=4;
  root.dataset.zoom=state.z.toFixed(2);
  root.classList.toggle('magnified',state.z>1)
 }
 function show(index){
  if(index===active)index=-1;
  active=index;
  btns.forEach((b,i)=>b.setAttribute('aria-expanded',String(i===active)));
  note.hidden=index===-1;
  if(index<0)return;
  const [label,x,y,key,desc,pic]=points[index];
  el('.place-title').textContent=label;
  el('.place-copy').textContent=desc;
  const thumb=el('.place-thumb');thumb.hidden=!pic;
  if(pic){thumb.src={"tower":"https://thefrant.com/wp-content/uploads/mercato-di-portolago/lakki-20-tower.jpg?v=a1c2180327","harbour":"https://thefrant.com/wp-content/uploads/mercato-di-portolago/lakki-35-harbour.jpg?v=c76f5ef63c","lepida":"https://thefrant.com/wp-content/uploads/mercato-di-portolago/lakki-39-lepida.jpg?v=0ae83d7305","overhead":"https://thefrant.com/wp-content/uploads/mercato-di-portolago/overhead.jpg?v=3c626e38","cinema":"https://thefrant.com/wp-content/uploads/mercato-di-portolago/lakki-42-cinema.jpg?v=20b89ea19b","church":"https://thefrant.com/wp-content/uploads/mercato-di-portolago/lakki-53-church.jpg?v=176e8e0aa1"}[pic];thumb.alt=pic==='overhead'?'Market roof, reconstructed':label}
  el('.place-link').href='https://www.openstreetmap.org/?mlat='+y+'&mlon='+x+'#map='+(bay?15:19)+'/'+y+'/'+x;
 }
 function closeNote(){const prev=active;show(-1);if(prev>=0)btns[prev].focus({preventScroll:true})}
 el('.endnote').onclick=closeNote;
 function zoom(dir){
   if(dir===0){state.x=0;state.y=0;state.z=1;show(-1)}
   else{
    let old=state.z;
    state.z=clamp(state.z*(dir>0?Math.SQRT2:1/Math.SQRT2),1,4);
    if(Math.abs(state.z-1)<.001){state.z=1;state.x=state.y=0}
    else if(active>=0&&state.z>old){let [x,y]=pos(points[active]);state.x=x;state.y=y}
   }
   layout()
 }
 root.querySelectorAll('[data-step]').forEach(b=>b.onclick=()=>zoom(Number(b.dataset.step)));
 function pan(x,y){state.x=clamp(x,bay?-1770:-139,bay?1780:155);state.y=clamp(y,bay?-1230:-106,bay?1220:117);layout()}
 let drag=null;
 area.onpointerdown=e=>{
  if(e.target.closest('button')||state.z===1||e.button!==0)return;
  drag=[e.clientX,e.clientY,state.x,state.y];area.setPointerCapture(e.pointerId);
 };
 area.onpointermove=e=>{if(drag)pan(drag[2]+(drag[0]-e.clientX)/s,drag[3]+(drag[1]-e.clientY)/s)};
 area.onpointerup=area.onpointercancel=area.onlostpointercapture=()=>{drag=null};
 root.addEventListener('keydown',e=>{
   if(e.ctrlKey||e.altKey||e.metaKey)return;
   e.stopPropagation();
   if(e.key==='Escape')closeNote();
   if(['+','=','-','0'].includes(e.key)){e.preventDefault();zoom(e.key==='0'?0:e.key==='-'?-1:1)}
   if(e.key.startsWith('Arrow')&&state.z>1){e.preventDefault();pan(state.x+({ArrowRight:70,ArrowLeft:-70}[e.key]||0)/s,state.y+({ArrowUp:-70,ArrowDown:70}[e.key]||0)/s)}
 });
 new ResizeObserver(layout).observe(area);layout()
}
})();
