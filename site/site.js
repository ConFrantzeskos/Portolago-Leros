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

  const view = one('#view');
  if (view) {
    const img = one('img', view), words = one('p', view);
    const show = (src, alt, text) => { img.src = src; img.alt = alt; words.textContent = text; view.showModal(); };
    document.addEventListener('click', e => {
      const b = e.target.closest('[data-big]'), a = e.target.closest('.front a[data-plate]');
      if (b) show(b.dataset.big, one('img', b)?.alt || '', b.closest('figure') && !b.closest('.proof') ? (one('figcaption', b.closest('figure'))?.innerText || '').replace(/\s+/g, ' ') : b.dataset.caption || '');
      if (a) { e.preventDefault(); const then = a.closest('.is-then') && one('.then', a), p = then || one('img', a); show(then ? (then.srcset ? then.srcset.split(', ').pop().split(' ')[0] : then.src) : a.href, p.alt, p.alt); }
    });
    view.addEventListener('click', () => view.close());
    view.addEventListener('close', () => img.removeAttribute('src'));
  }

  if (document.body.classList.contains('essay') && location.hash === '#play') one('#play')?.focus();
})();
