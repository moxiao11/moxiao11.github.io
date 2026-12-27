;(() => {
  const local = location.origin === 'http://127.0.0.1:4378'
  const worker = local ? 'http://127.0.0.1:8797' : 'https://mograde-hw0.mograde-hw0.workers.dev'
  const api = worker + '/api/blog/'
  let key,
    popup,
    request,
    lastCheck = 0
  try {
    key = sessionStorage.getItem('mograde-progress')
  } catch {}
  const card = () => document.querySelector('#progress.grades')
  const groups = {
    homework: 'CS 61A · HW',
    lab: 'CS 61A · Lab',
    project: 'CS 61A · Project',
    cs61b: 'CS 61B · 编程练习',
    cs61c: 'CS 61C · 公开测评',
    cs61cPractice: 'CS 61C · 独立自测',
    '6s081': 'MIT 6.S081 · 实验',
    csapp: 'CSAPP · 自动测评',
    cmu: 'CMU · HW',
  }
  function name(id) {
    if (id.startsWith('csapp-')) {
      const names = { datalab: 'Data', bomblab: 'Bomb', archlab: 'Architecture', cachelab: 'Cache',
        perflab: 'Performance', shlab: 'Shell', malloclab: 'Malloc', proxylab: 'Proxy' }
      return 'CSAPP · ' + (names[id.slice(6)] ? names[id.slice(6)] + ' Lab' : '旧版练习')
    }
    if (id.startsWith('6s081-')) return 'MIT 6.S081 · ' + id.slice(6)
    if (id.startsWith('cs61c-')) return 'CS 61C · ' + id.slice(6).toUpperCase()
    if (id.startsWith('cs61b-')) return 'CS 61B · ' + id.slice(6).toUpperCase()
    return id.startsWith('cs61a-')
      ? 'CS 61A · ' + id.slice(6).replace('-ts', ' (TS)').toUpperCase()
      : 'CMU · ' + id.toUpperCase()
  }
  function view(message, data) {
    const box = card()
    if (!box) return
    const report = box.querySelector('[data-report]')
    report.replaceChildren()
    report.hidden = !data
    const hint = box.querySelector('[data-hint]')
    hint.textContent = message
    hint.hidden = !message
    box.querySelector('[data-connect]').hidden = !!key
    box.querySelector('[data-manage]').hidden = !key
    if (!data) return
    for (const [id, title] of Object.entries(groups)) {
      if (!data.groups[id]) continue
      const { done, total } = data.groups[id]
      const line = document.createElement('div')
      const meter = document.createElement('progress')
      const count = document.createElement('b')
      meter.max = total
      meter.value = done
      meter.setAttribute('aria-label', title)
      count.textContent = done + ' / ' + total
      line.append(title, count, meter)
      report.append(line)
    }
    const last = document.createElement('a')
    if (data.last) {
      const date = new Date(data.last.created * 1000)
      last.textContent =
        '上次提交 · ' +
        name(data.last.id) +
        ' · ' +
        date.toLocaleDateString('zh-CN', { month: 'numeric', day: 'numeric' })
      last.href = worker + '/?hw=' + encodeURIComponent(data.last.id) + '&track=course#history'
      last.target = '_blank'
      last.rel = 'noopener'
      report.append(last)
    }
    if (data.next && /^(?:(?:cs61[abc]|6s081|csapp)-[a-z0-9-]+|hw[0-4])$/.test(data.next)) {
      const link = document.createElement('a')
      link.className = 'resume'
      const slug = data.next.startsWith('hw') ? 'dlsys-' + data.next : data.next
      link.href = document.body.dataset.base + 'courses/' + slug + '/index.html'
      link.textContent = (data.last ? '接着学' : '从这里开始') + ' · ' + name(data.next) + ' →'
      report.append(link)
    } else if (!data.next) {
      report.append('所有必做作业都完成了！')
    }
  }
  function clear() {
    request?.abort()
    key = null
    try {
      sessionStorage.removeItem('mograde-progress')
    } catch {}
  }
  const headers = () => ({ Authorization: 'Bearer ' + key })
  async function refresh() {
    if (!key || !card()) return
    lastCheck = Date.now()
    request?.abort()
    const active = new AbortController()
    request = active
    const timeout = setTimeout(() => active.abort(), 10000)
    const btn = card().querySelector('[data-refresh]')
    btn.disabled = true
    if (!card().querySelector('[data-report]').childElementCount) view('正在读取进度…')
    try {
      const res = await fetch(api + 'progress', {
        headers: headers(),
        credentials: 'omit',
        redirect: 'error',
        signal: active.signal,
      })
      if (request !== active || !key) return
      if (res.status === 401) {
        clear()
        return view('连接已过期，重新连接就能查看最新进度。')
      }
      if (!res.ok) throw Error()
      const data = await res.json()
      if (request === active && key) view('按必做题统计，选做和加测另计。', data)
    } catch {
      if (request === active && key) view('暂时没能读取进度，稍后再试试。')
    } finally {
      clearTimeout(timeout)
      if (request === active) btn.disabled = false
    }
  }
  window.addEventListener('message', (event) => {
    if (!popup || event.source !== popup || event.origin !== worker) return
    if (event.data === 'mograde:ready') popup.postMessage('blog:ready', worker)
    if (event.data?.type !== 'mograde:connected' || !/^mp_[0-9a-f]{64}$/.test(event.data.key)) return
    popup = null
    key = event.data.key
    try {
      sessionStorage.setItem('mograde-progress', key)
    } catch {}
    refresh()
  })
  function init() {
    const box = card()
    if (!box) return
    box.querySelector('[data-connect]').onclick = () => {
      if (!local && location.origin !== 'https://moxiao11.github.io')
        return view('请在 moxiao11.github.io 的首页连接 MoGrade。')
      if (popup && !popup.closed) return popup.focus()
      popup = window.open(api + 'connect', '_blank', 'popup,width=490,height=600')
      if (!popup) view('浏览器拦住了登录窗口，请允许弹窗后重试。')
    }
    box.querySelector('[data-refresh]').onclick = refresh
    box.querySelector('[data-revoke]').onclick = async () => {
      const revoke = fetch(api + 'progress', {
        method: 'DELETE',
        headers: headers(),
        credentials: 'omit',
        redirect: 'error',
      })
      clear()
      view('已断开，测评记录仍保留在 MoGrade。')
      try {
        if (!(await revoke).ok) throw Error()
      } catch {
        if (!key) view('本页已断开。远端授权撤销失败，可退出 MoGrade 使它失效。')
      }
    }
    refresh()
  }
  function check() {
    if (!document.hidden && Date.now() - lastCheck > 5000) refresh()
  }
  window.addEventListener('focus', check)
  window.addEventListener('pageshow', (event) => {
    if (event.persisted) refresh()
  })
  document.addEventListener('visibilitychange', check)
  document.addEventListener('pagechange', init)
  setInterval(check, 90000)
  init()
})()
