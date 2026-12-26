// Only this explicit publish flow can send files. Personal listening stays in radio.js.
export const musicPane = `<section data-view="music" class="music-editor" hidden>
  <div class="music-folder">
    <button type="button" data-file-picker>＋ 选择 MP3</button>
    <input type="file" accept=".mp3,audio/mpeg" multiple hidden data-song-input>
    <span>可多选 · 每首最多 16 MiB</span>
  </div>
  <p>所有访客都能收听。请只发布你有权公开分享的音乐。</p>
  <div data-pending></div>
  <div class="music-library"><strong>已发布</strong><small data-capacity></small></div>
  <div data-published></div>
</section>`

export function songEditor({ root, send, dirty, report, run }) {
  const find = (selector) => root.querySelector(selector)
  const input = find('[data-song-input]')
  const pending = find('[data-pending]')
  const published = find('[data-published]')
  const queue = new Map()
  const make = (tag, text) => {
    const node = document.createElement(tag)
    if (text) node.textContent = text
    return node
  }
  const size = (bytes) => (bytes / 1048576).toFixed(1) + ' MiB'
  const button = find('[data-file-picker]')
  const save = find('[data-submit]')
  const update = () => {
    dirty(queue.size > 0)
    if (find('[data-view=music]').hidden) return
    save.disabled = queue.size === 0
    save.textContent = queue.size ? '发布 ' + queue.size + ' 首' : '发布歌曲'
  }
  function add(file) {
    const key = JSON.stringify([file.name, file.size, file.lastModified])
    if (queue.has(key)) return
    const row = make('div')
    row.className = 'activity-row'
    const [title, artist] = ['歌名', '歌手（可选）'].map((text) => {
      const field = make('input')
      field.placeholder = text
      field.setAttribute('aria-label', text)
      field.maxLength = 80
      return field
    })
    const name = file.name.replace(/\.mp3$/i, '')
    const info = name.match(/^(.+?)\s+[-—–]\s+(.+)$/)
    artist.value = info?.[1] || ''
    title.value = info?.[2] || name
    const remove = make('button', '移除')
    remove.onclick = () => {
      queue.delete(key)
      row.remove()
      update()
    }
    row.title = file.name + ' · ' + size(file.size)
    row.append(title, artist, remove)
    pending.append(row)
    queue.set(key, { row, file, title, artist })
  }
  button.onclick = () => input.click()
  input.onchange = () => {
    let skipped = 0
    for (const file of input.files) {
      if (!/\.mp3$/i.test(file.name) || !file.size || file.size > 16 * 1048576) skipped++
      else add(file)
    }
    input.value = ''
    update()
    report(
      skipped
        ? '已跳过 ' + skipped + ' 个无效文件，请选择 16 MiB 以内的 MP3。'
        : '发布前可以改歌名和歌手。',
    )
  }

  let version = 0
  async function refresh() {
    const request = ++version
    try {
      const data = await send('music', 'GET')
      if (request !== version) return
      const bytes = data.songs.reduce((n, s) => n + s.bytes, 0)
      find('[data-capacity]').textContent =
        data.songs.length + ' 首 · ' + size(bytes) + ' / ' + size(data.maxBytes)
      published.replaceChildren()
      if (!data.songs.length) published.append(make('p', '这里还没有上传的歌。'))
      for (const song of data.songs) {
        const row = make('div')
        const title = make('span', [song.title, song.artist].filter(Boolean).join(' · '))
        title.title = title.textContent
        const remove = make('button', '下架')
        remove.onclick = () => {
          if (!confirm('确定从公开歌单移除《' + song.title + '》和对应的音频文件吗？')) return
          run(async () => {
            await send('music/' + encodeURIComponent(song.id), 'DELETE')
            document.dispatchEvent(new Event('musicchange'))
            report('已下架《' + song.title + '》。')
            await refresh()
          })
        }
        row.append(title, remove)
        published.append(row)
      }
    } catch {
      if (request === version) {
        const retry = make('button', '重试')
        retry.onclick = refresh
        published.replaceChildren('歌单暂时读不到。', retry)
      }
    }
  }
  async function publish() {
    const total = queue.size
    let sent = 0
    for (const song of queue.values()) {
      if (
        !song.title.value.trim() ||
        song.title.value.trim().length > 80 ||
        song.artist.value.trim().length > 80
      )
        throw Error('歌名不能为空，歌名和歌手分别不超过 80 字。')
    }
    try {
      for (const [key, song] of queue) {
        const title = song.title.value.trim()
        report('正在上传「' + title + '」 · ' + (sent + 1) + ' / ' + total)
        await send('music', 'PATCH', { file: song.file, title, artist: song.artist.value.trim() })
        sent++
        queue.delete(key)
        song.row.remove()
      }
      if (sent) report('已发布 ' + sent + ' 首，打开随身听就能听。')
    } finally {
      if (sent) {
        document.dispatchEvent(new Event('musicchange'))
        await refresh()
      }
    }
  }
  return { refresh, update, publish }
}
