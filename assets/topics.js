// The builder also embeds this small, self-contained function on direct course visits.
// Its listeners live on the course element and disappear with that element.
export function enableTopics(subjects) {
  if (subjects.refreshTopic) return subjects.refreshTopic
  const tabs = Array.from(subjects.querySelectorAll('[data-topic]'))
  const grades = document.querySelector('[data-course-grade]')
  function showTopic() {
    const selected = tabs.find((tab) => tab.hash === location.hash) || tabs[0]
    for (const tab of tabs) {
      if (tab === selected) tab.setAttribute('aria-current', 'location')
      else tab.removeAttribute('aria-current')
    }
    const url = new URL(grades.href)
    url.searchParams.set('hw', selected.dataset.grade)
    grades.href = url.href
    for (const list of subjects.querySelectorAll('[data-list]'))
      list.hidden = list.dataset.list !== selected.dataset.topic
    subjects.dispatchEvent(new Event('topicchange'))
  }
  for (const tab of tabs) {
    tab.addEventListener('click', (event) => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return
      event.preventDefault()
      if (location.hash !== tab.hash) history.pushState(null, '', tab.hash)
      showTopic()
      if (subjects.getBoundingClientRect().top < document.querySelector('.top').offsetHeight - 1)
        subjects.scrollIntoView({ block: 'start' })
    })
  }
  subjects.addEventListener('keydown', (event) => {
    const tab = event.target.closest('[data-topic]')
    if (!tab || !['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) return
    event.preventDefault()
    const shift = event.key === 'ArrowRight' ? 1 : -1
    const next =
      event.key === 'Home'
        ? tabs[0]
        : event.key === 'End'
          ? tabs.at(-1)
          : tabs[(tabs.indexOf(tab) + shift + tabs.length) % tabs.length]
    next.focus({ preventScroll: true })
    next.click()
  })
  subjects.classList.add('enhanced')
  subjects.refreshTopic = showTopic
  return showTopic
}
