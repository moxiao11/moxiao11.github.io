import { make, icon, pageHref } from './library.js?v=2'

const api =
  (location.origin === 'http://127.0.0.1:4378'
    ? 'http://127.0.0.1:8797'
    : 'https://mograde-hw0.mograde-hw0.workers.dev') + '/api/blog/posts'
const groups = {
  campus: ['生活分享', 'coffee', 'amber'],
  contests: ['比赛分享', 'trophy', 'orange'],
  research: ['科研经历', 'flask-conical', 'violet'],
  courses: ['课程学习', 'book-open', 'blue'],
}
export const subjects = JSON.parse(document.querySelector('#course-entries').textContent)
export function group(post) {
  const course = subjects.find((c) => c.slug === 'courses/' + post.course)
  const [name, logo, color] = groups[post.section] || groups.campus
  return {
    label: course?.title || name,
    icon: course?.icon || logo,
    color: course?.color || color,
    subject: course,
    slug: course?.slug || post.section,
  }
}
const art = (doc, key) => api + '/' + doc.id + '/image/' + key + '?v=' + doc.revision
const sort = (a, b) => b.date.localeCompare(a.date) || b.published - a.published
const clock = () => Date.now()
let catalog = [],
  index,
  loading,
  loaded = 0,
  generation = 0
async function get(path, signal) {
  const timeout = new AbortController()
  const stop = () => timeout.abort()
  signal?.addEventListener('abort', stop, { once: true })
  const timer = setTimeout(stop, 12000)
  try {
    const response = await fetch(api + path, {
      credentials: 'omit',
      cache: 'no-store',
      signal: timeout.signal,
      redirect: 'error',
    })
    if (!response.ok) {
      const err = new Error('无法加载文章。')
      err.status = response.status
      throw err
    }
    return await response.json()
  } finally {
    clearTimeout(timer)
    signal?.removeEventListener('abort', stop)
  }
}
async function pages(full) {
  const result = []
  let after = ''
  do {
    const data = await get('?full=' + (full ? 1 : 0) + (after ? '&after=' + encodeURIComponent(after) : ''))
    result.push(...data.posts)
    after = data.after
  } while (after)
  return result.sort(sort)
}
const revisionKey = 'moxiao-live-articles'
window.addEventListener('storage', (event) => {
  if (event.key !== revisionKey) return
  invalidatePosts(false)
  document.dispatchEvent(new Event('articlesrefresh'))
})
export function invalidatePosts(notify = true) {
  if (notify) {
    try {
      localStorage.setItem(revisionKey, String(Date.now()))
    } catch {}
  }
  generation++
  catalog = []
  index = loading = fullRequest = null
  loaded = 0
  document.dispatchEvent(new Event('articleindex'))
}
function catalogue() {
  if (clock() - loaded < 30000) return Promise.resolve(catalog)
  if (!loading) {
    const run = generation
    loading = pages(false)
      .then((list) => {
        if (generation !== run) return catalog
        if (JSON.stringify(list) !== JSON.stringify(catalog)) {
          index = null
          catalog = list
          document.dispatchEvent(new Event('articleindex'))
        }
        loaded = clock()
        // Full-text requests use this reference to reject results for a superseded catalogue.
        return catalog
      })
      .finally(() => {
        if (generation === run) loading = null
      })
  }
  return loading
}

export function searchPosts() {
  return (index || catalog).map((post) => {
    const item = group(post)
    return {
      title: post.title,
      slug: 'post/' + post.id,
      category: [item.label, ...post.tags].join(' · '),
      color: item.color,
      icon: item.icon,
      text: [post.summary, post.body].filter(Boolean).join(' '),
    }
  })
}
let fullRequest
export async function loadSearchPosts() {
  const list = await catalogue()
  if (!list.length || index) return
  if (!fullRequest) {
    const run = generation
    fullRequest = pages(true)
      .then((result) => {
        if (run === generation && list === catalog) {
          index = result
          document.dispatchEvent(new Event('articleindex'))
        }
      })
      .finally(() => {
        if (generation === run) fullRequest = null
      })
  }
  await fullRequest
}
function row(post, detail) {
  const item = group(post)
  const slug = 'post/' + post.id
  const link = make('a')
  link.className = 'row online-row'
  link.href = pageHref(slug)
  link.dataset.post = slug
  link.dataset.group = post.course || post.section
  link.dataset.dynamic = ''
  const badge = make('span')
  badge.className = 'badge ' + item.color
  if (post.cover) {
    const photo = make('img')
    photo.loading = 'lazy'
    photo.alt = ''
    photo.src = art(post, post.cover)
    badge.classList.add('post-thumb')
    badge.append(photo)
  } else badge.append(icon(item.icon))
  const text = make('div')
  const info = make('div')
  info.className = 'meta'
  info.append(item.label)
  for (const tag of post.tags.slice(0, detail ? 5 : 2)) info.append(make('i'), tag)
  text.append(make('strong', post.title))
  if (detail && post.summary) text.append(make('p', post.summary))
  text.append(info)
  const date = make('time', post.date)
  date.dateTime = post.date
  link.append(badge, text, date)
  return link
}
function join(container, docs, detail = false) {
  for (const el of container.querySelectorAll('a[data-dynamic]')) (el.closest('.shelf-item') || el).remove()
  const top = container.querySelector(':scope > .shelf-item, :scope > .row')
  for (const doc of docs) {
    const node = row(doc, detail)
    if (container.dataset.published === 'campus') {
      const start = document.querySelector('.timeline').dataset.start
      const n =
        Number(doc.date.slice(0, 4)) -
        Number(start.slice(0, 4)) -
        Number(doc.date.slice(5, 7) < start.slice(5, 7))
      node.dataset.yearGroup = document.querySelectorAll('.stages [data-stage]')[n]?.dataset.stage || ''
    }
    const before =
      top &&
      [...container.children].find((el) => {
        const date = el.querySelector('time')?.textContent || ''
        return (
          date < doc.date ||
          (date === doc.date && !el.matches('[data-dynamic]') && !el.querySelector('[data-dynamic]'))
        )
      })
    container.insertBefore(node, before || null)
  }
}

export function attachPosts(signal) {
  const panel = document.querySelector('[data-published]')
  const archive = document.querySelector('.archive-list')
  const recent = document.querySelector('.recent-list')
  const counts = [...document.querySelectorAll('[data-subject] [data-course-count]')]
  const courseNotes = document.querySelector('.footprints')
  if (!(archive || recent || panel || counts.length)) return
  const more = document.querySelector('[data-more-recent]')
  function recents() {
    if (!recent) return
    const opened = more.getAttribute('aria-expanded') === 'true'
    ;[...recent.children].forEach((entry, i) => (entry.hidden = i >= (opened ? 10 : 5)))
    more.hidden = recent.children.length <= 5
    more.firstChild.textContent = opened ? '收起 ' : '再看几篇 '
  }
  if (more) {
    more.onclick = () => {
      const opened = more.getAttribute('aria-expanded') === 'true'
      more.setAttribute('aria-expanded', String(!opened))
      recents()
      if (opened && recent.getBoundingClientRect().top < 0)
        recent.closest('section').scrollIntoView({ block: 'start' })
    }
    recents()
  }
  let last
  function render(docs) {
    if (signal.aborted || last === docs) return
    last = docs
    if (panel) {
      const matches = docs.filter((p) => (p.course || p.section) === panel.dataset.published)
      join(panel, matches, true)
      const wrapper = panel.closest('.cloud-shelf')
      if (wrapper) wrapper.hidden = !panel.children.length
      const blank = document.querySelector('.journal-empty')
      if (blank) blank.hidden = !!panel.children.length
    }
    if (archive) join(archive, docs)
    if (recent) {
      join(recent, docs.slice(0, 10))
      recents()
    }
    if (courseNotes) {
      courseNotes.querySelectorAll('[data-dynamic]').forEach((el) => el.remove())
      const start = document.querySelector('.timeline').dataset.start
      for (const doc of docs.filter((d) => d.course).reverse()) {
        const n =
          Number(doc.date.slice(0, 4)) -
          Number(start.slice(0, 4)) -
          Number(doc.date.slice(5, 7) < start.slice(5, 7))
        const item = make('div')
        item.dataset.dynamic = ''
        item.dataset.period = document.querySelectorAll('.stages [data-stage]')[n]?.dataset.stage || ''
        const link = make('a')
        link.href = pageHref('post/' + doc.id)
        link.append(
          make('time', doc.date.slice(5).replace('-', '.')),
          make('span', group(doc).subject?.code + ' · ' + doc.title),
          icon('chevron-right'),
        )
        item.append(link)
        courseNotes.querySelector('h2').after(item)
      }
    }
    for (const count of counts) {
      const key = count.closest('[data-subject]').dataset.subject
      const items = docs.filter((d) => d.course === key)
      count.textContent = Number(count.dataset.courseCount) + items.length
      count.dataset.added = items.map((d) => 'post/' + d.id).join(' ')
    }
    document.dispatchEvent(new Event('deskupdate'))
    document.dispatchEvent(new Event('articleschange'))
  }
  async function refresh() {
    if (signal.aborted || document.hidden) return
    try {
      const docs = await catalogue()
      render(docs)
      if (!signal.aborted) document.querySelector('[data-retry-posts]')?.remove()
    } catch {
      if (signal.aborted || !(archive || panel) || document.querySelector('[data-retry-posts]')) return
      const btn = make('button', '在线文章暂时没加载出来，点此重试')
      btn.dataset.retryPosts = ''
      btn.onclick = refresh
      ;(archive || panel.closest('.single')).append(btn)
    }
  }
  if (loaded) render(catalog)
  refresh()
  document.addEventListener('visibilitychange', refresh, { signal })
  window.addEventListener('focus', refresh, { signal })
  document.addEventListener('articlesrefresh', refresh, { signal })
}

export function headingFor(post) {
  const header = make('div')
  header.className = 'public-heading'
  if (post.cover) {
    const image = make('img')
    image.src = post.cover
    image.alt = ''
    image.className = 'cover-photo'
    header.append(image)
  }
  header.append(make('h1', post.title || '未命名文章'))
  const by = make('div')
  by.className = 'byline'
  const details = make('div')
  details.className = 'meta'
  details.append('Moxiao', make('i'), post.date)
  if (post.tags.length) details.append(make('i'), post.tags.map((t) => '#' + t).join(' '))
  by.append(details)
  header.append(by)
  return header
}

export async function showPost(signal) {
  const host = document.querySelector('[data-story]')
  const id = new URL(location.href).searchParams.get('id')
  try {
    if (!/^[a-f0-9-]{36}$/.test(id || '')) throw Object.assign(Error(), { status: 404 })
    const [post, { typeset }] = await Promise.all([get('/' + id, signal), import('./typeset.js')])
    if (signal.aborted) return false
    const info = group(post)
    const slug = 'post/' + id
    const main = host.closest('main')
    main.dataset.page = slug
    host.dataset.section = post.section
    host.dataset.subject = post.course
    document.title = post.title + ' · Moxiao 的 CS 手记'
    for (const a of document.querySelectorAll('#nav a')) {
      if (a.pathname.endsWith('/' + post.section + '/index.html')) a.setAttribute('aria-current', 'page')
      else a.removeAttribute('aria-current')
    }
    const article = make('article')
    article.dataset.course = info.subject?.code || ''
    const crumb = make('div')
    crumb.className = 'crumb'
    const parent = make('a', info.label)
    parent.href = pageHref(info.slug)
    crumb.append(parent, icon('chevron-right'))
    const header = headingFor({ ...post, cover: post.cover && art(post, post.cover) })
    const actions = make('div')
    actions.className = 'read-actions'
    for (const [action, desc, svg] of [
      ['scale', '调整正文字号'],
      ['share', '复制文章链接', 'link-2'],
      ['save', '收藏文章', 'bookmark'],
    ]) {
      const b = make('button')
      b.dataset[action] = action === 'save' ? slug : ''
      b.title = desc
      b.setAttribute('aria-label', desc)
      if (svg) b.append(icon(svg))
      else b.append('A', make('span', '+'))
      actions.append(b)
    }
    header.querySelector('.byline').append(actions)
    const prose = make('div')
    prose.className = 'prose'
    const headings = typeset(prose, post.body, (name) =>
      post.images.includes(name) ? art(post, name) : '',
    )
    const toc = make('aside')
    toc.className = 'toc'
    if (headings.length) toc.append(make('b', '本页目录'))
    for (const h of headings) {
      const a = make('a', h.name)
      a.href = '#' + h.id
      toc.append(a)
    }
    toc.append(make('b', '继续浏览'))
    for (const [link, title] of [
      [info.slug, info.label],
      ['archive', '全部文章'],
    ]) {
      const a = make('a', title)
      a.href = pageHref(link)
      toc.append(a)
    }
    const edit = make('a', '编辑这篇文章')
    edit.href = pageHref('write') + '?id=' + id
    edit.dataset.editPost = ''
    edit.hidden = true
    toc.append(edit)
    article.append(crumb, header, prose)
    host.className = 'reader'
    host.removeAttribute('aria-live')
    host.replaceChildren(article, toc)
    document.dispatchEvent(new Event('postready'))
    return true
  } catch (error) {
    if (signal.aborted) return false
    const link = make('a', '回到全部文章')
    link.href = pageHref('archive')
    const missing = error.status === 404
    host.replaceChildren(make('h1', missing ? '这篇文章暂未公开' : '这篇文章暂时无法加载'), link)
    if (!missing) {
      const retry = make('button', '重试')
      retry.onclick = () => location.reload()
      host.append(retry)
    }
    return false
  }
}
