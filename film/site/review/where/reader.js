;(() => {
  'use strict'
  const {create, stops, scenes, look} = window.PortolagoChart
  const find = name => document.querySelector(name)
  const chart = create(find('canvas'))
  find('#width').textContent = Math.round(window.PortolagoGeography.local.entrance.metres / 10) * 10
  const play = find('#play')
  const range = find('input')
  const elapsed = find('#elapsed')
  const buttons = [...document.querySelectorAll('.stops button')]
  const embedded = document.documentElement.hasAttribute('data-embed')
  const duration = Number(range.max)
  const startAt = Number(new URL(location.href).searchParams.get('t'))
  let position = 0, current = -1, running = false, start = 0, frame
  if (embedded) {
    for (const link of document.links) {
      link.target = '_blank'
      link.rel = 'noopener'
    }
  }
  buttons.forEach((button, i) => {
    button.setAttribute('aria-label', button.textContent + ' · ' + scenes[i][0])
    button.addEventListener('click', () => seek(stops[i]))
  })

  function draw(t) {
    position = Math.max(0, Math.min(1, t))
    chart.seek(position)
    const seconds = position * duration
    range.value = seconds
    range.style.setProperty('--at', position * 100 + '%')
    const time = '0:' + String(Math.floor(seconds)).padStart(2, '0')
    if (current === -1 || elapsed.textContent !== time) {
      elapsed.textContent = time
      range.setAttribute('aria-valuetext', Math.floor(seconds) + ' seconds of ' + duration)
    }
    const next = look(position)
    if (current === next) return
    current = next
    const [title, caption] = scenes[current]
    find('#title').textContent = title
    find('#caption').textContent = caption
    buttons.forEach((button, i) => {
      if (i === current) button.setAttribute('aria-current', 'step')
      else button.removeAttribute('aria-current')
    })
  }

  function setPlaying(on) {
    running = on
    play.toggleAttribute('data-playing', on)
    play.querySelector('span').textContent = on ? 'Pause' : position === 1 ? 'Replay' : 'Play'
  }

  function seek(t) {
    cancelAnimationFrame(frame)
    draw(t)
    setPlaying(false)
  }

  function tick(now) {
    draw((now - start) / (duration * 1000))
    if (position === 1) setPlaying(false)
    else frame = requestAnimationFrame(tick)
  }

  function toggle() {
    if (running) return seek(position)
    if (position === 1) draw(0)
    start = performance.now() - position * duration * 1000
    setPlaying(true)
    frame = requestAnimationFrame(tick)
  }

  play.addEventListener('click', toggle)
  range.addEventListener('pointerdown', () => seek(position))
  range.addEventListener('input', () => seek(range.valueAsNumber / duration))
  document.addEventListener('keydown', event => {
    if (event.altKey || event.metaKey || event.ctrlKey || event.target.closest('a')) return
    if (event.key === ' ' && event.target.closest('button')) return
    if (event.key === ' ') toggle()
    else if (event.key === 'Home') seek(0)
    else if (event.key === 'End') seek(1)
    else if (['ArrowRight','ArrowDown','ArrowLeft','ArrowUp'].includes(event.key)) {
      if (event.target === range) {
        const direction = ['ArrowRight','ArrowUp'].includes(event.key) ? 1 : -1
        const step = event.shiftKey ? .1 : 1
        seek(position + direction * step / duration)
      } else {
        if (event.key === 'ArrowUp' || event.key === 'ArrowDown') return
        const direction = event.key === 'ArrowRight' ? 1 : -1
        const target = Math.min(stops.length - 1, Math.max(0, current + direction))
        seek(stops[target])
        if (event.target.closest('.stops')) buttons[target].focus()
      }
    } else return
    event.preventDefault()
  })
  document.addEventListener('visibilitychange', () => {
    if (document.hidden && running) seek(position)
  })
  window.addEventListener('pagehide', () => seek(position))
  seek(Number.isFinite(startAt) ? startAt : 0)
})()
