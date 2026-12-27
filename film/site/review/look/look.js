'use strict'

const by = id => document.getElementById(id)
const frame = by('frame'), photo = by('image'), ring = by('locator')
const picker = by('picker'), filter = by('filter'), sizes = document.querySelectorAll('[data-size]')
let list = readings, current, marks = [], selected = -1
let zoom = 0, focus = [.5, .5], box, drag

// Work in fractions of the uncropped original at all magnifications.
const clamp = (n, lo, hi) => Math.min(hi, Math.max(lo, n))
function place() {
  if (!photo.complete || !photo.naturalWidth) return
  const w = frame.clientWidth, h = frame.clientHeight
  const factor = zoom || Math.min(w / photo.naturalWidth, h / photo.naturalHeight)
  const width = photo.naturalWidth * factor, height = photo.naturalHeight * factor
  const offset = (size, viewport, centre) => size <= viewport ? (viewport - size) / 2 :
    clamp(viewport / 2 - centre * size, viewport - size, 0)
  const x = Math.round(offset(width, w, focus[0])), y = Math.round(offset(height, h, focus[1]))
  box = { x, y, width, height }
  Object.assign(photo.style, {left:x+'px',top:y+'px',width:width+'px',height:height+'px'})
  const mark = marks[selected]
  ring.hidden = !mark
  if (mark) {
    ring.style.left = (x + width * mark[0]) + 'px'
    ring.style.top = (y + height * mark[1]) + 'px'
  }
}
function size(n, pos = focus, mark = selected) {
  zoom = n
  focus = pos
  selected = mark
  frame.classList.toggle('zoom', !!zoom)
  for (const b of sizes) b.setAttribute('aria-pressed', +b.dataset.size === zoom)
  document.querySelectorAll('.pin').forEach((b, i) => {
    if (i === selected) b.setAttribute('aria-current', 'true')
    else b.removeAttribute('aria-current')
  })
  by('index').textContent = selected < 0 ? (marks.length === 1 ? '1 detail' : marks.length + ' details') :
    (selected + 1) + ' / ' + marks.length
  by('point').textContent = selected < 0 ? 'Show detail' : marks.length === 1 ? 'Whole picture' : 'Next detail'
  by('hint').textContent = zoom ? 'Drag to inspect · Esc to fit' : 'Click to enlarge'
  place()
}
const fit = () => size(0, [.5, .5], -1)
function detail(i) {
  size(2, marks[i], i)
  if (frame.getBoundingClientRect().top < 8) frame.scrollIntoView({block:'center'})
}
by('point').onclick = () => {
  if (!marks.length) return
  if (marks.length === 1 && selected === 0) fit()
  else detail((selected + 1) % marks.length)
}
for (const b of sizes) b.onclick = () => +b.dataset.size ? size(+b.dataset.size) : fit()
photo.onload = place
new ResizeObserver(place).observe(frame)

frame.onpointerdown = e => {
  if (!box || !e.isPrimary || e.button) return
  frame.setPointerCapture(e.pointerId)
  drag = { id:e.pointerId, x:e.clientX, y:e.clientY, box, moved:false }
}
frame.onpointermove = e => {
  if (!drag || e.pointerId !== drag.id) return
  const dx = e.clientX - drag.x, dy = e.clientY - drag.y
  if (Math.hypot(dx, dy) > 4) drag.moved = true
  if (!drag.moved || !zoom) return
  const b = drag.box
  focus = [clamp((frame.clientWidth/2-b.x-dx)/b.width,0,1),clamp((frame.clientHeight/2-b.y-dy)/b.height,0,1)]
  place()
}
frame.onpointercancel = () => { drag = null }
frame.onpointerup = e => {
  if (!drag || drag.id !== e.pointerId) return
  const click = !drag.moved
  drag = null
  if (!click) return
  const r = photo.getBoundingClientRect()
  if (zoom) fit()
  else size(2,[clamp((e.clientX-r.x)/r.width,0,1),clamp((e.clientY-r.y)/r.height,0,1)],-1)
}

function finding(what) {
  const text = by('finding')
  text.replaceChildren()
  marks = []
  let end = 0
  for (const m of what.matchAll(/(\(?)((?:0?|1)\.\d+),\s*((?:0?|1)\.\d+)(\)?)/g)) {
    const i = marks.length
    marks.push([+m[2], +m[3]])
    text.append(what.slice(end,m.index))
    const button = document.createElement('button')
    button.className = 'pin'
    button.textContent = m[1] + m[2] + ', ' + m[3] + m[4]
    button.title = 'Inspect at 2×'
    button.setAttribute('aria-label','Detail ' + (i+1) + ' at ' + (+m[2]*100).toFixed(1) + '% across, ' + (+m[3]*100).toFixed(1) + '% down')
    button.onclick = () => detail(i)
    text.append(button)
    end = m.index + m[0].length
  }
  text.append(what.slice(end))
  by('inspect').hidden = !marks.length
}

function reference(text) {
  const el = by('source')
  el.replaceChildren()
  let end = 0, which = 0
  for (const m of text.matchAll(/https:\/\/[^\s]+|film\/site\/archive\/[\w.-]+/g)) {
    const url = m[0]
    const local = url.startsWith('film/site/')
    const a = document.createElement('a')
    a.href = local ? '../../' + url.slice('film/site/'.length) : url
    a.rel = 'noreferrer noopener'
    a.target = '_blank'
    const caption = text.slice(end,m.index).replace(/^ and /,'').replace(/[,\s]+$/,'')
    a.textContent = (caption || (local ? 'Archive' : 'Photograph')) + ' ↗'
    a.title = url
    a.setAttribute('aria-label','Open comparison ' + (++which) + ' in a new tab')
    if (end) el.append(document.createElement('br'))
    el.append(a)
    end = m.index + url.length
  }
  el.append(text.slice(end))
  document.querySelector('.ref h2').textContent = which > 1 ? 'Photographs for comparison' : 'Photograph for comparison'
}

const reader = id => ({codex:'Codex', antigravity:'Antigravity', cold:'Cold reader', builder:'Builder', renderer:'Renderer'}[id] || id)
const verdict = flag => flag === 'back' ? 'Returned' : 'Pass'
function readingsFor(item) {
  by('eye').textContent = verdict(item.reading)
  const others = by('other')
  others.replaceChildren()
  others.hidden = !item.other?.length
  for (const note of item.other || []) {
    const panel = document.createElement('details')
    const title = document.createElement('summary')
    title.textContent = reader(note.reader) + ' · ' + verdict(note.verdict)
    if (note.later) title.append(' a later drawing · ' + note.drawn)
    const text = document.createElement('p')
    text.textContent = note.what
    const source = document.createElement('a')
    source.href = note.reader + '.csv'
    source.textContent = reader(note.reader) + ' · CSV ↗'
    panel.append(title,text,source)
    panel.open = item.reading === 'pass' && note.verdict === 'back'
    panel.classList.toggle('back', note.verdict === 'back')
    others.append(panel)
  }
  const reply = by('reply')
  reply.hidden = item.picture !== reply.dataset.picture || item.drawn !== reply.dataset.drawn ||
    !item.other?.some(note => note.reader === 'antigravity' && note.verdict === 'back' && !note.later)
}

function show(item) {
  current = item
  drag = null
  box = null
  picker.value = current.slug
  const number = list.indexOf(item) + 1
  by('count').textContent = String(number).padStart(2,'0') + ' / ' + String(list.length).padStart(2,'0')
  const back = item.verdict === 'back'
  readingsFor(item)
  const decision = by('decision')
  decision.textContent = back ? (by('reply').hidden ? 'Back for repair' : 'Held for a closer view') :
    item.pending ? 'Awaiting ' + item.pending.map(reader).join(' and ') : 'Both readings passed'
  decision.classList.toggle('back',back)
  decision.classList.toggle('pending',!!item.pending)
  by('title').textContent = item.title
  document.title = item.title + ' · Portolago'
  finding(item.what)
  reference(item.beside)
  by('stamp').textContent = (item.maker === 'builder' ? 'Builder' : 'Renderer') + ' · ' +
    new Date(item.drawn).toLocaleString('en-GB',{day:'numeric',month:'short',hour:'2-digit',minute:'2-digit',timeZone:'UTC'}) + ' UTC'
  by('seat').hidden = item.picture !== 'hotel-salone'
  by('file').href = item.src
  photo.alt = item.title + ', a rendered view'
  photo.src = item.src
  fit()
  history.replaceState(null,'','#'+item.slug)
}
function menu(start) {
  list = readings.filter(r => filter.value === 'all' || r.verdict === filter.value)
  picker.replaceChildren(...list.map(r => new Option(r.title,r.slug)))
  show(list.find(r => r.slug === start) || list[0])
}
const step = d => show(list[(list.indexOf(current)+d+list.length)%list.length])
by('previous').onclick = () => step(-1)
by('next').onclick = () => step(1)
filter.onchange = () => menu(current.slug)
picker.onchange = () => show(list[picker.selectedIndex])
for (const option of filter.options) {
  const n = readings.filter(r => option.value === 'all' || r.verdict === option.value).length
  option.disabled = n === 0
  option.text += ' · ' + n
}
document.addEventListener('keydown', e => {
  if (e.target.tagName === 'SELECT' || e.altKey || e.ctrlKey || e.metaKey) return
  if (e.key === 'ArrowLeft') step(-1)
  else if (e.key === 'ArrowRight') step(1)
  else if (e.key === 'Escape') fit()
  else if (e.target === frame && ['Enter',' '].includes(e.key)) zoom ? fit() : size(2)
  else return
  e.preventDefault()
})
window.addEventListener('hashchange', () => {
  filter.value = 'all'
  menu(location.hash.slice(1))
})
menu(location.hash.slice(1))
