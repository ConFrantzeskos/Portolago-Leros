/* Portolago. No libraries. Everything about the buildings comes from places.json, copied into index.html.
   A picture or film is shown only once its file has been found, so files can be added one at a time. */
(() => {
'use strict'

const $ = (q, in_ = document) => in_.querySelector(q)
const $$ = (q, in_ = document) => [...in_.querySelectorAll(q)]
const { film, places } = JSON.parse($('#places').textContent)
const byKey = Object.fromEntries(places.map(p => [p.key, p]))
const web = location.protocol.startsWith('http')
const town = $('#town'), entry = $('#entry')
const titleOfPage = document.title

/* Files. Naming is explained in README.md. */
const file = {
  walk: k => `media/walks/${k}.mp4`,
  poster: k => `media/walks/${k}.jpg`,
  large: (k, v) => `media/stills/${k}-${v}.jpg`,
  middle: (k, v) => `media/stills/${k}-${v}-1600.jpg`,
  small: (k, v) => `media/stills/${k}-${v}-800.jpg`,
  drawing: k => `media/compare/${k}-drawing.jpg`,
  model: k => `media/compare/${k}-model.jpg`,
}

function make(tag, attrs = {}, ...kids) {
  const node = document.createElement(tag)
  for (const [k, v] of Object.entries(attrs)) {
    if (v === undefined || v === false) continue
    if (k === 'html') node.innerHTML = v
    else if (k.startsWith('on')) node.addEventListener(k.slice(2), v)
    else node.setAttribute(k, v === true ? '' : v)
  }
  node.append(...kids.filter(Boolean))
  return node
}
const icon = id => make('i', { html: `<svg aria-hidden="true"><use href="#${id}"/></svg>` })

/* Is the file there? Ask the server; from a folder, try to load the picture. */
const asked = new Map()
const tryPicture = src => new Promise(done => {
  const img = new Image()
  img.onload = () => done(true)
  img.onerror = () => done(false)
  img.src = src
})
async function look(src, type) {
  if (!web) return type === 'image' ? tryPicture(src) : true
  try {
    const r = await fetch(src, { method: 'HEAD' })
    if (r.ok) return (r.headers.get('content-type') || '').startsWith(type)
    if (r.status === 404 || r.status === 410) return false
  } catch { /* fall through */ }
  return type === 'image' ? tryPicture(src) : false
}
const there = (src, type = 'image') => {
  if (!asked.has(src)) asked.set(src, look(src, type))
  return asked.get(src)
}

/* The stills of a building that exist, in the order given. */
const stillsOf = async p => (await Promise.all(p.stills.map(async s => {
  const small = file.small(p.key, s.view), large = file.large(p.key, s.view)
  const [a, b] = await Promise.all([there(small), there(large)])
  return a || b ? { ...s, small: a ? small : large, large: b ? large : small, both: a && b } : null
}))).filter(Boolean)

function picture(s, sizes, eager) {
  return make('img', {
    src: s.small, width: 800, height: 450, alt: s.alt, decoding: 'async', loading: eager ? undefined : 'lazy',
    srcset: s.both && sizes ? `${s.small} 800w, ${s.small.replace('-800.', '-1600.')} 1600w, ${s.large} 2880w` : undefined, sizes: s.both ? sizes : undefined,
  })
}

/* A piece of the map with one building picked out. */
function locator(p, ratio = 9 / 16, least = 250) {
  const shape = $(`#shapes [data-b="${p.key}"]`)
  if (!shape) return make('span', { class: 'nowhere' }, p.where)
  const [x0, y0, x1, y1] = shape.dataset.box.split(' ').map(Number)
  const w = Math.max(least, (x1 - x0) * 1.35, (y1 - y0) * 1.35 / ratio), h = w * ratio
  const inside = (mid, size, from, to) => Math.max(from, Math.min(to - size, mid - size / 2))
  const box = [inside((x0 + x1) / 2, w, 85, 985), inside((y0 + y1) / 2, h, 20, 640), w, h].map(n => n.toFixed(1)).join(' ')
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg')
  svg.setAttribute('viewBox', box)
  svg.setAttribute('class', 'locator')
  svg.setAttribute('preserveAspectRatio', 'xMidYMid slice')
  svg.setAttribute('aria-hidden', 'true')
  svg.innerHTML = `<rect class="m-water" x="-900" y="-900" width="3000" height="3000"/><use href="#town-base"/><path class="m-on" d="${shape.getAttribute('d')}"/>`
  return svg
}

/* Map and its list */
function buildMap() {
  const [vx, vy, vw, vh] = $('.chart svg').getAttribute('viewBox').split(' ').map(Number)
  const light = (key, on) => $$(`[data-b="${key}"], [data-go="${key}"]`, $('#map')).forEach(n => n.classList.toggle('on', on))
  const watch = (node, key) => {
    for (const e of ['mouseenter', 'focus']) node.addEventListener(e, () => light(key, true))
    for (const e of ['mouseleave', 'blur']) node.addEventListener(e, () => light(key, false))
  }
  for (const p of places) {
    const row = make('a', { href: '#' + p.key, 'data-go': p.key },
      make('b', {}, p.label), make('span', { lang: 'it' }, p.it), make('small', {}, p.en))
    $(p.part === 'town' ? '#legend-town' : '#legend-lost').append(make('li', {}, row))
    watch(row, p.key)
    if (!p.map) continue
    const { x, y, pin, pinSmall } = p.map
    const arm = ([dx, dy]) => [dx, dy, Math.hypot(dx, dy).toFixed(1), Math.atan2(dy, dx).toFixed(3)]
    const [a, b, c, d] = arm(pin), [e, f, g, h] = arm(pinSmall)
    const mark = make('a', {
      class: 'pin', href: '#' + p.key, 'data-go': p.key, title: p.it, tabindex: -1, 'aria-hidden': 'true',
      style: `left:${((x - vx) / vw * 100).toFixed(2)}%;top:${((y - vy) / vh * 100).toFixed(2)}%;--dx:${a};--dy:${b};--len:${c};--ang:${d};--sx:${e};--sy:${f};--slen:${g};--sang:${h}`,
    }, make('span', {}, p.label))
    $('#pins').append(mark)
    watch(mark, p.key)
    const shape = $(`#shapes [data-b="${p.key}"]`)
    watch(shape, p.key)
    shape.addEventListener('click', () => { clicked = true; location.hash = p.key })
  }
}

/* Cards. Each looks for its first picture as it comes near the screen. */
function buildCards() {
  const near = new IntersectionObserver(seen => seen.forEach(async ({ isIntersecting, target }) => {
    if (!isIntersecting) return
    near.unobserve(target)
    const p = byKey[target.dataset.card], shot = $('.shot', target)
    let s = null
    for (const v of p.stills.slice(0, 3)) {
      const small = file.small(p.key, v.view), large = file.large(p.key, v.view)
      if (await there(small)) { s = { small, large, both: await there(large) }; break }
    }
    if (!s && await there(file.poster(p.key))) s = { small: file.poster(p.key) }
    if (!s) return
    const wide = target.matches(':nth-child(-n+2), :nth-child(9), :nth-child(10), :nth-child(14), :nth-child(15), .two *')
    shot.replaceChildren(picture({ ...s, alt: '' }, wide ? '(max-width:820px) 100vw, 45vw' : '(max-width:560px) 100vw, 30vw'))
    $('.soonline', target)?.remove()
  }), { rootMargin: '700px' })
  for (const p of places) {
    const card = make('a', { class: 'card', href: '#' + p.key, 'data-card': p.key },
      make('div', { class: 'shot' }, locator(p)),
      p.status && make('p', { class: 'state' }, p.status),
      make('h3', { lang: 'it' }, p.it),
      make('p', {}, p.en),
      make('span', { class: 'soonline' }, 'Pictures coming soon'))
    $(p.part === 'town' ? '#cards-town' : '#cards-lost').append(card)
    near.observe(card)
  }
}

/* Films */
function player(src, poster, name) {
  return make('video', { src, poster, controls: true, playsinline: true, preload: 'none', width: 1920, height: 1080, 'aria-label': name })
}
function addCaptions(video) {
  if (web) {
    for (const [code, name] of [['en', 'English'], ['it', 'Italiano'], ['el', 'Ελληνικά']])
      video.append(make('track', { kind: 'captions', srclang: code, label: name, src: `captions/portolago-film.${code}.vtt` }))
    return
  }
  // Browsers refuse a caption file when the page is opened from a folder, so the copy in the page is used.
  const track = video.addTextTrack('captions', 'English', 'en')
  const secs = t => t.split(':').reduce((a, b) => a * 60 + Number(b), 0)
  for (const block of $('#captions-copy').textContent.trim().split(/\n\s*\n/)) {
    const lines = block.trim().split('\n'), at = lines.findIndex(l => l.includes('-->'))
    if (at < 0) continue
    const [from, , to] = lines[at].split(/\s+/)
    const cue = new VTTCue(secs(from), secs(to), lines.slice(at + 1).join('\n'))
    cue.snapToLines = false
    cue.line = 8
    track.addCue(cue)
  }
  track.mode = 'disabled'
}
const start = video => { video.focus({ preventScroll: true }); video.play().catch(() => {}) }

function buildCover() {
  const cover = $('#film'), link = $('#play-film'), img = $('#cover-picture')
  const none = () => { img.remove(); cover.classList.remove('pictured') }
  const soon = () => { link.classList.add('soon'); link.removeAttribute('href'); $('small', link).textContent = 'Film coming soon' }
  cover.classList.add('pictured')
  if (img.complete && !img.naturalWidth) none()
  else img.addEventListener('error', none)
  there(film.video, 'video').then(async ok => { if (!ok || !(await there(film.poster) || web)) soon() })
  link.addEventListener('click', e => {
    e.preventDefault()
    if (!link.hasAttribute('href')) return
    const video = player(film.video, img.isConnected ? film.poster : undefined, film.title)
    addCaptions(video)
    const close = () => { video.pause(); screen.remove(); link.focus() }
    const screen = make('div', { class: 'screen', onkeydown: e => e.key === 'Escape' && !document.fullscreenElement && close() },
      video, make('button', { type: 'button', onclick: close }, 'Close film'))
    video.addEventListener('error', () => { screen.remove(); soon() })
    cover.append(screen)
    scrollTo(0, 0)
    start(video)
  })
}

/* The story. A picture that has not been made yet takes its frame and caption away with it. */
function buildStory() {
  const gone = new Set()
  const settle = figure => {
    const left = $$('img', figure).filter(i => !gone.has(i))
    if (figure.classList.contains('years')) return setYears(figure, left)
    figure.hidden = left.length < (figure.classList.contains('before') ? 2 : 1)
    const pair = figure.closest('.two-up')
    if (pair) pair.hidden = $$('figure', pair).every(f => f.hidden)
  }
  for (const figure of $$('#story figure')) {
    for (const img of $$('img', figure)) {
      const lost = () => { gone.add(img); settle(figure) }
      if (img.complete && img.currentSrc && !img.naturalWidth) lost()
      else img.addEventListener('error', lost)
    }
  }
  // Every picture of the story opens large, and from there the reader can go on to the next.
  const looks = []
  for (const img of $$('#story figure:not(.years, .before) img')) {
    const button = make('button', { class: 'look', type: 'button', 'aria-label': `Enlarge: ${img.alt}`, onclick: () => {
      const set = looks.filter(l => !l.figure.hidden)
      view(set.map(l => ({ alt: l.img.alt, small: l.img.currentSrc || l.img.src, large: l.large, caption: l.text })), set.findIndex(l => l.img === img))
    } })
    const figure = img.closest('figure')
    looks.push({ img, figure, large: img.srcset ? img.srcset.split(',').pop().trim().split(' ')[0] : img.getAttribute('src'),
      text: [figure.querySelector('.credit')].reduce((t, c) => c ? `${t.slice(0, t.length - c.textContent.length).trim().replace(/\.?$/, '.')} ${c.textContent}` : t, $('figcaption', figure).textContent.trim()) })
    img.replaceWith(button)
    button.append(img)
  }
  setYears($('#years'), $$('#years img'))
  const before = $('.before'), [without, whole] = $$('img', before)
  before.prepend(slider(without, whole, before.dataset.a, before.dataset.b, 'How much of the picture without the wing is uncovered, in per cent'))
}

/* One view in several years */
function setYears(figure, images) {
  const pick = $('.years-pick', figure)
  figure.hidden = images.length < 2
  const show = i => {
    $$('img', figure).forEach(m => { m.classList.toggle('on', m === images[i]); m.setAttribute('aria-hidden', m !== images[i]) })
    $$('button', pick).forEach((b, j) => b.setAttribute('aria-pressed', i === j))
  }
  pick.replaceChildren(...images.map((m, i) => make('button', { type: 'button', onclick: () => show(i) }, m.dataset.year)))
  if (images.length) show(0)
}

/* The films: the long one, then a walk for each building. */
async function buildFilms() {
  const link = $('#play-film'), length = $('time', link).textContent, still = 'media/stills/film-1600.jpg'
  const ready = web && await there(film.video, 'video')
  const frame = make('div', { class: 'film-frame shade' })
  there(still).then(ok => ok && frame.prepend(make('img', { src: still, width: 1600, height: 900, loading: 'lazy', alt: '' })))
  frame.append(ready
    ? make('button', { class: 'play', type: 'button', onclick: () => link.click() }, icon('play'), make('b', {}, 'Play the film'))
    : make('span', { class: 'tag' }, 'Coming soon'))
  $('#film-lead').append(frame, make('div', {},
    make('h3', { lang: 'it' }, film.title),
    make('p', {}, 'From the marsh before sunrise to the lamps along the sea wall. It has no actors and no music, only the wind, the water, the wireless and the town.'),
    make('small', {}, `${length}. Titles in English, with captions in Italian and Greek.`)))
  for (const p of places) {
    const shot = make('div', { class: 'shot' }, locator(p)), line = make('small', {}, 'Coming soon')
    $('#film-list').append(make('a', { href: '#' + p.key }, shot, make('b', { lang: 'it' }, p.it), line))
    there(file.walk(p.key), 'video').then(ok => { if (ok && web) line.textContent = 'Watch' })
    Promise.all(p.stills.slice(0, 3).map(s => there(file.small(p.key, s.view)))).then(found => {
      const i = found[1] ? 1 : found.indexOf(true)
      if (i >= 0) shot.replaceChildren(make('img', { src: file.small(p.key, p.stills[i].view), width: 800, height: 450, loading: 'lazy', alt: '' }))
    })
  }
}

/* The film or best picture at the head of an entry */
async function fillReel(p, frame, stills) {
  const poster = file.poster(p.key), src = file.walk(p.key)
  const [hasPoster, hasFilm] = await Promise.all([there(poster), there(src, 'video')])
  const tag = text => frame.append(make('span', { class: 'tag' }, text))
  if (hasPoster || stills.length) {
    frame.classList.remove('low')
    const lead = stills[0]
    frame.replaceChildren(hasPoster
      ? make('img', { src: poster, width: 1920, height: 1080, alt: `${p.it}, the opening of the film` })
      : picture({ ...lead, small: lead.large, both: false }, '', true))
    $('.facts .shot', entry)?.removeAttribute('hidden')
  }
  if (!hasPoster && !(web && hasFilm)) { tag(stills.length ? 'Film coming soon' : 'Film and pictures coming soon'); return !!stills.length }
  if (!hasFilm) { tag('Film coming soon'); return false }
  const button = make('button', { class: 'play', type: 'button' }, icon('play'),
    make('b', {}, 'Play the film'))
  frame.classList.add('shade')
  frame.append(button)
  button.addEventListener('click', () => {
    const still = [...frame.childNodes]
    const video = player(src, hasPoster ? poster : undefined, `Film of ${p.it}`)
    video.addEventListener('error', () => { frame.replaceChildren(...still); button.remove(); tag('Film coming soon') })
    frame.classList.remove('shade')
    frame.replaceChildren(video)
    start(video)
  })
  return !hasPoster && !!stills.length
}

function fillStills(p, box, stills, skip) {
  const shown = stills.slice(skip)
  if (!shown.length) return
  const rows = []
  for (let i = 0, k = 0; i < shown.length; k++) {
    // One wide picture, then two, then three. A last row is never left with a gap.
    const n = Math.min(k % 3 + 1, shown.length - i)
    const sizes = n === 1 ? '92vw' : n === 2 ? '46vw' : '30vw'
    rows.push(make('div', { class: `row n${n}` }, ...shown.slice(i, i + n).map((s, j) =>
      make('button', { class: 'still', type: 'button', 'aria-label': `Enlarge: ${s.alt}`, onclick: () => view(stills, skip + shown.indexOf(s)) }, picture(s, sizes)))))
    i += n
  }
  box.append(make('h2', {}, 'Pictures'), ...rows, make('p', { class: 'note' }, 'These are computer renderings, and show the building as it was designed.'))
  box.hidden = false
}

/* Two pictures, one over the other, with a handle to uncover the first. */
function slider(under, over, a, b, label) {
  const frame = make('div', { class: 'pair-frame' }, under, over, make('b', {}, a), make('b', {}, b), make('i'))
  const range = make('input', { type: 'range', min: 0, max: 100, value: 50, 'aria-label': label })
  range.addEventListener('input', () => frame.style.setProperty('--at', range.value + '%'))
  frame.append(range)
  return frame
}

/* Drawing and reconstruction. Shown only when both files are there. */
async function fillPair(p, box) {
  if (!p.pair) return
  const drawing = file.drawing(p.key), model = file.model(p.key)
  const [a, b] = await Promise.all([there(drawing), there(model)])
  if (!a || !b) return
  const frame = slider(
    make('img', { src: drawing, alt: `Original drawing. ${p.pair.caption}`, loading: 'lazy' }),
    make('img', { src: model, alt: `The same view of the reconstruction.`, loading: 'lazy' }),
    'Drawing', 'Reconstruction', 'How much of the drawing is uncovered, in per cent')
  $('img', frame).addEventListener('load', e => { frame.style.aspectRatio = `${e.target.naturalWidth}/${e.target.naturalHeight}` })
  box.append(make('h2', {}, 'Drawing and reconstruction'), make('figure', {}, frame, make('figcaption', {}, `${p.pair.caption} ${p.pair.credit}.`)))
  box.hidden = false
}

/* Picture viewer */
const viewer = $('#viewer')
let set = [], now = 0
function show(i) {
  now = (i + set.length) % set.length
  const s = set[now], img = $('img', viewer)
  img.onerror = () => { img.onerror = null; img.src = s.small }
  img.src = s.large
  img.alt = s.alt
  $('figcaption', viewer).textContent = (s.caption || s.alt) + (set.length > 1 ? ` (${now + 1} of ${set.length})` : '')
}
function view(stills, i) {
  set = stills
  for (const b of $$('.v-prev, .v-next', viewer)) b.hidden = set.length < 2
  show(i)
  viewer.showModal()
}
$('.v-close').onclick = () => viewer.close()
$('.v-prev').onclick = () => show(now - 1)
$('.v-next').onclick = () => show(now + 1)
viewer.addEventListener('close', () => $('img', viewer).removeAttribute('src'))
viewer.addEventListener('click', e => { if (e.target.tagName !== 'BUTTON') viewer.close() })
viewer.addEventListener('keydown', e => {
  if (e.key === 'ArrowLeft') show(now - 1)
  if (e.key === 'ArrowRight') show(now + 1)
})
let touch = null
viewer.addEventListener('touchstart', e => { touch = e.touches.length === 1 ? e.touches[0].clientX : null }, { passive: true })
viewer.addEventListener('touchend', e => {
  if (touch === null) return
  const d = e.changedTouches[0].clientX - touch
  if (Math.abs(d) > 50) { e.preventDefault(); show(now + (d < 0 ? 1 : -1)) }
})

/* One building */
function openEntry(p) {
  const i = places.indexOf(p), last = places[(i + places.length - 1) % places.length], next = places[(i + 1) % places.length]
  const fact = (t, d) => d && make('div', {}, make('dt', {}, t), make('dd', {}, d))
  const frame = make('div', { class: p.map ? 'frame' : 'frame low' }, locator(p, 9 / 16, 420))
  const pair = make('section', { class: 'pair wide', hidden: true, 'aria-label': 'Drawing and reconstruction' })
  const stills = make('section', { class: 'stills wide', hidden: true, 'aria-label': 'Pictures' })
  const sources = p.sources.flatMap(({ text, url }, n) => [n ? '; ' : '', make('a', { href: url, target: '_blank', rel: 'noopener' }, text)])
  const turn = (q, text, art) => make('a', { href: '#' + q.key }, ...[art, make('small', {}, text), make('span', { lang: 'it' }, q.it)])
  const heading = make('h1', { lang: 'it', tabindex: -1 }, p.it)
  const art = id => { const n = icon(id).firstChild; return n }

  entry.replaceChildren(
    make('header', { class: 'entry-head wide' },
      make('div', { class: 'top' },
        make('a', { class: 'brand', href: '#town', html: '<svg aria-hidden="true"><use href="#clock"/></svg>Portolago' }),
        make('a', { class: 'back', href: '#buildings' }, '← All buildings')),
      make('div', { class: 'entry-title' }, heading, make('p', { class: 'lead' }, p.en + (p.status ? '. ' + p.status + '.' : '')))),
    make('div', { class: 'reel wide' }, frame),
    make('main', {},
      make('div', { class: 'entry-body wide' },
        make('aside', { class: 'facts', 'aria-label': 'Facts' },
          make('dl', {}, fact('Architect', p.architect), fact('Dates', p.dates), fact('Today', p.today), fact('Where', p.where)),
          p.map && make('div', { class: 'shot', hidden: true }, locator(p, 9 / 16, 620))),
        make('div', { class: 'entry-text' },
          make('div', { class: 'prose' }, ...p.text.map(t => make('p', {}, t))),
          p.more && make('p', { class: 'more' }, make('a', { href: p.more.url, target: '_top' }, p.more.text)),
          make('div', { class: 'basis' },
            make('div', {}, make('h2', {}, 'What it rests on'), make('p', {}, p.rests)),
            make('div', {}, make('h2', {}, 'What is inferred'), make('p', {}, p.inferred))),
          make('p', { class: 'sources' }, 'Sources: ', ...sources, '.'))),
      pair, stills,
      make('nav', { class: 'turn wide', 'aria-label': 'Other buildings' }, turn(last, 'Previous', art('left')), turn(next, 'Next', art('right')))))

  town.hidden = true
  entry.hidden = false
  document.title = `${p.it} · Portolago`
  scrollTo(0, 0)
  heading.focus({ preventScroll: true })
  fillPair(p, pair)
  stillsOf(p).then(async found => {
    const used = await fillReel(p, frame, found)
    fillStills(p, stills, found, used ? 1 : 0)
  })
}

/* Addresses: #cinema opens a building, #map and the rest are places on the main page. */
let clicked = false, left = null
document.addEventListener('click', e => {
  const a = e.target.closest?.('a[href^="#"]')
  if (!a) return
  clicked = true
  if (!town.hidden && byKey[a.hash.slice(1)]) left = { y: scrollY, link: a }
})
function route() {
  const key = decodeURIComponent(location.hash.slice(1)), p = byKey[key]
  const wasEntry = !entry.hidden, byClick = clicked
  clicked = false
  if (viewer.open) viewer.close()
  if (p) return openEntry(p)
  if (!wasEntry) return
  entry.hidden = true
  entry.replaceChildren()
  town.hidden = false
  document.title = titleOfPage
  if (left && (!byClick || key === 'buildings')) {
    scrollTo(0, left.y)
    left.link.focus({ preventScroll: true })
  } else {
    const at = document.getElementById(key)
    if (at && at !== town) { at.scrollIntoView(); at.focus({ preventScroll: true }) } else scrollTo(0, 0)
  }
}

/* index.html?check lists every file the page can use and whether it is there. */
async function check() {
  const list = [[film.video, 'video'], [film.poster]]
  for (const img of $$('#cover-picture, #story img')) list.push(...(img.srcset || img.getAttribute('src')).split(',').map(x => [x.trim().split(' ')[0]]))
  for (const p of places) {
    list.push([file.walk(p.key), 'video'], [file.poster(p.key)])
    for (const s of p.stills) list.push([file.large(p.key, s.view)], [file.middle(p.key, s.view)], [file.small(p.key, s.view)])
  }
  const found = await Promise.all(list.map(([src, type]) => there(src, type)))
  const missing = list.filter((_, i) => !found[i])
  document.body.append(make('section', { class: 'check' },
    make('p', {}, `${list.length - missing.length} of ${list.length} files found.${web ? '' : ' Films can only be checked on a server, so all are counted here.'}${missing.length ? ' Missing:' : ''}`),
    make('ul', {}, ...missing.map(([src]) => make('li', {}, src)))))
}

buildCover()
buildStory()
buildFilms()
buildMap()
buildCards()
addEventListener('hashchange', route)
route()
if (location.hash && entry.hidden) document.getElementById(location.hash.slice(1))?.scrollIntoView()
if (location.search === '?check') check()
})()
