;(() => {
  const radio = document.querySelector('.radio')
  const find = (selector) => radio.querySelector(selector)
  const audio = find('audio')
  const disc = find('.disc')
  const panel = find('#playlist')
  const play = find('[data-play]')
  const volume = find('[data-volume]')
  const seek = find('[data-seek]')
  const status = find('[role=status]')
  const list = find('.track-list')
  const input = find('[type=file]')
  const music = new URL('music/', document.currentScript.src)
  const tracks = [
    { title: '骑过梧桐路', url: new URL('ride.mp3', music).href, duration: 58.8 },
    { title: '图书馆熄灯前', url: new URL('library.mp3', music).href, duration: 65 },
  ]
  const builtIn = tracks.length
  let saved
  try {
    saved = JSON.parse(localStorage.getItem('moxiao-radio'))
  } catch {}
  let index = tracks[saved?.index] && Number.isInteger(saved.index) ? saved.index : 0
  let position = Math.max(0, Math.min(Number(saved?.time) || 0, tracks[index].duration))
  if (typeof saved?.volume === 'number') volume.value = saved.volume
  audio.volume = Number(volume.value)
  const clock = (seconds) =>
    Math.floor(seconds / 60) + ':' + String(Math.floor(seconds % 60)).padStart(2, '0')
  function save() {
    const state = { volume: audio.volume }
    if (index < builtIn) Object.assign(state, { index, time: position })
    try {
      localStorage.setItem('moxiao-radio', JSON.stringify(state))
    } catch {}
  }
  function time() {
    const duration = tracks[index].duration || 0
    seek.disabled = !duration
    seek.max = duration
    seek.value = position
    seek.setAttribute('aria-valuetext', clock(position))
    find('.clock span').textContent = clock(position)
    find('.clock span:last-child').textContent = clock(duration)
  }
  function show() {
    const track = tracks[index]
    find('[data-song]').textContent = track.title
    find('[data-artist]').textContent =
      index < builtIn ? '校园小调 · 原创纯音乐' : '本地歌曲 · 仅在本机播放'
    disc.title = track.title + ' · 随身听'
    status.hidden = true
    for (const [i, item] of tracks.entries()) {
      if (!list.children[i]) {
        const button = document.createElement('button')
        button.textContent = item.title
        button.onclick = () => select(i)
        list.append(button)
      }
      list.children[i].setAttribute('aria-pressed', String(i === index))
    }
    time()
  }
  function toggle(open) {
    panel.hidden = !open
    disc.setAttribute('aria-expanded', String(open))
    disc.setAttribute('aria-label', open ? '收起随身听' : '打开随身听')
  }
  function displayState() {
    radio.classList.toggle('playing', !audio.paused)
    play.setAttribute('aria-label', audio.paused ? '播放' : '暂停')
  }
  function fail() {
    status.hidden = false
    status.textContent = '这首没能播放，换一首试试？'
    displayState()
  }
  async function start() {
    status.hidden = true
    if (audio.src !== tracks[index].url || audio.error) {
      audio.src = tracks[index].url
      if (position) audio.currentTime = position
    }
    try {
      await audio.play()
    } catch (error) {
      if (error.name !== 'AbortError') fail()
    }
  }
  function select(next) {
    index = (next + tracks.length) % tracks.length
    position = 0
    audio.currentTime = 0
    show()
    start()
    save()
  }
  play.onclick = () => (audio.paused ? start() : audio.pause())
  find('[data-prev]').onclick = () => select(index - 1)
  find('[data-next]').onclick = () => select(index + 1)
  audio.onended = () => select(index + 1)
  audio.onplay = displayState
  audio.onpause = () => {
    displayState()
    save()
  }
  audio.onerror = fail
  audio.onloadedmetadata = () => {
    if (Number.isFinite(audio.duration)) tracks[index].duration = audio.duration
    time()
  }
  audio.ontimeupdate = () => {
    if (audio.readyState < 1) return
    position = audio.currentTime
    time()
  }
  seek.oninput = () => {
    position = Number(seek.value)
    if (audio.src) audio.currentTime = position
    time()
    save()
  }
  volume.oninput = () => {
    audio.volume = Number(volume.value)
    save()
  }
  find('[data-local]').onclick = () => input.click()
  input.onchange = () => {
    const offset = tracks.length
    for (const file of input.files) {
      tracks.push({ title: file.name.replace(/\.[^.]+$/, ''), url: URL.createObjectURL(file) })
    }
    input.value = ''
    if (tracks.length > offset) select(offset)
  }
  disc.onclick = () => {
    toggle(panel.hidden)
    if (!panel.hidden) play.focus({ preventScroll: true })
  }
  function close() {
    toggle(false)
    disc.focus({ preventScroll: true })
  }
  find('[data-close]').onclick = close
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && !panel.hidden) close()
  })
  document.addEventListener('click', (event) => {
    if (!radio.contains(event.target)) toggle(false)
  })
  window.addEventListener('pagehide', save)
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) save()
  })

  // A real anchor opens a chart directly. Never contact the music service on page load.
  const charts = ['19723756', '3779629', '2884035', '3778678']
  let last
  try {
    last = sessionStorage.getItem('moxiao-chart')
  } catch {}
  function choose() {
    const available = charts.filter((id) => id !== last)
    return available[Math.floor(Math.random() * available.length)]
  }
  function prepareChart(anchor) {
    anchor.href = 'https://music.163.com/#/discover/toplist?id=' + choose()
  }
  function shuffle(event) {
    const anchor = event.target.closest('[data-chart]')
    if (!anchor || event.button > 1) return
    if (!anchor.href.includes('id=') || anchor.href.endsWith('=' + last)) prepareChart(anchor)
    last = anchor.href.split('id=')[1]
    try {
      sessionStorage.setItem('moxiao-chart', last)
    } catch {}
    if (!audio.paused) audio.pause()
    setTimeout(() => document.querySelectorAll('[data-chart]').forEach(prepareChart), 0)
  }
  document.addEventListener('click', shuffle)
  document.addEventListener('auxclick', shuffle)
  document.querySelectorAll('[data-chart]').forEach(prepareChart)
  document.addEventListener('pagechange', () =>
    document.querySelectorAll('[data-chart]').forEach(prepareChart),
  )

  // Dock in the toolbar when the page margins cannot fit the record.
  // Moving the controls must not detach the playing media element.
  document.body.append(audio)
  const compact = matchMedia('(max-width: 1240px)')
  function dock() {
    if (compact.matches) document.querySelector('.tools').prepend(radio)
    else document.body.append(radio)
  }
  compact.addEventListener('change', dock)
  dock()
  show()
  radio.hidden = false
})()
