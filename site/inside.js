/* On foot in one building: walk.html#market */
(async () => {
  const { walks, words } = JSON.parse(document.getElementById('walks').textContent), stage = document.getElementById('stage'), wait = document.getElementById('model-wait');
  const bar = document.querySelector('.onfoot-bar'), key = location.hash.slice(1), it = walks.find(w => w.key === key) || walks[0], page = `buildings/${it.key}.html`;
  const h = bar.querySelector('h1'), a = document.createElement('a'); a.href = page; a.textContent = it.name; h.append(a);
  bar.querySelector('.street').href = `map.html#walk-${it.key}`;
  walks.forEach(w => { const d = document.createElement('a'); d.href = `#${w.key}`; d.lang = 'it'; d.textContent = w.name; d.title = w.en; if (w === it) d.setAttribute('aria-current', 'page'); document.querySelector('.doors').append(d); });
  addEventListener('hashchange', () => { if (walks.some(w => w.key === location.hash.slice(1)) && location.hash.slice(1) !== it.key) location.reload(); });
  // The plan of the floor one is on, cut from the same model: where one stands, which way one looks, and the rooms to go to.
  const chart = document.createElement('div'); chart.className = 'chart'; let model = null, shown = -1;
  const svg = (tag, attrs, ...inside) => { const e = document.createElementNS('http://www.w3.org/2000/svg', tag); for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v); e.append(...inside); return e; };
  const me = svg('g', { class: 'me' }, svg('path', { d: 'M0 0L-170-330A370 370 0 0 1 170-330Z' }), svg('circle', { r: 78 }));
  const sheets = (it.plans || []).map(p => {
    const here = it.stops.filter(q => Math.abs(q.at[1] - .35 - p.cut) < 1.7).map(q => [q.at[0], q.at[2]]), [x0, y0, x1, y1] = [Math.min(p.box[0], ...here.map(q => q[0])), Math.min(p.box[1], ...here.map(q => q[1])), Math.max(p.box[2], ...here.map(q => q[0])), Math.max(p.box[3], ...here.map(q => q[1]))].map(v => v * 100), r = Math.max(x1 - x0, y1 - y0) * .05;
    const s = svg('svg', { viewBox: [x0 - r, y0 - r, x1 - x0 + 2 * r, y1 - y0 + 2 * r].join(' '), 'aria-hidden': 'true' }, svg('path', { class: 'mass', d: p.mass, 'fill-rule': 'evenodd' }), svg('path', { class: 'wall', d: p.d, 'fill-rule': 'evenodd' }));
    s.dataset.wide = ((x1 - x0 + 2 * r) / (y1 - y0 + 2 * r)).toFixed(3);
    it.stops.forEach((q, i) => { if (Math.abs(q.at[1] - .35 - p.cut) > 1.7) return; const c = svg('circle', { class: 'room', cx: q.at[0] * 100, cy: q.at[2] * 100, r: r * .85, 'stroke-width': r * .3 }, svg('title', {}, q.name)); c.addEventListener('click', e => { e.stopPropagation(); model?.go(i + 1); }); s.append(c); });
    s.addEventListener('click', e => { if (!model || e.target.tagName === 'path') return; const t = new DOMPoint(e.clientX, e.clientY).matrixTransform(s.getScreenCTM().inverse()); model.jump(t.x / 100, p.cut - 1.27, t.y / 100); });
    return s;
  });
  const onMove = ({ feet, yaw }) => {
    if (!sheets.length) return;
    let n = 0; it.plans.forEach((p, i) => { if (Math.abs(p.cut - 1.27 - feet[1]) < Math.abs(it.plans[n].cut - 1.27 - feet[1])) n = i; });
    if (n !== shown) { shown = n; sheets[n].append(me); chart.replaceChildren(sheets[n]); chart.style.setProperty('--a', sheets[n].dataset.wide); if (!chart.isConnected) stage.after(chart); }
    me.setAttribute('transform', `translate(${(feet[0] * 100).toFixed()} ${(feet[2] * 100).toFixed()}) rotate(${(-yaw * 180 / Math.PI).toFixed(1)}) scale(${Math.max(it.plans[n].box[2] - it.plans[n].box[0], it.plans[n].box[3] - it.plans[n].box[1]) / 32})`);
  };
  try {
    const { open } = await import('./inside-3d.js');
    model = await open({ stage, onMove, file: matchMedia('(pointer: coarse)').matches ? it.phone : it.file, start: it.start, stops: it.stops, sun: it.sun, strength: it.strength, exposure: it.exposure, words: { ...words, leave: words.leave }, onLeave: () => { location.href = page; },
      onProgress: n => { wait.textContent = `${words.wait}, ${(n / 1e6).toFixed(1)} MB`; } });
    wait.hidden = true; window.inside = model;
    it.stops.forEach((s, i) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = s.name; b.addEventListener('click', () => model.go(i + 1)); bar.querySelector('.stops').append(b); });
    const t = document.createElement('button'); t.type = 'button'; t.className = 'round'; t.dataset.tour = ''; t.textContent = words.round; bar.querySelector('.stops').prepend(t);
    const marks = [...bar.querySelectorAll('.stops button:not(.round)')];
    t.addEventListener('click', () => model.touring ? model.endTour() : model.tour(n => { t.textContent = n ? words.stop : words.round; stage.classList.toggle('touring', !!n); marks.forEach((b, i) => b.classList.toggle('here', i + 1 === n)); }));
  } catch (e) { console.error(e); wait.textContent = words.failed; }
})();
