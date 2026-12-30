const header = [
  'name', 'stage', 'source', 'source_host', 'source_status', 'target_host',
  'target_status', 'host_evidence', 'evidence', 'url', 'owner', 'decision', 'notes'
]

function quote(value) {
  let text = String(value ?? '')
  // CSV quotes alone do not stop formulas. Allow for ignored spaces and controls.
  if (/^[\s\p{Cf}\p{Cc}]*[=+\-@＝＋－＠\t\r\n]/u.test(text)) text = "'" + text
  return '"' + text.replaceAll('"', '""') + '"'
}

export function reviewCSV(rows, from, to) {
  const markers = [from, to].map(host => host.toLowerCase() + ' integration · ')
  const records = rows.map(({ name, stage, source, compat, evidence = [], url }) => {
    const relevant = evidence.filter(line => markers.some(prefix => line.toLowerCase().startsWith(prefix)))
    return [
      name, stage, source, from, compat[from], to, compat[to],
      relevant.join(' | '), evidence.join(' | '), url, '', '', ''
    ]
  })
  return [header, ...records].map(fields => fields.map(quote).join(',')).join('\r\n') + '\r\n'
}
