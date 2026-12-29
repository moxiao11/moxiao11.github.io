import { make, icon, write, read, finished, keywords, normalize, toast, pageHref } from './library.js?v=2'
import { subjects } from './posts.js'

const $ = (s) => document.querySelector(s)
const all = (s) => Array.from(document.querySelectorAll(s))
const animate = (node, frames, duration = 160) => {
  if (!matchMedia('(prefers-reduced-motion: reduce)').matches)
    node.animate(frames, { duration, easing: 'ease-out' })
}

function colleges() {
  const tools = $('.filter-colleges')
  if (!tools) return
  const buttons = all('[data-college]')
  function select(school) {
    for (const b of buttons) b.setAttribute('aria-pressed', String(b.dataset.college === school))
    for (const section of all('.course-section')) {
      let total = 0
      for (const card of section.querySelectorAll('[data-school]')) {
        card.hidden = !!school && card.dataset.school !== school
        if (!card.hidden) {
          total++
          if (school !== undefined)
            animate(card, [
              { opacity: 0.75, translate: '0 4px' },
              { opacity: 1, translate: '0 0' },
            ])
        }
      }
      section.hidden = !!school && !total
      section.querySelector('.section-head span').textContent = total + ' 门'
    }
  }
  tools.hidden = false
  for (const button of buttons)
    button.onclick = () => {
      const school = button.dataset.college
      select(school)
      history.replaceState({ ...history.state, school }, '')
    }
  if (history.state?.school) select(history.state.school)
}

// Filtering matches all tabs without relocating links or changing their IDs.
function lessons(signal) {
  const input = $('.filter-lessons input')
  if (!input) return
  const shelf = $('.subjects')
  const sections = all('.subjects [data-list]')
  const result = $('.lesson-result')
  const lists = sections.map((el) => ({
    el,
    name: el.querySelector('h2').textContent,
    entries: [...el.querySelectorAll('.study-row')].map((row) => ({
      item: row.closest('.shelf-item') || row,
      text: normalize(row.textContent + ' ' + (row.dataset.post || '')),
    })),
  }))
  function display() {
    const query = keywords(input.value)
    result.hidden = !query.length
    shelf.classList.toggle('filtering', !!query.length)
    let total = 0
    const current = $('[data-topic][aria-current]')?.dataset.topic
    for (const { el, name, entries } of lists) {
      let count = 0
      const prefix = normalize(name)
      for (const { item, text } of entries) {
        item.hidden = !query.every((word) => (prefix + text).includes(word))
        if (!item.hidden) count++
      }
      total += count
      el.hidden = query.length ? !count : el.dataset.list !== current
    }
    result.querySelector('span').textContent = query.length
      ? total
        ? '找到 ' + total + ' 条'
        : '没有匹配的内容'
      : ''
    history.replaceState({ ...history.state, lessonQuery: input.value }, '')
  }
  input.parentElement.hidden = false
  input.value = history.state?.lessonQuery || ''
  if (input.value) display()
  function clear() {
    if (!input.value) return
    input.value = ''
    display()
  }
  $('[data-reset-lessons]').onclick = () => {
    clear()
    input.focus()
  }
  input.oninput = display
  input.onkeydown = (e) => {
    if (e.key === 'Escape') {
      clear()
      input.blur()
    }
    if (e.key === 'Enter' && !e.isComposing) {
      e.preventDefault()
      const rows = all(
        '.subjects [data-list]:not([hidden]) .shelf-item:not([hidden]) > a, .subjects [data-list]:not([hidden]) > a.study-row:not([hidden])',
      )
      if (rows.length === 1) rows[0].click()
      else rows[0]?.focus()
    }
  }
  shelf.addEventListener('topicchange', clear, { signal })
}

// The checkmark is a local reading marker. It never changes course grades.
function readingMarks(signal) {
  const article = $('.reader article:not([data-unlisted])')
  const slug = $('main').dataset.page
  const cards = all('.catalog [data-subject]')
  const lesson = $('[data-study]')
  const toggles = []
  if (article) {
    const bottom = make('div')
    bottom.className = 'end-mark'
    const action = make('button')
    action.append(icon('circle-check'), make('span'))
    action.dataset.read = ''
    bottom.append(action)
    article.querySelector('.prose').after(bottom)
    const top = make('button')
    top.append(icon('circle-check'))
    top.dataset.read = ''
    article.querySelector('.read-actions').append(top)
    toggles.push(action, top)
    for (const btn of toggles)
      btn.onclick = () => {
        const set = finished()
        const done = !set.has(slug)
        if (done) set.add(slug)
        else set.delete(slug)
        if (read('resume')?.slug === slug && done) write('resume', null)
        const stored = write('finished', [...set])
        refresh()
        toast((done ? '已标为读过' : '已取消已读') + (stored ? '' : ' · 仅在当前页面有效'))
        animate(btn.firstChild, [{ scale: 0.7 }, { scale: 1.12 }, { scale: 1 }], 300)
      }
  }
  function refresh() {
    const set = finished()
    const done = set.has(slug)
    for (const btn of toggles) {
      btn.setAttribute('aria-pressed', String(done))
      btn.title = done ? '取消已读' : '标为已读'
      btn.setAttribute('aria-label', btn.title)
      const label = btn.querySelector('span')
      if (label) label.textContent = done ? '已读完' : '标为已读'
    }
    for (const link of all('a[data-post]')) {
      const wasRead = set.has(link.dataset.post)
      const mark = link.querySelector('.already-read')
      if (!wasRead) {
        mark?.remove()
        continue
      }
      if (mark) continue
      const checked = icon('circle-check')
      checked.classList.add('already-read')
      checked.setAttribute('role', 'img')
      checked.setAttribute('aria-label', '已读')
      checked.removeAttribute('aria-hidden')
      link.querySelector('strong')?.append(checked)
    }
    for (const node of [...cards, ...(lesson ? [lesson] : [])]) {
      const added = node.querySelector('[data-course-count]')?.dataset.added
      const extra =
        node === lesson
          ? all('.cloud-shelf [data-post]').map((l) => l.dataset.post)
          : added?.split(' ').filter(Boolean) || []
      const names = [...node.dataset.members.split(' ').filter(Boolean), ...extra]
      const count = names.filter((name) => set.has(name)).length
      const previous = node.querySelector('.read-progress')
      if (!count) {
        previous?.remove()
        continue
      }
      const progress = previous || make('span')
      progress.className = 'read-progress'
      progress.textContent = '已读 ' + count + ' / ' + names.length
      if (!previous) node.querySelector(node === lesson ? '.course-cover .lead' : '.meta').append(progress)
      node.style.setProperty('--completed', (100 * count) / names.length + '%')
    }
  }
  refresh()
  window.addEventListener(
    'storage',
    (e) => {
      if (!e.key || e.key === 'moxiao-finished') {
        refresh()
        document.dispatchEvent(new Event('readingmarks'))
      }
    },
    { signal },
  )
  document.addEventListener('articleschange', refresh, { signal })
}

export function setupJournal(signal) {
  const compose = $('.compose-link')
  if ($('[data-studio]')) compose.setAttribute('aria-current', 'page')
  else compose.removeAttribute('aria-current')
  // A new note inherits the subject of the page that opened the studio.
  const origin = $('main').dataset.page.split('/')[0]
  const section = $('[data-story]')?.dataset.section || origin
  const course =
    $('[data-study]')?.dataset.study ||
    $('[data-story]')?.dataset.subject ||
    subjects.find((s) => s.code === $('.reader article')?.dataset.course)?.slug.slice('courses/'.length)
  const url = new URL(pageHref('write'), location.href)
  if (['campus', 'contests', 'research'].includes(section) && !$('[data-preface]')) {
    url.searchParams.set('section', section)
  } else if (course) {
    url.searchParams.set('section', 'courses')
    url.searchParams.set('course', course)
  }
  compose.href = url.href
  const sky = $('[data-view-sky]')
  if (sky) sky.onclick = () => $('#theme').click()
  colleges()
  lessons(signal)
  readingMarks(signal)
  photographs(signal)
}

// Public photos keep their original aspect ratio and remain keyboard accessible.
function photographs(signal) {
  const main = $('main')
  const gallery = $('#photo-view'),
    photo = gallery.querySelector('img')
  const info = $('[data-photo-info]'),
    area = gallery.querySelector('.photo-canvas')
  const close = $('[data-light-close]'),
    less = $('[data-zoom-out]'),
    more = $('[data-zoom-in]'),
    reset = $('[data-zoom-reset]')
  let current,
    images = [],
    level = 1,
    x = 0,
    y = 0,
    moved = false,
    distance = 0
  const pointers = new Map()
  function thumbnails() {
    return Array.from(
      main.querySelectorAll('.prose img, .jot img, .public-heading img, .profile img'),
    ).filter((img) => !img.closest('a,button,[data-rich]') && !img.hidden)
  }
  function prepare() {
    for (const img of thumbnails()) {
      if (img.hasAttribute('data-photo')) continue
      img.dataset.photo = ''
      img.tabIndex = 0
      img.setAttribute('role', 'button')
      img.setAttribute('aria-label', '查看大图' + (img.alt ? '，' + img.alt : ''))
      img.setAttribute('aria-haspopup', 'dialog')
    }
  }
  const bound = (v, m) => Math.max(-m, Math.min(v, m))
  function place() {
    const horiz = Math.max(0, (photo.clientWidth * level - area.clientWidth) / 2)
    const vert = Math.max(0, (photo.clientHeight * level - area.clientHeight) / 2)
    x = bound(x, horiz)
    y = bound(y, vert)
    photo.style.transform = 'translate3d(' + x + 'px,' + y + 'px,0) scale(' + level + ')'
    area.classList.toggle('zoomed', level > 1)
    reset.textContent = Math.round(level * 100) + '%'
    more.disabled = level >= 5
    less.disabled = level <= 1
  }
  function zoom(n, point) {
    const next = Math.min(5, Math.max(1, n))
    const ratio = next / level
    const rect = area.getBoundingClientRect()
    x = x * ratio + (point ? (point.clientX - rect.left - rect.width / 2) * (1 - ratio) : 0)
    y = y * ratio + (point ? (point.clientY - rect.top - rect.height / 2) * (1 - ratio) : 0)
    level = next
    place()
  }
  const steps = all('[data-photo-step]')
  function display(source) {
    current = source
    photo.alt = source.alt
    photo.referrerPolicy = 'no-referrer'
    photo.src = source.currentSrc || source.src
    const multi = images.length > 1
    for (const button of steps) button.hidden = !multi
    info.textContent =
      (multi ? images.indexOf(source) + 1 + ' / ' + images.length + '   ' : '') + source.alt
    if (!gallery.open) gallery.showModal()
    moved = false
    zoom(1)
  }
  function step(n) {
    if (images.length < 2) return
    display(images[(images.indexOf(current) + n + images.length) % images.length])
  }
  function show(event) {
    if (!event.target.matches('[data-photo]')) return
    event.preventDefault()
    images = thumbnails().filter((img) => img.getClientRects().length)
    display(event.target)
  }
  prepare()
  if (main.querySelector('[data-notes],.post-preview')) {
    const target = main.querySelector('[data-notes],.post-preview')
    const updates = new MutationObserver(prepare)
    updates.observe(target, { childList: true, subtree: true })
    signal.addEventListener('abort', () => updates.disconnect(), { once: true })
  }
  main.addEventListener('click', show, { signal })
  main.addEventListener(
    'keydown',
    (event) => {
      if (event.key === 'Enter' || event.key === ' ') show(event)
    },
    { signal },
  )
  for (const b of steps) b.onclick = () => step(Number(b.dataset.photoStep))
  less.onclick = () => zoom(level - 0.5)
  more.onclick = () => zoom(level + 0.5)
  reset.onclick = () => zoom(1)
  close.onclick = () => gallery.close()
  gallery.onclose = () => {
    pointers.clear()
    photo.removeAttribute('src')
    images = []
    current = null
  }
  gallery.onclick = (e) => {
    if (moved) {
      moved = false
      return
    }
    if (e.target === area || e.target === gallery) gallery.close()
    if (e.target === photo) zoom(level > 1 ? 1 : 2, e)
  }
  gallery.onkeydown = (e) => {
    if (e.key === 'ArrowRight') step(1)
    else if (e.key === 'ArrowLeft') step(-1)
    else if (e.key === '+' || e.key === '=') zoom(level + 0.5)
    else if (e.key === '-') zoom(level - 0.5)
    else if (e.key === '0') zoom(1)
    else return
    e.preventDefault()
  }
  area.addEventListener(
    'wheel',
    (e) => {
      e.preventDefault()
      zoom(level - Math.sign(e.deltaY) * 0.25, e)
    },
    { passive: false, signal },
  )
  const span = () => {
    const [a, b] = pointers.values()
    return Math.max(1, Math.hypot(a.x - b.x, a.y - b.y))
  }
  photo.onpointerdown = (e) => {
    if (e.button !== 0) return
    moved = false
    photo.setPointerCapture(e.pointerId)
    pointers.set(e.pointerId, { x: e.clientX, y: e.clientY, startX: e.clientX, startY: e.clientY })
    if (pointers.size === 2) distance = span()
  }
  photo.onpointermove = (e) => {
    const prev = pointers.get(e.pointerId)
    if (!prev) return
    const dx = e.clientX - prev.x,
      dy = e.clientY - prev.y
    prev.x = e.clientX
    prev.y = e.clientY
    if (pointers.size === 2) {
      const now = span()
      zoom((level * now) / distance)
      distance = now
      moved = true
    } else if (moved || Math.hypot(prev.x - prev.startX, prev.y - prev.startY) > 5) {
      moved = true
      x += dx
      y += dy
      place()
    }
  }
  photo.onpointercancel = (e) => pointers.delete(e.pointerId)
  photo.onpointerup = (e) => {
    const start = pointers.get(e.pointerId)
    pointers.delete(e.pointerId)
    if (!start || level !== 1 || !moved || pointers.size) return
    const dx = e.clientX - start.startX
    if (Math.abs(dx) > Math.max(60, Math.abs(e.clientY - start.startY))) {
      step(dx < 0 ? 1 : -1)
      moved = true
    }
  }
  window.addEventListener(
    'resize',
    () => {
      if (gallery.open) place()
    },
    { signal },
  )
  signal.addEventListener(
    'abort',
    () => {
      if (gallery.open) gallery.close()
      // The dialog stays mounted across page transitions.
      for (const el of [gallery, photo, close, reset, more, less, ...steps])
        el.onclick =
          el.onkeydown =
          el.onpointerup =
          el.onpointerdown =
          el.onpointermove =
          el.onpointercancel =
            null
      photo.removeAttribute('src')
      gallery.onclose = null
    },
    { once: true },
  )
}
