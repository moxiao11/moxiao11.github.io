// Only public article slugs and local UI preferences are persisted.
const memory = new Map()
const storageKey = (name) => 'moxiao-' + name
export function read(name, fallback = null) {
  if (memory.has(name)) return memory.get(name)
  try {
    return JSON.parse(localStorage.getItem(storageKey(name))) ?? fallback
  } catch {
    return fallback
  }
}
export function write(name, value) {
  memory.set(name, value)
  try {
    if (value === null) localStorage.removeItem(storageKey(name))
    else localStorage.setItem(storageKey(name), JSON.stringify(value))
    memory.delete(name)
    return true
  } catch {
    return false
  }
}
export function pageHref(slug) {
  const path = slug.startsWith('post/')
    ? 'post/index.html?id=' + encodeURIComponent(slug.slice(5))
    : slug + '/index.html'
  return document.body.dataset.base + path
}
export function icon(name) {
  const icons = document.querySelector('#ui-icons').content
  return (icons.querySelector('.lucide-' + name) || icons.querySelector('.lucide-book-open')).cloneNode(
    true,
  )
}
export function make(tag, text = '') {
  const node = document.createElement(tag)
  node.textContent = text
  return node
}
let timer
export function toast(message) {
  const note = document.querySelector('.feedback')
  clearTimeout(timer)
  note.textContent = message
  note.classList.add('show')
  timer = setTimeout(() => note.classList.remove('show'), 1700)
}
export function favorites() {
  const stored = read('bookmarks', [])
  return new Set(Array.isArray(stored) ? stored : [])
}
export function finished() {
  const stored = read('finished', [])
  return new Set(Array.isArray(stored) ? stored : [])
}
function mark(button, saved) {
  const label = saved ? '取消收藏' : '收藏文章'
  button.title = label
  button.setAttribute('aria-label', label)
  button.setAttribute('aria-pressed', String(saved))
}
function refreshMarks(saved) {
  for (const btn of document.querySelectorAll('[data-save]')) mark(btn, saved.has(btn.dataset.save))
  document.querySelector('[data-saved]')?.classList.toggle('has-saved', saved.size > 0)
}
function updateMarks() {
  refreshMarks(favorites())
  document.dispatchEvent(new Event('bookmarkschange'))
}
export function installBookmarks() {
  window.addEventListener('storage', (event) => {
    if (!event.key || event.key === storageKey('bookmarks')) updateMarks()
  })
  document.addEventListener('click', (event) => {
    const button = event.target.closest('[data-save]')
    if (!button) return
    const saved = favorites()
    const slug = button.dataset.save
    if (saved.has(slug)) saved.delete(slug)
    else saved.add(slug)
    const permanent = write('bookmarks', [...saved])
    updateMarks()
    toast((saved.has(slug) ? '已加入收藏' : '已取消收藏') + (permanent ? '' : ' · 仅当前页面有效'))
  })
}
function resume(container) {
  const saved = read('resume')
  container.hidden = true
  if (
    !saved ||
    !/^[a-z0-9-]+\/[a-z0-9-]+$/.test(saved.slug) ||
    !(saved.progress > 0 && saved.progress < 100)
  )
    return
  const link = make('a')
  link.href = pageHref(saved.slug) + (saved.heading ? '#' + encodeURIComponent(saved.heading) : '')
  if (Number.isFinite(saved.offset)) link.dataset.resumeOffset = saved.offset
  const title = make('span', saved.title)
  title.title = saved.title
  const meter = make('small', saved.progress + '%')
  meter.style.setProperty('--percent', saved.progress + '%')
  link.append(icon('book-open'), make('b', '接着读'), title, meter)
  const clear = make('button')
  clear.append(icon('x'))
  clear.setAttribute('aria-label', '清除这条阅读记录')
  clear.title = '清除记录'
  clear.onclick = () => {
    write('resume', null)
    container.hidden = true
  }
  container.replaceChildren(link, clear)
  container.hidden = false
}

export const normalize = (text) =>
  text.normalize('NFKC').toLowerCase().replace(/\s+/g, '').replaceAll('cs:app', 'csapp')
export const keywords = (query) => query.trim().split(/\s+/).map(normalize).filter(Boolean)
export function searchHits(entries, query, scope, saved) {
  const tokens = keywords(query)
  const whole = tokens.join('')
  const matches = []
  for (const entry of entries) {
    if (scope === 'saved' && !saved.has(entry.slug)) continue
    if (scope === 'course' && !entry.course) continue
    if (scope === 'post' && entry.course) continue
    const title = normalize(entry.title)
    const head = title + normalize(entry.category) + normalize(entry.slug)
    let rank = 0
    if (whole) {
      if (title === whole) rank = 10
      else if (title.startsWith(whole)) rank = 9
      else if (title.includes(whole)) rank = 8
      else if (tokens.every((token) => head.includes(token))) rank = 6
      else {
        const body = head + normalize(entry.text || '')
        if (!tokens.every((token) => body.includes(token))) continue
        rank = 1
      }
    }
    matches.push({ entry, rank })
  }
  return matches.sort((a, b) => b.rank - a.rank)
}

export function setupLibrary(signal) {
  const container = document.querySelector('[data-resume]')
  if (container) {
    resume(container)
    window.addEventListener(
      'storage',
      (event) => {
        if (!event.key || event.key === storageKey('resume')) resume(container)
      },
      { signal },
    )
  }
  const layout = document.querySelector('.layout-options')
  if (layout) {
    const set = (mode) => {
      layout.closest('.catalog').dataset.layout = mode
      for (const b of layout.children) b.setAttribute('aria-pressed', String(b.dataset.layout === mode))
    }
    for (const b of layout.children)
      b.onclick = () => {
        set(b.dataset.layout)
        write('courses-view', b.dataset.layout)
      }
    set(read('courses-view') === 'rows' ? 'rows' : 'cards')
    layout.hidden = false
  }
  const archive = document.querySelector('.archive-tools')
  function wrapRows() {
    for (const row of document.querySelectorAll(
      '.archive-list > a, .subject-page a.study-row:not([target]), .subject-page a.row',
    )) {
      if (row.closest('.shelf-item')) continue
      const slug = row.dataset.post || row.pathname.match(/(courses\/[a-z0-9-]+)\/index\.html$/)?.[1]
      if (!slug) continue
      row.dataset.post = slug
      const item = make('div')
      item.className = 'shelf-item'
      const button = make('button')
      button.dataset.save = slug
      button.append(icon('bookmark'))
      row.replaceWith(item)
      item.append(row, button)
    }
    refreshMarks(favorites())
  }
  wrapRows()
  document.addEventListener('articleschange', wrapRows, { signal })
  if (!archive) return
  archive.hidden = false
  const filter = archive.querySelector('input')
  const only = archive.querySelector('[data-only-saved]')
  const completed = archive.querySelector('[data-only-read]')
  const section = archive.querySelector('select')
  const lines = () =>
    Array.from(document.querySelectorAll('.archive-list .shelf-item'), (item) => {
      const row = item.querySelector('a')
      return {
        item,
        group: row.dataset.group,
        slug: row.dataset.post,
        text: normalize(row.textContent + row.dataset.post),
      }
    })
  // Keep the filter with this history entry so Back restores the same list.
  const state = history.state?.archive
  section.value = state?.section || ''
  filter.value = state?.query || ''
  only.setAttribute('aria-pressed', String(!!state?.onlySaved))
  completed.setAttribute('aria-pressed', String(!!state?.onlyRead))
  function apply() {
    const saved = favorites()
    const checked = finished()
    const reads = completed.getAttribute('aria-pressed') === 'true'
    const tokens = keywords(filter.value)
    const onlySaved = only.getAttribute('aria-pressed') === 'true'
    let n = 0
    for (const { item, group, slug, text } of lines()) {
      item.hidden =
        (reads && !checked.has(slug)) ||
        (section.value && group !== section.value) ||
        (onlySaved && !saved.has(slug)) ||
        !tokens.every((token) => text.includes(token))
      if (!item.hidden) n++
    }
    archive.querySelector('[data-total]').textContent = n + ' 篇'
    const absent = document.querySelector('[data-absent]')
    absent.hidden = n > 0
    if (!n)
      absent.textContent =
        reads && !checked.size
          ? '还没有标记为已读的文章。'
          : onlySaved && !saved.size
            ? '还没有收藏。点文章旁的书签就能存下它。'
            : '没有匹配的文章。'
  }
  function updateFilter() {
    apply()
    const archive = {
      section: section.value,
      query: filter.value,
      onlyRead: completed.getAttribute('aria-pressed') === 'true',
      onlySaved: only.getAttribute('aria-pressed') === 'true',
    }
    history.replaceState({ ...history.state, archive }, '')
  }
  section.onchange = updateFilter
  document.addEventListener('articleschange', apply, { signal })
  filter.oninput = updateFilter
  for (const button of [only, completed])
    button.onclick = () => {
      button.setAttribute('aria-pressed', String(button.getAttribute('aria-pressed') !== 'true'))
      updateFilter()
    }
  document.addEventListener('bookmarkschange', apply, { signal })
  document.addEventListener('readingmarks', apply, { signal })
  apply()
}
