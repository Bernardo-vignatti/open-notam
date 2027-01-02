// Item D of a NOTAM: the days and hours it is active, in UTC.
// DLY 0300-0800 · DLY SR-SS · SS-2130 · MON-FRI 0900-1200 1300-1700 · JAN 11-15 FEB 15-19 0445-0745 · MAR 01-MAY 08 MON-SAT 0920-1020 EXC MAR 26
import type { Point } from '../types.ts'
import { nextSun, type SunEvent } from './sun.ts'

const MONTHS: Record<string, number> = {
  JAN: 1, FEB: 2, MAR: 3, APR: 4, MAY: 5, JUN: 6, JUL: 7, AUG: 8, SEP: 9, OCT: 10, NOV: 11, DEC: 12,
  FEV: 2, ABR: 4, MAI: 5, AGO: 8, SET: 9, OUT: 10, DEZ: 12, ENE: 1, DIC: 12,
}
const DAYS: Record<string, number> = { SUN: 0, MON: 1, TUE: 2, WED: 3, THU: 4, FRI: 5, SAT: 6, DOM: 0, SEG: 1, TER: 2, QUA: 3, QUI: 4, SEX: 5, SAB: 6 }
const DAY = 86_400_000

/** Month × 100 + day, so two dates compare as numbers. A day alone, as in "02 1300-1500, 03 1230-1330", is of any month: the notice itself says from when to when. */
type Date4 = number
/** Minutes of the day, or so many minutes after the sun rises or sets. */
type Time = number | { sun: SunEvent; plus: number }
export interface Rule {
  dates: [Date4, Date4][]
  weekdays: number[]
  /** The end may be on the next day. */
  times: [Time, Time][]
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

/** The ways to write sunrise and sunset, as SR, SS, BCMT and ECET. "SR PLUS 30" and "30 MIN BFR SS" become SRP30 and SSM30. */
export function sunWords(text: string): string {
  const min = '(?: ?(?:MIN|MINS|MINUTES|MINUTOS))', one = '(SR|SS|BCMT|ECET)'
  return text
    .replace(/\b(?:O |THE )?(?:NASCER|SALIDA)(?: D[OE]L? SOL)\b|\bSUNRISE\b|\bORTO\b/g, 'SR').replace(/\b(?:O |LA |THE )?(?:POR|PUESTA)(?: D[OE]L? SOL)\b|\bSUNSET\b|\bOCASO\b/g, 'SS')
    // "Do pôr ao nascer do sol" says the sun only once.
    .replace(/\b(?:O )?POR (AO?|E|ATE)(?: O)? SR\b/g, 'SS $1 SR').replace(/\b(?:O )?NASCER (AO?|E|ATE)(?: O)? SS\b/g, 'SR $1 SS').replace(/\b(?:LA )?PUESTA (A|Y|HASTA|UNTIL)(?: LA)? SR\b/g, 'SS $1 SR').replace(/\b(?:LA )?SALIDA (A|Y|HASTA|UNTIL)(?: LA)? SS\b/g, 'SR $1 SS')
    .replace(/\b(?:CCCM|CCM|MCTB|DAWN)\b/g, 'BCMT').replace(/\b(?:FCCV|FCV|ECTE|DUSK)\b/g, 'ECET').replace(/\bHJ\b/g, 'SR-SS').replace(/\bHN\b/g, 'SS-SR')
    .replace(new RegExp(`\\b(\\d{1,3})${min} (BFR|BEFORE|PRIOR TO|PRIOR|ANTES D?[EOA]?L?|AFT|AFTER|APOS|DESPUES DE?L?)(?: THE| O| LA)? ?${one}\\b`, 'g'), (_, n: string, side: string, sun: string) => `${sun}${/^(?:B|P|AN)/.test(side) ? 'M' : 'P'}${n}`)
    .replace(new RegExp(`\\b${one} ?(?:\\+|PLUS|MAIS|MAS) ?(\\d{1,3})(?!\\d)${min}?`, 'g'), '$1P$2').replace(new RegExp(`\\b${one} ?(?:-|MINUS|MENOS) ?(\\d{1,3})(?!\\d)${min}?`, 'g'), '$1M$2')
}

/** An hour, or the sun. */
export const TIME = '(?:\\d{4}|(?:SR|SS|BCMT|ECET)(?:[PM]\\d{1,3})?)'
const SPAN = new RegExp(`^(${TIME})-(${TIME})$`), WORDS = new RegExp(`${TIME}-${TIME}(?![A-Z\\d])|[A-Z]+|\\d+|-`, 'y')

function words(text: string): string[] | null {
  const clean = inEnglish(sunWords(text.toUpperCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '')))
    .replace(/\b(EXCETO|EXCEPT|EXCEPTO)\b/g, 'EXC')
    // Chile writes "DLY BTN 1200-2100".
    .replace(new RegExp(`\\b(?:BTN|BETWEEN|ENTRE) (${TIME}) (?:AND|Y|E) (${TIME})\\b`, 'g'), '$1-$2').replace(/\b(?:BTN|BETWEEN|ENTRE|FM|FROM|DE|DAS|DO|DESDE)\b/g, ' ')
    .replace(/\s*(?:\b(?:TIL|TILL|TO|ATE|A|AO|AL|HASTA)\b)\s*/g, '-').replace(/\b(E|Y|AND)\b/g, ' ').replace(/[,;.]/g, ' ').replace(/\s*-\s*/g, '-')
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
const time = (word: string): Time => {
  const m = /^([A-Z]+?)(?:([PM])(\d+))?$/.exec(word)
  return m ? { sun: m[1] as SunEvent, plus: Number(m[3] ?? 0) * (m[2] === 'M' ? -1 : 1) } : minutes(word)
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
        if (SPAN.test(w[i] ?? '') || w[i] in DAYS) {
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
    if (SPAN.test(word)) {
      const [a, b] = word.split('-').map(time)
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

/** "SS-2130" is nothing when the sun sets after 2130, and not almost a whole day. */
const LONGEST = 18 * 3_600_000
/** From when to when, for what starts on the UTC day of `midnight`. Null when it takes the sun of a place, and there is no place or the sun does not get there. */
function spansOn([a, b]: [Time, Time], midnight: number, place?: Point): [number, number][] | null {
  const end = (start: number): number | null => {
    if (typeof b === 'number') { const t = midnight + b * 60_000; return t > start ? t : t + DAY }
    const t = nextSun(b.sun, place!, start + 60_000 - b.plus * 60_000)
    return typeof t === 'number' ? t + b.plus * 60_000 : null
  }
  if (typeof a === 'number') { const start = midnight + a * 60_000, to = typeof b === 'number' || place ? end(start) : null; return to === null ? null : typeof b !== 'number' && to - start > LONGEST ? [] : [[start, to]] }
  if (!place) return null
  const out: [number, number][] = [], plus = a.plus * 60_000
  for (let from = midnight - plus; ;) {
    const t = nextSun(a.sun, place, from)
    if (typeof t !== 'number') {
      if (out.length) return out
      // Near the poles the sun may stay up, or down, for weeks: "SR-SS" is then the whole day, or nothing.
      const rises = (sun: SunEvent) => sun === 'SR' || sun === 'BCMT'
      return typeof b === 'number' || rises(a.sun) === rises(b.sun) ? null : (t === 'above') === rises(a.sun) ? [[midnight, midnight + DAY]] : []
    }
    if (t + plus >= midnight + DAY) return out
    const to = end(t + plus)
    if (to === null) return null
    if (typeof b !== 'number' || to - t - plus <= LONGEST) out.push([t + plus, to])
    from = t + 60_000
  }
}

/** The moments when it starts and ends, for what starts on the UTC day of `midnight`. Null when there is no telling. */
export function spans(rules: Rule[], midnight: number, place?: Point): [number, number][] | null {
  const all = rules.filter((rule) => dayMatches(rule, midnight)).flatMap((rule) => rule.times.map((t) => spansOn(t, midnight, place)))
  return all.some((s) => s === null) ? null : all.flatMap((s) => s!)
}

/** Whether the rules cover this moment. No rules means always. Null when that depends on the sun of an unknown place. */
export function covers(rules: Rule[], now: number, place?: Point): boolean | null {
  if (!rules.length) return true
  // What started yesterday may still go on.
  const midnight = Math.floor(now / DAY) * DAY, days = [midnight - DAY, midnight].map((day) => spans(rules, day, place))
  return days.some((d) => d === null) ? null : days.some((d) => d!.some(([from, to]) => now >= from && now < to))
}
