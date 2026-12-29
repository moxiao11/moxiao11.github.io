import { author } from './writer.js?v=4'
import { icon, make, pageHref, read, write, normalize, toast } from './library.js?v=2'
import { headingFor, group, invalidatePosts, subjects } from './posts.js'
import {
  newDraft,
  today,
  validate,
  blobData,
  compressPicture,
  selectedFiles,
  pictures,
  listLocal,
  localArticle,
  keepLocal,
  forgetLocal,
} from './drafts.js'
import { activeCommands, linkDialog, formulaDialog, sourceCommand, richCommand } from './format.js'

const pause = (fn, ms) => {
  let timer
  const run = () => {
    clearTimeout(timer)
    timer = setTimeout(fn, ms)
  }
  run.cancel = () => clearTimeout(timer)
  return run
}

export async function openStudio(signal) {
  const root = document.querySelector('[data-studio]')
  const $ = (sel) => root.querySelector(sel)
  const all = (sel) => Array.from(root.querySelectorAll(sel))
  const title = $('.post-title'),
    source = $('[data-source]'),
    rich = $('[data-rich]'),
    preview = $('.post-preview')
  const coverButton = $('[data-pick-cover]'),
    coverPhoto = coverButton.querySelector('img')
  const category = $('[data-category]'),
    course = $('[data-course-select]'),
    date = $('[data-date-edit]'),
    tags = $('[data-tags]'),
    summary = $('[data-summary]')
  const files = $('[data-image-file]'),
    library = $('[data-documents]'),
    confirmation = $('[data-confirm-post]')
  const status = $('.studio-status'),
    state = $('[data-save-state]')
  const splitButton = $('[data-split]')
  const wide = matchMedia('(min-width:961px)')
  const params = new URL(location.href).searchParams
  let split = !!read('split-writing', false),
    ready = false,
    restoreId = null,
    stored = 0,
    syncFrame
  const showSplit = () => mode === 'source' && wide.matches && split
  function seed() {
    const article = newDraft()
    const group = params.get('section')
    if (['research', 'contests', 'campus', 'courses'].includes(group)) article.section = group
    if (group === 'courses') article.course = params.get('course') || ''
    return article
  }
  let doc = newDraft(),
    pad,
    mode,
    localDocs = [],
    cloudDocs = [],
    dirty = false,
    busy = false,
    screen = 0,
    changed = 0,
    writing = Promise.resolve(),
    addingCover = false
  let filter = 'all',
    hadStorageError = false,
    lastAttempt,
    waitingForAuth = '',
    waitForId = new URL(location.href).searchParams.get('id')
  let previewSize = 'wide'
  const tab = crypto.randomUUID()
  const offlineKey = 'writing-recent'
  const initialId = params.has('section') ? null : read(offlineKey)
  const pendingOpen = waitForId && /^[a-f0-9-]{36}$/.test(waitForId)
  if (!pendingOpen) waitForId = null
  function message(note = '', error = false) {
    status.hidden = !note
    status.textContent = note
    status.classList.toggle('bad', error)
    if (note) {
      const close = make('button')
      close.append(icon('x'))
      close.setAttribute('aria-label', '关闭提示')
      close.onclick = () => message()
      status.append(close)
    }
  }
  function fail(error) {
    message(error.message || '刚才的操作没有完成，请重试。', true)
  }
  const safe =
    (fn) =>
    async (...args) => {
      try {
        return await fn(...args)
      } catch (error) {
        if (!signal.aborted) fail(error)
      }
    }
  function presentation() {
    const live = !!doc.published
    $('[data-login] span').textContent = author.signedIn ? 'Moxiao' : '作者登录'
    $('[data-login]').title = author.signedIn ? '查看我的文章' : '使用 GitHub 登录'
    $('[data-login]').setAttribute('aria-label', author.signedIn ? 'Moxiao 的文章' : '作者登录')
    $('[data-start]').hidden = !dirty && !doc.revision && !doc.saveKey
    $('[data-signout]').hidden = !author.signedIn
    $('[data-publish] span').textContent = live ? '更新' : '发布'
    $('[data-take-down]').hidden = !live
    $('[data-reset-live]').hidden = !(live && (dirty || doc.public_revision !== doc.revision))
    $('[data-live-link]').hidden = !live
    $('[data-live-link]').href = pageHref('post/' + doc.id)
    $('[data-trash]').hidden = live || (!dirty && !doc.revision && !doc.saveKey)
    $('[data-pick-course]').hidden = category.value !== 'courses'
    if (!dirty)
      state.textContent =
        doc.published && doc.revision === doc.public_revision
          ? '已发布'
          : doc.revision
            ? '云草稿已保存'
            : '本机草稿'
    if (!author.signedIn && !dirty && !doc.revision && !busy) state.textContent = '仅保存在本机'
  }
  function lock(on) {
    busy = on
    root.setAttribute('aria-busy', String(on))
    for (const el of all('.work-paper,.post-options,.studio-bar,.studio-wait')) el.inert = on
    if (on) root.classList.add('saving')
    else root.classList.remove('saving')
  }
  function media(name) {
    const data = doc.files[name]
    return data ? 'data:image/webp;base64,' + data : ''
  }
  function showCover() {
    coverPhoto.hidden = !doc.cover
    if (doc.cover) coverPhoto.src = media(doc.cover)
    else coverPhoto.removeAttribute('src')
    coverButton.querySelector('span').textContent = doc.cover ? '更换封面' : '选一张封面'
    $('[data-clear-cover]').hidden = !doc.cover
  }
  function grow(field) {
    if (!field.offsetWidth) return
    field.style.height = 'auto'
    field.style.height = field.scrollHeight + 2 + 'px'
  }
  const size = () => {
    grow(title)
    if (mode === 'source') {
      if (showSplit()) source.style.height = ''
      else grow(source)
    }
  }
  function syncPreview() {
    if (!showSplit()) return
    cancelAnimationFrame(syncFrame)
    syncFrame = requestAnimationFrame(() => {
      const amount = source.scrollTop / Math.max(1, source.scrollHeight - source.clientHeight)
      preview.scrollTop = amount * (preview.scrollHeight - preview.clientHeight)
    })
  }
  source.onscroll = syncPreview
  function updatePanes() {
    const paired = showSplit()
    root.classList.toggle('dual', paired)
    splitButton.hidden = !wide.matches || mode !== 'source'
    splitButton.setAttribute('aria-pressed', String(paired))
    preview.hidden = mode !== 'preview' && !paired
    if (paired) renderPreview()
    root.classList.toggle('drawer', paired || !wide.matches)
    size()
  }
  function metrics() {
    const words =
      doc.body.replace(/\]\([^)]+\)/g, ']').match(/[\p{Script=Han}]|[a-zA-Z0-9_]+/gu)?.length || 0
    $('[data-words]').textContent = words + ' 字'
    $('[data-reading-time]').textContent = words ? '约 ' + Math.ceil(words / 420) + ' 分钟读完' : ''
    root.classList.toggle('blank-post', !doc.body.trim())
  }
  function collect() {
    doc.title = title.value.trim()
    doc.section = category.value
    doc.course = category.value === 'courses' ? course.value : ''
    doc.date = date.value
    doc.tags = [
      ...new Set(
        tags.value
          .split(/[,，、]/)
          .map((t) => t.trim())
          .filter(Boolean),
      ),
    ]
    doc.summary = summary.value.trim()
  }
  async function flush() {
    autosave.cancel()
    if (!dirty || (stored === changed && !hadStorageError)) return writing
    const current = doc,
      stamp = changed
    current.owned = !!(current.owned || current.revision || author.signedIn)
    const item = { ...current, files: selectedFiles(current), modified: Date.now() }
    writing = writing
      .catch(() => {})
      .then(async () => {
        const saved = await keepLocal({ ...item, saveKey: current.saveKey }, tab)
        if (saved.conflict) {
          current.id = crypto.randomUUID()
          current.revision = 0
          current.images = []
          current.published = current.public_revision = current.saveKey = null
          const copy = await keepLocal(
            { ...item, id: current.id, revision: 0, published: null, public_revision: null, saveKey: null },
            tab,
          )
          current.saveKey = copy.saveKey
          if (current === doc && !signal.aborted) {
            setAddress()
            presentation()
            message('另一页改过这篇文章，已把这份内容另存为本机副本。')
          }
        } else current.saveKey = saved.saveKey
        write(offlineKey, current.id)
        if (stamp === changed && current === doc) {
          state.textContent =
            '已存本机 · ' +
            new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit', hour12: false })
          hadStorageError = false
          stored = stamp
        }
      })
      .catch(() => {
        hadStorageError = true
        state.textContent = '本机保存失败'
        message('浏览器无法保存草稿，请先导出备份或保存到云端。', true)
      })
    return writing
  }
  const autosave = pause(flush, 420)
  const rePreview = pause(() => renderPreview(), 180)
  function change() {
    if (!dirty) setAddress(true)
    collect()
    changed++
    dirty = true
    lastAttempt = null
    state.textContent = '保存中…'
    metrics()
    presentation()
    autosave()
    if (mode === 'preview' || showSplit()) rePreview()
  }
  async function renderPreview() {
    const which = screen
    try {
      const { typeset } = await import('./typeset.js')
      if (signal.aborted || which !== screen || (mode !== 'preview' && !showSplit())) return
      const header = headingFor({ ...doc, cover: doc.cover && media(doc.cover) })
      const text = make('div')
      text.className = 'prose'
      typeset(text, doc.body, media)
      const column = make('div')
      column.className = 'preview-paper'
      column.append(header, text)
      preview.replaceChildren(column)
      preview.dataset.width = showSplit() ? 'wide' : previewSize
      if (showSplit()) syncPreview()
    } catch (error) {
      fail(error)
    }
  }
  const askLink = () => linkDialog(root, mode === 'rich' ? pad : null, source)
  const askFormula = safe(() => formulaDialog(root, mode === 'rich' ? pad : null, source))
  async function view(next, force = false) {
    if (next === mode && !force) return
    const which = ++screen
    mode = next
    if (next !== 'preview') doc.mode = next
    root.dataset.mode = next
    for (const b of all('[data-mode-edit]'))
      b.setAttribute('aria-pressed', String(b.dataset.modeEdit === next))
    $('.pad-body').hidden = next === 'preview'
    $('.format-tools').hidden = next === 'preview'
    $('.preview-size').hidden = next !== 'preview'
    preview.hidden = next !== 'preview'
    rich.hidden = next !== 'rich'
    source.hidden = next !== 'source'
    activeCommands(root, null)
    updatePanes()
    if (next === 'preview') return renderPreview()
    if (next === 'source') {
      source.value = doc.body
      source.readOnly = false
    } else if (!pad) {
      try {
        const { createPad } = await import('./rich-pad.js')
        if (which !== screen || signal.aborted) return
        pad = createPad({
          mount: rich,
          body: doc.body,
          onChange: (body) => {
            doc.body = body
            change()
          },
          onSelect: (editor) => activeCommands(root, editor),
          media,
          insertFiles: safe((input) => insertPictures(input, false)),
          onLink: askLink,
          onFormula: askFormula,
          paint: (target, tex, display) =>
            import('./typeset.js')
              .then(({ paintFormula }) => paintFormula(target, tex, display))
              .catch(() => {}),
        })
      } catch {
        message('排版编辑器没有加载成功，已切换到 Markdown。', true)
        return view('source')
      }
    }
    if (next === 'rich') activeCommands(root, pad)
    size()
  }
  function clearPad() {
    pad?.destroy()
    pad = null
    rich.replaceChildren()
  }
  function setAddress(typing = false) {
    if (signal.aborted || !root.isConnected) return
    const url = new URL(location.href)
    if (typing || doc.revision || doc.saveKey) {
      url.searchParams.delete('section')
      url.searchParams.delete('course')
    }
    if (doc.revision) url.searchParams.set('id', doc.id)
    else url.searchParams.delete('id')
    if (url.href === location.href) return
    history.replaceState(history.state, '', url)
    document.dispatchEvent(new Event('studiochange'))
  }
  function awaiting(id, failed = false) {
    waitForId = id
    $('.studio-layout').hidden = !!id
    $('.studio-wait').hidden = !id
    $('.studio-bar').hidden = !!id
    if (!id) return
    const button = $('[data-retry-loading]')
    button.textContent = author.signedIn ? '重试' : '作者登录'
    button.disabled = author.signedIn && !failed
    $('.studio-wait p').textContent = !author.signedIn
      ? '请用 GitHub 作者账号登录，继续编辑这篇文章。'
      : failed
        ? '没能打开这篇文章。请检查网络，或查看我的文章。'
        : '正在打开文章…'
  }
  async function open(item, local = false) {
    if (signal.aborted) return
    awaiting(null)
    restoreId = null
    clearPad()
    message()
    lastAttempt = null
    doc = item || newDraft()
    dirty = local
    changed++
    stored = changed
    hadStorageError = false
    setAddress()
    title.value = doc.title
    category.value = doc.section
    if (!category.value) category.value = 'campus'
    course.value = doc.course || subjects[0]?.slug.slice(8)
    if (!course.value) course.selectedIndex = 0
    tags.value = doc.tags.join('，')
    summary.value = doc.summary
    date.value = doc.date || today()
    if (!date.value) date.value = today()
    collect()
    metrics()
    showCover()
    presentation()
    if (local) {
      state.textContent = '已恢复本机草稿'
      write(offlineKey, doc.id)
    }
    toggleSettings(false)
    library.close()
    await view(doc.mode === 'source' ? 'source' : 'rich', true)
    if (!signal.aborted) window.scrollTo(0, 0)
  }
  async function nextDocument(item, local = false) {
    await flush()
    if (hadStorageError && !confirm('本机没有成功保存。仍要离开这篇文章吗？')) return
    await open(item, local)
  }
  async function openCloud(id, force = false) {
    if (busy || signal.aborted) return
    lock(true)
    try {
      if (!force) {
        const pending = await localArticle(id).catch(() => null)
        if (pending && authored(pending)) return await nextDocument(pending, true)
      }
      const article = await author.request('studio/' + id, null, signal)
      const entries = await Promise.all(
        article.images.map(async (key) => [
          key,
          await blobData(await author.request('studio/' + id + '/image/' + key, null, signal)),
        ]),
      )
      if (!signal.aborted)
        await nextDocument({
          ...article,
          mode: article.mode || 'source',
          files: Object.fromEntries(entries),
        })
    } finally {
      lock(false)
    }
  }
  function authored(item) {
    return !item.owned || author.signedIn
  }
  function showDocuments() {
    const box = $('[data-doc-list]')
    const list = new Map()
    for (const item of cloudDocs) list.set(item.id, item)
    for (const item of localDocs.filter(authored)) {
      const cloud = list.get(item.id)
      if (cloud && cloud.revision !== item.revision) {
        cloud.newer = true
        list.set('local/' + item.id, { ...item, local: true, stale: true })
      } else list.set(item.id, { ...item, local: true })
    }
    const sorted = [...list.values()].sort((a, b) => b.modified - a.modified)
    const query = normalize(library.querySelector('input').value)
    box.replaceChildren()
    for (const item of sorted) {
      if (
        (filter === 'local' && !item.local) ||
        (filter === 'draft' && (!item.revision || item.public_revision === item.revision)) ||
        (filter === 'live' && !item.published)
      )
        continue
      if (!normalize([item.title, ...item.tags].join(' ')).includes(query)) continue
      const b = make('button')
      const col = make('div')
      const badge = make(
        'span',
        item.stale
          ? '本机旧版本'
          : item.newer
            ? '云端新版'
            : item.local
              ? item.published
                ? '有本机修改'
                : '本机草稿'
              : item.published
                ? item.public_revision === item.revision
                  ? '已发布'
                  : '有未发布修改'
                : '云草稿',
      )
      badge.className = item.local ? 'local' : item.published ? 'published' : 'cloud'
      col.append(
        make('b', item.title || '未命名文章'),
        make('small', group(item).label + ' · ' + new Date(item.modified).toLocaleDateString('zh-CN')),
      )
      b.append(icon(item.local ? 'notebook-pen' : item.published ? 'book-open' : 'pen-line'), col, badge)
      b.onclick = safe(async () => {
        library.close()
        if (item.local) {
          const record = await localArticle(item.id)
          if (!record) throw Error('这份本机草稿已更新，请重新打开列表。')
          await nextDocument(record, true)
        } else await openCloud(item.id, item.newer)
      })
      box.append(b)
    }
    if (!box.children.length) box.append(make('p', query ? '没找到这篇文章。' : '这里还没有文章。'))
    all('[data-filter]').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.filter === filter)))
  }
  async function documents() {
    await flush()
    localDocs = await listLocal().catch(() => [])
    cloudDocs = []
    library.querySelector('input').value = ''
    filter = 'all'
    showDocuments()
    library.showModal()
    const note = $('[data-doc-status]')
    note.textContent = author.signedIn ? '正在读取云端文章…' : '本机草稿仅在此浏览器可见。'
    if (!author.signedIn) {
      const b = make('button', '登录并查看云端文章')
      b.onclick = () => {
        library.close()
        signIn('library')
      }
      note.append(b)
      return
    }
    try {
      let after = ''
      do {
        const result = await author.request('studio/list' + (after ? '?after=' + after : ''), null, signal)
        cloudDocs.push(...result.posts)
        after = result.after
      } while (after)
      showDocuments()
      note.textContent = '已读取 ' + cloudDocs.length + ' 篇云端文章'
    } catch {
      note.textContent = '云端文章暂时无法读取，请检查登录状态和网络。'
    }
  }
  async function insertPictures(input, asCover) {
    if (busy || !input.length || signal.aborted) return
    const used = pictures(doc).filter(
      (key) => !asCover || key !== doc.cover || doc.body.includes('attach/' + key + '.webp'),
    )
    if (input.length + used.length > 8) throw Error('每篇最多 8 张图片，含封面。')
    const current = doc
    lock(true)
    try {
      const pictures = []
      // Decode one image at a time to bound peak memory on mobile.
      for (const file of input) {
        if (signal.aborted) return
        pictures.push(await compressPicture(file))
      }
      if (signal.aborted || current !== doc) return
      for (const [i, data] of pictures.entries()) {
        const name = crypto.randomUUID()
        const src = 'attach/' + name + '.webp'
        const alt = '文章配图'
        doc.files[name] = data
        if (asCover) {
          doc.cover = name
          showCover()
          change()
        } else if (mode === 'rich' && pad)
          pad.commands.insertContent([{ type: 'image', attrs: { src, alt } }, { type: 'paragraph' }])
        else {
          source.setRangeText(
            '\n\n![' + alt + '](' + src + ')\n\n',
            source.selectionStart,
            source.selectionEnd,
            'end',
          )
          source.dispatchEvent(new Event('input'))
        }
      }
      message()
    } finally {
      lock(false)
    }
  }
  function pick(asCover = false) {
    addingCover = asCover
    files.multiple = !asCover
    files.value = ''
    files.click()
  }
  async function download() {
    const { backup } = await import('./backup.js')
    const images = selectedFiles(doc)
    if (Object.values(images).some((v) => !v)) throw Error('有配图未找到，无法打包。')
    const blob = backup(doc, images)
    const a = make('a')
    a.download =
      (doc.title || '未命名文章').replace(/[\\/:*?"<>|]/g, '-') +
      (blob.type === 'application/zip' ? '.zip' : '.md')
    a.href = URL.createObjectURL(blob)
    a.click()
    setTimeout(() => URL.revokeObjectURL(a.href), 5000)
  }
  async function duplicate(move = false) {
    const original = doc
    const item = {
      ...newDraft(),
      title: doc.title ? doc.title.slice(0, 95) + '（副本）' : '',
      body: doc.body,
      tags: [...doc.tags],
      cover: doc.cover,
      summary: doc.summary,
      course: doc.course,
      section: doc.section,
      files: selectedFiles(doc),
      mode: doc.mode,
      date: doc.date,
    }
    await nextDocument(item)
    if (doc === item) {
      change()
      await flush()
      if (hadStorageError || !doc.saveKey) return
      // Detach a stale working copy only after its replacement is safely stored.
      if (move === true && original.saveKey) await forgetLocal(original.id, original.saveKey)
      toast('已另存为新文章')
    }
  }
  function signIn(action = '') {
    if (!author.canLogin) return message('本地预览支持写作和导出。请从已部署的博客登录。', true)
    waitingForAuth = action
    if (!author.login()) return message('请允许弹出 GitHub 登录窗口，再试一次。', true)
    message('请在弹窗中用 GitHub 登录，并确认进入编辑模式。')
  }
  async function loadTarget() {
    if (busy || !waitForId) return
    awaiting(waitForId)
    try {
      await openCloud(waitForId)
    } catch (error) {
      if (signal.aborted) return
      awaiting(waitForId, true)
      fail(error)
    }
  }
  async function onAuth() {
    if (!ready || signal.aborted) return
    presentation()
    if (!author.signedIn) {
      if (library.open) library.close()
      cloudDocs = []
      if (waitForId) awaiting(waitForId)
      return
    }
    message()
    if (waitForId) {
      await loadTarget()
    } else if (restoreId && !dirty && !busy && !waitingForAuth) {
      const local = await localArticle(restoreId).catch(() => null)
      if (local && !dirty && author.signedIn && !busy) await open(local, true)
    } else if (waitingForAuth === 'library') await documents()
    else if (waitingForAuth === 'publish') confirmPost()
    else if (waitingForAuth === 'save') message('已登录。点“存草稿”可把当前文章保存到云端。')
    waitingForAuth = ''
  }
  function confirmPost() {
    validate(doc, true)
    if (!author.signedIn) return signIn('publish')
    const content = $('[data-post-info]')
    content.replaceChildren()
    if (doc.cover) {
      const cover = make('img')
      cover.src = media(doc.cover)
      cover.alt = ''
      content.append(cover)
    }
    content.append(make('b', doc.title), make('small', group(doc).label + ' · ' + doc.date))
    if (doc.summary) content.append(make('p', doc.summary))
    const action = doc.published ? '确认更新' : '确认发布'
    confirmation.querySelector('h2').textContent = action
    $('[data-send]').lastChild.textContent = action
    confirmation.showModal()
  }
  async function send(action) {
    if (busy || signal.aborted) return
    const saving = action === 'save' || action === 'publish'
    if (saving) validate(doc, action === 'publish')
    if (!author.signedIn) return signIn(action)
    if (action === 'publish') confirmation.close()
    lock(true)
    message()
    try {
      const id = doc.id
      await flush()
      if (doc.id !== id || signal.aborted) return
      const { title, body, summary, section, tags, date, cover, course, revision } = doc
      const payload =
        lastAttempt?.action === action && lastAttempt.revision === revision
          ? lastAttempt
          : { action, revision, requestId: crypto.randomUUID() }
      if (saving) {
        payload.article = { title, body, summary, section, tags, date, cover, course }
        payload.mode = doc.mode
        const known = new Set(doc.images || [])
        payload.files = Object.fromEntries(
          Object.entries(selectedFiles(doc)).filter(([key]) => !known.has(key)),
        )
      }
      state.textContent = '正在保存…'
      lastAttempt = payload
      const result = await author.request('studio/' + id, payload, signal)
      lastAttempt = null
      await forgetLocal(id, doc.saveKey).catch(() => {})
      if (read(offlineKey) === id) write(offlineKey, null)
      doc.saveKey = null
      Object.assign(doc, result)
      if (action === 'publish' || action === 'withdraw') invalidatePosts()
      if (action !== 'delete') setAddress()
      if (action === 'delete') {
        dirty = false
        await open(newDraft())
        toast('已删除草稿')
        return
      }
      if (action === 'revert') {
        dirty = false
        lock(false)
        await openCloud(id, true)
        toast('已还原为公开版')
        return
      }
      if (saving) {
        doc.images = pictures(doc)
        dirty = false
        hadStorageError = false
      } else if (dirty) {
        stored = -1
        await flush()
      }
      presentation()
      if (action === 'publish') {
        message('文章已发布。')
        const a = make('a', '查看文章')
        a.href = pageHref('post/' + id)
        const copy = make('button', '复制链接')
        copy.onclick = safe(async () => {
          await navigator.clipboard.writeText(a.href)
          toast('已复制链接')
        })
        status.append(a, copy)
      } else if (action === 'withdraw') message('文章已撤回，访客不能再打开原链接。')
      else toast('已保存到云草稿')
    } catch (error) {
      if (!signal.aborted) {
        state.textContent = hadStorageError ? '尚未保存' : '云端未确认'
        const desc = error.status ? error.message : '没收到云端的保存结果，请检查网络后重试。'
        message(desc, true)
        if (error.status === 409) {
          const copy = make('button', '另存为新文章')
          copy.onclick = safe(() => duplicate(true))
          status.append(copy)
        }
      }
    } finally {
      lock(false)
    }
  }
  function toggleSettings(open) {
    root.classList.toggle('show-options', open)
    const b = $('[data-settings]')
    const before = b.getAttribute('aria-expanded')
    b.setAttribute('aria-expanded', String(open))
    $('.options-scrim').hidden = !open
    const panel = $('.post-options')
    if (open) {
      panel.setAttribute('role', 'dialog')
      panel.setAttribute('aria-modal', 'true')
      panel.querySelector('[data-close-settings]').focus({ preventScroll: true })
    } else {
      panel.removeAttribute('role')
      panel.removeAttribute('aria-modal')
      if (before === 'true') b.focus({ preventScroll: true })
    }
  }
  function zen() {
    const focused = root.classList.toggle('zen')
    $('[data-zen]').setAttribute('aria-pressed', String(focused))
    $('[data-zen]').title = focused ? '退出专注' : '专注写作'
    $('[data-zen]').setAttribute('aria-label', $('[data-zen]').title)
    requestAnimationFrame(size)
  }
  function command(name) {
    if (!mode || mode === 'preview' || busy) return
    if (name === 'image') return pick()
    if (name === 'link') return askLink()
    if (name === 'formula') return askFormula()
    if (mode === 'source') return sourceCommand(source, name)
    if (pad) richCommand(pad, name)
  }
  for (const b of all('[data-command]')) {
    b.onmousedown = (e) => e.preventDefault()
    b.onclick = () => command(b.dataset.command)
  }
  $('[data-code-language]').onchange = (e) => {
    if (!pad) return
    pad.commands.updateAttributes('codeBlock', { language: e.target.value || null })
    pad.view.focus()
  }
  const finishCode = $('[data-finish-code]')
  finishCode.onmousedown = (e) => e.preventDefault()
  finishCode.onclick = () => {
    if (!pad) return
    pad.commands.exitCode()
    // Restore the DOM selection before the next keystroke, even on a fast paste.
    pad.view.focus()
  }
  $('[data-img-alt]').oninput = (e) => {
    const alt = e.target.value.replace(/[\[\]\\]/g, '')
    if (pad?.isActive('image')) pad.commands.updateAttributes('image', { alt })
  }
  $('[data-img-alt]').onkeydown = (e) => {
    if (e.key === 'Enter' && !e.isComposing) {
      e.preventDefault()
      pad?.commands.focus()
    }
  }
  $('[data-make-cover]').onclick = () => {
    if (!pad?.isActive('image')) return
    const key = pad.getAttributes('image').src?.match(/^attach\/([a-f0-9-]{36})\.webp$/)?.[1]
    if (!key || !doc.files[key]) return
    doc.cover = key
    showCover()
    change()
    toast('已设为封面')
  }
  $('[data-remove-img]').onclick = () => {
    if (pad?.isActive('image')) pad.chain().focus().deleteSelection().run()
  }
  for (const b of all('[data-table]')) {
    b.onmousedown = (e) => e.preventDefault()
    b.onclick = () => {
      if (pad) pad.chain().focus()[b.dataset.table]().run()
    }
  }
  for (const b of all('[data-mode-edit]')) b.onclick = safe(() => view(b.dataset.modeEdit))
  for (const b of all('[data-size-preview]'))
    b.onclick = () => {
      preview.dataset.width = previewSize = b.dataset.sizePreview
      all('[data-size-preview]').forEach((other) => other.setAttribute('aria-pressed', String(other === b)))
    }
  for (const b of all('[data-close]')) b.onclick = () => b.closest('dialog').close()
  for (const b of all('[data-close-settings]')) b.onclick = () => toggleSettings(false)
  for (const b of all('[data-filter]'))
    b.onclick = () => {
      filter = b.dataset.filter
      showDocuments()
    }
  for (const panel of all('dialog'))
    panel.onclick = (event) => {
      const rect = panel.getBoundingClientRect()
      if (
        event.target === panel &&
        (event.clientX < rect.left ||
          event.clientX > rect.right ||
          event.clientY < rect.top ||
          event.clientY > rect.bottom)
      )
        panel.close()
    }
  const more = $('[data-show-tools]')
  more.onmousedown = (e) => e.preventDefault()
  more.onclick = () => {
    const expanded = $('.format-tools').classList.toggle('expanded')
    more.setAttribute('aria-expanded', String(expanded))
    more.title = expanded ? '收起排版工具' : '更多排版工具'
    more.setAttribute('aria-label', more.title)
  }
  $('[data-settings]').onclick = () => toggleSettings(!root.classList.contains('show-options'))
  $('[data-zen]').onclick = zen
  splitButton.onclick = () => {
    split = !split
    write('split-writing', split)
    updatePanes()
    source.focus({ preventScroll: true })
    syncPreview()
  }
  wide.addEventListener(
    'change',
    () => {
      toggleSettings(false)
      updatePanes()
    },
    { signal },
  )
  library.querySelector('input').oninput = showDocuments
  $('[data-library]').onclick = safe(documents)
  async function startNew(useSection = false) {
    if (busy) return
    const old = doc.id
    await nextDocument(useSection ? seed() : newDraft())
    if (old !== doc.id) {
      if (read(offlineKey) === old) write(offlineKey, null)
      title.focus({ preventScroll: true })
    }
  }
  $('[data-new]').onclick = $('[data-start]').onclick = safe(() => startNew())
  $('[data-retry-loading]').onclick = safe(() => (author.signedIn ? loadTarget() : signIn()))
  $('[data-abandon-load]').onclick = safe(() => startNew())
  $('[data-login]').onclick = safe(() => (author.signedIn ? documents() : signIn()))
  $('[data-signout]').onclick = safe(async () => {
    await flush()
    if (hadStorageError) return
    await author.logout()
    await open(newDraft())
    message('已退出编辑。')
  })
  title.oninput = () => {
    grow(title)
    change()
  }
  title.onkeydown = (e) => {
    if (e.key === 'Enter' && !e.isComposing) {
      e.preventDefault()
      if (mode === 'source') source.focus()
      else pad?.commands.focus('start')
    }
  }
  title.onpaste = (e) => {
    const str = e.clipboardData.getData('text/plain')
    if (/[\r\n]/.test(str)) {
      e.preventDefault()
      document.execCommand('insertText', false, str.replace(/[\r\n]+/g, ' '))
    }
  }
  for (const el of [tags, summary, date, category, course]) el.oninput = change
  source.oninput = () => {
    clearPad()
    doc.body = source.value
    grow(source)
    change()
  }
  source.onpaste = (e) => {
    const list = [...e.clipboardData.files].filter((file) => file.type.startsWith('image/'))
    if (list.length) {
      e.preventDefault()
      safe(insertPictures)(list, false)
    }
  }
  source.ondragover = (e) => {
    if (e.dataTransfer.types.includes('Files')) e.preventDefault()
  }
  source.ondrop = (e) => {
    if (e.dataTransfer.files.length) {
      e.preventDefault()
      safe(insertPictures)([...e.dataTransfer.files], false)
    }
  }
  files.onchange = safe(() => insertPictures([...files.files], addingCover))
  coverButton.onclick = () => pick(true)
  $('[data-clear-cover]').onclick = () => {
    doc.cover = ''
    showCover()
    change()
  }
  $('[data-draft]').onclick = safe(() => send('save'))
  $('[data-publish]').onclick = safe(confirmPost)
  $('[data-send]').onclick = safe(() => send('publish'))
  $('[data-take-down]').onclick = safe(async () => {
    if (confirm('撤回后访客将无法打开文章，云端草稿会保留。确定撤回吗？')) await send('withdraw')
  })
  $('[data-reset-live]').onclick = safe(async () => {
    if (confirm('将用最近一次公开的文章替换草稿及本机修改。确定还原吗？')) await send('revert')
  })
  $('[data-trash]').onclick = safe(async () => {
    if (!confirm('将删除这篇草稿和它的配图，无法撤销。确定删除吗？')) return
    if (doc.revision) return send('delete')
    await flush()
    await forgetLocal(doc.id, doc.saveKey)
    dirty = false
    await open(newDraft())
    toast('已删除本机草稿')
  })
  $('[data-copy-post]').onclick = safe(duplicate)
  $('[data-export]').onclick = safe(download)
  const upload = $('[data-markdown-file]')
  $('[data-import]').onclick = () => {
    upload.value = ''
    upload.click()
  }
  upload.onchange = safe(async () => {
    const file = upload.files[0]
    if (!file) return
    const { unpack } = await import('./backup.js')
    const data = await unpack(file)
    if (signal.aborted) return
    const article = { ...newDraft(), ...data, mode: 'source' }
    await nextDocument(article)
    if (doc === article) {
      change()
      await flush()
      message('已导入为新草稿。可以切换到预览检查排版。')
    }
  })
  window.addEventListener(
    'keydown',
    (e) => {
      if (e.isComposing || document.querySelector('dialog[open]') || busy) return
      if (root.classList.contains('show-options') && e.key === 'Tab') {
        const choices = all('.post-options :is(button,a,select,input,textarea)').filter(
          (el) => el.offsetWidth && !el.disabled,
        )
        const at = choices.indexOf(document.activeElement)
        if (at < 0 || (e.shiftKey && at === 0) || (!e.shiftKey && at === choices.length - 1)) {
          e.preventDefault()
          choices[e.shiftKey ? choices.length - 1 : 0]?.focus()
        }
        return
      }
      if (e.key === 'Escape') {
        if (root.classList.contains('show-options')) toggleSettings(false)
        else if (root.classList.contains('zen')) zen()
      }
      if (waitForId || !(e.metaKey || e.ctrlKey)) return
      const key = e.key.toLowerCase()
      if (key === 's') {
        e.preventDefault()
        if (author.signedIn) safe(send)('save')
        else
          flush().then(() => {
            if (!hadStorageError) toast('已保存到本机')
          })
      } else if (e.target === source && ['b', 'i', 'k'].includes(key)) {
        e.preventDefault()
        command({ b: 'bold', i: 'italic', k: 'link' }[key])
      }
    },
    { capture: true, signal },
  )
  window.addEventListener('resize', size, { signal })
  window.addEventListener(
    'beforeunload',
    (e) => {
      if (hadStorageError || busy || (dirty && stored !== changed)) {
        e.preventDefault()
        e.returnValue = true
      }
      if (dirty) flush()
    },
    { signal },
  )
  document.addEventListener(
    'visibilitychange',
    () => {
      if (document.hidden && dirty) flush()
    },
    { signal },
  )
  document.addEventListener(
    'beforepagechange',
    (e) => {
      if (busy || (hadStorageError && !confirm('本机保存失败，确定离开吗？'))) e.preventDefault()
    },
    { signal },
  )
  signal.addEventListener(
    'abort',
    () => {
      rePreview.cancel()
      cancelAnimationFrame(syncFrame)
      if (dirty) flush()
      clearPad()
    },
    { once: true },
  )
  document.addEventListener('authorchange', safe(onAuth), { signal })
  lock(true)
  root.inert = false
  const initial = initialId && !waitForId ? await localArticle(initialId).catch(() => null) : null
  if (signal.aborted) return
  if (waitForId) awaiting(waitForId)
  else {
    const restore = !!initial && authored(initial)
    await open(restore ? initial : seed(), restore)
    if (initial && !restore) restoreId = initial.id
  }
  ready = true
  lock(false)
  if (author.signedIn) await onAuth()
}
