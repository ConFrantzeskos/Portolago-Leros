/* What every page shares: the menu, the switches, the sliders and the view of one picture. */
(() => {
  'use strict';
  const all = (s, at = document) => [...at.querySelectorAll(s)], one = (s, at = document) => at.querySelector(s);

  const top = one('.top'), menu = one('.menu');
  menu?.addEventListener('click', () => { const open = top.classList.toggle('open'); menu.setAttribute('aria-expanded', open); });
  addEventListener('keydown', e => { if (e.key === 'Escape' && top.classList.contains('open')) { top.classList.remove('open'); menu.setAttribute('aria-expanded', false); menu.focus(); } });

  // A switch has one button pressed. What it does depends on where it stands.
  all('.switch').forEach(s => s.addEventListener('click', e => {
    const b = e.target.closest('button');
    if (!b) return;
    all('button', s).forEach(x => x.setAttribute('aria-pressed', x === b));
    if (b.dataset.face) all('figure', s.parentElement).forEach((f, i) => { f.hidden = i !== +b.dataset.face; });
    if ('new' in s.dataset) s.closest('section').classList.toggle('is-then', b.dataset.when === 'then');
    if ('cards' in s.dataset) one('main').classList.toggle('show-was', b.dataset.when === 'was');
  }));

  // One seat, several years
  all('.seat').forEach(s => {
    const views = all('.big', s), mark = one('.mark', s);
    const go = i => { views.forEach((v, n) => { v.classList.toggle('on', n === i); v.tabIndex = n === i ? 0 : -1; }); mark.textContent = views[i].dataset.mark; };
    all('[data-seat]', s).forEach(b => b.addEventListener('click', () => go(+b.dataset.seat)));
    go(views.findIndex(v => v.classList.contains('on')));
  });

  // One picture over another. The guide writes some of them as two plain pictures.
  all('.before').forEach(f => {
    const [a, b] = all('img', f), frame = document.createElement('div'), range = document.createElement('input');
    frame.className = 'pair-frame'; frame.style.aspectRatio = '16/9';
    Object.assign(range, { type: 'range', min: 0, max: 100, value: 50, ariaLabel: `${f.dataset.a} / ${f.dataset.b}` });
    f.prepend(frame);
    const word = t => Object.assign(document.createElement('b'), { textContent: t });
    frame.append(a, b, word(f.dataset.a), word(f.dataset.b), document.createElement('i'), range);
  });
  all('.pair-frame').forEach(f => one('input', f).addEventListener('input', e => f.style.setProperty('--at', e.target.value + '%')));

  // The market ring in four years.
  all('.years').forEach(f => {
    const pics = all('img', f), box = one('.years-pick', f);
    const go = k => { pics.forEach((p, i) => p.classList.toggle('on', i === k)); all('button', box).forEach((b, i) => b.setAttribute('aria-pressed', i === k)); };
    box.replaceChildren(...pics.map((p, i) => {
      const b = document.createElement('button'); b.type = 'button'; b.textContent = p.dataset.year;
      b.append(Object.assign(document.createElement('small'), { textContent: p.dataset.watch }));
      b.addEventListener('click', () => go(i)); return b;
    }));
    go(0);
  });

  // The numbers on the bird's-eye view and its key find each other.
  all('.key li').forEach(li => {
    const n = one('b', li)?.textContent.trim(), dots = all(`.key-map i[data-n="${n}"]`);
    for (const [on, off] of [['mouseenter', 'mouseleave']]) { li.addEventListener(on, () => dots.forEach(d => d.classList.add('on'))); li.addEventListener(off, () => dots.forEach(d => d.classList.remove('on'))); }
  });

  // One picture at full size: a click comes nearer, a drag moves about, the arrows go on to the next picture of the same row.
  const view = one('#view');
  if (view) {
    const img = one('img', view), box = one('.view-pic', view), words = one('p', view), bar = all('.view-bar button', view);
    const bigs = b => all('[data-big]', b.closest('.block,.words,.wall,main') || document).filter(x => x.offsetParent);
    let z = 1, x = 0, y = 0, now = null, row = [];
    const put = () => {
      const w = img.clientWidth, h = img.clientHeight, fit = Math.min(w / (img.naturalWidth || w), h / (img.naturalHeight || h));
      const mx = Math.max(0, (img.naturalWidth * fit * z - w) / 2), my = Math.max(0, (img.naturalHeight * fit * z - h) / 2);
      x = Math.min(mx, Math.max(-mx, x)); y = Math.min(my, Math.max(-my, y));
      img.style.transform = z > 1 ? `translate(${x}px,${y}px) scale(${z})` : ''; box.classList.toggle('near', z > 1);
    };
    const near = (to, cx, cy) => { // the point under the finger stays under it
      to = Math.min(6, Math.max(1, to)); const r = box.getBoundingClientRect(), px = (cx ?? r.x + r.width / 2) - r.x - r.width / 2, py = (cy ?? r.y + r.height / 2) - r.y - r.height / 2;
      x = px - (px - x) * to / z; y = py - (py - y) * to / z; z = to; if (z === 1) x = y = 0; put();
    };
    const show = (src, alt, text) => { z = 1; x = y = 0; img.style.transform = ''; box.classList.remove('near'); img.src = src; img.alt = alt; words.textContent = text; bar[0].hidden = bar[1].hidden = row.length < 2; if (!view.open) view.showModal(); };
    const open = b => { now = b; show(b.dataset.big, one('img', b)?.alt || '', b.closest('figure') && !b.closest('.proof') ? [...one('figcaption', b.closest('figure'))?.childNodes || []].filter(n => !n.classList?.contains('of')).map(n => n.textContent).join(' ').replace(/\s+/g, ' ') : b.dataset.caption || ''); };
    const step = n => { if (row.length > 1) open(row[(row.indexOf(now) + n + row.length) % row.length]); };
    document.addEventListener('click', e => {
      const b = e.target.closest('[data-big]'), a = e.target.closest('.front a[data-plate]');
      if (b) { row = bigs(b); open(b); }
      if (a) { e.preventDefault(); row = []; const then = a.closest('.is-then') && one('.then', a), p = then || one('img', a); show(then ? (then.srcset ? then.srcset.split(', ').pop().split(' ')[0] : then.src) : a.href, p.alt, p.alt); }
    });
    bar.forEach(b => b.addEventListener('click', () => ({ back: () => step(-1), on: () => step(1), in: () => near(z * 1.6), out: () => near(z / 1.6), close: () => view.close() })[b.dataset.do]()));
    view.addEventListener('keydown', e => { const f = { ArrowLeft: () => step(-1), ArrowRight: () => step(1), '+': () => near(z * 1.6), '=': () => near(z * 1.6), '-': () => near(z / 1.6) }[e.key]; if (f) { e.preventDefault(); f(); } });
    box.addEventListener('wheel', e => { e.preventDefault(); near(z * Math.exp(-e.deltaY * .0022), e.clientX, e.clientY); }, { passive: false });
    const down = new Map(); let moved = false, was = null;
    const apart = () => { const [a, b] = [...down.values()]; return Math.hypot(a[0] - b[0], a[1] - b[1]); };
    box.addEventListener('pointerdown', e => { box.setPointerCapture(e.pointerId); if (!down.size) moved = false; down.set(e.pointerId, [e.clientX, e.clientY]); was = down.size === 2 ? { d: apart(), z } : { at: [e.clientX, e.clientY], x, y }; });
    box.addEventListener('pointermove', e => {
      if (!down.has(e.pointerId)) return; down.set(e.pointerId, [e.clientX, e.clientY]);
      if (down.size === 2 && was.d) { moved = true; const p = [...down.values()]; near(was.z * apart() / was.d, (p[0][0] + p[1][0]) / 2, (p[0][1] + p[1][1]) / 2); return; }
      if (!was.at) return; const dx = e.clientX - was.at[0], dy = e.clientY - was.at[1]; if (Math.hypot(dx, dy) > 6) moved = true;
      if (moved && z > 1) { x = was.x + dx; y = was.y + dy; put(); }
    });
    const up = e => {
      if (!down.delete(e.pointerId) || down.size) { was = {}; return; }
      if (e.type === 'pointercancel') return;
      const dx = was.at ? e.clientX - was.at[0] : 0;
      if (moved) { if (z === 1 && Math.abs(dx) > 60) step(dx < 0 ? 1 : -1); return; }
      const w = img.clientWidth, h = img.clientHeight, fit = Math.min(w / img.naturalWidth, h / img.naturalHeight), r = box.getBoundingClientRect();
      const off = Math.abs(e.clientX - r.x - r.width / 2) > img.naturalWidth * fit / 2 || Math.abs(e.clientY - r.y - r.height / 2) > img.naturalHeight * fit / 2;
      if (z === 1 && off) view.close(); else near(z > 1 ? 1 : Math.max(2.4, Math.min(4, 1 / fit)), e.clientX, e.clientY);
    };
    box.addEventListener('pointerup', up); box.addEventListener('pointercancel', up);
    view.addEventListener('close', () => { img.removeAttribute('src'); down.clear(); });
  }

  if (document.body.classList.contains('essay') && location.hash === '#play') one('#play')?.focus();

  // The index of buildings: by place, architect and what is left. The choice stays in the address.
  const picks = one('[data-picks]');
  if (picks) {
    const chosen = all('[data-pick]', picks), said = one('output', picks), from = new URLSearchParams(location.search);
    const show = () => {
      let n = 0;
      all('.cards>li').forEach(li => {
        li.hidden = !chosen.every(s => !s.value || (li.dataset[s.dataset.pick] || '').split(' ').includes(s.value));
        n += !li.hidden;
      });
      all('main>.block').forEach(b => { b.hidden = !one('.cards>li:not([hidden])', b); });
      document.body.classList.toggle('picked', chosen.some(s => s.value));
      said.textContent = n === 1 ? '1 building' : `${n} buildings`;
      const q = new URLSearchParams(chosen.filter(s => s.value).map(s => [s.dataset.pick, s.value])).toString();
      history.replaceState(null, '', location.pathname + (q ? '?' + q : '') + location.hash);
    };
    chosen.forEach(s => { const v = from.get(s.dataset.pick); if (v && [...s.options].some(o => o.value === v)) s.value = v; s.addEventListener('change', show); });
    picks.addEventListener('submit', e => e.preventDefault());
    show();
  }

  // The archive, one building at a time.
  const sieve = one('[data-sieve]');
  if (sieve) {
    const pick = one('select', sieve), said = one('output', sieve), first = new URLSearchParams(location.search).get('building');
    if ([...pick.options].some(o => o.value === first)) pick.value = first;
    // Without a building chosen each row begins short.
    all('.masonry').forEach(m => {
      const k = m.children.length; if (k < 16) return;
      const b = Object.assign(document.createElement('button'), { type: 'button', textContent: `All ${k} pictures` }), p = document.createElement('p');
      p.className = 'go'; p.append(b); m.after(p); m.classList.add('short'); b.addEventListener('click', () => { m.classList.remove('short'); p.remove(); });
    });
    const show = () => {
      let n = 0;
      all('.masonry>figure').forEach(f => { f.hidden = !!pick.value && !(f.dataset.of || '').split(' ').includes(pick.value); n += !f.hidden; });
      all('main>.block').forEach(b => { b.hidden = !!pick.value && !one('.masonry>figure:not([hidden])', b); });
      one('main').classList.toggle('one-building', !!pick.value);
      said.textContent = n === 1 ? '1 picture' : `${n} pictures`;
      history.replaceState(null, '', location.pathname + (pick.value ? '?building=' + pick.value : '') + location.hash);
    };
    pick.addEventListener('change', show); sieve.addEventListener('submit', e => e.preventDefault()); show();
  }
})();
