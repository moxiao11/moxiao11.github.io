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
    const state = { volume: audio.volume, shuffle: order !== 'ordered' }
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
    mini()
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
        button.onclick = () => {
          if (order === 'chart' && !matched.includes(i)) updateMode('ordered')
          bag = []
          select(i)
        }
        list.append(button)
      }
      list.children[i].setAttribute('aria-pressed', String(i === index))
    }
    time()
  }
  function toggle(open) {
    panel.hidden = !open
    if (open) loadCharts()
    disc.setAttribute('aria-expanded', String(open))
    disc.setAttribute('aria-label', open ? '收起随身听' : '打开随身听')
  }
  function displayState() {
    mini()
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
  find('[data-prev]').onclick = previous
  find('[data-next]').onclick = nextSong
  audio.onended = nextSong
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
    if (tracks.length > offset) {
      pair()
      loadCharts()
      bag = []
      if (order === 'chart' && matched.length) nextSong()
      else
        select(
          order === 'shuffle' ? offset + Math.floor(Math.random() * (tracks.length - offset)) : offset,
        )
    }
  }
  disc.onclick = () => {
    toggle(panel.hidden)
    if (!panel.hidden) play.focus({ preventScroll: true })
  }
  function close() {
    toggle(false)
    const opener = disc.offsetWidth ? disc : document.querySelector('[data-open-radio]')
    opener?.focus({ preventScroll: true })
  }
  find('[data-close]').onclick = close
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && !panel.hidden) close()
  })
  document.addEventListener('click', (event) => {
    if (!radio.contains(event.target) && !event.target.closest('.right-edge')) toggle(false)
  })
  window.addEventListener('pagehide', save)
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) save()
  })

  // Shuffle only built-in tracks and files selected in this tab.
  const mode = find('[data-mode]')
  const matches = find('[data-matches]')
  const listen = find('[data-listen]')
  const waiting = find('[data-wait]')
  const link = find('[data-top]')
  const pick = find('[data-pick]')
  let order = saved?.shuffle ? 'shuffle' : 'ordered'
  let recent = [],
    bag = [],
    matched = [],
    songs = [],
    choices = []
  let chartTime = 0
  let pending = false
  function mix(values) {
    const result = [...values]
    for (let i = result.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1))
      ;[result[i], result[j]] = [result[j], result[i]]
    }
    return result
  }
  function updateMode(next) {
    order = next
    recent = []
    bag = []
    mode.setAttribute('aria-pressed', String(order !== 'ordered'))
    mode.querySelector('span').textContent = {
      ordered: '顺序播放',
      shuffle: '随机播放',
      chart: '本地榜单随机',
    }[order]
    save()
  }
  function nextSong() {
    if (order === 'ordered') return select(index + 1)
    const pool =
      order === 'chart'
        ? matched
        : tracks.length > builtIn
          ? tracks.slice(builtIn).map((_, i) => i + builtIn)
          : tracks.map((_, i) => i)
    if (!pool.length) {
      updateMode('ordered')
      return select(index + 1)
    }
    if (!bag.length) bag = mix(pool.filter((i) => i !== index))
    recent.push(index)
    if (recent.length > 100) recent.shift()
    select(bag.pop() ?? pool[0])
  }
  function previous() {
    if (order === 'ordered') return select(index - 1)
    if (!recent.length) return nextSong()
    bag.push(index)
    select(recent.pop())
  }
  mode.onclick = () => updateMode(order === 'ordered' ? 'shuffle' : 'ordered')
  matches.onclick = () => {
    updateMode('chart')
    nextSong()
  }
  function pair() {
    const normalize = (s) => s.normalize('NFKC').toLowerCase().replace(/\s/g, '')
    const titles = new Set(songs.map((s) => normalize(s.title)))
    matched = []
    for (let i = builtIn; i < tracks.length; i++) {
      const name = tracks[i].title
      const parts = [name, ...name.split(/\s+[-–—]\s+/)]
      if (parts.some((part) => titles.has(normalize(part)))) matched.push(i)
    }
    matches.hidden = !matched.length
    matches.textContent = '本地随机听 · ' + matched.length + ' 首'
    find('.pair-tip').textContent =
      tracks.length > builtIn ? '暂无同名歌曲，可再添加本地歌曲。' : '添加本地歌曲，可随机播放同名曲目。'
    if (order === 'chart') {
      bag = []
      if (!matched.length) updateMode('shuffle')
    }
  }
  // A chart provides titles and links only. The audio element never receives an external URL.
  function recommend() {
    if (!songs.length) return loadCharts()
    if (!choices.length) {
      choices = mix(songs)
      if (choices.length > 1 && listen.href.endsWith('id=' + choices.at(-1).id))
        choices.unshift(choices.pop())
    }
    const song = choices.pop()
    listen.querySelector('b').textContent = song.title
    listen.querySelector('small').textContent = song.artist || '网易云音乐'
    listen.href = 'https://music.163.com/#/song?id=' + song.id
    listen.title = song.title + ' · 去网易云收听'
    link.textContent = song.chart + ' · 第 ' + song.rank + ' 名 ↗'
    link.href = 'https://music.163.com/#/discover/toplist?id=' + song.chartId
    listen.hidden = link.hidden = false
    waiting.hidden = true
    pick.lastChild.textContent = '换一首'
  }
  async function loadCharts() {
    if (pending || Date.now() - chartTime < 3 * 3600000) return
    pending = pick.disabled = true
    if (!songs.length) {
      waiting.textContent = '正在读取榜单…'
      link.hidden = true
    }
    const endpoint =
      location.origin === 'http://127.0.0.1:4378'
        ? 'http://127.0.0.1:8797'
        : 'https://mograde-hw0.mograde-hw0.workers.dev'
    try {
      const res = await fetch(endpoint + '/api/radio/charts', {
        credentials: 'omit',
        signal: AbortSignal.timeout(11000),
      })
      if (!res.ok) throw Error()
      const { charts } = await res.json()
      const tracksById = new Map()
      for (const entry of mix(charts)) {
        if (!/^\d+$/.test(entry.id)) continue
        for (const row of entry.tracks) {
          if (/^\d+$/.test(row.id))
            tracksById.set(row.id, { ...row, chart: entry.name, chartId: entry.id })
        }
      }
      if (!tracksById.size) throw Error()
      chartTime = Date.now()
      songs = Array.from(tracksById.values())
      choices = []
      pair()
      recommend()
    } catch {
      if (!songs.length) {
        waiting.textContent = '暂时读不到榜单，站内歌曲仍可播放。'
        link.hidden = false
        link.href = 'https://music.163.com/#/discover/toplist?id=3778678'
        pick.lastChild.textContent = '重试'
      }
    } finally {
      pending = pick.disabled = false
    }
  }
  pick.onclick = recommend
  listen.onclick = link.onclick = () => audio.pause()

  function mini() {
    const rail = document.querySelector('.right-edge')
    if (!rail) return
    rail.hidden = false
    rail.classList.toggle('playing', !audio.paused)
    rail.querySelector('[data-mini-title]').textContent = tracks[index].title
    rail.querySelector('[data-mini-play]').setAttribute('aria-label', audio.paused ? '播放' : '暂停')
  }
  document.addEventListener('click', (event) => {
    const target = event.target
    if (target.closest('[data-open-radio]')) {
      toggle(panel.hidden)
      if (!panel.hidden) play.focus({ preventScroll: true })
    }
    if (target.closest('[data-mini-prev]')) previous()
    if (target.closest('[data-mini-play]')) play.click()
    if (target.closest('[data-mini-next]')) nextSong()
  })
  document.addEventListener('pagechange', () => {
    toggle(false)
    mini()
  })
  updateMode(order)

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
