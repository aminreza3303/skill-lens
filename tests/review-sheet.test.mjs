import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { compareHosts } from '../docs/moves.mjs'
import { reviewCSV } from '../docs/review-sheet.mjs'

const header = '"name","stage","source","source_host","source_status","target_host","target_status",' +
  '"host_evidence","evidence","url","owner","decision","notes"\r\n'
const skill = {
  name: 'نمونه, "A"', stage: 'Build', source: 'one\ntwo',
  compat: { claude: 'setup', codex: 'review' }, url: 'https://example.com/pinned'
}

test('the entire Claude to Codex setup-to-review selection is exported in catalog order', () => {
  const rows = JSON.parse(readFileSync(new URL('../docs/skills.json', import.meta.url), 'utf8'))
  const picked = compareHosts(rows, 'claude', 'codex').matrix.setup.review
  assert.equal(picked.length, 105)
  const lines = reviewCSV(picked, 'claude', 'codex').trimEnd().split('\r\n')
  assert.equal(lines.shift(), header.trimEnd())
  assert.equal(lines.length, 105)
  picked.forEach((row, i) => {
    const cells = [...lines[i].matchAll(/"((?:[^"]|"")*)"/g)].map(m => m[1].replaceAll('""', '"'))
    assert.deepEqual(cells, [
      row.name, row.stage, row.source, 'claude', 'setup', 'codex', 'review',
      row.evidence.find(line => line.startsWith('Claude integration · ')),
      row.evidence.join(' | '), row.url, '', '', ''
    ])
  })
})

test('empty selections keep the header and absent markers leave blank evidence', () => {
  assert.equal(reviewCSV([], 'claude', 'codex'), header)
  assert.equal(reviewCSV([skill], 'codex', 'claude'), header +
    '"نمونه, ""A""","Build","one\ntwo","codex","review","claude","setup","","","https://example.com/pinned","","",""\r\n')
})

test('host evidence isolates both selected integrations and retains every citation separately', () => {
  const evidence = ['Shell · a:1', 'Antigravity integration · b:2', 'Codex integration · c:3', 'Claude integration · d:4']
  const csv = reviewCSV([{ ...skill, evidence }], 'claude', 'codex')
  assert.ok(csv.includes('"' + evidence.slice(2).join(' | ') + '","' + evidence.join(' | ') + '"'))
})

test('spreadsheet formula prefixes are escaped even after whitespace or invisible characters', () => {
  for (const prefix of ['=', ' +', '\t-', '\r@', '\n=', '\u00a0=', '\u200b+', '＝', '＠']) {
    const value = prefix + '1'
    const row = { ...skill, name: value, stage: value, source: value, evidence: [value], url: value }
    const csv = reviewCSV([row], 'claude', 'codex')
    assert.equal(csv.split(`"'${value}"`).length - 1, 5)
  }
})
