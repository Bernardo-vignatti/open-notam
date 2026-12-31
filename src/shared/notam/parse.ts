import type { Notam } from '../types.ts'

/** 2612240000 to milliseconds. */
export function parseTime(text: string): number | null {
  const m = /^(\d\d)(\d\d)(\d\d)(\d\d)(\d\d)/.exec(text.trim())
  if (!m) return null
  const [y, mo, d, h, mi] = m.slice(1).map(Number)
  const at = Date.UTC(2000 + y, mo - 1, d, h, mi)
  // 2359 is the usual last minute, and a date that does not exist is a mistake.
  return new Date(at).getUTCDate() === (h === 24 ? new Date(Date.UTC(2000 + y, mo - 1, d + 1)).getUTCDate() : d) ? at : null
}

const squash = (s: string) => s.replace(/\s+/g, ' ').trim()

const ENTITIES: Record<string, string> = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'" }
const plain = (s: string) => s.replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g, '$1').replace(/<[^>]*>/g, ' ').replace(/&(\w+);/g, (all, name: string) => ENTITIES[name] ?? all)

/** The XML of DECEA's AISWEB, area=notam. Field names as its own website reads them. */
export function parseAisweb(xml: string): Notam[] {
  if (!/<aisweb|<notam/.test(xml)) throw new Error('Not an AISWEB reply')
  const seen = new Set<string>()
  return [...xml.matchAll(/<item\b[^>]*>([\s\S]*?)<\/item>/g)].flatMap(([, item]) => {
    const field = (tag: string) => squash(plain(new RegExp(`<${tag}>([\\s\\S]*?)</${tag}>`).exec(item)?.[1] ?? ''))
    const id = field('n') || field('id'), text = field('e')
    // The same notice comes in Portuguese and in English, with numbers of its own series. Both stay.
    if (!text || seen.has(id)) return []
    seen.add(id)
    return [{ id, icao: field('loc') || field('icaoairport_id'), from: parseTime(field('b')), to: parseTime(field('c')), schedule: field('d'), text }]
  })
}

/** One or more NOTAMs in the ICAO format, as copied from a briefing. Without the items, the whole text counts as item E. */
export function parsePasted(pasted: string, icao = ''): Notam[] {
  const text = pasted.replace(/\r/g, '').trim()
  if (!text) return []
  const id = /\b[A-Z]\d{4}\/\d{2}\b/
  // A new notice starts at its number, or at "(A1234/26".
  const parts = text.split(/\n(?=\s*\(?[A-Z]\d{4}\/\d{2}\s+NOTAM)|\n\s*\n(?=[\s\S]*?\bE\)\s)/).filter((p) => p.trim())
  return parts.map((part, i) => {
    // An item starts with its letter, in order: this skips a "D)" that is part of the text.
    const items: Record<string, string> = {}
    let rest = part, last = ''
    for (const letter of 'QABCDEFG') {
      const m = new RegExp(`(?:^|\\s|\\()${letter}\\)\\s*`).exec(rest)
      if (!m || (letter === 'G' && !items.F && !items.E)) continue
      items[last] = rest.slice(0, m.index)
      rest = rest.slice(m.index + m[0].length)
      last = letter
    }
    items[last] = rest
    const e = items.E ?? (last ? '' : part)
    return {
      id: id.exec(part)?.[0] ?? `#${i + 1}`,
      icao: /[A-Z]{4}/.exec(items.A ?? '')?.[0] ?? icao,
      from: parseTime(items.B ?? ''), to: parseTime(items.C ?? ''), schedule: squash(items.D ?? ''),
      // A closing parenthesis ends the message, unless it belongs to the text.
      text: squash(e).replace(/\)$/, (p) => (/\([^)]*\)$/.test(squash(e)) ? p : '')),
    }
  }).filter((n) => n.text)
}
