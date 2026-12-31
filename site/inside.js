/* On foot in one building: walk.html#market */
(async () => {
  const { walks, words } = JSON.parse(document.getElementById('walks').textContent), stage = document.getElementById('stage'), wait = document.getElementById('model-wait');
  const bar = document.querySelector('.onfoot-bar'), key = location.hash.slice(1), it = walks.find(w => w.key === key) || walks[0], page = `buildings/${it.key}.html`;
  const h = bar.querySelector('h1'), a = document.createElement('a'); a.href = page; a.textContent = it.name; h.append(a);
  try {
    const { open } = await import('./inside-3d.js');
    const model = await open({ stage, file: matchMedia('(pointer: coarse)').matches ? it.phone : it.file, start: it.start, stops: it.stops, sun: it.sun, strength: it.strength, exposure: it.exposure, words: { ...words, leave: words.leave }, onLeave: () => { location.href = page; },
      onProgress: n => { wait.textContent = `${words.wait}, ${(n / 1e6).toFixed(1)} MB`; } });
    wait.hidden = true; window.inside = model;
    it.stops.forEach((s, i) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = s.name; b.addEventListener('click', () => model.go(i + 1)); bar.querySelector('.stops').append(b); });
  } catch (e) { console.error(e); wait.textContent = words.failed; }
})();
