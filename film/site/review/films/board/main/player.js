const byId = id => document.getElementById(id)
const two = n => String(n).padStart(2, '0')
const clock = frame => two(Math.floor(frame / 1440)) + ':' + two(Math.floor(frame / 24) % 60)
const cuts = [], tabs = []
const play = byId('play'), position = byId('position'), choose = byId('choose')
let duration = 0, current = -1, start = 0, active = false, offset = 0, request
acts.forEach((act, a) => {
  const first = duration
  const tab = document.createElement('button')
  tab.innerHTML = act.numeral + '<span> &nbsp; ' + act.title + '</span><time>' + clock(first) + '</time>'
  tab.setAttribute('aria-label', act.numeral + ' · ' + act.title)
  tab.onclick = () => seek(first)
  document.querySelector('nav').append(tab)
  tabs.push(tab)
  const group = document.createElement('optgroup')
  group.label = act.numeral + ' · ' + act.title
  choose.append(group)
  for (const shot of act.shots) {
    const index = cuts.length
    cuts.push({...shot, a, start:duration})
    group.append(new Option(two(index + 1) + '  ' + shot.title, index))
    duration += shot.frames
  }
})
position.max = duration
byId('total').textContent = clock(duration)
const preload = new Image()
const chart = PortolagoChart.create(byId('passage'))
let lastLook = -1
function passage(shot, frame) {
  const f = Math.min(1, (frame-shot.start)/(shot.frames-1))
  chart.seek(f)
  byId('plate').href = new URL('index.html?t='+f.toFixed(5),PortolagoChart.root).href
  const index = PortolagoChart.look(f)
  if (index===lastLook) return
  lastLook=index
  const [heading,text] = PortolagoChart.scenes[index]
  byId('day').textContent = 'Leros'
  byId('title').textContent = heading
  byId('meta').textContent = 'Chart  ·  '+(index+1)+' of 3  ·  '+(shot.frames/24)+' s'
  byId('move').textContent = text
  byId('gap').textContent = [
    'Sea lanes are indicative. The Dardanelles open the way to the Black Sea. Port Said is at the mouth of the Suez Canal.',
    'The nearest Turkish coast lies 34 km from the bay.',
    'Watch the spit just off the southern head.',
  ][index]
}
function paint(frame) {
  const i = cuts.findIndex(c => frame < c.start + c.frames)
  const index = i < 0 ? cuts.length - 1 : i
  position.value = frame
  byId('now').textContent = clock(frame)
  if (index === current) {
    if (cuts[index].chart) passage(cuts[index], frame)
    return
  }
  current = index
  const shot = cuts[index], act = acts[shot.a]
  lastLook = -1
  document.querySelector('main').classList.toggle('chart', !!shot.chart)
  byId('passage').hidden = !shot.chart
  byId('frame').hidden = !!shot.chart
  byId('plate').title = shot.chart ? 'Open this view on the chart' : 'Open the model study'
  choose.value = index
  byId('marker').href = '#' + (index + 1)
  byId('marker').textContent = 'Shot ' + two(index + 1) + ' ↗'
  tabs.forEach((t, a) => t.setAttribute('aria-current', String(a === shot.a)))
  byId('frame').src = byId('plate').href = shot.src
  byId('frame').alt = 'Model study for ' + shot.title + (shot.gap ? '. ' + shot.gap : '')
  byId('day').textContent = act.period
  byId('title').textContent = shot.title
  byId('meta').textContent = shot.hour + '  ·  ' + shot.lens + ' mm  ·  Eye ' + shot.eye + '  ·  ' + shot.frames / 24 + ' s'
  byId('move').textContent = shot.move
  byId('sound').textContent = shot.sound
  byId('gap').textContent = shot.gap ? 'Study only  ·  ' + shot.gap : ''
  if (shot.chart) passage(shot, frame)
  if (cuts[index+1]) preload.src = cuts[index+1].src
}
function tick() {
  const f = Math.min(duration, Math.floor(offset + (performance.now() - start) * .024 * Number(byId('speed').value)))
  paint(f)
  if (f === duration) seek(duration, false)
  else request = requestAnimationFrame(tick)
}
function seek(frame, run = active) {
  cancelAnimationFrame(request)
  offset = frame
  start = performance.now()
  active = run && frame < duration
  paint(frame)
  play.textContent = active ? 'Pause' : frame === duration ? 'Replay' : 'Play'
  if (active) request = requestAnimationFrame(tick)
}
function skip(delta) {
  seek(cuts[Math.max(0, Math.min(cuts.length-1, current+delta))].start)
}
play.onclick = () => seek(+position.value === duration ? 0 : +position.value, !active)
byId('prev').onclick = () => skip(-1)
byId('next').onclick = () => skip(1)
choose.onchange = () => seek(cuts[+choose.value].start)
position.oninput = () => seek(+position.value)
byId('speed').onchange = () => seek(+position.value)
document.addEventListener('keydown', e => {
  if (e.altKey || e.ctrlKey || e.metaKey || e.target.matches('select,input')) return
  if (e.code === 'Space' && !e.target.matches('button')) play.click()
  else if (e.key === 'ArrowLeft') skip(-1)
  else if (e.key === 'ArrowRight') skip(1)
  else return
  e.preventDefault()
})
document.addEventListener('visibilitychange', () => {
  if (document.hidden && active) seek(+position.value, false)
})
function openMarker() {
  const shot = cuts[Number(location.hash.slice(1)) - 1]
  seek(shot ? shot.start : 0, false)
}
window.addEventListener('hashchange', openMarker)
openMarker()
