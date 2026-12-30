// The SVG and native list share a single set of source-line identifiers.
(() => {
  const root = document.getElementById('atlas');
  if (!root) return;
  const by = id => root.querySelector('#atlas-' + id);
  const map = by('plan'), search = by('search'), list = by('list'), info = by('info');
  const zoom = by('zoom'), toggle = by('numbers'), ring = by('ring');
  const markers = Array.from(map.querySelectorAll('g[data-key]'));
  const marker = key => markers.find(m => m.dataset.key === key);
  const aliases = {nco:'non commissioned officers sottufficiali υπαξιωματικοί πολυκατοικίες',workers:'operai worker εργατικές κατοικίες',
    officers:'villa officers ufficiali αξιωματικοί βίλα',civic:'public civic military'};
  const extra = {'16':'mercato clock αγορά ρολόι', '17':'albergo roma teatro κινηματοθέατρο', '18':'scuola σχολείο',
    '19':'san francesco agios nikolaos άγιος νικόλαος', '20':'ospedale νοσοκομείο', '21':'naval barracks poseidonio ποσειδώνιο',
    '22':'municipio casa del fascio δημαρχείο', '23':'dogana τελωνείο', '24':'barracks στρατώνας'};
  const fold = s => s.normalize('NFD').toLowerCase().replace(/[\u0300-\u036f]/g,'').replace(/[^a-zα-ω0-9.]+/gu,' ').trim();
  const entries = Array.from(map.querySelectorAll('path[data-ms]'), shape => {
    const {key,ms} = shape.dataset;
    const data = marker(key)?.dataset;
    const title = data ? key + ' · ' + data.name : 'Building outline';
    const label = title + ' · MS' + ms;
    const terms = fold([label,aliases[data?.group] || '',extra[key] || ''].join(' '));
    return {ms,key,shape,title,label,terms,group:data?.group};
  }).sort((a,b) => Number(a.key || 99)-Number(b.key || 99) || Number(a.ms)-Number(b.ms));
  const full = map.getAttribute('viewBox');
  let chosen, close = false, hidden = false;
  function draw() {
    const mapped = entries.filter(e => e === chosen || (chosen?.key && e.key === chosen.key));
    for (const e of entries) e.shape.classList.toggle('atlas-choice',mapped.includes(e));
    info.replaceChildren();
    ring.setAttribute('r',0);
    map.setAttribute('viewBox',full);
    if (!chosen) {
      info.textContent = list.options.length ? 'Select a result to highlight its outline on the map.' : 'No matching buildings. Try market, a building number or an MS reference.';
      close = false;
    } else {
      const boxes = mapped.map(e => e.shape.getBBox());
      const x0 = Math.min(...boxes.map(b=>b.x)), y0 = Math.min(...boxes.map(b=>b.y));
      const w = Math.max(...boxes.map(b=>b.x+b.width))-x0;
      const h = Math.max(...boxes.map(b=>b.y+b.height))-y0;
      const x=x0+w/2, y=y0+h/2;
      ring.setAttribute('cx',x); ring.setAttribute('cy',y);
      ring.setAttribute('r',Math.max(15,Math.hypot(w,h)/2+4));
      if (close) {
        const clamp=(v,max)=>Math.min(Math.max(0,v),max);
        map.setAttribute('viewBox',[clamp(x-156,768),clamp(y-104,512),312,208].join(' '));
      }
      const title = document.createElement('strong');
      title.textContent = chosen.title;
      info.append(title,mapped.map(e=>'MS'+e.ms).join(', '));
      if (chosen.group) {
        const link = document.createElement('a');
        link.href = '#plate-' + chosen.key;
        link.textContent = 'See building ' + chosen.key;
        info.append(' · ',link);
      }
    }
    zoom.disabled = !chosen;
    zoom.textContent = close ? 'Whole town' : 'Zoom in';
    map.classList.toggle('atlas-plain',hidden);
    toggle.textContent = hidden ? 'Show numbers' : 'Hide numbers';
    toggle.setAttribute('aria-pressed',String(!hidden));
  }
  function filter(pick) {
    const q = fold(search.value);
    const words = q.split(' ');
    const rows = entries.filter(e => words.every(s=>e.terms.includes(s)));
    list.replaceChildren(...rows.map(e=>new Option(e.label,e.ms)));
    list.disabled = !rows.length;
    by('total').textContent = rows.length + ' of ' + entries.length + ' outlines';
    for (const e of entries) e.shape.classList.toggle('atlas-dim',!rows.includes(e));
    for (const m of markers) m.classList.toggle('atlas-dim',!rows.some(e=>e.key===m.dataset.key));
    chosen = pick || (q && rows.find(e=>q==='ms'+e.ms || q===e.ms || q===e.key))
                  || (q && rows.length ? rows[0] : null);
    list.value = chosen?.ms || '';
    close = false;
    draw();
  }
  function select() {
    chosen = entries.find(e=>e.ms===list.value);
    draw();
  }
  list.addEventListener('change',select);
  list.addEventListener('input',select);
  search.addEventListener('input',()=>filter());
  zoom.addEventListener('click',()=>{close=!close;draw()});
  toggle.addEventListener('click',()=>{hidden=!hidden;draw()});
  by('reset').addEventListener('click',()=>{search.value='';hidden=false;filter();search.focus()});
  map.addEventListener('click',ev=>{
    const part = ev.target.closest('[data-key]');
    if (!part) return;
    const e = entries.find(e=>part.dataset.ms ? part.dataset.ms===e.ms : e.key===part.dataset.key);
    if (!e) return;
    if (search.value) {search.value='';filter(e)}
    else {list.value=e.ms;select()}
  });
  by('panel').hidden=false;
  filter();
})();
