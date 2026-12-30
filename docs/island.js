// Positions in both SVGs are atlas metres, with northing negated for SVG.
(() => {
  'use strict';
  const by = id => document.getElementById(id);
  const select = by('places'), cameras = by('cameras'), extents = by('extents');
  const maps = [by('leros'), by('lakki')];
  const statuses = {
    survey: 'Survey control', matched: 'Site match', estimated: 'Estimated position',
    disputed: 'Disputed orientation', context: 'Context', area: 'General area', lost: 'Lost site'
  };
  const frame = p => Number.isInteger(p.frame) && p.frame > 0;
  const town = p => p.x >= 2050 && p.x <= 3150 && p.y <= -3490 && p.y >= -4205;
  const label = p => p.key + ' · ' + p.name;
  const noteBase = 'https://github.com/ConFrantzeskos/Portolago-Leros/blob/main/data/atlas/';
  const svg = (tag, attrs) => {
    const node = document.createElementNS('http://www.w3.org/2000/svg', tag);
    for (const key of Object.keys(attrs)) node.setAttribute(key, attrs[key]);
    return node;
  };

  // The overview groups the closely spaced streets of Lakki into a single link.
  const offsets = {
    F1:[.78,.13], A2:[.83,.23], A1:[.87,.33], A3:[.89,.43], P1:[.90,.54],
    D7:[.91,.65], D6:[.87,.78], F2:[.50,.91], F4:[.31,.80], F3:[.21,.62],
    lakki:[.45,.51]
  };
  // The labels flank the streets, keeping the waterfront visible on phones.
  const streetOffsets = {
    '01':[.54,.14], '02':[.61,.25], '03':[.45,.26], '04':[.49,.38],
    '05':[.92,.18], '06':[.94,.29], '07':[.94,.40], '08':[.94,.51],
    '09':[.78,.13], '10':[.77,.25], '11':[.36,.43], '12':[.26,.45],
    '13':[.27,.56], '14':[.30,.69], '15':[.45,.76], '16':[.55,.49],
    '17':[.66,.75], '18':[.92,.75], '19':[.80,.38], '20':[.11,.32],
    '21':[.23,.80], '22':[.44,.57], '23':[.81,.76], '24':[.39,.13],
    '25':[.09,.65], '26':[.09,.78], '27':[.11,.90], '28':[.17,.57], '29':[.14,.45],
    H:[.67,.14], P:[.67,.38], S:[.72,.57], T:[.81,.49],
    D3:[.88,.63], X4:[.36,.86], '22W':[.55,.73]
  };
  let all, list, current, extent, model;
  function details() {
    const p = current;
    by('site-id').textContent = p.key + ' · ' + (statuses[p.status] || p.status);
    by('place-title').textContent = p.name;
    by('place-text').textContent = p.evidence;
    const facts = by('facts');
    facts.replaceChildren();
    function line(title, value) {
      const dt = document.createElement('dt'), dd = document.createElement('dd');
      dt.textContent = title;
      dd.textContent = value;
      facts.append(dt,dd);
    }
    line('Blender', frame(p) ? 'Frame ' + p.frame.toLocaleString('en-GB') : 'No camera stop');
    line('Position', p.lat.toFixed(5) + '° N, ' + p.lon.toFixed(5) + '° E');
    if (p.sources?.length) line('Footprints', p.sources.map(v => 'MS ' + v).join(', '));
    const links = by('place-links');
    links.replaceChildren();
    function link(text, href) {
      const a = document.createElement('a');
      a.textContent = text;
      a.href = href;
      links.append(a);
    }
    if (p.note) link('Site notes', noteBase + p.note);
    if (/^\d\d$/.test(p.key) && +p.key <= 24) link('Building plate', 'buildings.html#plate-' + p.key);
    else if (['D6','D7','F1','F2','F3','F4'].includes(p.key)) link('Separate study', 'drawings.html#view-' + p.key);
    else if (['X4','22W','D3','T'].includes(p.key)) link('Lost site', 'drawings.html#site-' + p.key);
    const preview=by('place-preview');
    preview.replaceChildren();
    const alias={P1:'square',F2:'lepida'};
    const file=frame(p)?'leros-'+(alias[p.key]||p.key):'';
    preview.hidden=!file;
    if (file) {
      const img=document.createElement('img'), caption=document.createElement('figcaption');
      const link=document.createElement('a');
      link.href=img.src=file+'.jpg';
      img.alt=p.name+' in the Leros island model';
      img.width=1280; img.height=720;
      caption.textContent='In situ in the island model · '+p.key;
      link.append(img);
      preview.append(link,caption);
    }
    if (p.key!=='F3') link('See it in 3D', '#model');
    link('OpenStreetMap', 'https://www.openstreetmap.org/?mlat=' + p.lat + '&mlon=' + p.lon + '#map=18/' + p.lat + '/' + p.lon);
  }

  // Spread neighbouring labels, leaving the dot on the original coordinate.
  // Recalculate on resize. The map and all controls stay still between actions.
  function spread(nodes,w,h) {
    for (let n=0; n<100; n++) {
      for (const [i,a] of nodes.entries()) {
        for (let j=i+1; j<nodes.length; j++) {
          const b = nodes[j], dx = b.x - a.x || .04, dy = b.y - a.y || .04;
          const d = Math.hypot(dx,dy);
          const amount = Math.max(0,(a.r+b.r+4-d)/2);
          a.x -= dx/d*amount; b.x += dx/d*amount;
          a.y -= dy/d*amount; b.y += dy/d*amount;
        }
      }
      for (const a of nodes) {
        a.x = Math.max(a.r+4, Math.min(w-a.r-4,a.x));
        a.y = Math.max(a.r+4, Math.min(h-a.r-4,a.y));
      }
    }
  }

  function draw() {
    if (!current) return;
    const chart = by(extent), base = by(extent+'-base');
    const w=chart.clientWidth, h=chart.clientHeight;
    if (!w || !h) return;
    const rect=base.viewBox.baseVal, scale=Math.min(w/rect.width,h/rect.height);
    const size=extent==='leros' ? Math.min(42,Math.max(30,w*.07)) : Math.min(40,Math.max(26,w*.061));
    let rows = list.filter(p => town(p) === (extent==='lakki'));
    if (extent==='leros' && list.some(town)) {
      rows.push({key:'lakki',name:'Open the Lakki map',x:2690,y:-3840});
    }
    const nodes=rows.map(p => {
      const x=(p.x-rect.x)*scale+(w-rect.width*scale)/2;
      const y=(-p.y-rect.y)*scale+(h-rect.height*scale)/2;
      const pos=(extent==='leros'?offsets:streetOffsets)[p.key];
      return {p,anchor:[x,y],x:pos ? pos[0]*w : x,y:pos ? pos[1]*h : y,r:p.key==='lakki' ? 37 : size/2};
    });
    spread(nodes,w,h);
    const leaders=svg('svg',{'aria-hidden':'true',class:'leaders'});
    const focused=chart.contains(document.activeElement) && document.activeElement.dataset.key;
    chart.querySelectorAll('.marker,.leaders').forEach(element => element.remove());
    chart.append(leaders);
    chart.style.setProperty('--diameter',size+'px');
    for (const {p,x,y,anchor:[ax,ay]} of nodes) {
      const active=p===current, group=p.key==='lakki';
      const g=svg('g',{class:active?'active':''});
      g.append(svg('path',{d:'M'+ax+','+ay+'L'+x+','+y}),svg('circle',{cx:ax,cy:ay,r:active?5.3:3.4}));
      if (active) leaders.append(g); else leaders.prepend(g);
      const b=document.createElement('button');
      b.type='button';
      b.className='marker'+(group?' lakki-link':p.status==='lost'?' lost':'');
      b.dataset.key=p.key;
      b.style.left=x+'px'; b.style.top=y+'px';
      b.textContent=group?'Lakki ↗':p.key;
      b.title=group?p.name:label(p);
      b.setAttribute('aria-label',b.title);
      if (!group) b.setAttribute('aria-pressed',String(active));
      b.addEventListener('click',() => {
        if (group) {
          changeMap('lakki');
          extents.querySelector('[data-view="lakki"]').focus({preventScroll:true});
        } else pick(p);
      });
      chart.append(b);
      if (focused===p.key) b.focus({preventScroll:true});
    }
  }
  function pick(p, updateURL=true) {
    current=p;
    select.value=p.key;
    by('place-count').textContent=(list.indexOf(p)+1)+' of '+list.length;
    extent=town(p)?'lakki':'leros';
    for (const map of maps) {
      map.hidden=map.id!==extent;
      if (map.hidden) map.querySelectorAll('.marker,.leaders').forEach(el=>el.remove());
    }
    for (const b of extents.children) b.setAttribute('aria-pressed',String(b.dataset.view===extent));
    details();
    draw();
    if (model) showInModel(p);
    if (updateURL && location.protocol!=='file:') {
      const u=new URL(location.href);
      u.searchParams.set('place',p.key);
      history.replaceState(null,'',u);
    }
  }
  function changeMap(id) {
    if (id===extent) return;
    const inView=list.filter(p=>town(p)===(id==='lakki'));
    const preferred=id==='lakki'?'16':'P1';
    pick(inView.find(p=>p.key===preferred)||inView[0]||current);
  }
  function refresh(p) {
    list=cameras.checked ? all.filter(frame) : all;
    select.replaceChildren(...list.map(item=>new Option(label(item),item.key)));
    pick(list.includes(p)?p:list.find(item=>town(item)===town(p))||list[0],Boolean(current));
  }
  function start(features) {
    all=features.map(({properties,geometry})=>({
      ...properties, key:String(properties.key), lon:geometry.coordinates[0],lat:geometry.coordinates[1]
    }));
    const key=new URLSearchParams(location.search).get('place')||'P1';
    by('static-guide').hidden=true;
    for (const id of ['extents','chooser','map-help','skip-map']) by(id).hidden=false;
    cameras.checked=false;
    cameras.disabled=!all.some(frame);
    refresh(all.find(p=>p.key===key)||all[0]);
    select.addEventListener('change',()=>pick(list[select.selectedIndex]));
    cameras.addEventListener('change',()=>refresh(current));
    for (const [id,step] of [['previous',-1],['next',1]]) {
      by(id).addEventListener('click',()=>pick(list[(list.indexOf(current)+step+list.length)%list.length]));
    }
    for (const b of extents.children) b.addEventListener('click',()=>changeMap(b.dataset.view));
    for (const a of document.querySelectorAll('[data-visit]')) {
      a.addEventListener('click',()=>{
        const p=all.find(item=>item.key===a.dataset.visit);
        if (p) {cameras.checked=false;refresh(p);}
      });
    }
    const observer=new ResizeObserver(draw);
    maps.forEach(map=>observer.observe(map));
    prepareModel();
  }
  // The 3D code and geometry are fetched only when a visitor asks for them.
  function showInModel(p, instant) {
    model.show(p.key, instant);
    by('model-place').textContent=label(p);
  }
  function prepareModel() {
    const button=by('model-open'), stage=by('stage'), size=by('model-size'), help=by('model-help');
    const canvas=document.createElement('canvas');
    if (location.protocol==='file:' || !canvas.getContext('webgl2')) return;
    button.hidden=false;
    async function open() {
      if (button.disabled) return;
      button.disabled=true;
      button.firstChild.textContent='Loading ';
      size.textContent='';
      try {
        const viewer=await import('./leros-3d.js');
        model=await viewer.open({stage, places:all,
          onProgress:n=>{size.textContent=(n/1e6).toFixed(1)+' MB';},
          onPick:key=>{cameras.checked=false;refresh(all.find(p=>p.key===key));}});
      } catch (error) {
        console.error(error);
        button.disabled=false;
        button.firstChild.textContent='The model did not load. Try again ';
        return;
      }
      button.hidden=true;
      for (const id of ['model-views','model-bar','lost-toggle']) by(id).hidden=false;
      help.textContent='Drag to move and scroll or pinch to zoom. Turn with the right mouse button or two fingers. Choose a building to read about it below.';
      const lost=by('lost');
      lost.checked=false;
      lost.addEventListener('change',()=>model.lost(lost.checked));
      stage.addEventListener('lostchange',event=>{lost.checked=event.detail;});
      for (const b of document.querySelectorAll('[data-model]')) b.addEventListener('click',()=>{
        model.view(b.dataset.model);
        by('model-place').textContent=b.textContent;
      });
      const moves={left:()=>model.orbit(-.35),right:()=>model.orbit(.35),in:()=>model.zoom(.7),out:()=>model.zoom(1.4)};
      for (const b of document.querySelectorAll('[data-move]')) b.addEventListener('click',moves[b.dataset.move]);
      const full=by('model-full'), box=by('model-frame');
      full.hidden=!box.requestFullscreen;
      full.addEventListener('click',()=>document.fullscreenElement?document.exitFullscreen():box.requestFullscreen());
      showInModel(current,true);
      stage.querySelector('canvas').focus({preventScroll:true});
      window.lerosModel=model;
    }
    button.addEventListener('click',open);
  }
  async function load() {
    if (location.protocol!=='file:') {
      try {
        const response=await fetch('island.geojson');
        if (response.ok) {
          const data=await response.json();
          if (data.features?.length) return data.features;
        }
      } catch {
        // The static copy below also works after a network interruption.
      }
    }
    return JSON.parse(by('island-backup').textContent);
  }
  load().then(start);
})();
