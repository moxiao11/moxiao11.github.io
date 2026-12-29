// Only unsent work lives on the device. A cloud save clears its local working copy.
const storeName = 'drafts'
let database
function openStorage() {
  if (!database)
    database = new Promise((resolve, reject) => {
      const request = indexedDB.open('moxiao-writing', 1)
      request.onupgradeneeded = () => request.result.createObjectStore(storeName, { keyPath: 'id' })
      request.onsuccess = () => resolve(request.result)
      request.onerror = () => reject(request.error)
    })
  return database
}
async function transaction(mode, task) {
  const db = await openStorage()
  return new Promise((resolve, reject) => {
    const tx = db.transaction(storeName, mode)
    const value = task(tx.objectStore(storeName))
    tx.oncomplete = () => resolve(value.result)
    tx.onabort = () => reject(tx.error || new Error('没有写入本机'))
  })
}
export const listLocal = () => transaction('readonly', (store) => store.getAll())
export const localArticle = (id) => transaction('readonly', (store) => store.get(id))
export function keepLocal(item, tab) {
  return transaction('readwrite', (store) => {
    const result = {}
    const request = store.get(item.id)
    request.onsuccess = () => {
      const stored = request.result
      if (stored && stored.tab !== tab && stored.saveKey !== item.saveKey) {
        // Another tab wrote after this tab opened. A separate copy keeps both edits.
        result.result = { conflict: true }
        return
      }
      const saveKey = crypto.randomUUID()
      store.put({ ...item, tab, saveKey })
      result.result = { saveKey }
    }
    return result
  })
}
export function forgetLocal(id, saveKey) {
  return transaction('readwrite', (store) => {
    const request = store.get(id)
    request.onsuccess = () => {
      if (request.result?.saveKey === saveKey) store.delete(id)
    }
    return request
  })
}
export function today() {
  return new Intl.DateTimeFormat('sv-SE', { timeZone: 'Asia/Shanghai' }).format(new Date())
}
export function newDraft() {
  return {
    id: crypto.randomUUID(),
    title: '',
    summary: '',
    body: '',
    section: 'campus',
    date: today(),
    tags: [],
    course: '',
    cover: '',
    revision: 0,
    files: {},
    modified: Date.now(),
    mode: 'rich',
  }
}
export function pictures(doc) {
  const names = new Set()
  if (doc.cover) names.add(doc.cover)
  for (const m of doc.body.matchAll(
    /!\[(?:\\.|[^\]\\\r\n])*\]\(\s*<?attach\/([0-9a-f-]{36})\.webp>?(?=\s|\))/g,
  ))
    names.add(m[1])
  return [...names]
}
export function selectedFiles(doc) {
  return Object.fromEntries(pictures(doc).map((key) => [key, doc.files[key]]))
}
export function validate(doc, publish) {
  if (!doc.title && !doc.body.trim() && !doc.cover && !doc.summary) throw Error('先写点东西吧。')
  if (publish && (!doc.title || !doc.body.trim())) throw Error('请写好标题和正文再发布。')
  const when = new Date(doc.date + 'T00:00:00Z')
  if (
    !/^\d{4}-\d\d-\d\d$/.test(doc.date) ||
    !Number.isFinite(+when) ||
    when.toISOString().slice(0, 10) !== doc.date
  )
    throw Error('请检查文章日期。')
  if (doc.title.length > 100 || /[\r\n]/.test(doc.title)) throw Error('标题最多 100 字，只能写一行。')
  if (doc.summary.length > 200) throw Error('摘要最多 200 字。')
  if (doc.body.length > 100000 || new TextEncoder().encode(doc.body).length > 300000)
    throw Error('文章太长了，请分篇发布。')
  if (doc.tags.length > 5 || doc.tags.some((t) => t.length > 16))
    throw Error('最多 5 个标签，每个标签不超过 16 字。')
  const ids = pictures(doc)
  if (ids.length > 8) throw Error('每篇最多 8 张图片，含封面。')
  if (ids.some((key) => !doc.files[key])) throw Error('找不到文章里的配图，请重新插入或移除。')
  if (publish && /!\[[^\]\n]*\]\((?!\s*<?(?:https:\/\/|attach\/[0-9a-f-]{36}\.webp))/.test(doc.body))
    throw Error('文章里有本地图片路径。请从工具栏插入图片，或使用 HTTPS 图片地址。')
}
export function blobData(blob) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = () => resolve(reader.result.split(',')[1])
    reader.onerror = () => reject(Error('图片读取失败。'))
    reader.readAsDataURL(blob)
  })
}
export async function compressPicture(file) {
  if (!/^image\/(png|jpeg|webp)$/.test(file.type) || file.size > 20 * 1024 * 1024)
    throw Error('请选择 20 MiB 以内的 JPG、PNG 或 WebP 图片。')
  const source = await createImageBitmap(file)
  try {
    const canvas = document.createElement('canvas')
    const context = canvas.getContext('2d')
    for (const length of [1800, 1520, 1280, 1080, 900, 760, 600]) {
      const ratio = Math.min(1, length / Math.max(source.width, source.height))
      canvas.width = Math.max(1, Math.round(source.width * ratio))
      canvas.height = Math.max(1, Math.round(source.height * ratio))
      context.drawImage(source, 0, 0, canvas.width, canvas.height)
      const image = await new Promise((resolve) => canvas.toBlob(resolve, 'image/webp', 0.85))
      if (image && image.type === 'image/webp' && image.size <= 360000) return blobData(image)
    }
    throw Error('图片压缩失败，请换一张图片。')
  } finally {
    source.close()
  }
}
