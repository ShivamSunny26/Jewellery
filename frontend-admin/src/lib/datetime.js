// Parse API timestamps as UTC when older responses omit an explicit offset.
function parseApiTimestamp(value) {
  if (!value) return null
  const raw = String(value)
  const hasZone = /(?:Z|[+-]\d{2}:?\d{2})$/i.test(raw)
  const normalized = hasZone ? raw : raw.replace(' ', 'T') + 'Z'
  const date = new Date(normalized)
  return Number.isNaN(date.getTime()) ? null : date
}

export function formatISTDateTime(value, { includeYear = true } = {}) {
  const date = parseApiTimestamp(value)
  if (!date) return '—'
  const dateOptions = { day: 'numeric', month: 'short', timeZone: 'Asia/Kolkata' }
  if (includeYear) dateOptions.year = 'numeric'
  const datePart = new Intl.DateTimeFormat('en-IN', dateOptions).format(date)
  const timePart = new Intl.DateTimeFormat('en-IN', {
    hour: 'numeric', minute: '2-digit', timeZone: 'Asia/Kolkata'
  }).format(date)
  return datePart + ', ' + timePart + ' IST'
}
