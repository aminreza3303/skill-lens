const el = id => document.getElementById(id)
const hosts = { claude: 'Claude Code', codex: 'Codex', antigravity: 'Antigravity' }
const labels = { candidate:'Candidate', setup:'Setup', review:'Review' }
const stages = ['Discovery','Planning','Design','Build','Quality','Launch','Operations','Growth','Cross-functional']
const pageSize = 20
let rows, selected, page = 0

function add(parent,tag,text='',cls='') {
  const node=document.createElement(tag)
  node.textContent=text
  node.className=cls
  parent.append(node)
  return node
}
function drawBars(base) {
  el('bars').replaceChildren()
  el('scope').textContent=base.length.toLocaleString('en')+' skills before status filter'
  if (!base.length) return
  for (const [host,name] of Object.entries(hosts)) {
    const bar=add(el('bars'),'div','','bar')
    add(bar,'b',name)
    const track=add(bar,'div','','track')
    for (const [state,label] of Object.entries(labels)) {
      const n=base.filter(r=>r.compat[host]===state).length
      if (!n) continue
      const btn=add(track,'button',n,state)
      btn.style.flexGrow=n
      btn.title=name+' · '+label+' · '+n
      btn.setAttribute('aria-label',btn.title)
      const active=selected?.host===host && selected.state===state
      btn.setAttribute('aria-pressed',active)
      btn.onclick=()=>{ selected=active ? null : {host,state}; refresh() }
    }
  }
}

function details(panel,r) {
  add(panel,'b',r.source+' · '+r.code+' code files · '+r.manifests+' manifests')
  const basis=r.reason || (r.rule==='source category' ? r.category : r.cues.join(', '))
  add(panel,'p','Stage assignment · '+r.rule+(basis ? ' · '+basis : ''))
  if (r.evidence.length) {
    const ul=add(panel,'ul')
    for (const signal of r.evidence) add(ul,'li',signal)
  } else add(panel,'p','No configured signal found. Inspect the original instructions before use.')
  const direct=add(panel,'a','Link to this skill')
  direct.href='?skill='+encodeURIComponent(r.name)
  add(panel,'span',' · ')
  const link=add(panel,'a','Read pinned SKILL.md ↗')
  link.href=r.url
  link.target='_blank'
  link.rel='noopener noreferrer'
}
function refresh({reset=true, skill}={}) {
  if(reset) page=0
  const query=el('search').value.toLowerCase().trim().split(/\s+/)
  const base=rows.filter(r=>{
    if (el('stage').value && el('stage').value!==r.stage) return false
    if (el('source').value && el('source').value!==r.source) return false
    if (el('code').value && Boolean(r.code)!==(el('code').value==='yes')) return false
    const text=[r.name,r.stage,r.source,r.category,r.reason,...r.cues,...r.flags].join(' ').toLowerCase()
    return query.every(word=>text.includes(word))
  })
  drawBars(base)
  const visible=selected ? base.filter(r=>r.compat[selected.host]===selected.state) : base
  let linkedButton
  if (skill) {
    const index=visible.findIndex(r=>r.name===skill)
    if (index>=0) page=Math.floor(index/pageSize)
  }
  el('active').hidden=!selected
  if (selected) el('active').textContent=hosts[selected.host]+' · '+labels[selected.state]+' ×'
  el('total').textContent=visible.length ? visible.length+' results · Select a row for evidence' : 'No matches. Clear filters to start over.'
  const table=el('table')
  table.replaceChildren()
  for (const r of visible.slice(page*pageSize,(page+1)*pageSize)) {
    const button=add(table,'button','','entry')
    if (r.name===skill) linkedButton=button
    const name=add(button,'span',r.name)
    add(name,'small',r.stage)
    for (const host of Object.keys(hosts)) add(button,'span',labels[r.compat[host]],r.compat[host])
    const panel=add(table,'div','','details')
    panel.hidden=true
    button.setAttribute('aria-expanded',false)
    button.onclick=()=>{
      if (!panel.childElementCount) details(panel,r)
      panel.hidden=!panel.hidden
      button.setAttribute('aria-expanded',!panel.hidden)
    }
  }
  const pages=Math.ceil(visible.length/pageSize)
  el('page').textContent=pages ? (page+1)+' / '+pages : ''
  el('prev').disabled=page===0
  el('next').disabled=page+1>=pages
  return linkedButton
}
function turn(delta) {
  page+=delta
  refresh({reset:false})
  el('head').scrollIntoView()
}
try {
  const response=await fetch('skills.json')
  rows=await response.json()
  for(const s of stages) el('stage').add(new Option(s+' ('+rows.filter(r=>r.stage===s).length+')',s))
  for(const s of [...new Set(rows.map(r=>r.source))].sort()) el('source').add(new Option(s,s))
  const ids=['search','stage','source','code']
  for(const id of ids) el(id).oninput=()=>refresh()
  el('active').onclick=()=>{selected=null; refresh()}
  el('reset').onclick=()=>{for(const id of ids) el(id).value=''; selected=null; refresh()}
  el('prev').onclick=()=>turn(-1)
  el('next').onclick=()=>turn(1)
  const skill=new URLSearchParams(location.search).get('skill')
  if (skill) el('search').value=skill
  const button=refresh({skill})
  el('content').hidden=false
  if (button) {
    button.click()
    button.scrollIntoView({block:'center'})
  }
} catch (error) {
  el('error').hidden=false
  el('error').textContent='The catalog could not load. Download the CSV or refresh the page.'
  console.error(error)
}
