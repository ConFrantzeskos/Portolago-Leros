/* The town by year. #1936 opens a year, #1936-market a building in it. */
(() => {
  const T = window.TOWN, $ = i => document.getElementById(i), NS = 'http://www.w3.org/2000/svg';
  const YEARS = [[1912, '1912'], [1932, '1932'], [1933, '1933'], [1935, '1935'], [1936, '1936'], [1938, '21 April 1938'], [1938.8, 'October 1938'],
    [1939, '1939'], [1940, '1940'], [1943.9, 'End of 1943'], [2026, 'Today']];
  const STAGES = [['place', 'Its place on the ground'], ['shell', 'Walls and roof'], ['rooms', 'Rooms'], ['photographs', 'Colour pictures'], ['walk', 'Walk-through film']];
  let year = 5, open = null;
  const el = (n, a = {}, t) => { const e = document.createElement(n); for (const k in a) e.setAttribute(k, a[k]); if (t != null) e.textContent = t; return e; };
  const svg = (n, a) => { const e = document.createElementNS(NS, n); for (const k in a) e.setAttribute(k, a[k]); return e; };
  const place = Object.fromEntries(T.places.map(p => [p.key, p]));

  const map = $('map');
  map.append(svg('rect', { x: -400, y: -400, width: 2000, height: 1700, class: 'm-water' }));
  const group = (html, c, id) => { const g = svg('g', { class: c }); if (id) g.id = id; g.innerHTML = html; map.append(g); return g; };
  const old = svg('path', { d: T.base.before, class: 'm-land' }), after = group(T.base.land, 'm-land');
  after.append(svg('rect', { x: -400, y: -900, width: 2000, height: 950 })); map.insertBefore(old, after);
  const now = group(`<g class="m-streets">${T.base.streets}</g><g class="m-roofs">${T.base.roofs}</g>`, '');
  const kerbs = svg('g', {}); T.kerbs.forEach(d => kerbs.append(svg('path', { d, class: 'kerb' }))); map.append(kerbs);
  const wall = svg('g', {}); T.wall.forEach(d => wall.append(svg('path', { d, class: 'wall' }))); map.append(wall);
  const parts = T.parts.map(p => {
    const e = svg('path', { d: p.d, class: 'b', tabindex: 0, role: 'button', 'aria-label': `${place[p.site].en}. ${p.how}` });
    e.append(Object.assign(svg('title', {}), { textContent: place[p.site].en }));
    e.addEventListener('click', () => go(year, p.site));
    e.addEventListener('keydown', k => { if (k.key === 'Enter' || k.key === ' ') { k.preventDefault(); go(year, p.site); } });
    map.append(e); return { ...p, e };
  });
  const bay = svg('text', { x: 690, y: 540, class: 'bay', 'text-anchor': 'middle' }); bay.textContent = 'Lakki Bay'; map.append(bay);

  YEARS.forEach(([, name], i) => {
    const li = el('li'), b = el('button', { type: 'button' }, name);
    b.addEventListener('click', () => go(i, open)); li.append(b); $('years').append(li);
  });
  $('now').addEventListener('change', draw);

  const stands = (p, y) => p.from <= y && !(p.to && p.to < y);

  function draw() {
    const y = YEARS[year][0], before = year ? YEARS[year - 1][0] : 0;
    document.querySelectorAll('#years button').forEach((b, i) => b.setAttribute('aria-pressed', i === year));
    $('when').textContent = y === 2026 ? 'today' : (y === 1938 ? 'on ' : year === 9 ? 'at the ' : 'in ') + YEARS[year][1].replace('End', 'end');
    now.style.display = y === 2026 || $('now').checked ? '' : 'none';
    old.style.display = y === 2026 ? 'none' : ''; after.style.display = y === 2026 ? '' : 'none';
    kerbs.style.display = y >= 1935 && y !== 2026 ? '' : 'none';
    wall.style.display = y >= 1935 ? '' : 'none';
    let n = 0;
    parts.forEach(p => {
      const s = stands(p, y), gone = p.to && p.to < y;
      if (s) n++;
      p.e.setAttribute('class', 'b' + (gone ? ' gone' : !s ? ' not' : p.from > before && year ? (p.sure === 'dated' ? ' new' : ' open') : p.sure === 'year open' ? ' open' : '') + (p.site === open ? ' on' : ''));
      p.e.setAttribute('tabindex', s || gone ? 0 : -1);
    });
    $('count').textContent = `${n} of the ${parts.length} buildings in the model are standing`;
    sheet(y);
  }

  function sheet(y) {
    const s = $('sheet'); s.replaceChildren();
    if (!open) {
      s.append(el('h2', {}, y === 2026 ? 'Every building' : 'Standing now'));
      const ul = el('ul', { class: 'all' });
      T.places.map(p => [p, parts.filter(q => q.site === p.key)]).filter(([, q]) => q.some(r => stands(r, y)))
        .sort((a, b) => Math.max(...b[1].filter(r => r.from <= y).map(r => r.from)) - Math.max(...a[1].filter(r => r.from <= y).map(r => r.from)))
        .forEach(([p, q]) => { const li = el('li'), b = el('button', { type: 'button' }, p.en); b.append(el('small', {}, q[0].how.split(';')[0])); b.addEventListener('click', () => go(year, p.key)); li.append(b); ul.append(li); });
      s.append(ul);
      const never = T.places.filter(p => !parts.some(q => q.site === p.key));
      s.append(el('h3', {}, 'Drawn and never built'));
      const nl = el('ul', { class: 'all' });
      never.forEach(p => { const li = el('li'), b = el('button', { type: 'button' }, p.en); b.append(el('small', {}, p.dates)); b.addEventListener('click', () => go(year, p.key)); li.append(b); nl.append(li); });
      s.append(nl);
      return;
    }
    const p = place[open], q = parts.filter(r => r.site === open);
    const back = el('button', { type: 'button', class: 'small' }, '← All buildings'); back.addEventListener('click', () => go(year, null));
    s.append(back, el('h2', { lang: 'it' }, p.it), el('p', {}, p.en));
    const f = el('dl', { class: 'facts' }), row = (a, b) => b && f.append(el('dt', {}, a), el('dd', {}, b));
    row('Architect', p.architect); row('Dates', p.dates);
    [...new Set(q.map(r => r.how))].forEach((h, i) => row(i ? '' : 'Built', h));
    row('Rests on', p.rests); row('Today', p.today); s.append(f);
    const t = el('div', { class: 'prose' }); p.text.forEach(x => t.append(el('p', {}, x))); s.append(t);
    p.pictures.forEach(([file, cap, src]) => { const g = el('figure'), i = el('img', { src: `archive/${file}`, alt: cap, loading: 'lazy' }); g.append(i, el('figcaption', {}, `${cap.replace(/\.$/, '')}. ${src}`)); s.append(g); });
    s.append(el('h3', {}, 'The model'));
    const st = el('ul', { class: 'stages', style: 'list-style:none;padding:0' });
    STAGES.forEach(([k, n]) => { const li = el('li', {}, n), ok = p.passed.includes(k); li.append(ok ? el('b', {}, 'Passed by a second reader') : el('span', { class: 'soon' }, 'Coming soon')); st.append(li); });
    s.append(st);
    if (p.sources && p.sources.length) { s.append(el('h3', {}, 'Sources')); const u = el('ul'); p.sources.forEach(x => { const li = el('li'); li.append(x.url ? el('a', { href: x.url, target: '_blank', rel: 'noopener' }, x.text) : x.text); u.append(li); }); s.append(u); }
  }

  function go(y, b) {
    const moved = b !== open; year = y; open = b;
    history.replaceState(null, '', '#' + YEARS[y][1].replace(/ /g, '-') + (b ? '-' + b : ''));
    draw();
    if (moved && b && innerWidth <= 900) $('sheet').scrollIntoView({ block: 'start' });
  }
  const h = decodeURIComponent(location.hash.slice(1)), b = T.places.map(p => p.key).find(k => h.endsWith('-' + k)) || null;
  const i = YEARS.findIndex(y => y[1].replace(/ /g, '-') === (b ? h.slice(0, -b.length - 1) : h));
  go(i < 0 ? 5 : i, b);
})();
