/* The library: every work and every record, searched on the reader's own machine. */
(() => {
  const L = window.LIBRARY, $ = i => document.getElementById(i), STEP = 60;
  const el = (n, a = {}, t) => { const e = document.createElement(n); for (const k in a) e.setAttribute(k, a[k]); if (t != null) e.textContent = t; return e; };
  const NAMES = { en: 'English', it: 'Italian', el: 'Greek', de: 'German', nl: 'Dutch', fr: 'French', es: 'Spanish', pl: 'Polish', tr: 'Turkish', ru: 'Russian', pt: 'Portuguese', sv: 'Swedish', fi: 'Finnish', da: 'Danish', ro: 'Romanian', ar: 'Arabic' };
  const STATE = { read: 'Read', part: 'Read in part', book: 'No copy online', closed: 'Closed to us' };
  const flat = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/ς/g, 'σ');
  const works = L.works.map(w => ({ who: w[0], year: w[1], title: w[2], place: w[3], lang: w[4], about: w[5], pages: w[6], url: w[7], state: w[8], text: flat(w.slice(0, 7).join(' ')) }));
  const records = L.records.map(r => ({ id: r[0], kind: r[1], title: r[2], about: r[3], date: r[4], who: r[5], url: r[6], year: (r[4].match(/1[89]\d\d|20[0-2]\d/) || [''])[0], text: flat(r.slice(0, 6).join(' ')) }));
  let decade = '', shown = STEP;
  const option = (s, v, t) => s.append(el('option', { value: v }, t));
  const tally = (list, k) => Object.entries(list.reduce((a, x) => ((k === 'lang' ? x.lang.split(' ') : [x[k]]).filter(Boolean).forEach(v => { a[v] = (a[v] || 0) + 1; }), a), {})).sort((a, b) => b[1] - a[1]);
  option($('lang'), '', 'any'); tally(works, 'lang').filter(([k]) => NAMES[k]).forEach(([k]) => option($('lang'), k, NAMES[k]));
  option($('kind'), '', 'any'); tally(records, 'kind').forEach(([k]) => option($('kind'), k, k[0].toUpperCase() + k.slice(1)));

  // The bars, and the same twelve decades as a list for narrow screens. Made once, so that the keyboard keeps its place.
  const pick = d => { decade = d; shown = STEP; draw(); };
  option($('decade'), '', 'any');
  const tens = Array.from({ length: 12 }, (_, k) => {
    const d = String(191 + k), b = el('button', { type: 'button' }), i = el('i'), o = el('option', { value: d });
    b.append(i, el('span', {}, `${d}0s`)); b.addEventListener('click', () => pick(decade === d ? '' : d));
    $('decades').append(b); $('decade').append(o); return { d, b, i, o };
  });
  $('decade').addEventListener('change', () => pick($('decade').value));

  function match(any) {
    const w = $('set').value === 'works', q = flat($('q').value).split(/\s+/).filter(Boolean);
    return (w ? works : records).filter(x => q.every(t => x.text.includes(t)) && (any || !decade || x.year.slice(0, 3) === decade) &&
      (w ? (!$('lang').value || x.lang.split(' ').includes($('lang').value)) && (!$('state').value || x.state === $('state').value) : (!$('kind').value || x.kind === $('kind').value)));
  }
  function bars() {
    const n = {}; match(true).forEach(x => { const d = x.year.slice(0, 3); if (d >= '191') n[d] = (n[d] || 0) + 1; });
    const top = Math.max(1, ...Object.values(n));
    tens.forEach(({ d, b, i, o }) => {
      const c = n[d] || 0;
      b.setAttribute('aria-pressed', d === decade); b.setAttribute('aria-label', `${d}0s, ${c}`); b.title = `${d}0s: ${c}`;
      i.style.height = `${c ? Math.max(2, 66 * c / top) : 0}px`; o.textContent = `${d}0s (${c})`;
    });
    $('decade').value = decade;
  }
  function draw() {
    const w = $('set').value === 'works', all = match(false), list = $('list');
    $('lang-label').hidden = $('state-label').hidden = !w; $('kind-label').hidden = w;
    $('count').textContent = `${all.length.toLocaleString('en')} of ${(w ? works : records).length.toLocaleString('en')}`;
    list.replaceChildren();
    all.slice(0, shown).forEach(x => {
      const li = el('li'), b = el('b'), mid = el('div');
      b.append(x.url ? el('a', { href: x.url, target: '_blank', rel: 'noopener' }, x.title || x.about) : (x.title || x.about));
      if (x.lang && !x.lang.includes(' ')) b.lang = x.lang;
      mid.append(b, el('br'), el('span', {}, w ? [x.who, x.place].filter(s => s && s !== '?').join(' · ') : [x.id, x.who].filter(Boolean).join(' · ')));
      li.append(el('time', {}, x.year || '–'), mid, el('span', {}, [x.about !== x.title && x.about, x.pages && x.pages !== '?' && x.pages].filter(Boolean).join('. ')), el('span', {}, w ? STATE[x.state] : x.kind[0].toUpperCase() + x.kind.slice(1)));
      list.append(li);
    });
    $('more').hidden = all.length <= shown; bars();
  }
  let wait; $('q').addEventListener('input', () => { clearTimeout(wait); wait = setTimeout(() => { shown = STEP; draw(); }, 120); });
  ['set', 'lang', 'state', 'kind'].forEach(i => $(i).addEventListener('change', () => { shown = STEP; if (i === 'set') decade = ''; draw(); }));
  $('more').addEventListener('click', () => { shown += STEP * 2; draw(); });
  draw();
})();
