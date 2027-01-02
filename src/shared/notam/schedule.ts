// Item D of a NOTAM: the days and hours it is active, in UTC.
// DLY 0300-0800 · MON-FRI 0900-1200 1300-1700 · JAN 11-15 FEB 15-19 0445-0745 · MAR 01-MAY 08 MON-SAT 0920-1020 EXC MAR 26

const MONTHS: Record<string, number> = {
  JAN: 1, FEB: 2, MAR: 3, APR: 4, MAY: 5, JUN: 6, JUL: 7, AUG: 8, SEP: 9, OCT: 10, NOV: 11, DEC: 12,
  FEV: 2, ABR: 4, MAI: 5, AGO: 8, SET: 9, OUT: 10, DEZ: 12, ENE: 1, DIC: 12,
}
const DAYS: Record<string, number> = { SUN: 0, MON: 1, TUE: 2, WED: 3, THU: 4, FRI: 5, SAT: 6, DOM: 0, SEG: 1, TER: 2, QUA: 3, QUI: 4, SEX: 5, SAB: 6 }
const DAY = 86_400_000

/** Month × 100 + day, so two dates compare as numbers. A day alone, as in "02 1300-1500, 03 1230-1330", is of any month: the notice itself says from when to when. */
type Date4 = number
export interface Rule {
  dates: [Date4, Date4][]
  weekdays: number[]
  /** Minutes of the day. The end may be on the next day. */
  times: [number, number][]
  except: [Date4, Date4][]
}

const WEEK: [RegExp, string][] = [
  [/\b(?:LUN|LUNES|SEGUNDAS?(?:-FEIRAS?)?)\b/g, 'MON'], [/\b(?:MARTES|TERCAS?(?:-FEIRAS?)?)\b/g, 'TUE'], [/\b(?:MIE|MIERCOLES|QUARTAS?(?:-FEIRAS?)?)\b/g, 'WED'], [/\b(?:JUE|JUEVES|QUINTAS?(?:-FEIRAS?)?)\b/g, 'THU'],
  [/\b(?:VIE|VIERNES|SEXTAS?(?:-FEIRAS?)?)\b/g, 'FRI'], [/\bSABADOS?\b/g, 'SAT'], [/\bDOMINGOS?\b/g, 'SUN'], [/\b(?:DIARIAMENTE|DAILY|DIARIO|TODOS (?:LOS |OS )?DIAS)\b/g, 'DLY'],
]
/** The days of the week in Spanish, and written in full. MAR is a day next to the others, and March anywhere else. */
export function inEnglish(text: string): string {
  const t = /\b(?:LUN|MIE|JUE|VIE)\b/.test(text) ? text.replace(/(\d )?\bMAR\b(?! ?\d{1,2}\b)/g, (all, day?: string) => (day ? all : 'TUE')) : text
  return WEEK.reduce((out, [from, to]) => out.replace(from, to), t)
}

const WORDS = /\d{4}-\d{4}|[A-Z]+|\d+|-/y

function words(text: string): string[] | null {
  const clean = inEnglish(text.toUpperCase().normalize('NFD').replace(/[\u0300-\u036f]/g, ''))
    .replace(/\b(EXCETO|EXCEPT|EXCEPTO)\b/g, 'EXC')
    // Chile writes "DLY BTN 1200-2100".
    .replace(/\b(?:BTN|BETWEEN|ENTRE) (\d{4}) (?:AND|Y|E) (\d{4})\b/g, '$1-$2').replace(/\b(?:BTN|BETWEEN|ENTRE|FM|FROM|DE|DAS)\b/g, ' ')
    .replace(/\s*(?:\b(?:TIL|TILL|TO|ATE|A|AL|HASTA)\b)\s*/g, '-').replace(/\b(E|Y|AND)\b/g, ' ').replace(/[,;.]/g, ' ').replace(/\s*-\s*/g, '-')
  const out: string[] = []
  for (let i = 0; i < clean.length;) {
    if (/\s/.test(clean[i])) { i++; continue }
    WORDS.lastIndex = i
    const m = WORDS.exec(clean)
    if (!m) return null
    out.push(m[0])
    i = WORDS.lastIndex
  }
  return out
}

const minutes = (hhmm: string) => {
  const m = Number(hhmm.slice(0, 2)) * 60 + Number(hhmm.slice(2))
  return m <= 1440 && Number(hhmm.slice(2)) < 60 ? m : NaN
}

/** Null when any part of it is not understood: a wrong guess would close an open runway. */
export function parseSchedule(text: string): Rule[] | null {
  const w = words(text)
  if (!w) return null
  const rules: Rule[] = []
  let month = 0
  let dates: Rule['dates'] = [], weekdays: number[] = []
  let open = false // days were read and wait for their hours

  /** Reads a date or a range at i. A day alone belongs to the last month mentioned, if there was one. */
  const date = (i: number): { value: [Date4, Date4]; next: number } | null => {
    const one = (at: number): [Date4, number] | null => {
      if (w[at] in MONTHS) {
        if (!/^\d{1,2}$/.test(w[at + 1] ?? '')) return null
        month = MONTHS[w[at]]
        at++
      }
      const day = Number(w[at])
      return /^\d{1,2}$/.test(w[at] ?? '') && day >= 1 && day <= 31 ? [month * 100 + day, at + 1] : null
    }
    const a = one(i)
    if (!a) return null
    if (w[a[1]] !== '-') return { value: [a[0], a[0]], next: a[1] }
    const b = one(a[1] + 1)
    return b && { value: [a[0], b[0]], next: b[1] }
  }

  for (let i = 0; i < w.length;) {
    const word = w[i]
    if (word === 'EXC') {
      const last = rules.at(-1)
      if (!last || open) return null
      i++
      const from = i
      for (let d = date(i); d; d = i < w.length ? date(i) : null) {
        // "EXC NOV 20 DEC 25", but not the "JAN 05 0900-1000" that comes after.
        last.except.push(d.value)
        i = d.next
        if (/^\d{4}-/.test(w[i] ?? '') || w[i] in DAYS) {
          // Those were the days of the next rule.
          if (last.except.length < 2) return null
          dates = [last.except.pop()!]
          weekdays = []
          open = true
          break
        }
      }
      if (i === from) return null
      continue
    }
    if (/^\d{4}-\d{4}$/.test(word) || word === 'H24') {
      const [a, b] = word.split('-').map(minutes)
      if (Number.isNaN(a) || Number.isNaN(b)) return null
      if (open) rules.push({ dates, weekdays, times: [], except: [] })
      if (!rules.length) rules.push({ dates: [], weekdays: [], times: [], except: [] })
      rules.at(-1)!.times.push([a, b])
      open = false
      i++
      continue
    }
    if (word === 'H' && w[i + 1] === '24') {
      if (open || !rules.length) rules.push({ dates: open ? dates : [], weekdays: open ? weekdays : [], times: [], except: [] })
      rules.at(-1)!.times.push([0, 1440])
      open = false
      i += 2
      continue
    }
    if (word === 'DLY') {
      if (!open) { dates = []; weekdays = [] }
      open = true
      i++
      continue
    }
    if (word in DAYS) {
      // Weekdays after the hours keep the dates: "FEB 16-27 TUE THU 0500-1020 WED FRI 0400-0900".
      if (!open) weekdays = []
      open = true
      const first = DAYS[word]
      if (w[i + 1] === '-' && w[i + 2] in DAYS) {
        for (let d = first; ; d = (d + 1) % 7) { weekdays.push(d); if (d === DAYS[w[i + 2]]) break }
        i += 3
      } else { weekdays.push(first); i++ }
      continue
    }
    const d = date(i)
    if (!d) return null
    if (!open) { dates = []; weekdays = [] }
    open = true
    dates.push(d.value)
    i = d.next
  }
  // Days without hours would mean the whole day, but it is more often something cut short.
  return open || (!rules.length && w.length) ? null : rules
}

function within(date: Date4, [a, b]: [Date4, Date4]): boolean {
  const d = a < 100 && b < 100 ? date % 100 : date
  return a <= b ? d >= a && d <= b : d >= a || d <= b
}

function dayMatches(rule: Rule, at: number): boolean {
  const day = new Date(at), d = (day.getUTCMonth() + 1) * 100 + day.getUTCDate()
  return (!rule.dates.length || rule.dates.some((r) => within(d, r))) && (!rule.weekdays.length || rule.weekdays.includes(day.getUTCDay())) && !rule.except.some((r) => within(d, r))
}

/** Whether the rules cover this moment. No rules means always. */
export function covers(rules: Rule[], now: number): boolean {
  if (!rules.length) return true
  const midnight = Math.floor(now / DAY) * DAY, minute = (now - midnight) / 60_000
  return rules.some((rule) => rule.times.some(([a, b]) => {
    if (b > a) return minute >= a && minute < b && dayMatches(rule, midnight)
    // Past midnight: the evening of a day, and the early hours that belong to the day before.
    return (minute >= a && dayMatches(rule, midnight)) || (minute < b && dayMatches(rule, midnight - DAY))
  }))
}
