const movie = document.querySelector('video');
if (movie) {
  const start = Number(new URLSearchParams(location.search).get('t'));
  if (start > 0 && start < 120) {
    const setStart = () => { movie.currentTime = start; };
    if (movie.readyState >= 1) setStart();
    else movie.addEventListener('loadedmetadata', setStart, {once:true});
  }
  for (const a of document.querySelectorAll('[data-seconds]')) {
    a.addEventListener('click', event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      movie.currentTime = Number(a.dataset.seconds);
      history.replaceState(null, '', a.href);
      movie.scrollIntoView({block:'center'});
      movie.focus({preventScroll:true});
      movie.play().catch(() => movie.focus({preventScroll:true}));
    });
  }
}
const filter = document.querySelector('#source-filter');
if (filter) {
  const items = Array.from(document.querySelectorAll('.refs li'));
  const fold = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
  const labels = items.map(row => fold(row.textContent + ' ' + row.closest('section').querySelector('h2').textContent));
  const update = () => {
    const query = fold(filter.value).trim().split(/\s+/);
    let count = 0;
    items.forEach((row, i) => {
      const label = labels[i];
      row.hidden = !query.every(word => label.includes(word));
      if (!row.hidden) ++count;
    });
    document.querySelectorAll('#results section').forEach(section => {
      section.hidden = !section.querySelector('li:not([hidden])');
    });
    document.getElementById('total').textContent = count ? count + ' of ' + items.length + ' entries' : 'No matches. Try a shorter name, a year or a different spelling.';
  };
  filter.addEventListener('input',update);
  update();
}
