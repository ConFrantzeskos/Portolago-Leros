/* All the parts of the site and how far each has come. */
(() => {
  const el = (n, a = {}, t) => { const e = document.createElement(n); for (const k in a) e.setAttribute(k, a[k]); if (t != null) e.textContent = t; return e; };
  const NAME = { open: 'Open', progress: 'In progress', soon: 'Coming soon' }, R = window.ROOMS.rooms, box = document.getElementById('rooms');
  const n = s => R.filter(r => r[3] === s).length;
  document.getElementById('count').textContent = `${n('open')} open, ${n('progress')} in progress, ${n('soon')} coming soon`;
  [...new Set(R.map(r => r[0]))].forEach(g => {
    const s = el('section'), ol = el('ol'); s.append(el('h2', {}, g), ol);
    R.filter(r => r[0] === g).forEach(([, title, what, state, link, have, missing]) => {
      const li = el('li', { class: state }), h = el('h3'), out = /^http/.test(link);
      h.append(link ? el('a', out ? { href: link, target: '_blank', rel: 'noopener' } : { href: link }, title) : title);
      const d = el('dl'); if (have) d.append(el('dt', {}, 'We have'), el('dd', {}, have)); if (missing) d.append(el('dt', {}, 'Still missing'), el('dd', {}, missing));
      li.append(el('span', { class: 'state' }, NAME[state]), h, el('p', {}, what), d); ol.append(li);
    });
    box.append(s);
  });
})();
