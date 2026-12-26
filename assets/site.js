const $ = (selector) => document.querySelector(selector)
const all = (selector) => [...document.querySelectorAll(selector)]
const root = document.documentElement
const menu = $('#menu')
const nav = $('#nav')
const dialog = $('dialog')
const input = $('dialog input')
let base = document.body.dataset.base

function setupDownloads() {
  // Suggest the desktop when the browser supports a file picker.
  const homework = $('[data-homework]')
  if (homework && typeof window.showSaveFilePicker === 'function') {
    const status = $('[data-download-status]')
    homework.addEventListener('click', async (event) => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return
      event.preventDefault()
      if (homework.ariaBusy === 'true') return
      homework.ariaBusy = 'true'
      status.textContent = ''
      try {
        const handle = await window.showSaveFilePicker({
          suggestedName: homework.download,
          startIn: 'desktop',
          types: [{ description: 'ZIP 作业包', accept: { 'application/zip': ['.zip'] } }],
        })
        status.textContent = '正在下载…'
        const response = await fetch(homework.href)
        if (!response.ok) throw Error('下载失败')
        const data = await response.blob()
        if ((await data.slice(0, 4).text()) !== 'PK\x03\x04') throw Error('无效的作业包')
        const stream = await handle.createWritable()
        await stream.write(data)
        await stream.close()
        status.textContent = '已保存，解压到桌面即可。'
      } catch (error) {
        if (error.name === 'AbortError') return
        status.textContent = '已切换到浏览器下载，请查看下载列表。'
        const link = document.createElement('a')
        link.href = homework.href
        link.download = homework.download
        link.click()
      } finally {
        homework.ariaBusy = 'false'
      }
    })
  }

  // Browsers may display raw GitHub files as plain text.
  const notebook = $('[data-notebook-download]')
  if (notebook) {
    notebook.addEventListener('click', async (event) => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return
      event.preventDefault()
      if (notebook.ariaBusy === 'true') return
      notebook.ariaBusy = 'true'
      try {
        const path = notebook.pathname.replace('/raw/refs/heads/', '/refs/heads/')
        const response = await fetch('https://raw.githubusercontent.com' + path)
        if (!response.ok) throw Error('笔记本下载失败')
        const link = document.createElement('a')
        link.download = path.split('/').pop()
        link.href = URL.createObjectURL(await response.blob())
        link.click()
        setTimeout(() => URL.revokeObjectURL(link.href), 30000)
      } catch {
        location.assign(notebook.href)
      } finally {
        notebook.ariaBusy = 'false'
      }
    })
  }
}

function campusLight() {
  const art = $('.hero-art')
  if (!art) return
  const dark = root.dataset.theme === 'dark'
  art.src = base + 'assets/' + (dark ? 'twilight.webp' : 'summer.webp')
  art.alt = dark
    ? '月牙挂在校园钟楼旁，少年骑车经过亮着灯的教学楼'
    : '树影斑驳，骑车的少年经过校园钟楼，一架纸飞机划过蓝天'
}
$('#theme').onclick = () => {
  root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark'
  campusLight()
  try {
    localStorage.setItem('theme', root.dataset.theme)
  } catch {}
}
function showNav(open) {
  menu.setAttribute('aria-expanded', String(open))
  nav.classList.toggle('open', open)
}
menu.onclick = () => showNav(!nav.classList.contains('open'))
document.addEventListener('click', (e) => {
  if (!menu.contains(e.target) && !nav.contains(e.target)) showNav(false)
})

const normalize = (value) => value.toLowerCase().replace(/\s/g, '')
function results() {
  const q = normalize(input.value)
  const items = $('#results')
  items.replaceChildren()
  for (const entry of window.entries) {
    const title = entry.category + ' · ' + entry.title
    if (!normalize(title + ' ' + entry.text).includes(q)) continue
    const a = document.createElement('a')
    const excerpt = document.createElement('small')
    a.href = base + entry.slug + '/index.html'
    a.textContent = entry.title
    const start = Math.max(0, entry.text.toLowerCase().indexOf(input.value.toLowerCase()) - 18)
    excerpt.textContent = entry.category + (q ? ' · …' + entry.text.slice(start, start + 60) + '…' : '')
    a.append(excerpt)
    items.append(a)
  }
  if (!items.children.length) items.innerHTML = '<p>没有找到相关文章，换个关键词试试。</p>'
}
function openSearch() {
  showNav(false)
  dialog.showModal()
  input.focus()
  input.select()
  if (window.entries) return results()
  const script = document.createElement('script')
  script.src = base + 'assets/search.js'
  $('#results').innerHTML = '<p>读取文章中…</p>'
  script.onload = results
  script.onerror = () => {
    $('#results').innerHTML = '<p>搜索索引读取失败，请重新打开搜索。</p>'
  }
  document.head.append(script)
}
$('#search').onclick = openSearch
if (/Mac|iPhone|iPad/.test(navigator.platform)) $('kbd').textContent = '⌘ K'
window.addEventListener('keydown', (e) => {
  if ($('#writer[open]')) return
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
    e.preventDefault()
    if (dialog.open) dialog.close()
    else openSearch()
  }
  if (e.key === 'Escape' && !e.isComposing) {
    showNav(false)
    if (dialog.open) {
      e.preventDefault()
      dialog.close()
    }
  }
  if (dialog.open && ['ArrowDown', 'ArrowUp'].includes(e.key)) {
    const list = [input, ...all('#results a')]
    const next = list.indexOf(document.activeElement) + (e.key === 'ArrowDown' ? 1 : -1)
    e.preventDefault()
    list[(next + list.length) % list.length].focus()
  }
})
input.oninput = () => {
  if (window.entries) results()
}
input.onkeydown = (e) => {
  if (e.key === 'Enter' && !e.isComposing) {
    e.preventDefault()
    $('#results a')?.click()
  }
}
dialog.onclick = (e) => {
  if (e.target === dialog) dialog.close()
}
window.onpageshow = () => {
  dialog.close()
  showNav(false)
}

function setupArticle(signal) {
  for (const code of all('pre code')) {
    const button = document.createElement('button')
    const label = code.parentElement.classList.contains('example') ? '复制写法' : '复制代码'
    button.textContent = label
    button.onclick = async () => {
      try {
        await navigator.clipboard.writeText(code.textContent)
        button.textContent = '已复制'
      } catch {
        window.getSelection().selectAllChildren(code)
        button.textContent = '已选中，请手动复制'
      }
      setTimeout(() => {
        button.textContent = label
      }, 2000)
    }
    code.before(button)
  }

  // Keep course links shareable and preserve the selected list on back navigation.
  const subjects = $('.subjects')
  if (subjects) {
    const tabs = all('[data-topic]')
    const grades = $('[data-course-grade]')
    function showTopic() {
      const selected = tabs.find((tab) => tab.hash === location.hash) || tabs[0]
      for (const tab of tabs) {
        if (tab === selected) tab.setAttribute('aria-current', 'location')
        else tab.removeAttribute('aria-current')
      }
      const url = new URL(grades.href)
      url.searchParams.set('hw', selected.dataset.grade)
      grades.href = url.href
      for (const list of all('[data-list]')) list.hidden = list.dataset.list !== selected.dataset.topic
    }
    for (const tab of tabs) {
      tab.addEventListener('click', (event) => {
        if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return
        event.preventDefault()
        if (location.hash !== tab.hash) history.pushState(null, '', tab.hash)
        showTopic()
      })
    }
    subjects.classList.add('enhanced')
    window.addEventListener('hashchange', showTopic, { signal })
    window.addEventListener('popstate', showTopic, { signal })
    showTopic()
  }
}

function setupNow(signal) {
  const now = $('.now')
  if (!now) return
  const items = () => all('[data-activities] > *')
  const rotate = $('[data-rotate]')
  if (!rotate) return
  function next() {
    const entries = items()
    if (entries.length < 2) return
    const current = entries.findIndex((entry) => !entry.hidden)
    if (current >= 0) entries[current].hidden = true
    entries[(current + 1) % entries.length].hidden = false
  }
  rotate.onclick = next
  const motion = matchMedia('(prefers-reduced-motion: reduce)')
  const timer = setInterval(() => {
    if (!motion.matches && !document.hidden && !now.matches(':hover, :focus-within')) next()
  }, 8000)
  signal.addEventListener('abort', () => clearInterval(timer), { once: true })
}

function setupTimeline(signal) {
  const timeline = $('.timeline')
  if (!timeline) return
  const stages = all('.stages [data-stage]')
  const labels = stages.map((item) => item.dataset.stage)
  const buttons = all('button[data-stage]')
  const [year, month] = timeline.dataset.start.split('-').map(Number)
  const day = 86400000
  const start = (i) => Date.UTC(year + i, month - 1, 1)
  const chinaDate = new Intl.DateTimeFormat('sv-SE', { timeZone: 'Asia/Shanghai' })
  let current
  function select() {
    if (!buttons.length) return
    const wanted = stages.find((s) => '#' + s.id === location.hash)
    const selected = wanted?.dataset.stage || (location.hash ? '全部' : labels[current] || '全部')
    for (const item of buttons)
      item.setAttribute('aria-pressed', String(item.dataset.stage === selected))
    for (const item of all('.life [data-period], .life [data-year-group]')) {
      item.hidden = selected !== '全部' && selected !== (item.dataset.period || item.dataset.yearGroup)
    }
    for (const empty of all('[data-none]')) {
      empty.hidden = !!empty.parentElement.querySelector(
        '[data-period]:not([hidden]),[data-year-group]:not([hidden])',
      )
    }
  }
  function update() {
    const today = Date.parse(chinaDate.format(new Date()))
    const elapsed = Math.floor((today - start(0)) / day) + 1
    const sheet = $('.day-sheet')
    if (sheet) {
      const date = new Date(today)
      $('[data-month]').textContent = date.getUTCMonth() + 1 + ' 月'
      $('[data-date]').textContent = String(date.getUTCDate()).padStart(2, '0')
      $('[data-week]').textContent = '星期' + '日一二三四五六'[date.getUTCDay()]
      $('[data-since]').textContent =
        elapsed > 0 && today < start(4) ? '入学第 ' + elapsed + ' 天' : '大学四年'
      sheet.hidden = false
    }
    const i = stages.findIndex((_, n) => today >= start(n) && today < start(n + 1))
    const fraction = Math.max(0, Math.min(1, (today - start(0)) / (start(4) - start(0))))
    timeline.style.setProperty('--travel', fraction * 100 + '%')
    $('[data-day]').textContent =
      i >= 0
        ? labels[i] + ' · 入学第 ' + elapsed + ' 天'
        : elapsed < 1
          ? '距离入学还有 ' + (1 - elapsed) + ' 天'
          : year + ' — ' + (year + 4)
    for (const [n, stage] of stages.entries()) {
      stage.classList.toggle('passed', today >= start(n + 1))
      if (i === n) stage.setAttribute('aria-current', 'date')
      else stage.removeAttribute('aria-current')
    }
    if (current !== i) {
      current = i
      select()
    }
  }
  for (const item of buttons) {
    item.onclick = () => {
      const hash = '#' + (item.id || 'all')
      if (location.hash !== hash) history.pushState(null, '', hash)
      select()
    }
  }
  update()
  const timer = setInterval(update, 60000)
  signal.addEventListener('abort', () => clearInterval(timer), { once: true })
  document.addEventListener('deskupdate', select, { signal })
  window.addEventListener('hashchange', select, { signal })
  window.addEventListener('popstate', select, { signal })
}

let page
function setupPage() {
  page?.abort()
  page = new AbortController()
  setupDownloads()
  setupArticle(page.signal)
  campusLight()
  setupNow(page.signal)
  setupTimeline(page.signal)
}
setupPage()

// Keep the audio element and local files alive across static article pages.
// Unenhanced links, downloads, other sites and file previews retain native navigation.
if (location.protocol.startsWith('http')) {
  let shown = location.pathname + location.search
  let pending
  const site = new URL(base, location.href)
  // The favicon can be requested again after pushState changes directory depth.
  const favicon = $('link[rel=icon]')
  favicon.href = favicon.href
  const logo = $('.brand img')
  logo.src = logo.src
  const key = (url) => url.pathname + url.search
  function jump(url, top) {
    if (typeof top === 'number') return window.scrollTo(0, top)
    let anchor
    try {
      anchor = document.getElementById(decodeURIComponent(url.hash.slice(1)))
    } catch {}
    if (anchor && !anchor.matches('[data-topic],[data-stage]')) anchor.scrollIntoView()
    else window.scrollTo(0, 0)
  }
  async function follow(url, back = false) {
    pending?.abort()
    const task = new AbortController()
    const timer = setTimeout(() => task.abort(), 12000)
    pending = task
    try {
      const res = await fetch(url, { signal: task.signal, redirect: 'error' })
      if (!res.ok || !res.headers.get('content-type')?.includes('text/html')) throw Error()
      const doc = new DOMParser().parseFromString(await res.text(), 'text/html')
      const main = doc.querySelector('main.wrap')
      if (!main || !doc.body.dataset.base || !doc.querySelector('#nav')) throw Error()
      if (pending !== task) return
      if (!back) {
        history.replaceState({ ...history.state, top: scrollY }, '', location.href)
        history.pushState(null, '', url)
      }
      shown = key(url)
      dialog.close()
      showNav(false)
      document.title = doc.title
      base = document.body.dataset.base = doc.body.dataset.base
      $('.brand').href = base + 'index.html'
      nav.replaceChildren(...doc.querySelector('#nav').children)
      if (doc.querySelector('link[href$="katex.min.css"]') && !$('link[href$="katex.min.css"]')) {
        const style = document.createElement('link')
        style.rel = 'stylesheet'
        style.href = base + 'assets/katex.min.css'
        document.head.append(style)
      }
      $('main').replaceWith(main)
      main.tabIndex = -1
      main.focus({ preventScroll: true })
      setupPage()
      document.dispatchEvent(new Event('pagechange'))
      jump(url, back ? history.state?.top : undefined)
    } catch {
      if (pending === task) {
        if (back || url.href === location.href) location.reload()
        else location.assign(url.href)
      }
    } finally {
      clearTimeout(timer)
      if (pending === task) pending = null
    }
  }
  document.addEventListener('click', (event) => {
    const link = event.target.closest('a[href]')
    if (
      !link ||
      event.defaultPrevented ||
      event.button !== 0 ||
      event.metaKey ||
      event.ctrlKey ||
      event.altKey ||
      event.shiftKey ||
      link.target ||
      link.hasAttribute('download')
    )
      return
    const url = new URL(link.href)
    if (
      url.origin !== site.origin ||
      !url.pathname.startsWith(site.pathname) ||
      !url.pathname.endsWith('/index.html')
    )
      return
    if (key(url) === shown) {
      if (dialog.open) dialog.close()
      if (!location.hash && !url.hash) {
        event.preventDefault()
        showNav(false)
        window.scrollTo(0, 0)
      }
      return
    }
    event.preventDefault()
    follow(url)
  })
  window.addEventListener('popstate', () => {
    pending?.abort()
    pending = null
    if (key(location) !== shown) follow(new URL(location.href), true)
  })
}
