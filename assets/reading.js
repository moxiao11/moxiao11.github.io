import { icon, make, read, write, toast, finished } from './library.js?v=2'

// Keep the relative position inside a chapter when the screen or font size changes.
function chapterBounds(article, heading) {
  const start = heading || article
  const next = Array.from(article.querySelectorAll('.prose h2[id]')).find(
    (node) => !heading || heading.compareDocumentPosition(node) & Node.DOCUMENT_POSITION_FOLLOWING,
  )
  const top = start.getBoundingClientRect().top
  const bottom = next?.getBoundingClientRect().top ?? article.getBoundingClientRect().bottom
  const padding = parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop) || 0
  return { distance: top - padding, length: Math.max(1, bottom - top) }
}
export function restoreReading(heading, offset) {
  const article = document.querySelector('.reader article')
  if (!article || !Number.isFinite(offset) || offset < 0 || offset > 1) return false
  const { distance, length } = chapterBounds(article, heading)
  window.scrollBy(0, distance + length * offset)
  return true
}

async function share(url, button) {
  try {
    await navigator.clipboard.writeText(url.href)
    button.classList.add('copied')
    toast('已复制链接')
    setTimeout(() => button.classList.remove('copied'), 1500)
  } catch {
    window.prompt('复制这个链接', url.href)
  }
}

export function setupReading(signal) {
  const article = document.querySelector('.reader article')
  const line = document.querySelector('.read-line')
  line.style.transform = 'scaleX(0)'
  if (!article) return
  const slug = document.querySelector('main').dataset.page
  const title = [article.dataset.course, article.querySelector('h1').textContent]
    .filter(Boolean)
    .join(' · ')
  const tools = article.querySelector('.read-actions')
  tools.hidden = false
  const scale = tools.querySelector('[data-scale]')
  const sizes = ['regular', 'large', 'larger']
  const sizeLabels = ['标准字号', '大号字', '特大号字']
  let size = Math.max(0, sizes.indexOf(read('text-size')))
  function applySize() {
    article.dataset.size = sizes[size]
    scale.title = '正文字号 · ' + sizeLabels[size]
    scale.querySelector('span').textContent = size === 2 ? '−' : '+'
    scale.setAttribute('aria-label', scale.textContent + ' 调整正文字号')
  }
  applySize()
  scale.onclick = () => {
    size = (size + 1) % sizes.length
    write('text-size', sizes[size])
    applySize()
    toast(sizeLabels[size])
    sync()
  }
  const copy = tools.querySelector('[data-share]')
  copy.onclick = () =>
    share(
      new URL(location.pathname + (slug.startsWith('post/') ? location.search : ''), location.origin),
      copy,
    )
  const toc = document.querySelector('.toc')
  const reader = article.closest('.reader')
  const leave = make('button')
  leave.className = 'leave-reading'
  leave.append(icon('shrink'), make('span', '退出专注'))
  leave.title = '退出专注阅读'
  leave.setAttribute('aria-label', leave.title)
  const focus = make('button')
  focus.dataset.zenReading = ''
  focus.title = '专注阅读'
  focus.setAttribute('aria-label', focus.title)
  focus.setAttribute('aria-pressed', 'false')
  focus.append(icon('expand'))
  tools.append(focus)
  reader.append(leave)
  function enter(active) {
    const nearTop = scrollY < 120
    const at = current?.heading
    const { distance, length } = chapterBounds(article, at)
    reader.classList.toggle('focus-reading', active)
    const label = active ? '退出专注阅读' : '专注阅读'
    focus.title = label
    focus.setAttribute('aria-label', label)
    focus.setAttribute('aria-pressed', String(active))
    focus.replaceChildren(icon(active ? 'shrink' : 'expand'))
    if (!nearTop) restoreReading(at, Math.min(1, Math.max(0, -distance / length)))
    else scrollTo(0, 0)
    if (!active) focus.focus({ preventScroll: true })
    paint()
  }
  focus.onclick = () => enter(!reader.classList.contains('focus-reading'))
  leave.onclick = () => enter(false)
  document.addEventListener(
    'keydown',
    (e) => {
      if (
        e.key === 'Escape' &&
        reader.classList.contains('focus-reading') &&
        !document.querySelector('dialog[open],#playlist:not([hidden]),.nav-shade:not([hidden])')
      )
        enter(false)
    },
    { signal },
  )
  const drawer = document.querySelector('#outline')
  const open = document.querySelector('.open-outline')
  const body = drawer.querySelector('.outline-content')
  const nodes = Array.from(toc.querySelectorAll('a[href^="#"]'), (a) => ({
    link: a,
    heading: document.getElementById(decodeURIComponent(a.hash.slice(1))),
  })).filter((item) => item.heading)
  for (const { link, heading } of nodes) {
    const button = make('button')
    button.className = 'copy-heading'
    button.title = '复制章节链接'
    button.setAttribute('aria-label', button.title)
    button.append(icon('link-2'))
    button.onclick = () => share(new URL(link.hash, location.href), button)
    heading.append(button)
  }
  open.hidden = false
  open.onclick = () => {
    body.replaceChildren(...[...toc.children].map((el) => el.cloneNode(true)))
    drawer.showModal()
    const active =
      body.querySelector('[aria-current=location]') || body.querySelector('[aria-current=page]')
    body.scrollTop = 0
    if (active && active.offsetTop - body.offsetTop + active.offsetHeight > body.clientHeight)
      body.scrollTop = active.offsetTop - body.offsetTop - body.clientHeight / 3
  }
  drawer.onclick = (event) => {
    if (event.target === drawer || event.target.closest('button,a')) drawer.close()
  }
  const desktop = matchMedia('(min-width:841px)')
  desktop.addEventListener(
    'change',
    () => {
      if (desktop.matches) drawer.close()
    },
    { signal },
  )
  // Batch the scroll handler and keep storage writes out of the animation loop.
  let current,
    frame,
    lastPercent = -1,
    touched = false,
    timer
  function save() {
    if (!touched) return
    if (lastPercent > 8 && lastPercent < 99 && !finished().has(slug)) {
      const { distance, length } = chapterBounds(article, current?.heading)
      const offset = Math.max(0, Math.min(1, -distance / length))
      write('resume', { slug, title, progress: lastPercent, heading: current?.heading.id || '', offset })
    } else if (lastPercent >= 99 && read('resume')?.slug === slug) write('resume', null)
    touched = false
  }
  function sync() {
    frame = 0
    if (!article.isConnected) return
    const box = article.getBoundingClientRect()
    const start = document.querySelector('.top').offsetHeight
    const progress = Math.max(
      0,
      Math.min(1, (start - box.top) / Math.max(1, box.height - innerHeight + start)),
    )
    const percent = Math.round(progress * 100)
    const end = percent === 100
    const selected = end
      ? nodes.at(-1)
      : nodes.findLast((item) => item.heading.getBoundingClientRect().top <= start + 55)
    if (selected !== current) {
      current?.link.removeAttribute('aria-current')
      current = selected
      if (current) {
        const link = current.link
        link.setAttribute('aria-current', 'location')
        const top = link.offsetTop
        if (top < toc.scrollTop || top + link.offsetHeight > toc.scrollTop + toc.clientHeight)
          toc.scrollTop = top - toc.clientHeight / 3
      }
    }
    if (percent !== lastPercent) {
      lastPercent = percent
      open.querySelector('span').textContent = percent + '%'
      line.style.transform = 'scaleX(' + progress + ')'
    }
  }
  function paint() {
    if (!frame) frame = requestAnimationFrame(sync)
  }
  window.addEventListener(
    'scroll',
    () => {
      paint()
      touched = true
      clearTimeout(timer)
      timer = setTimeout(save, 230)
    },
    { signal, passive: true },
  )
  const observer = new ResizeObserver(paint)
  observer.observe(article)
  window.addEventListener('resize', paint, { signal })
  window.addEventListener('pagehide', save, { signal })
  signal.addEventListener(
    'abort',
    () => {
      cancelAnimationFrame(frame)
      clearTimeout(timer)
      observer.disconnect()
      save()
      if (drawer.open) drawer.close()
    },
    { once: true },
  )
  paint()
}
