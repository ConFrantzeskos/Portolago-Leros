/* One map. Lakki by year or the whole island, flat or in 3D.
   #1936  #1936-market  #leros  #leros-lepida  #3d  #3d-market  #3d-28 */
(() => {
  'use strict';
  const M = window.MAP, $ = i => document.getElementById(i), NS = 'http://www.w3.org/2000/svg';
  const YEARS = [[1912, '1912'], [1932, '1932'], [1933, '1933'], [1935, '1935'], [1936, '1936'], [1938, '21 April 1938'], [1938.8, 'October 1938'],
    [1939, '1939'], [1940, '1940'], [1943.9, 'End of 1943'], [2026, 'Today']];
  const el = (n, a = {}, t) => { const e = document.createElement(n); for (const k in a) e.setAttribute(k, a[k]); if (t != null) e.textContent = t; return e; };
  const svg = (n, a = {}) => { const e = document.createElementNS(NS, n); for (const k in a) e.setAttribute(k, a[k]); return e; };
  const place = Object.fromEntries(M.places.map(p => [p.key, p]));
  const lakki = M.places.filter(p => p.where === 'Lakki'), isle = M.places.filter(p => p.where !== 'Lakki');
  const owner = {}; M.places.forEach(p => p.model.forEach(r => { owner[r] ??= p.key; }));
  let near = null;
  const at = { scope: 'lakki', mode: 'flat', year: 5, open: null, group: null };

  /* Lakki, flat */
  const town = $('town-map');
  const pin = (e, go) => { e.addEventListener('click', go); e.addEventListener('keydown', k => { if (k.key === 'Enter' || k.key === ' ') { k.preventDefault(); go(); } }); };
  town.append(svg('rect', { x: -400, y: -400, width: 2000, height: 1700, class: 'm-water' }));
  const layer = html => { const g = svg('g'); g.innerHTML = html; town.append(g); return g; };
  const before = svg('path', { d: M.base.before, class: 'm-land' }); town.append(before);
  const after = layer(M.base.land); after.setAttribute('class', 'm-land');
  after.append(svg('rect', { x: -400, y: -900, width: 2000, height: 950 }));
  const now = layer(`<g class="m-streets">${M.base.streets}</g><g class="m-roofs">${M.base.roofs}</g>`);
  const kerbs = layer(M.kerbs.map(d => `<path d="${d}" class="kerb"/>`).join('')), wall = layer(M.wall.map(d => `<path d="${d}" class="wall"/>`).join(''));
  const parts = M.parts.map(p => {
    const name = p.label || place[p.site].en, e = svg('path', { d: p.d, class: 'b', tabindex: 0, role: 'button', 'aria-label': name });
    e.append(Object.assign(svg('title'), { textContent: name }));
    pin(e, () => go({ open: p.site })); town.append(e); return { ...p, e };
  });
  const bay = svg('text', { x: 690, y: 540, class: 'bay', 'text-anchor': 'middle' }); bay.textContent = 'Lakki Bay'; town.append(bay);
  const tag = svg('text', { class: 'tag', 'text-anchor': 'middle' }); town.append(tag);

  /* Moving about on the flat town: buttons, a drag, a pinch, the wheel with Ctrl. A chosen building comes nearer by itself. */
  const HOME = [85, 20, 900, 650]; let box4 = [...HOME], fly = 0;
  const set = b => { box4 = b; town.style.setProperty('--u', b[2] / (town.clientWidth || 900)); town.setAttribute('viewBox', b.map(v => v.toFixed(1)).join(' ')); $('zoom').classList.toggle('closer', b[2] < HOME[2] - 5); };
  const clamp = ([x, y, w]) => { w = Math.min(HOME[2], Math.max(150, w)); const h = w * HOME[3] / HOME[2]; return [Math.min(Math.max(x, HOME[0] - w * .2), HOME[0] + HOME[2] - w * .8), Math.min(Math.max(y, HOME[1] - h * .2), HOME[1] + HOME[3] - h * .8), w, h]; };
  function glide(to) {
    to = clamp(to); cancelAnimationFrame(fly); const from = box4, t0 = performance.now();
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return set(to);
    const step = t => { const k = Math.min(1, (t - t0) / 520), s = k * k * (3 - 2 * k); set(from.map((v, i) => v + (to[i] - v) * s)); if (k < 1) fly = requestAnimationFrame(step); };
    fly = requestAnimationFrame(step);
  }
  const about = (f, cx = box4[0] + box4[2] / 2, cy = box4[1] + box4[3] / 2) => { const w = Math.min(HOME[2], Math.max(150, box4[2] * f)), k = w / box4[2]; return [cx - (cx - box4[0]) * k, cy - (cy - box4[1]) * k, w]; };
  document.querySelectorAll('[data-zoom]').forEach(b => b.addEventListener('click', () => glide(b.dataset.zoom === 'in' ? about(.6) : box4[2] > 520 ? HOME : about(1.66))));
  const spot = e => { const m = town.getScreenCTM().inverse(); return [e.clientX * m.a + m.e, e.clientY * m.d + m.f]; };
  town.addEventListener('wheel', e => { if (!e.ctrlKey && !e.metaKey) return; e.preventDefault(); set(clamp(about(Math.exp(e.deltaY * .006), ...spot(e)))); }, { passive: false });
  const down = new Map(); let grip = null, dragged = false;
  town.addEventListener('pointerdown', e => { down.set(e.pointerId, e); dragged = false; grip = { box: box4, at: [e.clientX, e.clientY], apart: down.size === 2 ? Math.hypot(...['clientX', 'clientY'].map(k => [...down.values()][0][k] - [...down.values()][1][k])) : 0 }; });
  addEventListener('pointermove', e => {
    if (!down.has(e.pointerId) || !grip) return; down.set(e.pointerId, e);
    const per = 1 / town.getScreenCTM().a;
    if (down.size === 2) { const [a, b] = [...down.values()], d = Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY); if (grip.apart) { dragged = true; box4 = grip.box; set(clamp(about(grip.apart / d))); } return; }
    if (box4[2] > HOME[2] - 5) return;
    const dx = e.clientX - grip.at[0], dy = e.clientY - grip.at[1]; if (Math.hypot(dx, dy) > 5) dragged = true;
    if (dragged) set(clamp([grip.box[0] - dx * per, grip.box[1] - dy * per, grip.box[2]]));
  });
  const up = e => { down.delete(e.pointerId); if (!down.size) grip = null; };
  addEventListener('pointerup', up); addEventListener('pointercancel', up);
  town.addEventListener('click', e => { if (dragged) { e.stopPropagation(); e.preventDefault(); dragged = false; } }, true);

  /* The island, flat */
  const groups = [...new Set(isle.map(p => p.spot))].map(name => ({ name, all: isle.filter(p => p.spot === name) }));
  const iland = $('isle');
  groups.forEach(g => {
    const [x, y, side, dy = 0] = M.spots[g.name], e = svg('g', { class: 'i-place', tabindex: 0, role: 'button', 'aria-label': g.name });
    const t = svg('text', { x: x + (side === 'end' ? -14 : side === 'middle' ? 0 : 14), y: y + (side === 'middle' ? 34 : 6) + dy, 'text-anchor': side }); t.textContent = g.name;
    e.append(svg('circle', { cx: x, cy: y, r: 7 }), t);
    pin(e, () => go(g.all.length > 1 ? { open: null, group: g.name } : { open: g.all[0].key, group: null }));
    iland.append(e); g.e = e;
  });
  const cap = svg('g', { class: 'i-place i-town', tabindex: 0, role: 'button', 'aria-label': 'Lakki' });
  const ct = svg('text', { x: 596, y: 664, 'text-anchor': 'middle' }); ct.textContent = 'Lakki';
  cap.append(svg('circle', { cx: 596, cy: 634, r: 9 }), ct); pin(cap, () => go({ scope: 'lakki', open: null, group: null })); iland.append(cap);

  /* The model: its code and shapes are fetched when somebody asks for them. */
  let model = null, loading = null, sites = [];
  const bar = $('model-bar'), wait = $('model-wait');
  function load() {
    return loading ??= (async () => {
      wait.hidden = false; wait.textContent = 'Loading the island';
      const [viewer, geo] = await Promise.all([import('./leros-3d.js'), fetch('island.geojson').then(r => r.json())]);
      sites = geo.features.map(({ properties: p, geometry: g }) => ({ ...p, key: String(p.key), lon: g.coordinates[0], lat: g.coordinates[1],
        name: owner[p.key] ? place[owner[p.key]].it : p.name.replace(/ • /g, ', ') }));
      model = await viewer.open({ stage: $('stage'), places: sites, onProgress: n => { wait.textContent = `Loading the island, ${(n / 1e6).toFixed(1)} MB`; },
        onPick: k => go({ open: owner[k] || k, group: null }, k) });
      document.querySelectorAll('.model-labels button').forEach(b => { b.textContent = b.title; });
      $('stage').append(door); wait.hidden = true; bar.hidden = false; window.lerosModel = model;
    })().catch(e => { console.error(e); loading = null; wait.textContent = 'The island in 3D couldn’t be loaded. The flat map works.'; });
  }
  const moves = { left: () => model.orbit(-.35), right: () => model.orbit(.35), in: () => model.zoom(.7), out: () => model.zoom(1.4) };
  document.querySelectorAll('[data-move]').forEach(b => b.addEventListener('click', () => model && moves[b.dataset.move]()));
  $('lost').addEventListener('change', e => model && model.lost(e.target.checked));
  $('stage').addEventListener('lostchange', e => { $('lost').checked = e.detail; });
  // On foot: from the bar, from a building's card, or by an address such as #walk-market
  const FROM = { hotel: [2695.8, 3924.2, 2715.1, 3906.6], cinema: [2751.2, 3945.1, 2768.9, 3927.2] };
  function walk(k) { return load().then(() => { if (model) { model.walk(k || (at.open ? (place[at.open] ? place[at.open].model[0] : at.open) : null), false, FROM[at.open]); box.scrollIntoView({ block: 'nearest' }); } }); }
  $('model-walk').addEventListener('click', () => walk());
  // Beside a building that can be entered its door is offered: a click, or E.
  const door = el('a', { class: 'walk-door' }); door.hidden = true; let came = null;
  $('stage').addEventListener('walkchange', e => { bar.hidden = e.detail; came = null; if (!e.detail) door.hidden = true; });
  $('stage').addEventListener('walknear', e => {
    const { near, at: [x, z] } = e.detail, far = q => { const f = FROM[q.key]; return f ? Math.hypot(f[2] - x, f[3] - z) : 0; };
    let p = near.map(k => M.places.filter(q => (M.inside || []).includes(q.key) && q.model.includes(k)).sort((a, b) => far(a) - far(b))[0]).find(Boolean) || null;
    came ??= [x, z, at.open];
    if ((M.inside || []).includes(at.open) && came[2] === at.open && Math.hypot(came[0] - x, came[1] - z) < 8) p = place[at.open];
    door.hidden = !p; if (!p) return;
    door.href = `walk.html#${p.key}`; door.replaceChildren('Go inside ', el('b', { lang: 'it' }, p.it)); if (matchMedia('(pointer: fine)').matches) door.append(el('kbd', {}, 'E'));
  });
  addEventListener('keydown', e => { if (e.code === 'KeyE' && !door.hidden && !e.repeat && !e.ctrlKey && !e.metaKey && !/^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName)) door.click(); });
  const full = $('model-full'), box = $('model'); full.hidden = !box.requestFullscreen;
  full.addEventListener('click', () => document.fullscreenElement ? document.exitFullscreen() : box.requestFullscreen());

  /* Years */
  YEARS.forEach(([, name], i) => { const li = el('li'), b = el('button', { type: 'button' }, name); b.addEventListener('click', () => go({ year: i })); li.append(b); $('years').append(li); });
  $('now').addEventListener('change', draw);
  const stands = (p, y) => p.from <= y && !(p.to && p.to < y), rising = (p, y) => p.begun <= y && p.from > y, lost = (p, y) => p.to && p.to < y;
  const seen = (p, y) => stands(p, y) || rising(p, y) || lost(p, y);
  const never = lakki.filter(p => p.state === 'never');

  function draw() {
    const y = YEARS[at.year][0], prior = at.year ? YEARS[at.year - 1][0] : 0, is3d = at.mode === '3d', isTown = at.scope === 'lakki';
    document.body.dataset.scope = at.scope; document.body.dataset.mode = at.mode;
    town.style.display = !is3d && isTown ? '' : 'none'; $('zoom').hidden = is3d || !isTown; $('isle-box').hidden = is3d || isTown; box.hidden = !is3d;
    $('dates').hidden = is3d || !isTown; $('key-town').hidden = is3d || !isTown; $('key-isle').hidden = is3d || isTown; $('key-model').hidden = !is3d;
    document.querySelectorAll('[data-scope-to]').forEach(b => b.setAttribute('aria-pressed', b.dataset.scopeTo === at.scope));
    document.querySelectorAll('[data-mode-to]').forEach(b => b.setAttribute('aria-pressed', b.dataset.modeTo === at.mode));
    document.querySelectorAll('#years button').forEach((b, i) => b.setAttribute('aria-pressed', i === at.year));
    now.style.display = y === 2026 || $('now').checked ? '' : 'none';
    before.style.display = y === 2026 ? 'none' : ''; after.style.display = y === 2026 ? '' : 'none';
    kerbs.style.display = y >= 1935 && y !== 2026 ? '' : 'none'; wall.style.display = y >= 1935 ? '' : 'none';
    parts.forEach(p => {
      const c = p.sure === 'underground' ? ' under' : lost(p, y) ? ' gone' : rising(p, y) ? ' rising' : p.sure !== 'dated' ? ' open' : p.from > prior && at.year ? ' new' : '';
      p.e.setAttribute('class', 'b' + c + (p.site === at.open ? ' on' : '')); p.e.style.display = seen(p, y) ? '' : 'none';
    });
    const mine = parts.filter(p => p.site === at.open && seen(p, y));
    tag.textContent = '';
    if (!is3d && isTown && mine.length) {
      const b = mine.map(p => p.e.getBBox()), x0 = Math.min(...b.map(r => r.x)), x1 = Math.max(...b.map(r => r.x + r.width)), y0 = Math.min(...b.map(r => r.y));
      const x = (x0 + x1) / 2, y1 = Math.max(...b.map(r => r.y + r.height));
      if (near !== at.open) { near = at.open; const w = Math.max(innerWidth <= 900 ? 300 : 430, (x1 - x0) * 1.9, (y1 - y0) * 2.6); glide([x - w / 2, (y0 + y1) / 2 - w * HOME[3] / HOME[2] / 2, w]); }
      tag.setAttribute('x', Math.min(Math.max(x, 190), 860)); tag.setAttribute('y', Math.max(y0 - 9, 40)); tag.textContent = place[at.open].it;
    }
    if (!at.open && near) { near = null; glide(HOME); }
    groups.forEach(g => g.e.classList.toggle('on', g.name === at.group || g.all.some(p => p.key === at.open)));
    leaf(y);
  }

  const button = (text, act, cls) => { const b = el('button', { type: 'button', ...(cls ? { class: cls } : {}) }, text); b.addEventListener('click', act); return b; };
  function list(s, title, rows, level = 'h3') {
    if (!rows.length) return;
    const ul = el('ul', { class: 'all' });
    rows.forEach(([key, name, note]) => { const li = el('li'), b = el('button', { type: 'button', 'data-key': key }, name); b.append(el('small', {}, note || '')); b.addEventListener('click', () => go({ open: key })); li.append(b); ul.append(li); });
    s.append(el(level, {}, title), ul);
  }
  function leaf(y) {
    const s = $('leaf'); s.replaceChildren();
    if (at.open) return card(s, y);
    if (at.mode === '3d') {
      list(s, 'Lakki', lakki.filter(p => p.model.length).map(p => [p.key, p.it, M.state[p.state]]), 'h2');
      list(s, 'Elsewhere on Leros', isle.filter(p => p.model.length).map(p => [p.key, p.it, p.en]));
      const rest = sites.filter(p => !owner[p.key]);
      list(s, 'Also in the model', rest.map(p => [p.key, p.name, '']));
      return;
    }
    if (at.scope === 'leros') {
      const g = groups.filter(g => !at.group || g.name === at.group);
      if (at.group) s.append(button('← The whole island', () => go({ group: null }), 'back'));
      g.forEach((g, i) => list(s, g.name, g.all.map(p => [p.key, p.it, p.en]), i ? 'h3' : 'h2'));
      return;
    }
    const rows = want => { const done = new Set(); return parts.filter(want).sort((a, b) => b.from - a.from)
      .map(p => [p.site, p.label || place[p.site].en, p.how.split(/[;.]/)[0]]).filter(r => !done.has(r[1]) && done.add(r[1])); };
    const said = y === 2026 ? 'today' : (y === 1938 ? 'on ' : at.year === 9 ? 'at the ' : 'in ') + YEARS[at.year][1].replace('End', 'end');
    list(s, `Standing ${said}`, rows(p => stands(p, y)), 'h2');
    list(s, 'Being built', rows(p => rising(p, y)));
    list(s, 'Lost', rows(p => lost(p, y)));
    if (y >= 1938 && y !== 2026) list(s, 'Drawn and never built', never.map(p => [p.key, p.en, p.dates]));
  }
  function card(s, y) {
    const p = place[at.open], site = sites.find(q => q.key === at.open);
    s.append(button(at.group ? `← ${at.group}` : '← All places', () => go({ open: null }), 'back'));
    if (!p) { if (site) s.append(el('h2', {}, site.name), el('p', { class: 'note' }, M.notes[site.key] || '')); return; }
    const a = el('a', { href: p.url, class: 'card-pic' + (p.real ? ' old' : ' model') }); a.append(el('img', { src: pic(p.pic), alt: p.alt, width: 800, height: 450 })); s.append(a);
    const h = el('h2', { lang: 'it' }); h.append(el('a', { href: p.url }, p.it)); s.append(h, el('p', { class: 'also' }, p.en));
    const f = el('dl', { class: 'facts' }), row = (a, b) => b && f.append(el('dt', {}, a), el('dd', {}, b));
    row('Architect', p.architect); row('Dates', p.dates);
    if (at.mode === 'flat' && at.scope === 'lakki') [...new Map(parts.filter(r => r.site === p.key).map(r => [r.how, r.label])).entries()].forEach(([how, l]) => row(l || 'On the map', how));
    row('What is left', M.state[p.state]); row('Today', p.today); if (f.children.length) s.append(f);
    const go2 = el('p', { class: 'go' }); go2.append(el('a', { href: p.url, class: 'main' }, 'Open the building'));
    if (at.mode === 'flat' && p.model.length) go2.append(button('See it in 3D', () => go({ mode: '3d' })));
    if (at.mode === '3d' && p.model.length) go2.append(button('Walk here', () => walk(p.model[0])));
    if ((M.inside || []).includes(p.key)) go2.append(el('a', { href: `walk.html#${p.key}` }, 'Go inside'));
    if (at.mode === '3d' && !(p.state === 'never')) go2.append(button('See it on the flat map', () => go({ mode: 'flat', scope: p.where === 'Lakki' ? 'lakki' : 'leros' })));
    s.append(go2);
  }
  const pic = f => (window.PIC && window.PIC[f]) || f;

  function go(to, ref) {
    const was = at.open; Object.assign(at, to);
    const p = place[at.open];
    if (to.scope && !('open' in to)) at.open = null;
    if (to.scope && !('group' in to)) at.group = null;
    if (p && at.open && at.mode === 'flat') at.scope = p.where === 'Lakki' ? 'lakki' : 'leros';
    if (!p && at.open && at.mode === 'flat') at.open = null;
    if (at.mode === 'flat' && at.scope === 'lakki' && p && at.open && p.state !== 'never') {
      const mine = parts.filter(r => r.site === at.open);
      if (!mine.some(r => seen(r, YEARS[at.year][0]))) { if (to.year !== undefined && was === at.open) at.open = null; else at.year = YEARS.findIndex(v => mine.some(r => stands(r, v[0]))); }
    }
    const hash = at.mode === '3d' ? '3d' : at.scope === 'leros' ? 'leros' : YEARS[at.year][1].replace(/ /g, '-');
    history.replaceState(null, '', '#' + hash + (at.open ? '-' + at.open : ''));
    draw();
    if (at.mode === '3d') load().then(() => {
      if (!model) return;
      if (at.open) { const k = ref || (p ? p.model[0] : at.open); if (k) model.show(k); document.querySelectorAll('.model-labels button').forEach(b => { if (!b.classList.contains('active')) b.blur(); }); }
      else if (to.mode || to.scope) model.view(at.scope === 'leros' ? 'leros' : 'centre');
      if (!at.open) draw();
    });
    if (started && was !== at.open) { const f = at.open ? $('leaf').querySelector('button') : $('leaf').querySelector(`[data-key="${was}"]`); f?.focus({ preventScroll: true }); if (at.open && innerWidth <= 900) { const l = $('leaf'); l.style.scrollMarginTop = document.querySelector('.atlas-stage').offsetHeight - 4 + 'px'; l.scrollIntoView({ block: 'start', behavior: 'smooth' }); }; }
    document.querySelector('#years [aria-pressed=true]')?.parentElement && innerWidth <= 900 && ($('dates').scrollLeft = document.querySelector('#years [aria-pressed=true]').offsetLeft - innerWidth / 2);
  }
  document.querySelectorAll('[data-scope-to]').forEach(b => b.addEventListener('click', () => go({ scope: b.dataset.scopeTo, open: null, group: null })));
  document.querySelectorAll('[data-mode-to]').forEach(b => b.addEventListener('click', () => go({ mode: b.dataset.modeTo })));

  let started = false;
  function read() {
    let h = ''; try { h = decodeURIComponent(location.hash.slice(1)); } catch { /* a broken address opens the first view */ }
    const w = h.match(/^walk-(.+)$/); if (w) { go({ mode: '3d', scope: 'lakki', open: owner[w[1]] || w[1], group: null }); return walk(/^[A-Z\d]/.test(w[1]) ? w[1] : undefined); }
    const m = h.match(/^(3d|leros)(?:-(.+))?$/);
    if (m) return go({ mode: m[1] === '3d' ? '3d' : 'flat', scope: m[1] === 'leros' || isle.some(p => p.key === m[2]) ? 'leros' : 'lakki', open: m[2] ? owner[m[2]] || m[2] : null, group: null }, /^[A-Z\d]/.test(m[2] || '') ? m[2] : undefined);
    const key = M.places.map(p => p.key).filter(k => h.endsWith('-' + k)).sort((a, b) => b.length - a.length)[0] || null;
    const said = key ? h.slice(0, -key.length - 1) : h, i = YEARS.findIndex(y => y[1].replace(/ /g, '-') === said || String(Math.floor(y[0])) === said);
    go({ mode: 'flat', scope: 'lakki', year: i < 0 ? 5 : i, open: key, group: null });
  }
  addEventListener('hashchange', read); read(); started = true;
})();
