// Evaluate on a disposable map.html#walk-market preview once lerosModel is ready.
// Advance the real walker synchronously. Leave before returning to the browser clock.
(() => {
  const model = window.lerosModel, walk = model.walker, rows = [];
  const key = (code, pressed) => document.dispatchEvent(new KeyboardEvent(pressed ? 'keydown' : 'keyup', {code, bubbles: true}));
  const climb = pressed => { key('KeyE', pressed); key('ShiftLeft', pressed); };
  for (const fps of [20, 30, 60]) for (const seconds of [3, 4, 5, 6]) {
    walk.leave();
    try {
      const start = model.walk('16', false);
      if (!start.standing) throw Error('No market starting point');
      const ground = start.feet[1];
      let time = performance.now();
      const tick = () => walk.step(time += 1000 / fps);
      walk.toggle();
      climb(true);
      for (let i = 0; i < fps * seconds; i++) tick();
      climb(false);
      if (walk.feet[1] - ground < 10) throw Error('Climb failed');
      walk.toggle();
      if (walk.flying) throw Error('Cannot land');
      let drift = 0;
      for (let i = 0; i < fps; i++) {
        tick();
        drift = Math.max(drift, Math.abs(walk.feet[1] - ground));
      }
      rows.push({fps, seconds, drift});
    } finally {
      climb(false);
      walk.leave();
    }
  }
  if (rows.some(r => r.drift > 0.01)) throw Error('Bounced after landing ' + JSON.stringify(rows));
  return rows;
})()
