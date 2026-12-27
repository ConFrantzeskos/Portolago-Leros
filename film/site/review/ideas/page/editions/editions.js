// An anchor names a passage shared between the two manuscripts, never a sentence
// number. Individual years also have anchors. English opens the full reader.
(() => {
  const bar = document.querySelector('.edition-bar')
  const brand = bar.querySelector('.brand')
  const links = [...bar.querySelectorAll('.languages a:not([lang=en])')]
  const editions = [...document.querySelectorAll('main > article')]
  const byId = id => document.getElementById(id)
  let active
  const topGap = () => bar.getBoundingClientRect().height
  const measure = () => document.documentElement.style.setProperty('--bar', topGap() + 'px')
  measure()
  new ResizeObserver(measure).observe(bar)

  function show(lang) {
    active = byId(lang)
    document.documentElement.lang = lang
    for (const article of editions) article.hidden = article !== active
    for (const a of links) {
      if (a.lang === lang) a.setAttribute('aria-current', 'true')
      else a.removeAttribute('aria-current')
    }
    brand.href = '#' + lang + '-opening'
    measure()
  }

  function position() {
    const stops = [...active.querySelectorAll('[data-pair]')]
    const edge = topGap()
    const i = Math.max(0, stops.findLastIndex(el => el.getBoundingClientRect().top <= edge + 1))
    const top = stops[i].getBoundingClientRect().top
    const bottom = (stops[i + 1] || active).getBoundingClientRect()
    const height = (stops[i + 1] ? bottom.top : bottom.bottom) - top
    return { key: stops[i].dataset.pair, fraction: Math.max(0, edge - top) / Math.max(1, height) }
  }

  function restore({ key, fraction }) {
    const stops = [...active.querySelectorAll('[data-pair]')]
    const i = stops.findIndex(el => el.dataset.pair === key)
    if (i < 0) return
    const top = stops[i].getBoundingClientRect().top
    const bottom = (stops[i + 1] || active).getBoundingClientRect()
    const height = (stops[i + 1] ? bottom.top : bottom.bottom) - top
    window.scrollBy(0, top + height * fraction - topGap())
  }

  function route(state) {
    const query = new URL(location.href).searchParams
    const requested = query.get('lang') || query.get('head')
    const fragment = location.hash.slice(1)
    const lang = fragment.match(/^(it|el)(?:-|$)/)?.[1] || (requested === 'el' ? 'el' : 'it')
    show(lang)
    const target = byId(fragment) || byId(lang + '-' + fragment)
    if (state?.reading) restore(state.reading)
    else (target || active).scrollIntoView({block: 'start'})
  }

  for (const a of links) {
    a.addEventListener('click', e => {
      if (e.ctrlKey || e.metaKey || e.altKey || e.shiftKey || e.button) return
      e.preventDefault()
      if (a.lang === active.lang) return
      const reading = position()
      history.replaceState({ reading }, '')
      history.pushState({ reading }, '', '#' + a.lang + '-' + reading.key)
      show(a.lang)
      restore(reading)
    })
  }
  // Keep native hash links and Back/Forward usable on file: URLs.
  addEventListener('popstate', e => route(e.state))
  route(history.state)
})()
