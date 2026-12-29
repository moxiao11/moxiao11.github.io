import { musicPane, songEditor } from './song-editor.js'

export const author = (() => {
  const local = location.origin === 'http://127.0.0.1:4378'
  const worker = local ? 'http://127.0.0.1:8797' : 'https://mograde-hw0.mograde-hw0.workers.dev'
  const api = worker + '/api/blog/'
  const canLogin = local || location.origin === 'https://moxiao11.github.io'
  const $ = (selector) => document.querySelector(selector)
  const element = (tag, text) => {
    const node = document.createElement(tag)
    if (text !== undefined) node.textContent = text
    return node
  }
  function button(label, handler) {
    const node = element('button', label)
    node.type = 'button'
    node.onclick = handler
    return node
  }
  const storage = 'moxiao-writer'
  let token,
    popup,
    active,
    snapshot,
    editor,
    lastRead = 0
  try {
    token = sessionStorage.getItem(storage)
  } catch {}
  let signedIn = false

  async function request(path, method = 'GET', payload, key, signal) {
    const headers = {}
    if (key) headers.Authorization = 'Bearer ' + key
    const upload = path === 'music' && method === 'PATCH' && payload?.file instanceof File
    if (upload) {
      headers['Content-Type'] = 'audio/mpeg'
      headers['X-Track-Title'] = encodeURIComponent(payload.title)
      headers['X-Track-Artist'] = encodeURIComponent(payload.artist)
    } else if (payload) headers['Content-Type'] = 'application/json'
    const controller = new AbortController()
    const stop = () => controller.abort()
    signal?.addEventListener('abort', stop, { once: true })
    const timer = setTimeout(stop, upload ? 120000 : 20000)
    try {
      const res = await fetch(api + path, {
        method,
        headers,
        signal: controller.signal,
        credentials: 'omit',
        redirect: 'error',
        body: upload ? payload.file : payload ? JSON.stringify(payload) : undefined,
      })
      if (!res.ok) {
        const detail = await res.json().catch(() => ({}))
        const err = new Error(detail.error || '暂时连不上手记，请稍后再试。')
        err.status = res.status
        throw err
      }
      if (res.headers.get('Content-Type')?.startsWith('image/webp')) return await res.blob()
      if (res.status !== 204) return await res.json()
    } finally {
      clearTimeout(timer)
      signal?.removeEventListener('abort', stop)
    }
  }

  function notify(message) {
    if ($('.writer-feedback')) $('.writer-feedback').textContent = message
  }
  function setLogin(key) {
    token = key
    signedIn = !!key
    try {
      if (key) sessionStorage.setItem(storage, key)
      else sessionStorage.removeItem(storage)
    } catch {}
    controls()
    document.dispatchEvent(new Event('authorchange'))
  }
  function controls() {
    const article = $('[data-edit-post]')
    if (article) article.hidden = !signedIn
    const manage = $('[data-music-admin]')
    if (manage) {
      manage.hidden = !signedIn || !snapshot || !$('[data-notes]')
      manage.onclick = () => {
        $('.radio [data-close]').click()
        compose('music')
      }
    }
    const author = $('[data-author]')
    if (!author) return
    author.hidden = !canLogin
    author.querySelector('span').textContent = signedIn ? '写一条' : '作者登录'
    author.onclick = signedIn ? () => compose('note') : login
    const edit = $('[data-edit-now]')
    if (edit) {
      edit.hidden = !signedIn
      edit.onclick = () => compose('now')
    }
    for (const node of document.querySelectorAll('.jot-edit')) node.hidden = !signedIn
  }
  function login() {
    if (!canLogin) return false
    if (popup && !popup.closed) {
      popup.focus()
      return true
    }
    popup = window.open(api + 'connect?mode=editor', '_blank', 'popup,width=490,height=600')
    if (!popup) notify('登录窗口被拦住了，允许弹窗后再试一次。')
    return !!popup
  }
  window.addEventListener('message', async (event) => {
    if (!popup || event.source !== popup || event.origin !== worker) return
    if (event.data === 'mograde:ready') return popup.postMessage('blog:ready', worker)
    if (event.data?.type !== 'blog:author' || !/^mw_[a-f0-9]{64}$/.test(event.data.key)) return
    popup = null
    setLogin(event.data.key)
    if (editor?.open) {
      editor.querySelector('[data-reauth]').hidden = true
      editor.querySelector('[role=status]').textContent = '已重新登录，可以继续发布。'
      return
    }
    if (!snapshot) await load()
    if ($('[data-notes]')) compose('note')
  })
  async function logout() {
    const key = token
    setLogin(null)
    editor?.close()
    try {
      await request('editor', 'DELETE', null, key)
      notify('已退出编辑。')
    } catch {
      notify('本页已退出。要结束所有关联授权，可以退出 MoGrade。')
    }
  }

  // Render text as text, including any HTML-like snippets. Only allow web and site links.
  function linkFor(label, link) {
    try {
      if (!link || !/^(?:https?:\/\/|~?\/(?!\/))/.test(link) || /[\\\s]/.test(link)) throw Error()
      const url = new URL(link.replace(/^~\//, '/'), location.origin)
      if (url.username || url.password || !['https:', 'http:'].includes(url.protocol)) throw Error()
      const a = element('a', label)
      a.href = url.href
      if (url.origin !== location.origin) {
        a.target = '_blank'
        a.rel = 'noopener noreferrer'
      }
      return a
    } catch {
      return element('span', label)
    }
  }
  function renderText(target, text) {
    let position = 0
    for (const m of text.matchAll(/\[([^\]\n]+)\]\(([^)\s]+)\)/g)) {
      target.append(text.slice(position, m.index), linkFor(m[1], m[2]))
      position = m.index + m[0].length
    }
    target.append(text.slice(position))
  }
  function period(date) {
    const [year, month] = $('.timeline').dataset.start.split('-')
    const idx = Number(date.slice(0, 4)) - Number(year) - Number(date.slice(5, 7) < month)
    return document.querySelectorAll('.stages [data-stage]')[idx]?.dataset.stage || ''
  }
  function photoURL(note) {
    return api + 'photo/' + note.id + '?v=' + note.revision
  }
  function render() {
    const list = $('[data-notes]')
    if (!list || !snapshot) return
    const activities = $('[data-activities]')
    if (activities) {
      const current = activities.querySelector(':scope > :not([hidden])')?.textContent
      const items = snapshot.now.map(({ title, link }) => linkFor(title, link))
      const index = Math.max(
        0,
        items.findIndex((node) => node.textContent === current),
      )
      items.forEach((node, i) => (node.hidden = i !== index))
      activities.replaceChildren(...items)
      if (!items.length) activities.textContent = '还没写近况'
      $('[data-rotate]').hidden = items.length < 2
    }
    const fragment = document.createDocumentFragment()
    for (const note of snapshot.notes) {
      const article = element('article')
      article.className = 'jot'
      article.dataset.period = period(note.date)
      const head = element('div')
      const time = element('time', note.date.replaceAll('-', '.'))
      time.dateTime = note.date.length > 10 ? note.date.replace(' ', 'T') + ':00+08:00' : note.date
      head.append(time)
      if (note.mood) head.append(element('small', note.mood))
      const edit = button('编辑', () => compose('note', note))
      edit.className = 'jot-edit'
      edit.hidden = !signedIn
      head.append(edit)
      const p = element('p')
      renderText(p, note.text)
      article.append(head, p)
      if (note.photo) {
        const img = element('img')
        img.loading = 'lazy'
        img.alt = note.mood || '随记配图'
        img.src = photoURL(note)
        article.append(img)
      }
      fragment.append(article)
    }
    list.replaceChildren(fragment)
    $('.jots [data-none]').hidden = !!list.children.length
    document.dispatchEvent(new Event('deskupdate'))
  }
  async function load() {
    if (!$('[data-notes]')) return
    active?.abort()
    const task = new AbortController()
    active = task
    const home = !!$('[data-activities]')
    try {
      const data = await request(home ? 'desk?home=1' : 'desk', 'GET', null, null, task.signal)
      while (data.more && !task.signal.aborted) {
        const more = await request('desk?before=' + data.notes.at(-1).id, 'GET', null, null, task.signal)
        data.notes.push(...more.notes)
        data.more = more.more
      }
      if (active !== task) return
      lastRead = Date.now()
      if (JSON.stringify(snapshot) !== JSON.stringify(data)) {
        snapshot = data
        render()
        controls()
      }
      return true
    } catch {
      if (active !== task) return
      if (!snapshot) {
        const retry = button('重新加载', load)
        retry.className = 'jot-retry'
        $('[data-notes]').replaceChildren('手记暂时没能加载。', retry)
        if (home) {
          const reload = button('近况加载失败，点此重试', () => {
            reload.disabled = true
            reload.textContent = '正在重试…'
            load()
          })
          reload.className = 'now-retry'
          $('[data-activities]').replaceChildren(reload)
        }
      }
      return false
    }
  }
  async function init() {
    active?.abort()
    active = null
    snapshot = null
    if (editor?.open) editor.close()
    controls()
    if ($('[data-notes]')) load()
    else if (!$('[data-studio],[data-story]')) return
    if (!token) return
    const key = token
    try {
      await request('editor', 'GET', null, key)
      if (key === token) setLogin(key)
    } catch (error) {
      if (key === token && error.status === 401) setLogin(null)
    }
  }
  document.addEventListener('postready', controls)
  document.addEventListener('pagechange', init)
  function refresh() {
    if (!document.hidden && !editor?.open && Date.now() - lastRead > 30000) load()
  }
  document.addEventListener('visibilitychange', refresh)
  setInterval(refresh, 60000)

  // Resize and re-encode locally so the original file and its metadata stay on the device.
  async function resize(file) {
    if (
      !file ||
      !['image/png', 'image/jpeg', 'image/webp'].includes(file.type) ||
      file.size > 20 * 1024 * 1024
    )
      throw Error('请选择 20 MB 以内的 JPG、PNG 或 WebP 图片。')
    const image = await createImageBitmap(file)
    try {
      const canvas = element('canvas')
      const ctx = canvas.getContext('2d')
      for (const edge of [1440, 1080, 800, 600]) {
        const scale = Math.min(1, edge / Math.max(image.width, image.height))
        canvas.width = Math.max(1, Math.round(image.width * scale))
        canvas.height = Math.max(1, Math.round(image.height * scale))
        ctx.drawImage(image, 0, 0, canvas.width, canvas.height)
        const src = canvas.toDataURL('image/webp', 0.8)
        if (src.startsWith('data:image/webp;base64,') && src.length <= 480000) return src
      }
      throw Error('这张图没能压缩成功，换张图试试。')
    } finally {
      image.close()
    }
  }
  function compose(tab, note) {
    if (!signedIn) return login()
    if (!snapshot) {
      notify('请等随记加载完成后再编辑。')
      return
    }
    if (!editor) {
      editor = element('dialog')
      editor.id = 'writer'
      editor.setAttribute('aria-label', '编辑手记')
      document.body.append(editor)
    }
    editor.innerHTML = `<div class="writer-head"><strong>我的手记</strong>
      <button data-logout>退出编辑</button><button data-dismiss aria-label="关闭编辑器">×</button></div>
      <div class="writer-tabs"><button data-tab="note">碎碎念</button><button data-tab="now">最近在忙</button><button data-tab="music">公开歌单</button></div>
      <section data-view="note">
        <textarea rows="5" maxlength="1200" placeholder="今天有什么想记下来的？" aria-label="碎碎念正文"></textarea>
        <div class="writer-line"><input maxlength="16" placeholder="心情（可选）" aria-label="心情">
        <button data-choose>＋ 配图</button><input type="file" accept="image/png,image/jpeg,image/webp" hidden>
        <small data-count></small></div>
        <div class="writer-photo" hidden><img alt="配图预览"><button data-remove>移除配图</button></div>
      </section>
      <section data-view="now" hidden>
        <div data-items></div><button data-add>＋ 加一条近况</button>
      </section>
      ${musicPane}
      <div role="status" aria-live="polite"></div>
      <div class="writer-foot">
        <button data-delete hidden>删除这条</button>
        <span data-scope>发布后所有人可见</span>
        <button data-reauth hidden>重新登录</button><button data-submit>发布</button>
      </div>`
    const find = (sel) => editor.querySelector(sel)
    const input = find('textarea'),
      mood = find('input[maxlength]'),
      photo = find('input[type=file]')
    const choose = find('[data-choose]'),
      save = find('[data-submit]'),
      del = find('[data-delete]')
    const msg = find('[role=status]'),
      items = find('[data-items]')
    const rev = snapshot.revision
    const requestId = crypto.randomUUID()
    const guard = (event) => {
      if (dirty || busy) {
        event.preventDefault()
        event.returnValue = ''
      }
    }
    window.addEventListener('beforeunload', guard)
    editor.addEventListener('close', () => window.removeEventListener('beforeunload', guard), {
      once: true,
    })
    let image,
      dirty = false,
      busy = false,
      loading = false
    const initial = note?.photo ? photoURL(note) : ''
    function showImage(src) {
      find('.writer-photo').hidden = !src
      if (src) find('img').src = src
      else find('img').removeAttribute('src')
      choose.textContent = src ? '换一张' : '＋ 配图'
    }
    function activity(data = { title: '', link: '' }) {
      const row = element('div')
      row.className = 'activity-row'
      const title = element('input'),
        link = element('input')
      title.value = data.title
      link.value = data.link
      title.maxLength = 60
      link.maxLength = 800
      title.placeholder = '最近在忙什么？'
      link.placeholder = '链接（可选，网址或 / 开头的站内路径）'
      title.setAttribute('aria-label', '近况')
      link.setAttribute('aria-label', '近况链接')
      const remove = button('移除', () => {
        if (items.childElementCount === 1) {
          msg.textContent = '至少留一条近况吧。'
          return
        }
        row.remove()
        dirty = true
        find('[data-add]').disabled = false
      })
      row.append(title, link, remove)
      items.append(row)
      find('[data-add]').disabled = items.childElementCount >= 8
      return title
    }
    const library = songEditor({
      root: editor,
      send: (path, method, data) => request(path, method, data, method === 'GET' ? undefined : token),
      dirty: (value) => {
        dirty = value
      },
      report: (text) => {
        msg.textContent = text
      },
      run: musicTask,
    })
    async function musicTask(action) {
      if (busy || loading) return
      if (!token) return login()
      busy = true
      const buttons = [...editor.querySelectorAll('input:enabled,button:enabled')]
      buttons.forEach((node) => {
        node.disabled = true
      })
      try {
        await action()
      } catch (error) {
        if (error.status === 401) {
          setLogin(null)
          find('[data-reauth]').hidden = false
        }
        msg.textContent =
          error.name === 'AbortError' || error instanceof TypeError
            ? '网络暂时没连上。已上传的歌曲会保留，稍后再试。'
            : error.message
      } finally {
        busy = false
        buttons.forEach((node) => {
          node.disabled = false
        })
        library.update()
      }
    }
    function switchTab(next) {
      tab = next
      for (const node of editor.querySelectorAll('[data-view]')) node.hidden = node.dataset.view !== tab
      for (const node of editor.querySelectorAll('[data-tab]'))
        node.setAttribute('aria-pressed', String(node.dataset.tab === tab))
      save.textContent = tab === 'now' ? '保存近况' : note ? '保存修改' : '发布'
      save.disabled = false
      find('[data-scope]').textContent = tab === 'music' ? '发布后所有人可听' : '发布后所有人可见'
      if (tab === 'music') {
        library.update()
        library.refresh()
      }
      del.hidden = tab !== 'note' || !note
      msg.textContent = ''
    }
    for (const node of editor.querySelectorAll('[data-tab]')) {
      node.disabled = !!note && node.dataset.tab !== 'note'
      node.onclick = () => {
        if (node.dataset.tab === tab || busy || loading) return
        if (!dirty) return switchTab(node.dataset.tab)
        if (!confirm('这次修改还没保存，放弃修改并切换吗？')) return
        dirty = false
        editor.close()
        editor.addEventListener('close', () => compose(node.dataset.tab), { once: true })
      }
    }
    find('[data-add]').onclick = () => {
      dirty = true
      activity().focus()
    }
    input.value = note?.text || ''
    mood.value = note?.mood || ''
    input.oninput = () => {
      find('[data-count]').textContent = input.value.length + ' / 1200'
    }
    input.oninput()
    editor.oninput = () => {
      dirty = true
    }
    choose.onclick = () => photo.click()
    showImage(initial)
    find('[data-remove]').onclick = () => {
      dirty = true
      image = null
      showImage('')
    }
    photo.onchange = async () => {
      if (!photo.files[0]) return
      loading = true
      save.disabled = choose.disabled = find('[data-remove]').disabled = true
      msg.textContent = '正在处理图片…'
      try {
        const src = await resize(photo.files[0])
        image = src.split(',')[1]
        showImage(src)
        msg.textContent = ''
        dirty = true
      } catch (error) {
        msg.textContent = error.message || '图片读取失败。'
      } finally {
        loading = false
        save.disabled = choose.disabled = find('[data-remove]').disabled = false
        photo.value = ''
      }
    }
    for (const entry of snapshot.now) activity(entry)
    if (!items.childElementCount) activity()
    function canClose() {
      return !busy && !loading && (!dirty || confirm('还没保存，放弃这次修改吗？'))
    }
    editor.oncancel = (e) => {
      if (!canClose()) e.preventDefault()
    }
    find('[data-dismiss]').onclick = () => {
      if (canClose()) editor.close()
    }
    find('[data-logout]').onclick = () => {
      if (canClose()) logout()
    }
    find('[data-reauth]').onclick = login

    function payload(remove) {
      if (remove) return { action: 'delete', id: note.id, revision: note.revision }
      if (tab === 'now') {
        const entries = Array.from(items.children, (row) => {
          const [title, url] = row.querySelectorAll('input')
          const link = url.value.trim()
          if (!title.value.trim()) throw Error('把空白近况补上，或先移除这一行。')
          if (link && linkFor('', link).tagName !== 'A')
            throw Error('链接请以 https://、http:// 或 / 开头。')
          return { title: title.value.trim(), link: link.replace(/^~\//, '/') }
        })
        return { action: 'now', items: entries, revision: rev }
      }
      if (!input.value.trim()) throw Error('先写点什么吧。')
      return {
        action: note ? 'edit' : 'create',
        id: note?.id,
        revision: note?.revision,
        requestId,
        mood: mood.value,
        text: input.value,
        photo: image,
      }
    }
    async function submit(remove = false) {
      if (busy || loading) return
      if (!token) return login()
      let data
      try {
        data = payload(remove)
      } catch (error) {
        msg.textContent = error.message
        return
      }
      busy = true
      msg.textContent = remove ? '正在删除…' : '正在保存…'
      const controls = [...editor.querySelectorAll('input:enabled,textarea:enabled,button:enabled')]
      controls.forEach((node) => (node.disabled = true))
      try {
        await request('desk', 'PATCH', data, token)
        dirty = false
        editor.close()
        if (data.action === 'create' && $('.life') && location.hash.startsWith('#year-'))
          history.replaceState(null, '', '#notes')
        if (data.action === 'now' && $('[data-activities]'))
          $('[data-activities]').textContent = '正在更新…'
        const ok = await load()
        if (!ok) notify('已保存，刷新页面就能看到。')
        else if (data.action === 'now') {
          notify('近况已更新。')
          $('[data-activities]')?.scrollIntoView({ block: 'center' })
        } else {
          notify(remove ? '已删除。' : note ? '修改已保存。' : '已发布。')
          $('#notes')?.scrollIntoView({ block: 'start' })
        }
      } catch (error) {
        if (error.status === 401) {
          setLogin(null)
          find('[data-reauth]').hidden = false
        } else if (error.status === 409) load()
        msg.textContent = error.status ? error.message : '没有收到保存结果，请检查网络后再试。'
      } finally {
        busy = false
        controls.forEach((node) => (node.disabled = false))
      }
    }
    save.onclick = () => (tab === 'music' ? musicTask(library.publish) : submit())
    del.onclick = () => {
      if (confirm('确定删除这条碎碎念和配图吗？删除后无法恢复。')) submit(true)
    }
    switchTab(tab)
    editor.showModal()
    if (matchMedia('(pointer:fine)').matches)
      (tab === 'note'
        ? input
        : tab === 'music'
          ? find('[data-file-picker]')
          : items.querySelector('input')
      ).focus()
  }
  init()
  return {
    get signedIn() {
      return signedIn
    },
    canLogin,
    login,
    logout,
    async request(path, payload, signal) {
      if (
        !token ||
        !/^studio\/(?:list(?:\?after=[a-z0-9-]+)?|[a-f0-9-]{36}(?:\/image\/[a-f0-9-]{36})?)$/.test(path)
      )
        throw Error('请先登录。')
      const key = token
      try {
        return await request(path, payload ? 'PATCH' : 'GET', payload, key, signal)
      } catch (error) {
        if (error.status === 401 && token === key) setLogin(null)
        throw error
      }
    },
  }
})()
