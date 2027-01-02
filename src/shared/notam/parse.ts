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

/** The airports of the United States and its territories whose four letters are not K and the three of the FAA. */
const NOT_K: Record<string, string> = {
  ANC: 'PANC', FAI: 'PAFA', JNU: 'PAJN', KTN: 'PAKT', SIT: 'PASI', BET: 'PABE', OTZ: 'PAOT', OME: 'PAOM', ADQ: 'PADQ', CDV: 'PACV', YAK: 'PAYA', BRW: 'PABR', SCC: 'PASC', DLG: 'PADL', AKN: 'PAKN', ENA: 'PAEN', MRI: 'PAMR', LHD: 'PALH',
  PSG: 'PAPG', WRG: 'PAWG', ADK: 'PADK', CDB: 'PACD', DUT: 'PADU', VDZ: 'PAVD', HOM: 'PAHO', HNL: 'PHNL', OGG: 'PHOG', KOA: 'PHKO', ITO: 'PHTO', LIH: 'PHLI', MKK: 'PHMK', LNY: 'PHNY', GUM: 'PGUM', SPN: 'PGSN', PPG: 'NSTU',
  SJU: 'TJSJ', BQN: 'TJBQ', PSE: 'TJPS', MAZ: 'TJMZ', SIG: 'TJIG', VQS: 'TJVQ', STT: 'TIST', STX: 'TISX',
}
const american = (place: string) => (place.length === 4 || /\d/.test(place) ? place : NOT_K[place] ?? `K${place}`)

/** As the FAA writes them inside the United States: "!JFK 01/123 JFK RWY 04L/22R CLSD 2701021100-2701022200". Null when it is not one. */
function domestic(part: string): Notam | null {
  const m = /^!\s*[A-Z0-9]{3,4}\s+(\d{1,2}\/\d{3,4})\s+([A-Z0-9]{3,4})\s+([\s\S]+)$/.exec(part.trim())
  if (!m) return null
  const words = squash(m[3]), when = /\s*(?:\b(?:WEF|EFF(?:ECTIVE)?|TIL)\s+)?\b(\d{10})-(?:(\d{10})(?:\s?EST)?|PERM)\b\W*$/.exec(words)
  return { id: `${m[2]} ${m[1]}`, icao: american(m[2]), from: when && parseTime(when[1]), to: when?.[2] ? parseTime(when[2]) : null, schedule: '', text: when ? words.slice(0, when.index) : words }
}

/** One or more NOTAMs in the ICAO format, as copied from a briefing. Without the items, the whole text counts as item E. */
export function parsePasted(pasted: string, icao = ''): Notam[] {
  const text = pasted.replace(/\r/g, '').trim()
  if (!text) return []
  const id = /\b[A-Z]\d{4}\/\d{2}\b/
  // A new notice starts at its number, or at "(A1234/26".
  const parts = text.split(/\n(?=\s*\(?[A-Z]\d{4}\/\d{2}\s+NOTAM)|\n\s*\n(?=[\s\S]*?\bE\)\s)|\s+(?=![A-Z0-9]{3,4}\s+\d{1,2}\/\d{3,4}\s)/).filter((p) => p.trim())
  // A notice may end another one: NOTAMC cancels it, and NOTAMR takes its place.
  const over = new Set<string>()
  const all = parts.map((part, i): Notam | null => {
    const faa = domestic(part)
    if (faa) return faa
    const [, how, old] = /\bNOTAM([CR])\s+([A-Z]\d{4}\/\d{2})\b/.exec(part) ?? []
    if (old) over.add(old)
    if (how === 'C') return null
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
  })
  return all.filter((n): n is Notam => !!n?.text && !over.has(n.id))
}
