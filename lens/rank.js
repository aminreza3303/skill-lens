// The browser report and Node tests run this same function.
function searchSkills(rows, query, method = 'bm25') {
  function tokenize(text) {
    return text.toLowerCase().normalize('NFC').match(/[\p{L}\p{N}][\p{L}\p{N}\p{M}]*/gu) || []
  }

  const requested = [...new Set(tokenize(query))]
  const documents = rows.map(row => {
    const words = tokenize(row.name + ' ' + row.description)
    const counts = new Map()
    for (const word of words) counts.set(word, (counts.get(word) || 0) + 1)
    return { row, length: words.length, counts }
  })

  const n = documents.length
  const average = documents.reduce((sum, doc) => sum + doc.length, 0) / n || 1
  const idf = new Map()
  for (const term of requested) {
    const df = documents.filter(doc => doc.counts.has(term)).length
    idf.set(term, Math.log1p((n - df + 0.5) / (df + 0.5)))
  }

  const k1 = 1.2
  const b = 0.75
  const hits = []
  for (const { row, length, counts } of documents) {
    const norm = k1 * (1 - b + b * length / average)
    const terms = []
    for (const term of requested) {
      const tf = counts.get(term)
      if (!tf) continue
      const score = method === 'overlap' ? 1 : idf.get(term) * tf * (k1 + 1) / (tf + norm)
      terms.push({ term, score })
    }
    if (requested.length && !terms.length) continue
    const score = terms.reduce((sum, match) => sum + match.score, 0)
    hits.push({ row, score, terms })
  }
  // Name lookup takes priority without adding a fake term to the lexical score.
  const name = query.trim().toLowerCase().normalize('NFC')
  const exact = hit => Number(hit.row.name.toLowerCase().normalize('NFC') === name)
  return hits.sort((a, b) =>
    exact(b) - exact(a) || b.score - a.score || a.row.name.localeCompare(b.row.name, 'en'))

}

if (typeof module !== 'undefined') module.exports = { searchSkills }
