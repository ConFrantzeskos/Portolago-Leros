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
  const nav = $('.cover .top nav')
  const toggle = elt('button', 'index-toggle', 'Contents')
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

  const spread = elt('div', 'spread wide')
  const opening = $('#lake > .plate')
  const text = opening.nextElementSibling
  opening.before(spread)
  spread.append(opening, text)
  const folio = elt('span', 'folio', '01')
  folio.setAttribute('aria-hidden', 'true')
  text.prepend(folio)
  const cinema = $('#story [data-film="raid"]')
  if (cinema && cinema.hidden) {
    cinema.classList.add('no-poster')
    cinema.hidden = false
    cinema.prepend(elt('h3', '', cinema.dataset.title), elt('span', 'state', 'Film coming soon'))
  }
  if (cinema) {
    cinema.id = 'raid-film'
    const link = elt('a', 'raid-link')
    link.href = '#raid-film'
    link.append(elt('b', '', cinema.dataset.title), elt('small', '', 'Coming soon'))
    $('#film-lead').after(link)
  }
  const years = elt('nav', 'jump')
  years.setAttribute('aria-label','Periods of history')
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
    if (number) head.prepend(elt('span','folio',number.padStart(2,'0')))
  }
  mount()
  window.addEventListener('hashchange', mount)
})()
