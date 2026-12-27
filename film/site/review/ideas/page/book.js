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

  // PREVIEW START
  // Local first-screen proof only. The chapter text still belongs to the English edition.
  // A fourth label can come from the same list once a reader on Leros has approved it.
  const version = document.documentElement.dataset.version
  if (version === '1') {
    const clock = $('.cover .brand svg').cloneNode(true)
    clock.classList.add('panorama-clock')
    plate.prepend(clock)
  }
  if (version === '3') {
    const original = $('#story .sheet img[src*="aerial-"]').closest('figure')
    const image = original.querySelector('img').cloneNode()
    image.className = 'panorama-photo'
    image.loading = 'eager'
    image.sizes = '100vw'
    image.alt = ''
    const caption = original.querySelector('figcaption').cloneNode(true)
    const credit = elt('div', 'panorama-credit')
    credit.append(...caption.childNodes)
    plate.prepend(image)
    plate.append(credit)
  }
  const edition = new URL(location.href).searchParams.get('head')
  const proofs = {
    en: { name: 'English', label: 'Language', menu: toggle.textContent, title: 'Portolago',
      intro: lead.textContent, chapter: $('.read').textContent, film: $('#play-film small').textContent,
      links: Array.from(nav.querySelectorAll('a'), a => a.textContent) },
    it: { name: 'Italiano', label: 'Lingua', menu: 'Indice', title: 'Portolago',
      intro: 'Nel porto di Leros la strada segue la curva della baia. Fra i pini, il cinema, il mercato e le case di una città italiana che oggi si chiama Lakki.',
      chapter: 'Leggi il racconto', film: 'Film in arrivo',
      links: ['Racconto', 'Film', 'Mappa', 'Edifici', 'Cronologia', 'Dietro le quinte'] },
    el: { name: 'Ελληνικά', label: 'Γλώσσα', menu: 'Περιεχόμενα', title: 'Λακκί',
      intro: 'Στο Λακκί της Λέρου, ο δρόμος παίρνει τη στροφή του κόλπου. Κάτω από το ρολόι της αγοράς αρχίζει η βόλτα μας στην πόλη που οι Ιταλοί ονόμασαν Πορτολάγκο.',
      chapter: 'Η αφήγηση', film: 'Προσεχώς',
      links: ['Αφήγηση', 'Ταινίες', 'Χάρτης', 'Κτίρια', 'Χρονολόγιο', 'Η δημιουργία'] }
  }
  if (Object.hasOwn(proofs, edition)) {
    if (new URL(location.href).searchParams.has('measure')) cover.classList.add('measure')
    const strip = elt('div', 'languages')
    strip.setAttribute('role', 'group')
    nav.after(strip)
    for (const [id, { name }] of Object.entries(proofs)) {
      const a = elt('a', '', name)
      const url = new URL(location.href)
      url.searchParams.set('head', id)
      url.hash = ''
      a.href = url.href
      a.lang = id
      strip.append(a)
    }
    const apply = id => {
      const words = proofs[id]
      cover.lang = id
      strip.setAttribute('aria-label', words.label)
      for (const a of strip.children) {
        if (a.lang === id) a.setAttribute('aria-current', 'true')
        else a.removeAttribute('aria-current')
      }
      nav.querySelectorAll('a').forEach((a, i) => {
        a.textContent = words.links[i]
        a.hreflang = 'en'
      })
      toggle.textContent = words.menu
      const title = $('.panorama h1')
      title.lang = id === 'el' ? 'el' : 'it'
      title.textContent = words.title
      lead.textContent = words.intro
      $('.read').textContent = words.chapter
      $('.read').hreflang = 'en'
      $('#play-film small').textContent = words.film
      $('#play-film b').lang = 'it'
      expand(false)
    }
    apply(edition)
    strip.addEventListener('click', e => {
      const a = e.target.closest('a')
      if (!a || e.ctrlKey || e.metaKey || e.altKey || e.shiftKey || e.button) return
      e.preventDefault()
      history.pushState(null, '', a.href)
      apply(a.lang)
    })
    window.addEventListener('popstate', () => {
      const id = new URL(location.href).searchParams.get('head')
      if (Object.hasOwn(proofs, id)) apply(id)
    })
  }


  // PREVIEW END
  // Start the reader at sea. The chapter and the existing town plan keep their own links.
  const where = document.createElement('section')
  where.id = 'where'
  where.tabIndex = -1
  const chart = document.createElement('iframe')
  chart.title = (nav.querySelector('a[href="#map"]')?.textContent || 'Map') + ' · Leros · Portolago'
  chart.loading = 'lazy'
  chart.src = '../../where/index.html?embed=1'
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
