const hosts = ['claude', 'codex', 'antigravity']
const states = ['candidate', 'setup', 'review']

// Rows of the matrix use the source host's status, columns the destination's.
export function compareHosts(rows, from, to) {
  if (!hosts.includes(from) || !hosts.includes(to) || from === to) {
    throw new RangeError('Choose two distinct, supported hosts.')
  }
  if (!Array.isArray(rows)) throw new TypeError('Expected an array of skills.')

  const matrix = {}
  for (const state of states) {
    matrix[state] = Object.fromEntries(states.map(next => [next, []]))
  }

  let stricter = 0, lighter = 0, unchanged = 0
  for (const row of rows) {
    const before = row?.compat?.[from]
    const after = row?.compat?.[to]
    const oldRank = states.indexOf(before)
    const newRank = states.indexOf(after)
    if (oldRank < 0 || newRank < 0) {
      throw new RangeError('Missing or invalid compatibility status.')
    }
    matrix[before][after].push(row)
    if (newRank > oldRank) stricter++
    else if (newRank < oldRank) lighter++
    else unchanged++
  }
  return { total: rows.length, stricter, lighter, unchanged, matrix }
}
