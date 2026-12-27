const plates = [...document.querySelectorAll('article')]
const select = document.querySelector('select')
const hours = document.getElementById('hours')
let current = 0
const stops = plates.map((p,i) => {
  const time = p.querySelector('time').textContent
  const title = time + ' · ' + p.dataset.name
  const compact = {flats:'Flats',villa:'Villa',hospital:'Hospital',school:'School',square:'Arcade',church:'Church',cinema:'Cinema',market:'Mercato',street:'Querini',hotel:'Hotel'}
  select.add(new Option(time + ' · ' + compact[p.id],p.id))
  const a = document.createElement('a')
  a.href = '#' + p.id
  a.textContent = time
  a.title = title
  a.setAttribute('aria-label',title)
  a.onclick = e => {
    if (!e.metaKey && !e.shiftKey && !e.ctrlKey && !e.altKey) {
      e.preventDefault()
      change(i,true)
    }
  }
  hours.append(a)
  return a
})
document.querySelector('nav').hidden = hours.hidden = false
function change(i,reset=false) {
  current = (i + plates.length) % plates.length
  for (const [n,p] of plates.entries()) {
    p.hidden = n !== current
    if (n === current) stops[n].setAttribute('aria-current','step')
    else stops[n].removeAttribute('aria-current')
  }
  select.selectedIndex = current
  const card = plates[current]
  document.title = card.querySelector('h2').textContent + ' · Lakki, 2040'
  history.replaceState(null,'','#' + card.id)
  if (reset) window.scrollTo(0,0)
}
function load() {
  change(Math.max(0,plates.findIndex(p => p.id === location.hash.slice(1))),true)
}
document.querySelector('#prev').onclick = () => change(current-1)
document.querySelector('#next').onclick = () => change(current+1)
select.onchange = () => change(select.selectedIndex)
addEventListener('keydown',e => {
  if (e.target===select || e.altKey || e.metaKey || e.ctrlKey) return
  if (e.key==='ArrowRight' || e.key==='ArrowLeft') {
    e.preventDefault()
    change(current+(e.key==='ArrowRight'?1:-1),true)
  }
})
if ('scrollRestoration' in history) history.scrollRestoration='manual'
addEventListener('hashchange',load)
load()
// The first fragment jump can land after load when fonts finish late.
addEventListener('load',()=>requestAnimationFrame(()=>requestAnimationFrame(()=>scrollTo(0,0))),{once:true})
