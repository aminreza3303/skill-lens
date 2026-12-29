const test = require('node:test')
const assert = require('node:assert/strict')
const { searchSkills } = require('../lens/rank.js')

function skill(name, description = '') {
  return { name, description, sources: ['private'], paths: ['/hidden'] }
}

test('empty or punctuation-only queries include every row in name order', () => {
  const rows = [skill('z'), skill('a')]
  for (const query of ['', '  ! — ']) {
    assert.deepEqual(searchSkills(rows, query), [
      { row: rows[1], score: 0, terms: [] },
      { row: rows[0], score: 0, terms: [] },
    ])
  }
  assert.equal(rows[0].name, 'z')
  assert.deepEqual(searchSkills([], 'abc'), [])
})

test('search only whole words in the name and description', () => {
  const rows = [skill('code-review', 'lint'), skill('reviews')]
  assert.deepEqual(searchSkills(rows, 'private hidden view'), [])
  assert.equal(searchSkills(rows, 'REVIEW/unknown')[0].row, rows[0])
  assert.equal(searchSkills(rows, 'lint')[0].row, rows[0])
})

test('normalize Unicode and split punctuation in both corpus and query', () => {
  const row = skill('داده_کاوی', 'CAFÉ')
  const [hit] = searchSkills([row], 'داده،کاوی—cafe\u0301', 'overlap')
  assert.equal(hit.score, 3)
})

test('raw overlap counts unique common terms and breaks ties by name', () => {
  const rows = [skill('b', 'one one one'), skill('a', 'two'), skill('c', 'two one')]
  const hits = searchSkills(rows, 'one two one', 'overlap')
  assert.deepEqual(hits.map(hit => [hit.row.name, hit.score]), [['c', 2], ['a', 1], ['b', 1]])
  assert.deepEqual(hits[0].terms, [{ term: 'one', score: 1 }, { term: 'two', score: 1 }])
})

test('BM25 weights rarer terms more and accounts for every score contribution', () => {
  const rows = [skill('one', 'rare shared'), skill('two', 'shared shared')]
  const [hit] = searchSkills(rows, 'rare shared rare')
  assert.equal(hit.row, rows[0])
  assert.equal(hit.terms.length, 2)
  const [rare, shared] = hit.terms
  assert.ok(Math.abs(rare.score - Math.log(2)) < 1e-12)
  assert.ok(Math.abs(shared.score - Math.log(1.2)) < 1e-12)
  assert.equal(hit.score, rare.score + shared.score)
})

test('BM25 saturates term frequency and favors shorter equally relevant rows', () => {
  const rows = [skill('a', 'pdf pdf'), skill('b', 'pdf doc'), skill('c', 'pdf doc txt html')]
  const [a, b, c] = searchSkills(rows, 'pdf')
  assert.equal(a.row, rows[0])
  assert.ok(a.score > b.score && a.score < 2 * b.score)
  assert.ok(b.score > c.score)
})

test('a classic script exposes searchSkills without requiring Node globals', () => {
  const vm = require('node:vm')
  const fs = require('node:fs')
  const context = {}
  vm.runInNewContext(fs.readFileSync(require.resolve('../lens/rank.js'), 'utf8'), context)
  const rows = [skill('a', 'pdf pdf'), skill('b', 'pdf')]
  assert.equal(JSON.stringify(context.searchSkills(rows, 'pdf')), JSON.stringify(searchSkills(rows, 'pdf')))
})

test('exact skill names outrank highly repeated word matches', () => {
  const rows = [skill('cluster','cluster '.repeat(40)), skill('alpha','cluster '.repeat(50))]
  for (const mode of ['bm25', 'overlap']) {
    assert.equal(searchSkills(rows, ' CLUSTER ', mode)[0].row.name, 'cluster')
  }
})
