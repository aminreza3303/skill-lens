// A small, hand-labelled comparison. Every query has one intended skill.
// Missing results count as zero for all three metrics.
const assert = require('node:assert/strict')
const { searchSkills } = require('../lens/rank.js')
const rows = require('../examples/demo.json')
const queries = require('../examples/queries.json')

const names = new Set(rows.map(row => row.name))
assert.equal(names.size, rows.length, 'Duplicate skill in demo inventory')
assert.ok(queries.length > 0, 'Expected at least one query')
for (const { query, expected } of queries) {
  assert.ok(query.trim(), 'Empty evaluation query')
  assert.ok(names.has(expected), 'Unknown expected skill ' + expected)
}

function evaluate(method) {
  const ranks = queries.map(({ query, expected }) => {
    const results = searchSkills(rows, query, method)
    const index = results.findIndex(({ row }) => row.name === expected)
    return index < 0 ? Infinity : index + 1
  })
  const hit = k => ranks.filter(rank => rank <= k).length / ranks.length
  const mrr = ranks.reduce((sum, rank) => sum + 1 / rank, 0) / ranks.length
  return { method, ranks, mrr, hit1: hit(1), hit3: hit(3) }
}

const reports = ['bm25', 'overlap'].map(evaluate)
console.log('Synthetic inventory · ' + rows.length + ' skills · ' + queries.length + ' queries')
console.log('Method\tMRR\tHit@1\tHit@3')
for (const { method, mrr, hit1, hit3 } of reports) {
  console.log([method, mrr.toFixed(3), hit1.toFixed(3), hit3.toFixed(3)].join('\t'))
}

console.log('\nRank of intended skill (— means missing)')
console.log('bm25\toverlap\tExpected skill and query')
queries.forEach(({ expected, query }, i) => {
  const ranks = reports.map(({ ranks }) => Number.isFinite(ranks[i]) ? ranks[i] : '—')
  console.log([...ranks, expected + ' | ' + query].join('\t'))
})
