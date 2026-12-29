import { searchPosts, loadSearchPosts } from './posts.js'
import { pageHref, favorites, icon, make, read, searchHits, write } from './library.js?v=2'

function markedText(text, query) {
  const fragment = document.createDocumentFragment()
  const terms = query
    .trim()
    .split(/\s+/)
    .filter(Boolean)
    .map((word) => word.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'))
  if (!terms.length) return document.createTextNode(text)
  const pieces = text.split(new RegExp('(' + terms.join('|') + ')', 'ig'))
  pieces.forEach((word, n) => fragment.append(n % 2 ? make('mark', word) : word))
  return fragment
}

export function installFinder(closeNav) {
  const dialog = document.getElementById('finder')
  const input = dialog.querySelector('input')
  const items = dialog.querySelector('#results')
  const count = dialog.querySelector('[data-count]')
  const scopes = [...dialog.querySelectorAll('[data-scope]')]
  const courses = JSON.parse(document.getElementById('course-entries').textContent)
  function fitKeyboard() {
    if (dialog.open && window.visualViewport)
      dialog.style.setProperty('--visible-height', window.visualViewport.height + 'px')
  }
  window.visualViewport?.addEventListener('resize', fitKeyboard)
  let selected = 0
  let scope = 'all'
  let loading
  const base = () => document.body.dataset.base
  function load() {
    if (window.entries) return Promise.resolve(window.entries)
    if (!loading)
      loading = new Promise((resolve, reject) => {
        const script = document.createElement('script')
        script.src = base() + 'assets/search.js?v=2'
        script.onload = () => resolve(window.entries)
        script.onerror = () => {
          loading = null
          reject(Error())
        }
        document.head.append(script)
      })
    return loading
  }
  function point(index, scroll) {
    if (!items.querySelector('[role=option]')) return
    items.children[selected]?.removeAttribute('aria-selected')
    selected = (index + items.children.length) % items.children.length
    const option = items.children[selected]
    input.setAttribute('aria-activedescendant', option.id)
    option.setAttribute('aria-selected', 'true')
    if (scroll) option.scrollIntoView({ block: 'nearest' })
  }
  function render() {
    for (const tab of scopes) tab.setAttribute('aria-pressed', String(tab.dataset.scope === scope))
    if (!window.entries) return
    const q = input.value.slice(0, 120)
    const saved = favorites()
    const hits = searchHits([...courses, ...searchPosts(), ...window.entries], q, scope, saved)
    const content = document.createDocumentFragment()
    input.removeAttribute('aria-activedescendant')
    count.textContent = hits.length + ' 项'
    for (const [i, { entry, rank }] of hits.entries()) {
      const result = make('a')
      result.id = 'hit-' + i
      result.role = 'option'
      result.href = pageHref(entry.slug)
      result.tabIndex = -1
      const badge = make('span')
      badge.className = 'badge ' + entry.color
      badge.append(icon(entry.icon))
      const summary = make('span')
      const title = make('b')
      title.append(markedText(entry.title, q))
      const subtitle = make('small')
      subtitle.append(markedText(entry.category, q))
      if (rank === 1 && entry.text) {
        const pos = Math.max(
          0,
          ...q
            .trim()
            .toLowerCase()
            .split(/\s+/)
            .map((s) => entry.text.toLowerCase().indexOf(s)),
        )
        const from = Math.max(0, pos - 10)
        subtitle.append(' · ', markedText((from ? '…' : '') + entry.text.slice(from, pos + 42), q))
      }
      summary.append(title, subtitle)
      result.append(badge, summary, icon(saved.has(entry.slug) ? 'bookmark' : 'corner-down-left'))
      result.onpointermove = () => {
        if (selected !== i) point(i, false)
      }
      content.append(result)
    }
    if (!hits.length) {
      const empty = make('div')
      empty.className = 'no-hits'
      empty.append(
        icon(scope === 'saved' ? 'bookmark' : 'search-x'),
        make(
          'p',
          scope === 'saved' && !saved.size
            ? '点文章旁的书签，收藏会出现在这里。'
            : '没有找到，换个关键词试试。',
        ),
      )
      content.append(empty)
    }
    items.replaceChildren(content)
    items.scrollTop = 0
    selected = 0
    point(0, false)
  }
  async function open(mode = 'all') {
    closeNav()
    document.dispatchEvent(new Event('closeplayer'))
    scope = mode
    if (mode === 'saved') input.value = ''
    loadSearchPosts().catch(() => {})
    dialog.showModal()
    fitKeyboard()
    input.focus()
    input.select()
    render()
    if (window.entries) return
    items.replaceChildren(make('p', '正在加载索引…'))
    try {
      await load()
      render()
    } catch {
      items.replaceChildren(make('p', '暂时读不到索引，请重新打开搜索。'))
    }
  }
  for (const tab of scopes)
    tab.onclick = () => {
      scope = tab.dataset.scope
      render()
      input.focus()
    }
  input.oninput = render
  input.onkeydown = (e) => {
    if (e.isComposing) return
    if (e.key === 'Enter') {
      e.preventDefault()
      items.querySelector('[aria-selected=true]')?.click()
    } else if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault()
      point(selected + (e.key === 'ArrowDown' ? 1 : -1), true)
    }
  }
  dialog.onclick = (e) => {
    if (e.target === dialog) dialog.close()
  }
  document.querySelector('#search').onclick = () => open()
  if (/Mac|iPhone|iPad/.test(navigator.platform)) {
    document.querySelector('#search kbd').textContent = '⌘ K'
    document.querySelector('#search').setAttribute('aria-label', '搜索文章 ⌘ K')
  }
  window.addEventListener('keydown', (e) => {
    if (
      e.defaultPrevented ||
      e.isComposing ||
      e.target.closest?.('[data-studio] [contenteditable]') ||
      document.querySelector('dialog[open]:not(#finder)')
    )
      return
    const shortcut = (e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k'
    const slash =
      e.key === '/' &&
      !dialog.open &&
      !e.altKey &&
      !e.metaKey &&
      !e.ctrlKey &&
      !e.target.closest('input,textarea,select,[contenteditable]')
    if (shortcut || slash) {
      e.preventDefault()
      if (dialog.open) dialog.close()
      else open()
    }
  })
  document.addEventListener('click', (e) => {
    if (e.target.closest('[data-saved]')) open('saved')
  })
  document.addEventListener('articleindex', () => {
    if (dialog.open) render()
  })
  document.addEventListener('bookmarkschange', () => {
    if (dialog.open) render()
  })
  return function setupFinder(signal) {
    const saved = document.querySelector('[data-saved]')
    if (saved) saved.hidden = false
    const surprise = document.querySelector('[data-surprise]')
    if (!surprise) return
    surprise.onclick = async (event) => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || surprise.dataset.ready) return
      event.preventDefault()
      if (surprise.hasAttribute('aria-busy')) return
      surprise.setAttribute('aria-busy', 'true')
      try {
        const articles = [...searchPosts(), ...(await load())]
        if (signal.aborted) return
        const choices = articles.filter((p) => p.slug !== read('last-pick'))
        const entry = choices[Math.floor(Math.random() * choices.length)] || articles[0]
        if (entry) {
          write('last-pick', entry.slug)
          surprise.href = pageHref(entry.slug)
        }
        surprise.dataset.ready = 'true'
        surprise.click()
        delete surprise.dataset.ready
      } catch {
        if (!signal.aborted) location.assign(surprise.href)
      } finally {
        surprise.removeAttribute('aria-busy')
      }
    }
  }
}
