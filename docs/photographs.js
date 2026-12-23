// All sources are present in the HTML. No calls to a map or imagery service.
(() => {
  const byId = id => document.getElementById(id);
  const map = byId('shore'), select = byId('subject'), zoom = byId('closer');
  const pins = Array.from(map.querySelectorAll('[data-pin]'));
  const panels = document.querySelectorAll('[data-panel]');
  const full = map.getAttribute('viewBox');
  let close = false;
  function show(key) {
    const pin = pins.find(p => p.dataset.pin === key);
    if (!pin) return;
    select.value = key;
    for (const p of pins) p.setAttribute('aria-pressed', String(p === pin));
    for (const panel of panels) {
      panel.hidden = panel.dataset.panel !== key;
      if (!panel.hidden) panel.querySelector('ul').scrollTop = 0;
    }
    const { e, f } = pin.transform.baseVal.getItem(0).matrix;
    // These are the initial panorama bearings. Several views share one station.
    const rays = byId('rays');
    rays.replaceChildren();
    const ns = 'http://www.w3.org/2000/svg';
    for (const li of document.querySelectorAll('[data-panel]:not([hidden]) li[data-x]:not([data-x=""])')) {
      const x = Number(li.dataset.x) - 2048, y = -Number(li.dataset.y) - 3518;
      const g = document.createElementNS(ns, 'g');
      g.setAttribute('transform', 'translate(' + x + ' ' + y + ') rotate(' + li.dataset.angle + ')');
      const path = document.createElementNS(ns, 'path'), dot = document.createElementNS(ns, 'circle');
      path.setAttribute('d', 'M0,0V-24 M-4,-18L0,-24 4,-18');
      dot.setAttribute('r', '3.3');
      g.append(path, dot);
      rays.append(g);
    }
    const x = Math.min(744, Math.max(175, e - 162));
    const y = Math.min(456, Math.max(0, f - 125));
    map.setAttribute('viewBox', close ? [x, y, 324, 250].join(' ') : full);
    zoom.textContent = close ? 'Whole district' : 'Zoom to subject';
    zoom.setAttribute('aria-pressed', String(close));
  }
  for (const pin of pins) {
    pin.addEventListener('click', () => show(pin.dataset.pin));
    pin.addEventListener('keydown', ev => {
      if (ev.key === ' ' || ev.key === 'Enter') {
        ev.preventDefault();
        show(pin.dataset.pin);
      }
    });
  }
  select.addEventListener('change', () => show(select.value));
  zoom.addEventListener('click', () => {
    close = !close;
    show(select.value);
  });
  for (const [id, cls, inverse] of [
    ['past', 'hide-past', true], ['modern', 'hide-today', true],
    ['offsets', 'show-offsets', false]
  ]) {
    const control = byId(id);
    const apply = () => map.classList.toggle(cls, control.checked !== inverse);
    control.addEventListener('change', apply);
    apply();
  }
  function fromHash() {
    const key = location.hash.match(/^#(?:site|photo)-([A-Z0-9]+)$/)?.[1];
    if (key) show(key);
    if (location.hash.startsWith('#photo-')) byId('survey').scrollIntoView();
  }
  byId('photo-tools').hidden = false;
  byId('choose-subject').hidden = false;
  show('D3');
  fromHash();
  window.addEventListener('hashchange', fromHash);
})();
