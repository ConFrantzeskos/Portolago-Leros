/* Portolago. No libraries. Everything about the buildings comes from places.json, copied into index.html.
   media/files.js, written by pack.py, lists the pictures and films that have been made. The rest say "coming soon". */
(() => {
'use strict'

const $ = (q, in_ = document) => in_.querySelector(q)
const $$ = (q, in_ = document) => [...in_.querySelectorAll(q)]
const { film, places } = JSON.parse($('#places').textContent)
const byKey = Object.fromEntries(places.map(p => [p.key, p]))
const made = window.portolagoFiles || { pictures: {}, films: {} }
const web = location.protocol.startsWith('http')
const town = $('#town'), entry = $('#entry')
/* The small words of the page. The English ones stand in this file; a page in another language brings its own in #labels, English first. {0} stands for a name or a number. */
const labels = JSON.parse($('#labels')?.textContent || '{}')
const say = (t, ...v) => (labels[t] || t).replace(/\{(\d)\}/g, (_, i) => v[i])
const titleOfPage = document.title
/* The name of a picture from an address in the page, or nothing for one that is not in media/. */
const nameOf = url => url?.match(/^media\/(.*?)(-800|-1600)?\.jpg$/)?.[1]
/* Every picture the page itself names, read before anything is changed. check() goes by it. */
const written = $$('img, [data-large]').flatMap(n => [n.getAttribute('src'), n.dataset.large, ...(n.getAttribute('srcset') || '').split(',').map(c => c.trim().split(' ')[0])]).filter(Boolean)

/* The old photographs and drawings of the buildings, and the files of one of them, the largest first. */
const originals = JSON.parse($('#originals').textContent)
const archiveFiles = o => [`archive/${o.file}.jpg`, ...(o.w > 900 ? [`archive/${o.file}-900.jpg`] : [])]
written.push(...Object.values(originals).flat().flatMap(archiveFiles))

/* A picture is named as in media/, without its ending. made.pictures gives its widths. The widest is the plain file. */
const widths = name => made.pictures[name]
const src = (name, i) => `media/${name}${i === widths(name).length - 1 ? '' : '-' + widths(name)[i]}.jpg`
const small = name => src(name, 0)
const large = name => src(name, widths(name).length - 1)
const srcset = name => widths(name).map((w, i) => `${src(name, i)} ${w}w`).join(', ')
const walk = p => 'walks/' + p.key
const lasts = name => { const s = made.films[name]; return s < 60 ? say('{0} s', s) : s % 60 ? say('{0} min {1} s', Math.floor(s / 60), s % 60) : say('{0} min', s / 60) }
/* The pictures of a building that exist, in the order given. */
const stillsOf = p => p.stills.map(s => ({ ...s, name: `stills/${p.key}-${s.view}` })).filter(s => widths(s.name))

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

function picture(name, alt, sizes, eager) {
  const img = make('img', { width: 1600, height: 900, alt, sizes, srcset: srcset(name), src: small(name), decoding: 'async', loading: eager ? undefined : 'lazy' })
  retry(img)
  return img
}
/* A picture written into the page, given the sizes there are. */
function supply(img, name) {
  if (img.getAttribute('srcset') !== srcset(name)) img.srcset = srcset(name)
  if (img.getAttribute('src') !== small(name)) img.src = small(name)
  retry(img)
}
/* A picture that is known to exist but fails to load is asked for once more. */
const retry = img => img.addEventListener('error', () => setTimeout(() => { img.src = img.src }, 4000), { once: true })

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
  // --k is how many units of a map go to one pixel of the screen, so that its lettering keeps its size.
  const scale = new ResizeObserver(all => all.forEach(({ target: t }) => t.clientWidth && t.style.setProperty('--k', (t.viewBox.baseVal.width / t.clientWidth).toFixed(3))))
  for (const map of $$('.chart>svg, .isle svg')) scale.observe(map)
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
    shape.setAttribute('tabindex', -1)
    shape.addEventListener('click', () => { clicked = true; location.hash = p.key })
  }
}

function buildCards() {
  places.forEach((p, i) => {
    const first = stillsOf(p)[0]?.name || (widths(walk(p)) && walk(p))
    const wide = p.part !== 'town' || [0, 1, 8, 9, 13, 14].includes(i)
    $(p.part === 'town' ? '#cards-town' : '#cards-lost').append(make('a', { class: 'card', href: '#' + p.key },
      make('div', { class: 'shot' }, first ? picture(first, '', wide ? '(max-width:820px) 100vw, 45vw' : '(max-width:560px) 100vw, 30vw') : locator(p)),
      p.status && make('p', { class: 'state' }, p.status),
      make('h3', { lang: 'it' }, p.it),
      make('p', {}, p.en),
      !first && make('span', { class: 'soonline' }, say('Pictures coming soon'))))
  })
}

/* Films play in one window of their own, so there is never more than one. */
const cinema = $('#cinema')
function play(name, title, captions) {
  if (cinema.open) return
  const video = make('video', { src: `media/${name}.mp4`, poster: widths(name) && large(name), controls: true, playsinline: true, width: 1920, height: 1080, 'aria-label': title })
  video.addEventListener('error', () => video.replaceWith(make('p', {}, say('The film could not be loaded.'))))
  if (captions) addCaptions(video)
  cinema.prepend(video)
  cinema.showModal()
  video.focus()
  video.play().catch(() => {})
}
$('button', cinema).onclick = () => cinema.close()
cinema.addEventListener('close', () => { $('video', cinema)?.pause(); cinema.firstElementChild.remove() })

function addCaptions(video) {
  if (web) {
    for (const [code, name] of [['en', 'English'], ['it', 'Italiano'], ['el', 'Ελληνικά']])
      video.append(make('track', { kind: 'captions', srclang: code, label: name, src: `captions/portolago-film.${code}.vtt`, default: code !== 'en' && document.documentElement.lang.startsWith(code) }))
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
const playFilm = () => play(film.name, film.title, true)

function buildCover() {
  const link = $('#play-film'), img = $('#cover-picture')
  if (widths('stills/cover')) { supply(img, 'stills/cover'); $('#film').classList.add('pictured') } else img.remove()
  if (made.films[film.name]) return link.addEventListener('click', e => { e.preventDefault(); playFilm() })
  link.classList.add('soon')
  link.removeAttribute('href')
  $('small', link).textContent = say('Film coming soon')
  $('time', link)?.remove()
}

/* The story. A picture that has not been made yet takes its frame and caption away with it. */
function buildStory() {
  for (const figure of $$('#story figure')) {
    const all = $$('img', figure)
    for (const img of all) {
      const name = nameOf(img.getAttribute('src'))
      if (!name) continue
      if (widths(name)) supply(img, name); else img.remove()
    }
    const left = $$('img', figure).length
    // A film that is made is shown even without its picture, and the last sentence of the story stands without one.
    figure.hidden = left < (figure.matches('.years, .before') ? 2 : 1) && !figure.dataset.film && !figure.matches('.last')
    const pair = figure.closest('.two-up')
    if (pair) pair.hidden = $$('figure', pair).every(f => f.hidden)
  }
  // Every picture of the story opens large, and from there the reader can go on to the next.
  const looks = []
  for (const img of $$('#story figure:not(.years, .before) img')) {
    const button = make('button', { class: 'look', type: 'button', 'aria-label': say('Enlarge: {0}', img.alt), onclick: () => {
      view(looks.map(l => ({ alt: l.img.alt, small: l.img.currentSrc || l.img.src, large: l.large, caption: l.text })), looks.findIndex(l => l.img === img))
    } })
    const figure = img.closest('figure')
    looks.push({ img, large: img.srcset ? img.srcset.split(',').pop().trim().split(' ')[0] : img.getAttribute('src'),
      text: [figure.querySelector('.credit')].reduce((t, c) => c ? `${t.slice(0, t.length - c.textContent.length).trim().replace(/\.?$/, '.')} ${c.textContent}` : t, $('figcaption', figure).textContent.trim()) })
    img.replaceWith(button)
    button.append(img)
  }
  // The numbered drawing: a name lights its numbers, and a number its name.
  for (const f of $$('.keyed')) {
    const light = e => { const n = e?.target.closest?.('[data-n]')?.dataset.n; $$('[data-n]', f).forEach(x => x.classList.toggle('on', x.dataset.n === n)) }
    f.addEventListener('pointerover', light)
    f.addEventListener('focusin', light)
    f.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse') light() })
  }
  // A figure that is the opening of a film says so, and plays it once it is made.
  for (const figure of $$('#story figure[data-film]:not([hidden])')) {
    const name = figure.dataset.film, frame = make('div', { class: 'opening shade' })
    figure.prepend(frame)
    if (!made.films[name]) {
      const still = $('.look', figure)
      frame.classList.toggle('bare', !still)
      frame.append(...(still ? [still] : [make('strong', {}, figure.dataset.title)]), make('span', { class: 'tag' }, say('Film coming soon')))
      continue
    }
    const look = $('.look', figure), img = look && $('img', look)
    frame.classList.toggle('bare', !img)
    look?.remove()
    frame.append(...(img ? [img] : []), make('button', { class: 'play', type: 'button', onclick: () => play(name, figure.dataset.title) }, icon('play'), make('b', {}, say('Play the film, {0}', lasts(name)))))
  }
  setYears($('#years'), $$('#years img'))
  const before = $('.before'), [without, whole] = $$('img', before)
  if (whole) before.prepend(slider(without, whole, before.dataset.a, before.dataset.b, say('How much of the picture without the wing is uncovered, in per cent')))
}

/* One view on several dates, for as many as there are pictures. Each date names one thing to look for. */
function setYears(figure, images) {
  const pick = $('.years-pick', figure)
  const show = i => {
    $$('img', figure).forEach(m => { m.classList.toggle('on', m === images[i]); m.setAttribute('aria-hidden', m !== images[i]) })
    $$('button', pick).forEach((b, j) => b.setAttribute('aria-pressed', i === j))
  }
  pick.replaceChildren(...images.map((m, i) => make('button', { type: 'button', onclick: () => show(i) }, m.dataset.year, make('small', {}, m.dataset.watch))))
  if (images.length) show(0)
}

/* The films: the long one, then a walk for each building. */
function buildFilms() {
  const ready = made.films[film.name], length = $('#play-film time')?.textContent
  const frame = make('div', { class: 'film-frame shade' }, widths('stills/film') && picture('stills/film', '', '(max-width:820px) 100vw, 66vw'),
    ready ? make('button', { class: 'play', type: 'button', onclick: playFilm }, icon('play'), make('b', {}, say('Play the film'))) : make('span', { class: 'tag' }, say('Coming soon')))
  const index = places.every(p => made.films[walk(p)])
  $('#film-lead').append(frame, make('div', {},
    make('h3', { lang: 'it' }, film.title),
    make('p', {}, say('From the marsh before sunrise to the lamps along the sea wall. It has no actors and no music, only the wind, the water, the wireless and the town.')),
    make('small', {}, (length ? length + '. ' : '') + say('Titles in English, with captions in Italian and Greek.')),
    // With every walk made, the names and lengths are enough. The pictures stand further down, with the buildings.
    index && make('ul', { class: 'film-index' }, ...places.map(p => make('li', {}, make('button', { type: 'button', 'aria-label': say('Play the film of {0}, {1}', p.it, lasts(walk(p))), onclick: () => play(walk(p), say('Film of {0}', p.it)) }, make('span', { lang: 'it' }, p.it), make('small', {}, lasts(walk(p)))))))))
  $('#film-list').hidden = index
  if (!index) for (const p of places) {
    const shot = widths(walk(p)) ? walk(p) : (stillsOf(p)[1] || stillsOf(p)[0])?.name, can = made.films[walk(p)]
    const parts = [make('div', { class: 'shot' }, shot ? picture(shot, '', '20em') : locator(p)), make('b', { lang: 'it' }, p.it), make('small', {}, can ? say('Play, {0}', lasts(walk(p))) : say('Coming soon'))]
    $('#film-list').append(can ? make('button', { type: 'button', onclick: () => play(walk(p), say('Film of {0}', p.it)) }, ...parts) : make('a', { href: '#' + p.key }, ...parts))
  }
}

/* The film or best picture at the head of a building's page. True if it used the first of the stills. */
function fillReel(p, frame, stills) {
  const poster = widths(walk(p)), film = made.films[walk(p)], name = poster ? walk(p) : stills[0]?.name
  // The film does not wait for its picture: with neither, it plays from over the map.
  if (!name && !film) return frame.append(make('span', { class: 'tag' }, say('Film and pictures coming soon')))
  if (name) {
    const img = picture(name, poster ? say('{0}, the opening of the film', p.it) : stills[0].alt, '100vw', true)
    frame.classList.remove('low')
    frame.replaceChildren(film || poster ? img : make('button', { class: 'look', type: 'button', 'aria-label': say('Enlarge: {0}', img.alt), onclick: () => view(stills, 0) }, img))
    $('.facts .shot', entry)?.removeAttribute('hidden')
  }
  if (film) {
    frame.classList.add('shade')
    frame.append(make('button', { class: 'play', type: 'button', onclick: () => play(walk(p), say('Film of {0}', p.it)) }, icon('play'), make('b', {}, say('Play the film, {0}', lasts(walk(p))))))
  } else frame.append(make('span', { class: 'tag' }, say('Film coming soon')))
  if (p.walk) frame.after(make('p', { class: 'note' }, make('b', {}, film ? say('The film: ') : say('The film to come: ')), p.walk[0].toLowerCase() + p.walk.slice(1)))
  return !poster && !!name
}

function fillStills(box, stills, skip) {
  const shown = stills.slice(skip)
  if (!shown.length) return
  const rows = []
  for (let i = 0, k = 0; i < shown.length; k++) {
    // One wide picture, then two, then three. A last row is never left with a gap.
    const n = Math.min(k % 3 + 1, shown.length - i), sizes = ['92vw', '46vw', '30vw'][n - 1]
    rows.push(make('div', { class: `row n${n}` }, ...shown.slice(i, i + n).map(s =>
      make('button', { class: 'still', type: 'button', 'aria-label': say('Enlarge: {0}', s.alt), onclick: () => view(stills, skip + shown.indexOf(s)) }, picture(s.name, s.alt, sizes)))))
    i += n
  }
  box.append(make('h2', {}, say('Pictures')), ...rows)
  box.hidden = false
}

/* The old photographs and drawings of a building, whole, each with its source. */
function fillOld(p, box) {
  const old = originals[p.key]
  if (!old) return
  const all = old.map(o => ({ large: archiveFiles(o)[0], small: archiveFiles(o)[1], alt: o.alt, caption: o.caption.replace(/<[^>]*>/g, '') }))
  box.append(make('h2', {}, say('From the archives')), make('div', { class: 'olds' }, ...old.map((o, i) =>
    make('figure', { style: `--r:${(o.w / o.h).toFixed(3)};--w:${Math.round(o.w * 1.35)}px` },
      make('button', { class: 'look', type: 'button', 'aria-label': say('Enlarge: {0}', o.alt), onclick: () => view(all, i) },
        make('img', { class: o.kind, src: `archive/${o.file}${o.w > 900 ? '-900' : ''}.jpg`, ...(o.w > 900 && { srcset: `archive/${o.file}-900.jpg 900w, archive/${o.file}.jpg ${o.w}w`, sizes: '(max-width:820px) 100vw, 60vw' }), width: o.w, height: o.h, alt: o.alt, loading: 'lazy' })),
      make('figcaption', { html: `${o.caption} ` }, make('a', { class: 'credit', href: o.url, target: '_blank', rel: 'noopener' }, o.credit))))))
  box.hidden = false
}

/* Two pictures, one over the other, with a handle to uncover the first. */
function slider(under, over, a, b, label) {
  const frame = make('div', { class: 'pair-frame' }, under, over, make('b', {}, a), make('b', {}, b), make('i'))
  const range = make('input', { type: 'range', min: 0, max: 100, value: 50, 'aria-label': label })
  range.addEventListener('input', () => frame.style.setProperty('--at', range.value + '%'))
  frame.append(range)
  tagged(frame, range)
  return frame
}
/* Each of the two pictures carries its name in a lower corner. A name goes when the line reaches it, because the other picture then lies under it. */
function tagged(frame, range) {
  const [left, right] = $$('b', frame)
  const look = () => {
    const x = frame.clientWidth * range.value / 100
    left.style.visibility = x < left.offsetWidth ? 'hidden' : ''
    right.style.visibility = x > frame.clientWidth - right.offsetWidth ? 'hidden' : ''
  }
  range.addEventListener('input', look)
  new ResizeObserver(look).observe(frame)
}

/* Drawing or old photograph, and reconstruction. Each is shown only when both its files are there. */
const pairsOf = p => [...(p.pair ? [{ name: p.key, ...p.pair }] : []), ...(p.pairs || [])]
function fillPair(p, box) { pairsOf(p).forEach(q => onePair(q, box)) }
function onePair(q, box) {
  const [drawing, model] = ['drawing', 'model'].map(k => `compare/${q.name}-${k}`)
  if (!widths(drawing) || !widths(model)) return
  const was = q.was || 'drawing', Was = say(was[0].toUpperCase() + was.slice(1))      // each kind has its own whole sentences, because other languages bend their words
  const frame = slider(
    make('img', { src: large(drawing), alt: `${say(`Original ${was}`)}. ${q.caption}`, loading: 'lazy' }),
    make('img', { src: large(model), alt: say('The same view of our model.'), loading: 'lazy' }),
    Was, say('Our model'), say(`How much of the ${was} is uncovered, in per cent`))
  $('img', frame).addEventListener('load', e => { frame.style.setProperty('--r', e.target.naturalWidth / e.target.naturalHeight) })
  // First whole in the window, clock and kerb together. Then, for whoever wants it, as wide as the page.
  const wider = make('button', { class: 'wider', type: 'button', onclick: () => { wider.textContent = frame.classList.toggle('full') ? say('Fit to the window') : say('Full width') } }, say('Full width'))
  box.append(make('h2', {}, say(`${was[0].toUpperCase() + was.slice(1)} and model`)), make('figure', {}, frame, make('figcaption', {}, `${q.caption} ${q.credit}. `, wider)))
  box.setAttribute('aria-label', $$('.pair-frame', box).length > 1 ? say('Comparisons') : say(`${was[0].toUpperCase() + was.slice(1)} and model`))
  box.hidden = false
}

/* Picture viewer */
const viewer = $('#viewer')
let set = [], now = 0
function show(i) {
  now = (i + set.length) % set.length
  const s = set[now], img = $('img', viewer)
  const words = (s.caption || s.alt) + (set.length > 1 ? ' ' + say('({0} of {1})', now + 1, set.length) : '')
  const less = s.small || (s.name && widths(s.name) ? small(s.name) : '')
  const lost = () => { img.onerror = null; $('figcaption', viewer).textContent = `${say('This picture could not be loaded.')} ${words}` }
  img.onerror = () => { if (!less) return lost(); img.onerror = lost; img.src = less }
  img.src = s.large || large(s.name)
  img.alt = s.alt
  $('figcaption', viewer).textContent = words
}
function view(stills, i) {
  set = stills
  for (const b of $$('.v-prev, .v-next', viewer)) b.hidden = set.length < 2
  show(i)
  viewer.showModal()
}
/* The pictures of the rest of the island are written into the page. Each opens with the others in its own entry. */
for (const spot of $$('.spot')) {
  const all = $$('button[data-large]', spot).map(b => ({ b, large: b.dataset.large, small: $('img', b).getAttribute('src'), alt: $('img', b).alt || b.dataset.caption, caption: b.dataset.caption }))
  all.forEach((s, i) => s.b.addEventListener('click', () => view(all, i)))
  const range = $('.pair-frame input', spot)
  range?.addEventListener('input', () => range.parentNode.style.setProperty('--at', range.value + '%'))
}
$('.v-close', viewer).onclick = () => viewer.close()
$('.v-prev').onclick = () => show(now - 1)
$('.v-next').onclick = () => show(now + 1)
viewer.addEventListener('close', () => $('img', viewer).removeAttribute('src'))
viewer.addEventListener('click', e => { if (!e.target.closest('button')) viewer.close() })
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

/* The page is shown inside another one, whose address never changes, so a reader cannot copy the way to a building from the
   browser. This gives the address of the page itself, as written on #entry, with the building's name behind it. */
function copyLink(p) {
  const link = `${entry.dataset.address}#${p.key}`, words = make('span', { role: 'status' }, say('Copy link to this building'))
  return make('button', { class: 'copy', type: 'button', onclick: async () => {
    const done = await navigator.clipboard?.writeText(link).then(() => true, () => false)
    words.textContent = done ? say('Link copied') : link   // where copying is not allowed, the address itself can be selected
    if (done) setTimeout(() => { words.textContent = say('Copy link to this building') }, 2500)
  } }, words)
}

/* The same building in the other languages. The switch at the head of the page keeps the reader's place in the same way. */
const sisters = $$('.tongues a')
const tongues = p => sisters.length > 0 && make('nav', { class: 'tongues', 'aria-label': sisters[0].parentNode.getAttribute('aria-label') }, ...sisters.map(a =>
  make('a', { href: a.getAttribute('href') + '#' + p.key, lang: a.lang, hreflang: a.lang, 'aria-current': a.getAttribute('aria-current') || undefined }, a.textContent)))
for (const a of sisters) a.addEventListener('click', () => {
  const here = $$('section[id]', town).filter(s => s.getBoundingClientRect().top < innerHeight / 2).pop()
  a.hash = here && scrollY > innerHeight / 2 ? here.id : ''
})

/* One building */
function openEntry(p) {
  const i = places.indexOf(p), last = places[(i + places.length - 1) % places.length], next = places[(i + 1) % places.length]
  const fact = (t, d) => d && make('div', {}, make('dt', {}, t), make('dd', {}, d))
  const frame = make('div', { class: p.map ? 'frame' : 'frame low' }, locator(p, 9 / 16, 420))
  const pair = make('section', { class: 'pair wide', hidden: true, 'aria-label': say('Drawing and model') })
  const stills = make('section', { class: 'stills wide', hidden: true, 'aria-label': say('Pictures') })
  const old = make('section', { class: 'originals wide', hidden: true, 'aria-label': say('From the archives') })
  const sources = p.sources.flatMap(({ text, url }, n) => [n ? '; ' : '', make('a', { href: url, target: '_blank', rel: 'noopener' }, text)])
  const turn = (q, text, art) => make('a', { href: '#' + q.key }, ...[art, make('small', {}, text), make('span', { lang: 'it' }, q.it)])
  const heading = make('h1', { lang: 'it', tabindex: -1 }, p.it)
  const art = id => { const n = icon(id).firstChild; return n }

  entry.replaceChildren(
    make('header', { class: 'entry-head wide' },
      make('div', { class: 'top' },
        make('a', { class: 'brand', href: '#town', html: '<svg aria-hidden="true"><use href="#clock"/></svg>Portolago' }),
        make('div', { class: 'ways' }, copyLink(p), make('a', { class: 'back', href: '#buildings' }, '← ' + say('All buildings')), tongues(p))),
      make('div', { class: 'entry-title' }, heading, make('p', { class: 'lead' }, p.en + (p.status ? '. ' + p.status + '.' : '')))),
    make('div', { class: 'reel wide' }, frame),
    make('main', {},
      make('div', { class: 'entry-body wide' },
        make('aside', { class: 'facts', 'aria-label': say('Facts') },
          make('dl', {}, fact(say('Architect'), p.architect), fact(say('Dates'), p.dates), fact(say('Today'), p.today), fact(say('Where'), p.where)),
          p.map && make('div', { class: 'shot', hidden: true }, locator(p, 9 / 16, 620))),
        make('div', { class: 'entry-text' },
          make('div', { class: 'prose' }, ...p.text.map(t => make('p', {}, t))),
          p.tale && make('section', { class: 'tale' }, make('h2', {}, p.tale.title), make('p', {}, p.tale.text)),
          p.more && make('p', { class: 'more' }, make('a', { href: p.more.url, target: '_top' }, p.more.text)),
          make('div', { class: 'basis' },
            make('div', {}, make('h2', {}, say('Drawings and photographs used')), make('p', {}, p.rests))),
          make('p', { class: 'sources' }, say('Sources: '), ...sources, '.'))),
      old, pair, stills,
      make('nav', { class: 'turn wide', 'aria-label': say('Other buildings') }, turn(last, say('Previous'), art('left')), turn(next, say('Next'), art('right')))))

  town.hidden = true
  entry.hidden = false
  document.title = `${p.it} · Portolago`
  scrollTo(0, 0)
  heading.focus({ preventScroll: true })
  fillOld(p, old)
  fillPair(p, pair)
  const found = stillsOf(p)
  fillStills(stills, found, fillReel(p, frame, found) === true ? 1 : 0)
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
  for (const d of [viewer, cinema]) if (d.open) d.close()
  if (p) return openEntry(p)
  if (!wasEntry) return
  entry.hidden = true
  entry.replaceChildren()
  town.hidden = false
  document.title = titleOfPage
  // Going back returns the reader to the same spot. So does "All buildings", if that is where they came from.
  if (left && (!byClick || key === 'buildings' && left.link.closest('#buildings, #lost'))) {
    scrollTo(0, left.y)
    left.link.focus({ preventScroll: true })
  } else {
    const at = document.getElementById(key)
    if (at && at !== town) { at.scrollIntoView(); at.focus({ preventScroll: true }) } else scrollTo(0, 0)
  }
}

/* index.html?check asks the server for every file the page can show, and lists what has still to be made. */
async function check() {
  // What is wanted, by name, and what is there, by address. The sizes in the page are replaced by those in media/files.js, so they are not asked for.
  const wanted = new Set([...written.map(nameOf).filter(Boolean), 'stills/cover', 'stills/film', film.name, ...places.flatMap(p => [walk(p), ...p.stills.map(s => `stills/${p.key}-${s.view}`), ...pairsOf(p).flatMap(q => ['drawing', 'model'].map(k => `compare/${q.name}-${k}`))])])
  const films = new Set([film.name, ...$$('#story figure[data-film]').map(f => f.dataset.film), ...places.map(walk)])
  const files = [...new Set([...Object.keys(made.pictures).flatMap(n => widths(n).map((_, i) => src(n, i))), ...Object.keys(made.films).map(n => `media/${n}.mp4`), ...written.filter(u => !nameOf(u)), ...['en', 'it', 'el'].map(c => `captions/portolago-film.${c}.vtt`)])]
  const wait = [...[...wanted].filter(n => !widths(n)), ...[...films].filter(n => !made.films[n]).map(n => n + '.mp4')]
  const bad = [], queue = web ? [...files] : []
  await Promise.all(Array.from({ length: 6 }, async () => {
    for (let f; f = queue.shift();) if (!(await fetch(f, { method: 'HEAD' }).catch(() => 0)).ok) bad.push(f)
  }))
  const list = (title, names) => names.length ? [make('p', {}, title), make('ul', {}, ...names.sort().map(f => make('li', {}, f)))] : []
  const report = make('details', { class: 'check', open: bad.length > 0 },
    make('summary', {}, `${web ? `${files.length - bad.length} of ${files.length} files answer` : 'The files can only be checked on a server'}. ${wait.length} still to be made.`),
    ...list('No answer:', bad), ...list('Still to be made:', wait), make('button', { type: 'button', onclick: () => report.remove() }, 'Close'))
  document.body.append(report)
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

;
/* Each section starts with the same figure and paragraphs as the full edition. */
(() => {
  const $ = selector => document.querySelector(selector)
  const elt = (tag, cls, text = '') => {
    const node = document.createElement(tag)
    node.className = cls
    node.textContent = text
    return node
  }
  const plate = elt('div', 'panorama')
  const cover = $('#film')
  $('.cover-foot').before(plate)
  plate.append(...[$('.cover-plan'), $('#cover-picture'), $('.display h1')].filter(Boolean))
  const lead = $('.cover .lead')
  lead.querySelector('br')?.replaceWith(' ')
  $('.cover-end').before($('.read'))
  const nav = $('.cover .top nav:not(.tongues)')
  const lang = document.documentElement.lang.split('-')[0]
  const labels = JSON.parse($('#labels')?.textContent || '{}')
  if ($('.cover .top .tongues')) cover.lang = lang
  const toggle = elt('button', 'index-toggle', labels.Contents || ({ it: 'Indice', el: 'Περιεχόμενα' })[lang] || 'Contents')
  toggle.type = 'button'
  nav.id = 'contents'
  toggle.setAttribute('aria-controls', nav.id)
  const expand = state => {
    toggle.setAttribute('aria-expanded', String(state))
    cover.classList.toggle('expanded', state)
  }
  expand(false)
  toggle.onclick = () => expand(!cover.classList.contains('expanded'))
  nav.before(toggle)
  nav.addEventListener('click', () => expand(false))
  cover.addEventListener('keydown', e => {
    if (e.key === 'Escape' && cover.classList.contains('expanded')) {
      expand(false)
      toggle.focus()
    }
  })


  // Start the reader at sea. The chapter and the existing town plan keep their own links.
  const where = document.createElement('section')
  where.id = 'where'
  where.tabIndex = -1
  const chart = document.createElement('iframe')
  chart.title = (nav.querySelector('a[href="#map"]')?.textContent || 'Map') + ' · Leros · Portolago'
  chart.loading = 'lazy'
  chart.src = 'review/where/index.html?embed=1'
  where.append(chart)
  $('#content').prepend(where)
  $('.read').href = '#where'

  // When no still has cleared review, retain the complete contemporary photograph,
  // including its credit and the reader's original enlargement control.
  const opening = $('#lake > .plate')
  const text = opening.nextElementSibling
  const spread = elt('div', 'spread wide')
  opening.before(spread)
  const archive = $('#lake .margin.old')
  spread.append(opening.hidden && archive ? archive : opening, text)
  document.querySelectorAll('#story > .part').forEach((chapter, index) => {
    const title = chapter.querySelector('h2')
    const folio = elt('span', 'folio', String(index + 1).padStart(2, '0'))
    folio.setAttribute('aria-hidden', 'true')
    title.prepend(folio)
  })

  const cinema = $('#story [data-film="raid"]')
  if (cinema && !cinema.hidden) {
    cinema.id = 'raid-film'
    cinema.tabIndex = -1
    const link = elt('a', 'raid-link')
    link.href = '#raid-film'
    link.append(elt('b', '', cinema.dataset.title))
    const state = cinema.querySelector('.tag, .play b')
    if (state) link.append(elt('small', '', state.textContent))
    $('#film-lead').after(link)
  }

  const frame = $('.film-frame')
  if (frame && !frame.querySelector('img')) {
    const plan = $('.panorama .cover-plan').cloneNode(true)
    plan.setAttribute('viewBox', '370 83 350 197')
    frame.prepend(plan)
  }
  const years = elt('nav', 'jump')
  years.setAttribute('aria-labelledby', 'history-title')
  document.querySelectorAll('.era').forEach(section => {
    const year = section.querySelector('dt').textContent
    const link = elt('a', '', year + ' – ' + [...section.querySelectorAll('dt')].at(-1).textContent)
    section.id = 'year-' + year
    section.tabIndex = -1
    link.href = '#' + section.id
    years.append(link)
  })
  $('#history .heading').after(years)
  const places = JSON.parse($('#places').textContent).places
  function mount() {
    const head = $('.entry-title')
    if (!head || head.querySelector('.folio')) return
    const number = places.find(p => p.key === location.hash.slice(1))?.label
    if (number) head.prepend(elt('span', 'folio', String(number).padStart(2, '0')))
    const old = $('.originals')
    const first = old.querySelector('.olds figure')
    const reel = $('.reel')
    // Real posters, films and finished stills always have priority.
    if (first && !reel.querySelector('img, .play')) {
      reel.classList.add('with-original')
      reel.prepend(first)
      first.querySelector('img').loading = 'eager'
      if (!old.querySelector('figure')) old.hidden = true
    }
  }
  mount()
  window.addEventListener('hashchange', mount)
  if (location.hash && $('#entry').hidden) {
    document.getElementById(location.hash.slice(1))?.scrollIntoView()
  }
})()
