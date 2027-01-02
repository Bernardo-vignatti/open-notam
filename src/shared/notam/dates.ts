// When a notice is valid, in the ways that briefings write it: 2701010600, 01-JAN-27 0600, 01 JAN 06:00 2027, Jan 1, 2027 at 0600, 2027-01-01 06:00, 27/01/01 06:00 and 01/01/2027 06:00.

/** Null when there is no such day or hour. 2400 is the end of the day. */
export function utc(year: number, month: number, day: number, hour: number, minute: number): number | null {
  const at = Date.UTC(year, month - 1, day), d = new Date(at)
  return d.getUTCMonth() === month - 1 && d.getUTCDate() === day && minute < 60 && (hour < 24 || (hour === 24 && !minute)) ? at + (hour * 60 + minute) * 60_000 : null
}

const MONTHS = ['JAN|ENE', 'FEB|FEV', 'MAR', 'APR|ABR', 'MAY|MAI', 'JUN', 'JUL', 'AUG|AGO', 'SEP|SET', 'OCT|OUT', 'NOV', 'DEC|DEZ|DIC']
const monthOf = (name: string) => MONTHS.findIndex((all) => all.split('|').includes(name.slice(0, 3).toUpperCase())) + 1
const MON = `((?:${MONTHS.join('|')})[A-Z]*)\\.?`, TIME = '(\\d\\d):?(\\d\\d)(?::\\d\\d)?(?:\\s?(?:Z|UTC|GMT)\\b)?', BY = '[\\s,]+(?:AT\\s+)?', full = (year: string) => Number(year) + (year.length === 2 ? 2000 : 0)

type Order = 'ymd' | 'dmy' | 'mdy'
/** Each way: what it looks like, and the moment it means. Two numbers and a year may be read in more than one order. */
const WAYS: [string, (m: string[], order: Order) => number | null][] = [
  ['(?:20)?(\\d\\d)(\\d\\d)(\\d\\d)(\\d\\d)(\\d\\d)Z?', ([y, mo, d, h, mi]) => utc(full(y), +mo, +d, +h, +mi)],
  // The year at the end comes first, as in "01 JAN 20:00 2027" the hour may look like one.
  [`(\\d{1,2})[\\s-]?${MON}[\\s-]?${TIME}[\\s-]+(20\\d\\d)`, ([d, mon, h, mi, y]) => utc(+y, monthOf(mon), +d, +h, +mi)],
  [`(\\d{1,2})[\\s/-]?${MON}[\\s/-]?((?:20)?\\d\\d)${BY}${TIME}`, ([d, mon, y, h, mi]) => utc(full(y), monthOf(mon), +d, +h, +mi)],
  [`${MON}\\s?(\\d{1,2}),?\\s+(20\\d\\d)${BY}${TIME}`, ([mon, d, y, h, mi]) => utc(+y, monthOf(mon), +d, +h, +mi)],
  [`(20\\d\\d)[-/.](\\d\\d)[-/.](\\d\\d)(?:T|${BY})${TIME}`, ([y, mo, d, h, mi]) => utc(+y, +mo, +d, +h, +mi)],
  [`(\\d\\d)[-/.](\\d\\d)[-/.]((?:20)?\\d\\d)${BY}${TIME}`, ([a, b, c, h, mi], order) => {
    if (order === 'ymd') return c.length === 2 ? utc(full(a), +b, +c, +h, +mi) : null
    return order === 'dmy' ? utc(full(c), +b, +a, +h, +mi) : utc(full(c), +a, +b, +h, +mi)
  }],
]
const WHOLE = WAYS.map(([way, mean]) => [new RegExp(`^${way}$`, 'i'), mean] as const), ANY = WAYS.map(([way]) => way.replace(/\((?!\?)/g, '(?:')).join('|')

const meant = (text: string, order: Order): number | null => {
  for (const [way, mean] of WHOLE) { const m = way.exec(text); if (m) { const at = mean(m.slice(1), order); if (at !== null) return at } }
  return null
}

const DAY = 86_400_000
export interface Period { from: number | null; to: number | null; estimated: boolean }

/** Two dates, or one with no end. Both are written in the same order: the one that makes the shortest time, as days change the fastest. */
function between(first: string, last: string, now: number, usa: boolean): { from: number; to: number | null } | null {
  const local: Order[] = usa ? ['mdy', 'dmy'] : ['dmy', 'mdy'], read = (order: Order) => {
    const from = meant(first, order), to = last ? meant(last, order) : null
    return from === null || (last && (to === null || to < from)) ? null : { from, to }
  }
  const other = read(local[0]) ?? read(local[1]), years = read('ymd')
  if (!other || !years) return other ?? years
  const long = (p: { from: number; to: number | null }) => (p.to === null ? 0 : Math.round((p.to - p.from) / DAY))
  return long(years) < long(other) || (long(years) === long(other) && Math.abs(years.from - now) < Math.abs(other.from - now)) ? years : other
}

const LABEL = /(?:\b(?:VALID(?:ITY|ADE)?|VIG[EÊ]NCIA|PERIOD|EFF(?:ECTIVE)?|ACTIVE|FROM|WEF|START(?:S|ING)?|BEGIN(?:S|NING)?|IN[IÍ]CIO|DATES?|UTC|DE|DESDE)\b[\s:]*)+$/i
const UNTIL = '(?:TO|UNTIL|TILL?|THRU|UP TO|AT[EÉ]|A|HASTA|END(?:S|ING)?|EXPIR(?:ES|Y|ATION)|FIM|FIN)(?:\\s+(?:DATE|TIME|UTC))*'
const GAP = new RegExp(`^\\s*(?:[-–—/]\\s*|[,.;]?\\s*${UNTIL}\\s*:?\\s*)$`, 'i'), FOREVER = new RegExp(`^\\s*(?:[-–—/,.;]\\s*)?(?:${UNTIL}\\s*:?\\s*)?(?:PERM(?:ANENTE?)?|UFN|FURTHER NOTICE)\\b`, 'i')
const GUESS = /^\s*\(?\s*EST(?:IMATED|IMAD[OA])?\b\)?/i

/** The time it is valid, somewhere in a text, and the text without it. Only with the hours: "AIP SUP 8/26 FROM 23 MAR 2026" is about something else. */
export function periodIn(text: string, now: number, usa = false): (Period & { rest: string }) | null {
  const dates: [number, number][] = [], any = new RegExp(`\\b(?:${ANY})(?!\\d)`, 'gi')
  for (let m = any.exec(text); m; m = any.exec(text)) dates.push([m.index, m.index + m[0].length])
  for (let i = 0; i < dates.length; i++) {
    const [start, end] = dates[i], next = dates[i + 1], forever = FOREVER.exec(text.slice(end)), pair = next && GAP.test(text.slice(end, next[0]))
    if (!forever && !pair) continue
    const found = between(text.slice(start, end), pair ? text.slice(...next) : '', now, usa)
    if (!found) continue
    const stop = pair ? next[1] : end + forever![0].length, guess = pair ? GUESS.exec(text.slice(stop)) : null
    return { ...found, estimated: !!guess, rest: `${text.slice(0, start).replace(LABEL, '')} ${text.slice(stop + (guess?.[0].length ?? 0)).replace(/^\s*[.)\]]/, '')}` }
  }
  return null
}

/** Items B and C. They have ten digits each, and some pages write them in another way. */
export function periodOf(b: string, c: string, now: number, usa = false): Period {
  const date = (item: string) => new RegExp(`^\\s*(?:(?:FROM|TO|DE|AT[EÉ]|DESDE|HASTA)\\s*:?\\s*)?(${ANY})(?!\\d)`, 'i').exec(item), first = date(b), last = date(c)
  const both = first && between(first[1], last?.[1] ?? '', now, usa), alone = (m: RegExpExecArray | null) => m && (between(m[1], '', now, usa)?.from ?? null)
  return { from: both ? both.from : alone(first), to: both && last ? both.to : alone(last), estimated: !!last && GUESS.test(c.slice(last[0].length)) }
}
