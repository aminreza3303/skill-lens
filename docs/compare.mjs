import { compareHosts } from './moves.mjs'
import { reviewCSV } from './review-sheet.mjs'

const hosts = { claude: 'Claude Code', codex: 'Codex', antigravity: 'Antigravity' }
const labels = { candidate: 'Candidate', setup: 'Setup', review: 'Review' }
const states = Object.keys(labels)
const el = id => document.getElementById(id)
const from = el('from'), to = el('to'), stage = el('stage')

function add(parent, tag, text) {
  const item = document.createElement(tag)
  item.textContent = text
  parent.append(item)
  return item
}

function setDownload(link, rows, group, label) {
  if (link.hasAttribute('href')) URL.revokeObjectURL(link.href)
  link.removeAttribute('href')
  link.hidden = !rows.length
  if (!rows.length) return
  const scope = stage.value.toLowerCase() || 'all-stages'
  link.download = ['skill-lens', from.value, to.value, scope, group].join('-') + '.csv'
  link.textContent = label + ' (' + rows.length + ') ↓'
  const csv = reviewCSV(rows, from.value, to.value)
  link.href = URL.createObjectURL(new Blob(['\uFEFF', csv], { type: 'text/csv;charset=utf-8' }))
}

function showRows(rows) {
  const list = el('skills')
  list.replaceChildren()
  function more() {
    const index = list.childElementCount
    for (const row of rows.slice(index, index + 20)) {
      const item = add(list, 'li', '')
      add(item, 'a', row.name).href = './?skill=' + encodeURIComponent(row.name)
      add(item, 'span', row.stage)
      const marker = row.evidence.filter(line => line.includes(' integration · ')).join(' • ')
      add(item, 'span', marker || row.evidence[0] || 'No marker detected')
    }
    el('more').hidden = list.childElementCount >= rows.length
  }
  el('more').onclick = more
  more()
}

function render(rows, initial = '') {
  const base = stage.value ? rows.filter(row => row.stage === stage.value) : rows
  const report = compareHosts(base, from.value, to.value)
  const { stricter, lighter, unchanged, total } = report
  el('summary').textContent = (stricter + lighter) + ' of ' + total.toLocaleString('en') + ' skills change status'
  el('counts').textContent = stricter + ' need more review · ' + lighter + ' need less · ' + unchanged + ' unchanged'
  const changes = base.filter(row => row.compat[from.value] !== row.compat[to.value])
  setDownload(el('export-changes'), changes, 'changes', 'All changes CSV')
  el('caption').textContent = 'Rows · ' + hosts[from.value] + '     /     Columns · ' + hosts[to.value]
  const matrix = el('matrix')
  matrix.replaceChildren()
  const cells = new Map()
  function choose(key) {
    const [before, after] = key.split('-')
    const skills = report.matrix[before][after]
    for (const [k, button] of cells) button.setAttribute('aria-pressed', k === key)
    el('heading').textContent = labels[before] + ' → ' + labels[after] + ' · ' + skills.length
    const params = new URLSearchParams({ from: from.value, to: to.value, cell: key })
    if (stage.value) params.set('stage', stage.value)
    el('share').href = '?' + params
    history.replaceState(null, '', el('share').href)
    setDownload(el('export-cell'), skills, key, 'Selection CSV')
    showRows(skills)
  }
  states.forEach((before, i) => {
    const row = matrix.insertRow()
    add(row, 'th', labels[before]).scope = 'row'
    states.forEach((after, j) => {
      const count = report.matrix[before][after].length
      const btn = add(row.insertCell(), 'button', count)
      const key = before + '-' + after
      btn.disabled = !count
      btn.className = i === j ? 'same' : i < j ? 'higher' : 'lower'
      btn.setAttribute('aria-label', labels[before] + ' to ' + labels[after] + ', ' + count + ' skills')
      btn.onclick = () => choose(key)
      if (count) cells.set(key, btn)
    })
  })
  const available = [...cells.keys()]
  const changed = available.find(key => cells.get(key).className !== 'same')
  choose(cells.has(initial) ? initial : changed || available[0])
}

async function start() {
  const response = await fetch('skills.json')
  if (!response.ok) throw new Error('Catalog unavailable')
  const rows = await response.json()
  for (const [key, name] of Object.entries(hosts)) {
    from.add(new Option(name, key))
    to.add(new Option(name, key))
  }
  const stages = [...new Set(rows.map(row => row.stage))].sort()
  for (const name of stages) stage.add(new Option(name, name))
  const query = new URLSearchParams(location.search)
  from.value = Object.hasOwn(hosts, query.get('from')) ? query.get('from') : 'claude'
  to.value = Object.hasOwn(hosts, query.get('to')) ? query.get('to') : 'codex'
  if (from.value === to.value) to.value = from.value === 'codex' ? 'claude' : 'codex'
  if (stages.includes(query.get('stage'))) stage.value = query.get('stage')
  function refresh(initial) {
    const a = from.value, b = to.value
    from.onchange = () => {
      if (from.value === b) to.value = a
      refresh()
    }
    to.onchange = () => {
      if (to.value === a) from.value = b
      refresh()
    }
    el('swap').onclick = () => {
      from.value = b
      to.value = a
      const key = new URLSearchParams(location.search).get('cell')
      refresh(key.split('-').reverse().join('-'))
    }
    render(rows, initial)
  }
  stage.onchange = () => refresh(new URLSearchParams(location.search).get('cell'))
  refresh(query.get('cell'))
  el('work').hidden = false
  el('status').hidden = true
}

start().catch(() => {
  el('status').textContent = 'Could not load the catalog. Serve the docs directory over HTTP and reload.'
})
