const $ = (selector) => document.querySelector(selector)
const all = (selector) => [...document.querySelectorAll(selector)]
const root = document.documentElement
const menu = $('#menu')
const nav = $('#nav')
const dialog = $('dialog')
const input = $('dialog input')
const base = document.body.dataset.base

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

$('#theme').onclick = () => {
  root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark'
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

for (const button of all('[data-year]')) {
  button.onclick = () => {
    const year = button.dataset.year
    for (const tab of all('[data-year]')) tab.setAttribute('aria-pressed', String(button === tab))
    let count = 0
    for (const group of all('[data-year-group]')) {
      group.hidden = year !== '全部' && year !== group.dataset.yearGroup
      if (!group.hidden) count++
    }
    $('.empty').hidden = count > 0
  }
}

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
    const first = { lab: 'lab00', project: 'hog', contest: 'hog-contest' }
    url.searchParams.set('hw', 'cs61a-' + (first[selected.dataset.topic] || 'hw01'))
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
  window.addEventListener('hashchange', showTopic)
  window.addEventListener('popstate', showTopic)
  showTopic()
}
