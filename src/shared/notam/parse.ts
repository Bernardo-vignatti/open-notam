import type { Notam } from '../types.ts'
import { periodIn, periodOf, utc } from './dates.ts'
import { parseSchedule } from './schedule.ts'

/** 2612240000 to milliseconds. */
export function parseTime(text: string): number | null {
  const m = /^(\d\d)(\d\d)(\d\d)(\d\d)(\d\d)/.exec(text.trim())
  return m && utc(2000 + Number(m[1]), +m[2], +m[3], +m[4], +m[5])
}

const squash = (s: string) => s.replace(/\s+/g, ' ').trim()

/** The airports of the United States and its territories whose four letters are not K and the three of the FAA. */
const NOT_K: Record<string, string> = {
  ANC: 'PANC', FAI: 'PAFA', JNU: 'PAJN', KTN: 'PAKT', SIT: 'PASI', BET: 'PABE', OTZ: 'PAOT', OME: 'PAOM', ADQ: 'PADQ', CDV: 'PACV', YAK: 'PAYA', BRW: 'PABR', SCC: 'PASC', DLG: 'PADL', AKN: 'PAKN', ENA: 'PAEN', MRI: 'PAMR', LHD: 'PALH',
  PSG: 'PAPG', WRG: 'PAWG', ADK: 'PADK', CDB: 'PACD', DUT: 'PADU', VDZ: 'PAVD', HOM: 'PAHO', HNL: 'PHNL', OGG: 'PHOG', KOA: 'PHKO', ITO: 'PHTO', LIH: 'PHLI', MKK: 'PHMK', LNY: 'PHNY', GUM: 'PGUM', SPN: 'PGSN', PPG: 'NSTU',
  SJU: 'TJSJ', BQN: 'TJBQ', PSE: 'TJPS', MAZ: 'TJMZ', SIG: 'TJIG', VQS: 'TJVQ', STT: 'TIST', STX: 'TISX',
}
const american = (place: string) => (place.length === 4 || /\d/.test(place) ? place : NOT_K[place] ?? `K${place}`)

/** There an estimated end is the end. Everywhere else the notice goes on until another one cancels it or takes its place. */
export const ofFAA = (icao: string) => /^(?:K|P[AFGHMW]|T[IJ])[A-Z]{2,3}$|^NSTU$/.test(icao)

/** As the FAA writes them inside the United States: "!JFK 01/123 JFK RWY 04L/22R CLSD 2701021100-2701022200". Null when it is not one. */
function domestic(part: string): Notam | null {
  const m = /^!\s*[A-Z0-9]{3,4}\s+(\d{1,2}\/\d{3,4})\s+([A-Z0-9]{3,4})\s+([\s\S]+)$/.exec(part.trim())
  if (!m) return null
  const words = squash(m[3]), when = /\s*(?:\b(?:WEF|EFF(?:ECTIVE)?|TIL)\s+)?\b(\d{10})-(?:(\d{10})(?:\s?EST)?|PERM)\b\W*$/.exec(words)
  return { id: `${m[2]} ${m[1]}`, icao: american(m[2]), from: when && parseTime(when[1]), to: when?.[2] ? parseTime(when[2]) : null, schedule: '', text: when ? words.slice(0, when.index) : words }
}

const NUMBER = '[A-Z]\\d{4}\\/(?:20)?\\d\\d\\b', HEAD = new RegExp(`^\\W*\\d?${NUMBER}(?:\\s*NOTAM[NRC]?\\b(?:\\s+${NUMBER})?)?\\s*[-–:]?\\s*`)
/** A line that only separates. */
const blank = (line: string | undefined) => !line || /^[\W_]*$/.test(line)
const PLACE = /^\W*(?:(AIRPORT|AERODROME|AEROPORTO|AER[OÓ]DROMO|DEP(?:ARTURE)?|DEST(?:INATION|INO)?|ARR(?:IVAL)?|ALT(?:ERNATE|ERNATIVA|N)?|ORIG(?:IN|EM))\b(?:\s+(?:AIRPORT|ICAO))?\s*[:–-]\s*)?([A-Z]{4})\b(\s*\/\s*[A-Z]{3}\b)?(.*)$/i
/** The first letters that airports have, by country. With them, few words of a notice look like an airport, and here are those. */
const STARTS = /^(?:[CKUYZ]|A[GNY]|B[GIK]|D[ABFGINRTX]|E[BDEFGHIKLNPSTVY]|F[A-EGHIJKLMNOPQSTVWXYZ]|G[ABCEFGLMOQSUV]|H[A-EHKLRSTU]|L[A-Z]|M[BDGHKMNPRSTUWYZ]|N[CFGILSTVWZ]|O[ABEIJKLMOPRSTY]|P[ABCFGHJKLMOPTW]|R[CJKOP]|S[ABCDEGIJKLMNOPSUVWY]|T[ABDFGIJKLNQRTUVX]|V[ACDEGHILMNOQRTVY]|W[ABIMPRS])/
const WORDS = /^(?:CLSD|CREW|COMP|CTAF|CIVL|OPEN|OBST|OPER|TAXI|TAIL|TURN|TIME|TRUE|TYPE|THRU|MAIN|MUST|EAST|WILL|WITH|WIND|FROM|FUEL|FIRE|FREE|GATE|GRND|LINE|LGTD|LEFT|LAST|LAND|LIST|LONG|LOWE|LESS|LIMA|KILO|ZULU|ZONE|ZCZC|UNIT|USED|UPON|USBL|UNSV|YEAR|PAGE|PART|PLUS|POST|PREV|PROC|PARK|PASS|PATH|PLAN|SIDE|SEGO|SLOT|SNOW|SOON|SPEC|STOP|STAR|DATE|DEST|DEPT|DIST|DAYS|DUTY|DURG|ENRT|ELEV|EDGE|ETOP|EXPC|EXCP|ALSO|ALTN|AREA|ARFF|ATIS|AVBL|VIDE|VERY|VMIN|RWYS|TWYS|NITE|NEXT|NEAR|NOTE|NONE|HELI|HALF|HAVE|HOLD|HAND|HEAD|HIGH|INFO)$/

const hoursOf = (line: string) => line.replace(/^\W*(?:SCHEDULE|HOURS|HORARIO|HORÁRIO)\s*:\s*/i, '').trim()

/** The notices in a text, each with the airport of the heading it is under. */
function split(text: string): { part: string; under: string }[] {
  const lines = text.replace(/\s+(?=![A-Z0-9]{3,4}\s+\d{1,2}\/\d{3,4}\s)/g, '\n').split('\n'), all: { lines: string[]; under: string }[] = [{ lines: [], under: '' }]
  const next = (i: number) => { let k = i + 1; while (k < lines.length && blank(lines[k])) k++; return lines[k] === undefined ? -1 : k }
  let before = ''
  // Its number comes first, unless the line goes on from the one just before, as in "NOTAMR" or "SEE NOTAM". Alone at the end it belongs to what is above.
  const starts = (i: number, last: string) => /^\s*!/.test(lines[i]) || new RegExp(`^\\s*\\(?${NUMBER}\\s+NOTAM`).test(lines[i]) ||
    (HEAD.test(lines[i]) && !/(?:\b(?:NOTAM[CR]?|REF|REFER|SEE|VIDE|AND|TO|BY|RPLC|REPLAC\w*|CNL|CANCEL\w*)|[,&/])\s*$/i.test(lines[i - 1]?.trim() ? last : '') && (!blank(lines[i].replace(HEAD, '')) || !blank(lines[i + 1])))
  // After an empty line, another one starts where there are items again. The rest is still the text of the one above, and so are the items that it did not have yet.
  const items = (text: string, letters: string) => new RegExp(`(?:^|\\s)\\(?[${letters}]\\)`).test(text)
  const again = (i: number, now: string) => {
    let end = i
    while (end < lines.length && lines[end].trim() && !starts(end, '')) end++
    return i > 0 && !lines[i - 1].trim() && !blank(now.replace(HEAD, '')) && items(lines.slice(i, end).join('\n'), 'QAE') && (items(now, 'E') || !items(now, 'QAB'))
  }
  lines.forEach((line, i) => {
    const now = all[all.length - 1], apart = blank(lines[i - 1]), m = apart ? PLACE.exec(line) : null
    if (m && m[2] === m[2].toUpperCase() && STARTS.test(m[2]) && !WORDS.test(m[2]) && !/\b(?:CLSD|CLOSED|WIP|DUE|NOTAM)\b|\b[A-G]\)/.test(line)) {
      const k = next(i)
      if (m[1] || (m[3] && !/\d/.test(m[4])) || /^[\s:*=_-]*$/.test(m[4]) || (k >= 0 && starts(k, ''))) { all.push({ lines: [], under: m[2] }); before = ''; return }
    }
    if (starts(i, before) || again(i, now.lines.join('\n'))) all.push({ lines: [line], under: now.under })
    else now.lines.push(line)
    if (!blank(line)) before = line
  })
  return all.map(({ lines: own, under }) => ({ part: own.join('\n').trim(), under })).filter(({ part }) => !blank(part))
}

/** One or more NOTAMs, as copied from a briefing: in the ICAO format, in the one of the FAA, or each with its number, its dates and its text. What is not in items counts as item E. */
export function parsePasted(pasted: string, icao = '', now = Date.now()): Notam[] {
  // A notice may end another one: NOTAMC cancels it, and NOTAMR takes its place. Each country has its own numbers, so it has to be about the same airport.
  const over: { id: string; at: string[] }[] = []
  const all = split(pasted.replace(/\r/g, '')).flatMap(({ part: whole, under }, i): Notam[] => {
    const faa = domestic(whole)
    if (faa) return [faa]
    // When it was written and by whom comes after everything else. NNNN is how a message ends.
    const part = whole.replace(/\s*(?:\b(?:CREATED|SOURCE)\s*:[\s\S]*|\bNNNN\s*)$/i, ''), [, how, old] = new RegExp(`\\bNOTAM([CR])\\s+(${NUMBER})`).exec(part) ?? []
    // An item starts with its letter, in order: this skips a "D)" that is part of the text, as in "BTN A AND D)". F and G are heights.
    const items: Record<string, string> = {}, item = (letter: string, text: string) => new RegExp(`(?:^|\\s|\\()${letter}\\)\\s*${letter > 'E' ? '(?=SFC|GND|UNL|MSL|FL|\\d)' : ''}`).exec(text)
    let rest = item('E', part) && /(?:^|[\s(])A\)\s*[A-Z]{4}\b|^\W*E\)/.test(part) ? part.replace(/(\d\d:?\d\d)C\)/, '$1 C)') : '', last = ''
    for (const letter of rest && 'QABCDEFG') {
      const m = item(letter, rest)
      if (!m || (letter < 'E' && m.index > item('E', rest)!.index)) continue
      items[last] = rest.slice(0, m.index)
      rest = rest.slice(m.index + m[0].length)
      last = letter
    }
    items[last] = rest
    // Item A may have more than one airport, and the notice is valid at all of them.
    const listed = /^\W*([A-Z]{4}(?:[\s,;/]+[A-Z]{4})*)\b/.exec(items.A ?? '')?.[1].split(/[\s,;/]+/) ?? /[A-Z]{4}/.exec(items.A ?? '') ?? []
    const issued = /\(?\bISSUED FOR ([A-Z]{4})\b[^)\n]*\)?/i.exec(part), at = [...new Set(listed.length ? [...listed] : [issued?.[1] || under || icao])], usa = ofFAA(at[0])
    if (old) over.push({ id: old, at })
    if (how === 'C') return []
    const loose = last ? '' : part.replace(issued?.[0] ?? '', '').replace(HEAD, ''), found = items.B || items.C ? null : periodIn(last ? part.replace(items.E ?? '', '') : loose, now, usa)
    const { from, to, estimated } = found ?? periodOf(items.B ?? '', items.C ?? '', now, usa)
    // A line with nothing but hours is item D. Of a list of them, or when the line before asks for them, all is text.
    const lines = (items.E ?? (last ? '' : found?.rest ?? loose)).split('\n'), timed = last ? [] : lines.map((_, k) => k).filter((k) => /\d/.test(lines[k]) && parseSchedule(hoursOf(lines[k]))?.length)
    const hours = timed.length === 1 && !/(?:[:,]|\d{4}|\bEXC(?:EPT|ETO|EPTO)?)\s*$/.test(lines[timed[0] - 1] ?? '') ? timed[0] : -1
    // Its number is at the start, or in a line of its own at the end. Another one in the text is of another notice, and better than none.
    const number = (HEAD.exec(part) ?? new RegExp(`\\n\\s*\\(?${NUMBER}\\)?\\s*$`).exec(part) ?? [part]).map((s) => new RegExp(`(?:^|[^A-Z0-9])\\d?(${NUMBER})`).exec(s)?.[1])[0]
    const e = squash(lines.filter((_, k) => k !== hours).join('\n').replace(HEAD.test(part) ? /$^/ : new RegExp(`\\n\\s*\\(?${NUMBER}\\)?\\s*$`), ''))
    return at.map((place) => ({
      id: number ?? `#${i + 1}`,
      icao: place, from, to, ...(estimated && !ofFAA(place) ? { estimated } : {}), schedule: squash(items.D ?? hoursOf(lines[hours] ?? '')),
      // A closing parenthesis ends the message, unless it belongs to the text.
      text: e.replace(/\)$/, (p) => (/\([^)]*\)$/.test(e) ? p : '')).trim(),
    }))
  })
  const same = (a: string, b: string) => !a || !b || a === b
  return all.filter((n) => n.text && !over.some((o) => o.id === n.id && o.at.some((place) => same(place, n.icao))))
}
