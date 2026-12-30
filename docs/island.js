// Positions in both SVGs are atlas metres, with northing negated for SVG.
(() => {
  'use strict';
  const by = id => document.getElementById(id);
  const select = by('places'), cameras = by('cameras'), extents = by('extents');
  const maps = [by('leros'), by('lakki')];
  const statuses = {
    survey: 'Position surveyed', matched: 'Location identified', estimated: 'Estimated position',
    disputed: 'Direction uncertain', context: 'Local landmark', area: 'General area', lost: 'Lost site'
  };
  // Visitor notes use the same keys as the downloadable island register.
  const guide = {
    '01': 'The villa steps back from the corner of the square. The plan locates the house. The windows are our interpretation.',
    '02': 'Two roof outlines on the modern map belong to one villa on the earlier plan. The front is partly inferred.',
    '03': 'The plan and elevations of Villa A show how the two homes differ on either side of the dividing wall.',
    '04': 'Compare the two curved bays. We used related villas to estimate the glazing where the plan gives little detail.',
    '05': 'A straight band of windows lights the centre of each floor. The site plan locates the block. We used two related designs to fill gaps in the elevations.',
    '06': 'Follow the stair round the projecting bay. This model uses the Type 3 drawing for one of the six blocks of flats.',
    '07': 'Two projecting walls shelter the centre. This study follows the Type 1.3 drawings. The exact match to the plot is uncertain.',
    '08': 'The block turns with the road. We used a Type 3 design with round windows to study this corner.',
    '09': 'The road junction fixes the corner. The angle of the block on the old plan differs from the outline here. Which way did the door face?',
    '10': 'A glazed central section separates the entrances. We used the plans of Types 1.3 and 3 to reconstruct this side.',
    '11': 'One of two possible sites for the flats built on Navarchou Ioannidi in 1940. The building type at this address remains uncertain.',
    '12': 'The model shows a possible second block on Navarchou Ioannidi before bomb damage. Its size and angle are estimates.',
    '13': 'A side photograph shows the staircase. The site plan gives the position, but the precise design used here is unclear.',
    '14': 'The modern outline is wider and less regular. We used a side photograph and the workers’ housing plan for this study.',
    '15': 'The plan puts a Type A workers’ house by the sea. Later alterations make the original outline hard to trace.',
    '16': 'The clock tower marks the corner nearest the quay. Find the four passages into the courtyard. The model combines details from several years.',
    '17': 'Two columns hold up the cinema canopy. The hotel opened in April 1938 and the cinema in October. The model uses the original drawings at an estimated scale.',
    '18': 'Five arches shade the entrance. Photographs help place the railings. The ground level in the courtyard is approximate.',
    '19': 'The church of San Francesco was completed in May 1939. Its later name is Agios Nikolaos. We used the early plans to estimate the shape of the annex.',
    '20': 'Four wings surround an open court. The modern roof map fills it in. Postwar photographs helped us recover the opening.',
    '21': 'Survey points 5 to 8 locate the sailors’ barracks. Harbour photographs show the upper storey later lost. Its height in this model is an estimate.',
    '22': 'The round room marks the surviving corner of the town hall. Turn on “Show the lost buildings” to restore the wing that faced the sea.',
    '22W': 'We modelled two storeys and an arcade facing the square. The depth and the number of arches are estimates. Hide the lost buildings to compare the surviving corner.',
    '23': 'Two street fronts meet at the customs entrance. The original drawing shows them side by side. We estimated the angle of the corner and the depth of the building.',
    '24': 'Three doors mark the centre of the infantry barracks. This model shows the main range that faced the street.',
    '25': 'Survey points 1 to 4 locate the warehouse. Only the end by the quay has a roof. We estimated the spacing of the exposed trusses.',
    '26': 'Three bays and a balcony on brackets face the quay. Before it became a customs office, the building may have housed officers.',
    '27': 'Four arches lead to a covered gallery around the corner of the red house. The rear wall is an estimate.',
    '28': 'The old ice works survive on the ground floor. Converting the building into a home added the upper floors.',
    '29': 'A stair with five sides marks the north entrance. We estimated the building height and the shape of the rear wing.',
    'A1': 'The archaeological museum occupies a former school. The same walls served both uses.',
    'A2': 'The school grounds are identifiable. The dates of the individual wings are still unknown.',
    'A3': 'Ten square columns line the street. Photographs show the portico. We estimated the height and the depth of the side walls.',
    'D3': 'The Casa del Balilla housed the Fascist youth organisation. Two rear bays in an aerial view and number 59 on the plan help place it. The model size is approximate.',
    'D6': 'We placed the cemetery gate on the centre line of the original enclosure. The approach is slightly off that line.',
    'D7': 'The gate and chapel faced one another. The chapel has changed substantially. Its position on this axis is approximate.',
    'F1': 'Only the doorway of the old customs house is modelled in detail. The plain block behind it represents the rest of the building.',
    'F2': 'Look for the small balcony over the entrance to the seaplane base headquarters. A separate plan places the building within 1.23 metres of this position.',
    'F3': 'The marker locates the museum grounds. For the vaulted tunnel and its lighting, open the detailed study below.',
    'F4': 'Three curved surfaces once helped listeners detect aircraft. The wall spans about 18 metres. Its orientation here is approximate.',
    'H': 'The sign across the balcony identifies Hotel Artemis in a recent photograph. It gives no date for the façade.',
    'P': 'The corner shop has a round window on either side of its entrance. We estimated the partitions and the curve of the canopy.',
    'P1': 'The town hall and library share the edge of the square. The position of the dividing wall and the depth of the rooms are estimates.',
    'S': 'Three columns mark the curved entrance. The modern map combines the shop and the bank in one roof outline.',
    'T': 'A local guide places the tobacco warehouse near the National Bank, opposite the market. The marker shows the search area. The exact outline is unknown.',
    'X4': 'The memorial to the destroyer Vasilissa Olga and a circular landing help locate the former officers’ club. Its orientation is an estimate.',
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
    by('place-text').textContent = guide[p.key] || p.evidence;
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
    if (p.sources?.length) line('Map outlines', p.sources.map(v => 'MS ' + v).join(', '));
    const links = by('place-links');
    links.replaceChildren();
    function link(text, href) {
      const a = document.createElement('a');
      a.textContent = text;
      a.href = href;
      links.append(a);
    }
    if (p.note) link('Sources and measurements', noteBase + p.note);
    if (/^\d\d$/.test(p.key) && +p.key <= 24) link('Building study', 'buildings.html#plate-' + p.key);
    else if (['D6','D7','F1','F2','F3','F4'].includes(p.key)) link('Detailed study', 'drawings.html#view-' + p.key);
    else if (['X4','22W','D3','T'].includes(p.key)) link('Evidence for this site', 'drawings.html#site-' + p.key);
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
      caption.textContent='View in the island model · '+p.key;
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
    help.textContent='Choose a place on the map or open the 3D model here. The model downloads when you open it.';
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
        button.firstChild.textContent='Couldn’t load the model. Try again ';
        return;
      }
      button.hidden=true;
      for (const id of ['model-views','model-bar','lost-toggle']) by(id).hidden=false;
      help.textContent='Drag to move. Scroll or pinch to zoom. Right-drag or use two fingers to turn. Select a building for its history and sources below.';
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
