const el = id => document.getElementById(id)
const { rows, demo } = JSON.parse(el('data').textContent)
const sources = [...new Set(rows.flatMap(row => row.sources))].sort()
const multi = rows.filter(row => row.sources.length > 1).length
const versions = rows.reduce((n,row) => n + row.paths.length,0)

function add(parent, tag, text='') {
  const node = document.createElement(tag)
  node.textContent = text
  parent.append(node)
  return node
}

el('tag').textContent = demo ? 'Fictional demo' : 'Local inventory'
el('count').textContent = [
  rows.length+' distinct names', sources.length+' sources',
  multi+' names in multiple sources', ...(demo ? [] : [versions+' files'])
].join(' · ')
for (const source of sources) {
  el('source').add(new Option(source+' ('+rows.filter(r=>r.sources.includes(source)).length+')',source))
}

function inspect(hit) {
  const { row, terms, score } = hit
  const detail = el('detail')
  detail.replaceChildren()
  add(detail,'h2',row.name)
  add(detail,'small',row.sources.join(' · '))
  add(detail,'p',row.description || 'Description unavailable.').dir = 'auto'
  if (terms.length) {
    if (row.name.toLowerCase().normalize('NFC') === el('query').value.trim().toLowerCase().normalize('NFC')) {
      add(detail,'p','Exact name match. Shown first regardless of lexical score.')
    }
    add(detail,'h3','Why this matched')
    const sorted = [...terms].sort((a,b)=>b.score-a.score)
    for (const t of sorted) {
      const line = add(detail,'div')
      line.className = 'term'
      add(line,'code',t.term)
      add(add(line,'div'),'i').style.width = 100*t.score/sorted[0].score+'%'
      add(line,'code',t.score.toFixed(3))
    }
    add(detail,'p',el('method').value === 'bm25'
      ? 'BM25 score '+score.toFixed(3)+'. Rare terms carry more weight. Longer descriptions get a length adjustment.'
      : score+' distinct query terms appear in the name or description. Each counts once.')
  }
  if (row.paths.length) {
    const info = add(detail,'details')
    add(info,'summary','File locations ('+row.paths.length+')')
    for (const v of row.variants) {
      add(info,'code',v.path)
      if (v.description !== row.description) add(info,'p',v.description).dir = 'auto'
    }
    if (row.warnings.length) add(info,'p',row.warnings.join(', '))
  }
}

function render() {
  const source = el('source').value
  const subset = rows.filter(row => !source || row.sources.includes(source))
  const query = el('query').value.trim()
  const hits = searchSkills(subset,query,el('method').value)
  el('results').textContent = hits.length+' '+(hits.length === 1 ? 'result' : 'results')
  el('metric').textContent = query ? 'Score' : 'A–Z'
  const list = el('list')
  list.replaceChildren()
  list.scrollTop = 0
  if (!hits.length) {
    el('detail').textContent = 'No matching words. Try a shorter query or clear the source filter.'
    return
  }
  let selected
  for (const hit of hits) {
    const button = add(list,'button')
    button.className = 'choice'
    const name = add(button,'span',hit.row.name)
    add(name,'small',hit.row.sources.join(' · '))
    if (query) add(button,'b',hit.score.toFixed(3))
    button.setAttribute('aria-pressed','false')
    button.onclick = () => {
      selected?.setAttribute('aria-pressed','false')
      selected = button
      selected.setAttribute('aria-pressed','true')
      inspect(hit)
    }
  }
  list.firstChild.click()
}

const examples = demo ? [
  ['Retrieval quality','Compare retrieval quality using recall and MRR'],
  ['Check citations','Does the evidence support each claim in this answer?'],
  ['Python fixtures','Add pytest fixtures for our API client']
] : [['Python','python'],['Agent evaluation','agent evaluation'],['Design','design'],['GitHub','github']]
for (const [label,query] of [...examples,['Show all','']]) {
  add(el('examples'),'button',label).onclick = () => {
    el('query').value = query
    el('source').value = ''
    render()
  }
}
el('query').oninput = el('method').onchange = el('source').onchange = render
if (demo) el('query').value = examples[0][1]
render()
