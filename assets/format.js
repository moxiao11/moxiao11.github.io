// Source-mode commands keep the selected text and cursor inside paired markers.
const styles = {
  h2: ['## ', '', '小标题'],
  h3: ['### ', '', '小标题'],
  bold: ['**', '**', '粗体'],
  italic: ['*', '*', '斜体'],
  strike: ['~~', '~~', '删除线'],
  bulletList: ['- ', '', '列表项'],
  orderedList: ['1. ', '', '列表项'],
  taskList: ['- [ ] ', '', '待办事项'],
  quote: ['> ', '', '引用'],
  code: ['`', '`', '代码'],
  block: ['\n```\n', '\n```\n', '代码'],
  hr: ['\n\n---\n\n', '', ''],
  table: ['\n\n| 列一 | 列二 |\n| --- | --- |\n| ', ' |  |\n\n', '内容'],
}
export function sourceCommand(area, command, direct) {
  area.focus({ preventScroll: true })
  if (command === 'undo' || command === 'redo') {
    document.execCommand(command)
    return
  }
  const [first, last, example] = styles[command] || ['', '', '']
  const a = area.selectionStart,
    b = area.selectionEnd
  const selected = area.value.slice(a, b) || example
  const newText = direct ?? first + selected + last
  if (!document.execCommand('insertText', false, newText)) {
    area.setRangeText(newText, a, b, 'end')
    area.dispatchEvent(new Event('input'))
  }
  if (direct === undefined) area.setSelectionRange(a + first.length, a + first.length + selected.length)
}
export function richCommand(editor, command) {
  const c = editor.chain().focus()
  switch (command) {
    case 'bold':
      return c.toggleBold().run()
    case 'italic':
      return c.toggleItalic().run()
    case 'strike':
      return c.toggleStrike().run()
    case 'h2':
    case 'h3':
      return c.toggleHeading({ level: Number(command[1]) }).run()
    case 'bulletList':
      return c.toggleBulletList().run()
    case 'orderedList':
      return c.toggleOrderedList().run()
    case 'taskList':
      return c.toggleTaskList().run()
    case 'quote':
      return c.toggleBlockquote().run()
    case 'code':
      return c.toggleCode().run()
    case 'block':
      return c.toggleCodeBlock().run()
    case 'table':
      return c.insertTable({ rows: 3, cols: 3, withHeaderRow: true }).run()
    case 'hr':
      return c.setHorizontalRule().run()
    case 'undo':
      return c.undo().run()
    case 'redo':
      return c.redo().run()
  }
}
export function activeCommands(root, editor) {
  const map = { quote: 'blockquote', block: 'codeBlock' }
  for (const b of root.querySelectorAll('[data-command]')) {
    const k = b.dataset.command
    if (['undo', 'redo', 'hr', 'image', 'formula'].includes(k)) continue
    const pressed =
      editor &&
      (k === 'h2' || k === 'h3'
        ? editor.isActive('heading', { level: Number(k[1]) })
        : editor.isActive(map[k] || k))
    b.setAttribute('aria-pressed', String(!!pressed))
  }
  const extra = root.querySelector('[data-table-actions]')
  const type = editor?.isActive('image')
    ? 'image'
    : editor?.isActive('codeBlock')
      ? 'code'
      : editor?.isActive('table')
        ? 'table'
        : ''
  extra.hidden = !type
  extra.dataset.tool = type
  if (type === 'image') {
    const image = editor.getAttributes('image')
    const description = extra.querySelector('[data-img-alt]')
    if (document.activeElement !== description) description.value = image.alt || ''
    extra.querySelector('[data-make-cover]').hidden = !image.src?.startsWith('attach/')
  }
  if (type === 'code') {
    const lang = extra.querySelector('[data-code-language]')
    const value = editor.getAttributes('codeBlock').language || ''
    if (value && ![...lang.options].some((item) => item.value === value)) lang.add(new Option(value, value))
    lang.value = value
  }
}
export async function formulaDialog(root, editor, source) {
  const dialog = root.querySelector('[data-formula]')
  const form = dialog.querySelector('form')
  const { tex, placement } = form.elements
  const preview = dialog.querySelector('[data-render-math]')
  const submit = form.querySelector('[type=submit]')
  const { from, to, node } = editor?.state.selection || {}
  const type = node?.type?.name
  const existing = type === 'inlineFormula' || type === 'blockFormula'
  if (editor?.isActive('codeBlock')) throw Error('先结束代码块，再插入公式。')
  const input = existing
    ? node.attrs.tex
    : editor
      ? editor.state.doc.textBetween(from, to, '\n')
      : source.value.slice(source.selectionStart, source.selectionEnd)
  const full = input.match(/^(\${1,2})([\s\S]+)\1$/)
  tex.value = full?.[2] ?? input
  placement.value = existing
    ? type
    : full?.[1] === '$$' || input.includes('\n')
      ? 'blockFormula'
      : 'inlineFormula'
  submit.textContent = existing ? '保存公式' : '插入公式'
  submit.disabled = true
  preview.textContent = '正在加载预览…'
  dialog.showModal()
  tex.focus()
  const { paintFormula } = await import('./typeset.js').catch((err) => {
    dialog.close()
    throw err
  })
  if (!dialog.open || !root.isConnected) return
  const block = () => placement.value === 'blockFormula'
  const repaint = () => {
    const value = tex.value.trim()
    const valid =
      value &&
      !/(^|[^\\])\$/.test(value) &&
      (block() || !value.includes('\n')) &&
      paintFormula(preview, value, block())
    if (!valid)
      preview.textContent = !value
        ? '在这里查看公式效果'
        : !block() && value.includes('\n')
          ? '多行公式请选择「单独一行」'
          : '检查一下公式写法，无需在两端加 $。'
    submit.disabled = !valid
    preview.classList.toggle('invalid', !!value && !valid)
  }
  repaint()
  form.oninput = repaint
  form.onsubmit = (e) => {
    e.preventDefault()
    if (submit.disabled) return
    const value = tex.value.trim()
    dialog.close()
    if (!editor)
      return sourceCommand(source, 'formula', block() ? '\n\n$$' + value + '$$\n\n' : '$' + value + '$')
    editor.commands.insertContent({ type: placement.value, attrs: { tex: value } })
    editor.view.focus()
  }
}
export function linkDialog(root, editor, source) {
  const panel = root.querySelector('[data-enter-link]')
  const form = panel.querySelector('form')
  const label = form.elements.label,
    url = form.elements.url
  const unlink = form.querySelector('[data-unlink]')
  const { from, to } = editor?.state.selection || {}
  const selection = editor
    ? editor.state.doc.textBetween(from, to)
    : source.value.slice(source.selectionStart, source.selectionEnd)
  label.value = selection
  const previous = editor?.getAttributes('link').href || ''
  url.value = previous
  label.disabled = !!previous && !selection
  unlink.hidden = !previous
  unlink.onclick = () => {
    panel.close()
    editor.chain().focus().extendMarkRange('link').unsetLink().run()
  }
  url.oninput = () => url.setCustomValidity('')
  url.setCustomValidity('')
  form.onsubmit = (e) => {
    e.preventDefault()
    const href = url.value.trim()
    if (!/^(?:https?:\/\/|mailto:|\/(?!\/)|#)/i.test(href) || /[\s\\]/.test(href)) {
      url.setCustomValidity('请用 https://、http://、mailto:、/ 或 # 开头。')
      url.reportValidity()
      return
    }
    const text = label.value.trim() || href
    panel.close()
    if (!editor)
      return sourceCommand(
        source,
        'link',
        '[' + text.replace(/[\[\]]/g, '') + '](' + href.replace(/\)/g, '%29') + ')',
      )
    if (previous && !selection)
      return editor.chain().focus().extendMarkRange('link').setLink({ href }).run()
    editor
      .chain()
      .focus()
      .insertContent({ type: 'text', text, marks: [{ type: 'link', attrs: { href } }] })
      .unsetMark('link')
      .run()
  }
  panel.showModal()
  url.focus()
}
