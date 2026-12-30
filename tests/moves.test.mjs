import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { compareHosts } from '../docs/moves.mjs'

const rows = JSON.parse(readFileSync(new URL('../docs/skills.json', import.meta.url), 'utf8'))
const states = ['candidate', 'setup', 'review']

test('status changes count skills once and retain original rows in input order', () => {
  const skill = (claude, codex) => ({ compat: { claude, codex } })
  const input = [
    skill('candidate', 'review'), skill('review', 'setup'), skill('setup', 'setup'),
    skill('candidate', 'review'), skill('setup', 'candidate'), skill('candidate', 'setup')
  ]
  const { matrix, ...counts } = compareHosts(input, 'claude', 'codex')
  assert.deepEqual(counts, { total: 6, stricter: 3, lighter: 2, unchanged: 1 })
  assert.equal(matrix.candidate.review[0], input[0])
  assert.equal(matrix.candidate.review[1], input[3])
  assert.equal(matrix.setup.candidate[0], input[4])
})

test('an empty filter produces nine independent empty cells', () => {
  const { matrix, ...counts } = compareHosts([], 'codex', 'antigravity')
  assert.deepEqual(counts, { total: 0, stricter: 0, lighter: 0, unchanged: 0 })
  const cells = states.flatMap(a => states.map(b => matrix[a][b]))
  assert.equal(new Set(cells).size, 9)
  for (const cell of cells) assert.deepEqual(cell, [])
})

test('host validation runs even with no matches and invalid statuses fail explicitly', () => {
  for (const [from, to] of [['codex', 'codex'], ['other', 'claude'], ['codex', 'constructor']]) {
    assert.throws(() => compareHosts([], from, to), /hosts/)
  }
  for (const row of [null, {}, { compat: { claude: 'setup' } },
    { compat: { claude: 'unknown', codex: 'candidate' } },
    { compat: { claude: 'review', codex: '__proto__' } }]) {
    assert.throws(() => compareHosts([row], 'claude', 'codex'), /status/)
  }
})

test('Claude Code to Codex counts every transition in the pinned catalog', () => {
  const { matrix, ...counts } = compareHosts(rows, 'claude', 'codex')
  assert.deepEqual(counts, { total: 1000, stricter: 105, lighter: 17, unchanged: 878 })
  assert.deepEqual(states.map(a => states.map(b => matrix[a][b].length)), [
    [216, 0, 0],
    [0, 643, 105],
    [0, 17, 19]
  ])
})

test('reversing a host pair transposes the matrix and swaps the direction counts', () => {
  const forward = compareHosts(rows, 'codex', 'antigravity')
  const reverse = compareHosts(rows, 'antigravity', 'codex')
  assert.equal(forward.stricter, reverse.lighter)
  assert.equal(forward.lighter, reverse.stricter)
  assert.equal(forward.unchanged, reverse.unchanged)
  for (const a of states) {
    for (const b of states) assert.deepEqual(forward.matrix[a][b], reverse.matrix[b][a])
  }
})
