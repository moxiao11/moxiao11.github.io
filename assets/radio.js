import { chartEntries, pairSongs } from './chart-library.js'

;(() => {
  const radio = document.querySelector('.radio')
  const find = (selector) => radio.querySelector(selector)
  const audio = find('audio')
  const disc = find('.disc')
  const panel = find('#playlist')
  const play = find('[data-play]')
  const volume = find('[data-volume]')
  const seek = find('[data-seek]')
  const status = find('p[role=status]')
  const list = find('.track-list')
  const input = find('[type=file]')
  const music = new URL('music/', import.meta.url)
  const tracks = [
    { title: '骑过梧桐路', url: new URL('ride.mp3', music).href, duration: 58.8 },
    { title: '图书馆熄灯前', url: new URL('library.mp3', music).href, duration: 65 },
  ]
  const worker =
    location.origin === 'http://127.0.0.1:4378'
      ? 'http://127.0.0.1:8797'
      : 'https://mograde-hw0.mograde-hw0.workers.dev'
  const originals = tracks.slice()
  let sharedCount = 0
  let builtIn = tracks.length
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
    if (index >= sharedCount && index < builtIn)
      Object.assign(state, { index: index - sharedCount, time: position })
    try {
      localStorage.setItem('moxiao-radio', JSON.stringify(state))
    } catch {}
  }
  function fill(control) {
    const filled = Number(control.value) / (Number(control.max) || 1)
    control.style.setProperty('--filled', (filled * 100).toFixed(2) + '%')
  }
  fill(volume)
  function time() {
    const duration = tracks[index].duration || 0
    seek.disabled = !duration
    seek.max = duration
    seek.value = position
    fill(seek)
    seek.setAttribute('aria-valuetext', clock(position))
    find('.clock span').textContent = clock(position)
    find('.clock span:last-child').textContent = clock(duration)
  }
  function revealTrack() {
    if (panel.hidden) return
    const active = list.children[index].getBoundingClientRect()
    const frame = list.getBoundingClientRect()
    if (active.top < frame.top) list.scrollTop += active.top - frame.top
    else if (active.bottom > frame.bottom) list.scrollTop += active.bottom - frame.bottom
  }
  function show() {
    mini()
    if (localOnly && byTrack.has(index)) showPick(byTrack.get(index))
    else showPlayState()
    const track = tracks[index]
    find('[data-song]').textContent = track.title
    find('[data-artist]').textContent =
      index < sharedCount
        ? (track.artist || 'Moxiao') + ' · 公开歌单'
        : index < builtIn
          ? '校园小调 · 原创纯音乐'
          : '本地歌曲 · 仅在本机播放'
    disc.title = track.title + ' · 随身听'
    status.hidden = true
    for (const [i, item] of tracks.entries()) {
      if (!list.children[i]) {
        const button = document.createElement('button')
        button.textContent = item.title
        button.onclick = () => {
          if (order === 'published' && i >= sharedCount) updateMode('ordered')
          if (order === 'chart' && !matched.includes(i)) updateMode('ordered')
          bag = []
          select(i)
        }
        list.append(button)
      }
      list.children[i].setAttribute('aria-pressed', String(i === index))
    }
    revealTrack()
    time()
  }
  function toggle(open) {
    panel.hidden = !open
    document.querySelector('[data-chart]')?.setAttribute('aria-expanded', String(open))
    if (open) {
      panel.scrollTop = 0
      revealTrack()
      refreshLibrary()
      loadCharts()
    }
    disc.setAttribute('aria-expanded', String(open))
    disc.setAttribute('aria-label', open ? '收起随身听' : '打开随身听')
  }
  function displayState() {
    mini()
    showPlayState()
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
    fill(volume)
    audio.volume = Number(volume.value)
    save()
  }
  const fileKeys = new Set()
  let forChart = false
  function addFiles(chart) {
    forChart = chart
    input.click()
  }
  find('[data-local]').onclick = () => addFiles(false)
  input.onchange = () => {
    const offset = tracks.length
    for (const file of input.files) {
      const key = JSON.stringify([file.name, file.size, file.lastModified])
      if (fileKeys.has(key)) continue
      fileKeys.add(key)
      tracks.push({ title: file.name.replace(/\.[^.]+$/, ''), url: URL.createObjectURL(file) })
    }
    input.value = ''
    if (tracks.length === offset) return
    pair()
    loadCharts()
    bag = []
    if (order === 'published') updateMode('shuffle')
    if (forChart) {
      if (!matched.length) return show()
      localOnly = true
      updateMode('chart')
      return nextSong()
    }
    if (order === 'chart' && matched.length) nextSong()
    else
      select(
        order === 'shuffle' ? offset + Math.floor(Math.random() * (tracks.length - offset)) : offset,
      )
  }
  let returnTo
  disc.onclick = () => {
    returnTo = disc
    toggle(panel.hidden)
    if (!panel.hidden) play.focus({ preventScroll: true })
  }
  function close() {
    toggle(false)
    const opener = returnTo?.offsetWidth
      ? returnTo
      : disc.offsetWidth
        ? disc
        : document.querySelector('[data-open-radio]')
    opener?.focus({ preventScroll: true })
  }
  find('[data-close]').onclick = close
  find('[data-dismiss-player]').onclick = close
  document.addEventListener('closeplayer', () => toggle(false))
  panel.addEventListener('keydown', (event) => {
    if (event.key !== 'Tab' || !matchMedia('(max-width:760px)').matches) return
    const buttons = [...panel.querySelectorAll('button:not(:disabled), input:not(:disabled)')].filter(
      (el) => el.offsetWidth,
    )
    const first = buttons[0],
      last = buttons.at(-1)
    if (
      (event.shiftKey && document.activeElement === first) ||
      (!event.shiftKey && document.activeElement === last)
    ) {
      event.preventDefault()
      ;(event.shiftKey ? last : first).focus()
    }
  })
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && !panel.hidden) close()
  })
  document.addEventListener('click', (event) => {
    if (!radio.contains(event.target) && !event.target.closest('.right-edge, [data-chart]'))
      toggle(false)
  })
  window.addEventListener('pagehide', save)
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) save()
  })

  // Keep public playback and private file matching in separate queues.
  const mode = find('[data-mode]')
  const matches = find('[data-matches]')
  const listen = find('[data-listen]')
  const waiting = find('[data-wait]')
  const rank = find('[data-top]')
  const foot = find('.pick-foot')
  const hint = find('.pair-tip')
  const matchPlay = find('[data-play-match]')
  let shown
  let localOnly = false
  let bySong = new Map()
  let byTrack = new Map()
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
      published: '歌单随机播放',
    }[order]
    save()
  }
  function nextSong() {
    if (order === 'ordered') return select(index + 1)
    const pool =
      order === 'published'
        ? tracks.slice(0, sharedCount).map((_, i) => i)
        : order === 'chart'
          ? matched
          : tracks.length > builtIn
            ? tracks.slice(builtIn).map((_, i) => i + builtIn)
            : tracks.map((_, i) => i)
    if (!pool.length) {
      updateMode('ordered')
      return select(index + 1)
    }
    if (!bag.length) bag = mix(pool.filter((i) => i !== index))
    if (pool.includes(index)) recent.push(index)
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
  // Keep the recommendation deck and the local playback queue independent.
  function showPlayState() {
    const local = bySong.get(shown?.id)
    const playing = local === index && !audio.paused
    matchPlay.hidden = local === undefined
    matchPlay.textContent = playing ? '暂停' : '播放'
    matchPlay.setAttribute('aria-label', (playing ? '暂停' : '播放') + '本地歌曲')
  }
  function showPick(song) {
    shown = song
    listen.querySelector('b').textContent = song.title
    listen.querySelector('small').textContent = song.artist || '网易云音乐'
    listen.title = [song.title, song.artist].filter(Boolean).join(' · ')
    rank.textContent = song.chart + ' · 第 ' + song.rank + ' 名'
    listen.hidden = foot.hidden = pick.hidden = false
    waiting.hidden = true
    const count = matched.length
    const single = localOnly && count === 1
    pick.querySelector('span').textContent = single ? '再听一遍' : '换一首'
    matches.textContent = !count ? '选本地歌曲' : localOnly ? '查看全部' : '本地匹配 · ' + count + ' 首'
    hint.hidden = false
    if (localOnly) hint.textContent = '已匹配 ' + count + ' 首本地歌曲。'
    else if (count) hint.textContent = '点「本地匹配」只看能在这里听的歌。'
    else if (tracks.length > builtIn) hint.textContent = '没匹配到，试试「歌手 - 歌名.mp3」。'
    else hint.textContent = '这里只显示榜单。选同名的本地歌曲就能听。'
    showPlayState()
    if (find('.chart-pick').contains(document.activeElement)) panel.scrollTop = panel.scrollHeight
  }
  function recommend() {
    if (!choices.length) {
      choices = mix(songs)
      if (choices.length > 1 && shown?.id === choices.at(-1).id) choices.unshift(choices.pop())
    }
    showPick(choices.pop())
  }
  function pair() {
    const before = matched.length
    ;({ byTrack, bySong } = pairSongs(songs, tracks, builtIn))
    matched = [...byTrack.keys()]
    localOnly = !!matched.length && (localOnly || !before)
    if (order === 'chart') updateMode(matched.length ? 'chart' : 'shuffle')
    if (!songs.length) return
    if (localOnly) showPick(byTrack.get(index) || byTrack.get(matched[0]))
    else if (shown && songs.includes(shown)) showPick(shown)
    else recommend()
  }
  function playNextMatch() {
    if (order !== 'chart') updateMode('chart')
    if (matched.length === 1) return select(matched[0])
    if (!byTrack.has(index)) {
      const pool = matched.filter((i) => i !== bySong.get(shown?.id))
      return select(mix(pool)[0])
    }
    nextSong()
  }
  matchPlay.onclick = () => {
    const selected = bySong.get(shown?.id)
    if (selected === undefined) return
    if (selected === index && !audio.paused) return audio.pause()
    if (order !== 'chart' || selected !== index) updateMode('chart')
    if (selected === index) start()
    else select(selected)
  }
  matches.onclick = () => {
    if (!matched.length) return addFiles(true)
    localOnly = !localOnly
    if (localOnly) showPick(byTrack.get(index) || byTrack.get(matched[0]))
    else recommend()
  }
  pick.onclick = () => {
    if (!songs.length) return loadCharts()
    if (localOnly) playNextMatch()
    else recommend()
  }
  async function loadCharts() {
    if (pending || Date.now() - chartTime < 3 * 3600000) return
    pending = pick.disabled = true
    if (!songs.length) {
      waiting.textContent = '正在读取榜单…'
      pick.hidden = true
    }
    try {
      const res = await fetch(worker + '/api/radio/charts', {
        credentials: 'omit',
        signal: AbortSignal.timeout(11000),
      })
      if (!res.ok) throw Error()
      const { charts } = await res.json()
      const rows = chartEntries(mix(charts))
      if (!rows.length) throw Error()
      chartTime = Date.now()
      songs = rows
      choices = []
      pair()
    } catch {
      if (!songs.length) {
        waiting.textContent = '暂时读不到榜单，本地歌曲仍可播放。'
        pick.hidden = false
        pick.querySelector('span').textContent = '重试'
      }
    } finally {
      pending = pick.disabled = false
    }
  }

  function mini() {
    const chart = document.querySelector('[data-chart]')
    if (chart) chart.hidden = false
    const rail = document.querySelector('.right-edge')
    if (!rail) return
    rail.hidden = false
    rail.classList.toggle('playing', !audio.paused)
    rail.querySelector('[data-mini-title]').textContent = tracks[index].title
    rail.querySelector('[data-mini-play]').setAttribute('aria-label', audio.paused ? '播放' : '暂停')
  }
  document.addEventListener('click', (event) => {
    const target = event.target
    const chart = target.closest('[data-chart]')
    if (chart) {
      returnTo = chart
      toggle(true)
      const section = find('.chart-pick')
      section.focus({ preventScroll: true })
      panel.scrollTop = panel.scrollHeight
      return
    }
    if (target.closest('[data-open-radio]')) {
      returnTo = target.closest('[data-open-radio]')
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

  // A public refresh must preserve a local song, its object URL and its playhead.
  const shared = find('.shared-queue')
  let libraryRead = 0
  let revision = 0
  async function refreshLibrary(force = false) {
    if (!force && Date.now() - libraryRead < 300000) return
    const request = ++revision
    try {
      const response = await fetch(worker + '/api/blog/music', {
        signal: AbortSignal.timeout(12000),
        credentials: 'omit',
        redirect: 'error',
      })
      if (!response.ok) return
      const { songs: published } = await response.json()
      if (request !== revision || !Array.isArray(published)) return
      libraryRead = Date.now()
      const fresh = published
        .filter((s) => /^[a-f0-9-]{36}$/.test(s.id) && typeof s.title === 'string')
        .map(({ id, title, artist }) => ({ id, title, artist, url: worker + '/api/blog/music/' + id }))
      if (sharedCount === fresh.length && fresh.every((t, i) => tracks[i]?.id === t.id)) return
      const current = tracks[index]
      const first = !sharedCount && !audio.src && tracks.length === builtIn
      const personal = tracks.slice(builtIn)
      sharedCount = fresh.length
      builtIn = originals.length + sharedCount
      tracks.splice(0, tracks.length, ...fresh, ...originals, ...personal)
      const same = tracks.findIndex((track) => track.url === current.url)
      if (same === -1) {
        audio.pause()
        audio.removeAttribute('src')
        audio.load()
      }
      index = Math.max(0, same)
      if ((first || same === -1) && sharedCount) {
        if (order === 'ordered' && saved?.shuffle === false) index = 0
        else {
          index = Math.floor(Math.random() * sharedCount)
          updateMode('published')
        }
        position = 0
      } else if (same === -1) position = 0
      if (!sharedCount && order === 'published') updateMode('shuffle')
      bag = []
      recent = []
      list.replaceChildren()
      pair()
      shared.hidden = !sharedCount
      shared.querySelector('span').textContent = '公开歌单 · ' + sharedCount + ' 首'
      show()
    } catch {
      // A missing library never blocks the bundled songs or personal files.
    }
  }
  find('[data-shared]').onclick = () => {
    if (!sharedCount) return
    updateMode('published')
    nextSong()
  }
  document.addEventListener('musicchange', () => refreshLibrary(true))
  refreshLibrary()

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
