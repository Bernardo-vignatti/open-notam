// What a notice closes, from its text in English, Portuguese or the usual mix of both.
import type { Closure, Reference } from '../types.ts'

const LETTERS: Record<string, string> = {
  ALPHA: 'A', ALFA: 'A', BRAVO: 'B', CHARLIE: 'C', DELTA: 'D', ECHO: 'E', FOXTROT: 'F', FOXTROTT: 'F', GOLF: 'G', HOTEL: 'H', INDIA: 'I', JULIETT: 'J', JULIET: 'J', JULIETTE: 'J',
  KILO: 'K', LIMA: 'L', MIKE: 'M', NOVEMBER: 'N', OSCAR: 'O', PAPA: 'P', QUEBEC: 'Q', ROMEO: 'R', SIERRA: 'S', TANGO: 'T', UNIFORM: 'U', VICTOR: 'V', WHISKEY: 'W', XRAY: 'X', YANKEE: 'Y', ZULU: 'Z',
}

/** One vocabulary for the rest of the file: RWY, TWY, APN, STAND, AD, THR, CLSD, BTN, AND, EXC, DUE. */
export function normalize(text: string): string {
  return ` ${text.toUpperCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/X-RAY/g, 'XRAY')} `
    .replace(/\b(PISTAS?|FAIXAS?) DE (TAXI|TAXIAMENTO|ROLAMENTO)\b|\bTAXI ?(?:WAY|LANE)S?\b|\bTWYS\b|\bTXL\b/g, 'TWY')
    .replace(/\bRUNWAYS?\b|\bPISTAS?\b|\bRWYS\b/g, 'RWY')
    .replace(/\bPATIOS?\b|\bAPRONS?\b/g, 'APN')
    .replace(/\b(POSICAO|POSICOES|STANDS?|ACFT STANDS?|PRKG STANDS?|BOX)\b/g, 'STAND')
    .replace(/\b(AERODROMO|AERODROME|AEROPORTO|AIRPORT|AP)\b/g, 'AD')
    .replace(/\b(CABECEIRAS?|THRESHOLDS?)\b/g, 'THR')
    .replace(/\b(FECHAD[AO]S?|INTERDITAD[AO]S?|CLOSED)\b/g, 'CLSD')
    .replace(/\b(ENTRE|BETWEEN)\b/g, 'BTN')
    .replace(/\b(DEVIDO|DUE TO|DUE)\b/g, 'DUE')
    .replace(/\b(EXCETO|EXCEPT|EXCP)\b/g, 'EXC')
    .replace(/\b(PRIMEIROS|FIRST)\b/g, 'FST').replace(/\b(ULTIMOS)\b/g, 'LAST')
    .replace(/\b(\d+) ?(METROS|METRES|METERS|MTS)\b/g, '$1M')
    .replace(new RegExp(`\\b(${Object.keys(LETTERS).join('|')})\\b(?: (\\d{1,2})\\b)?`, 'g'), (_, word: string, n?: string) => LETTERS[word] + (n ?? ''))
    // "E" is "and" in Portuguese, but also a taxiway: only between two things that can be joined.
    .replace(/(?<=[\w)]) (?:E|&) (?=(?:A |AS |O |OS )?(?:RWY|TWY|APN|STAND|THR|AD|TKOF|LDG|DECOLAGEM|POUSO|\d|[A-Z]\d{0,2}\b))/g, ' AND ')
    .replace(/\s+/g, ' ')
}

const DESIGNATOR = /\d{2}[LRC]?(?:\/\d{2}[LRC]?)?/
const TAXI_NAME = /[A-Z]{1,2}\d{0,2}/
const list = (name: RegExp) => new RegExp(`(?:${name.source})(?:(?: ?, ?(?:AND )?| AND )(?:${name.source})(?![\\w/]))*`)

function reference(text: string): Reference | null {
  const t = text.trim().replace(/^(?:AS?|OS?|THE) (?=\w)/, '')
  const m = /^(THR|RWY|TWY|APN|INT)?(?: RWY| TWY)? ?([A-Z0-9/]*)/.exec(t)
  if (!m) return null
  if (m[1] === 'APN') return { kind: 'apron', name: '' }
  if (m[1] === 'THR') return { kind: 'threshold', name: m[2] }
  if (m[1] === 'RWY' || /^\d{2}[LRC]?\/\d{2}/.test(m[2])) return { kind: 'runway', name: m[2] }
  return new RegExp(`^${TAXI_NAME.source}$`).test(m[2]) ? { kind: 'taxiway', name: m[2] } : null
}

/** After CLSD: is it closed to everybody, or only for some? */
function restriction(after: string): Pick<Closure, 'taxiable' | 'limited'> {
  const t = after.replace(/^ /, '')
  const landing = /\b(LDG|POUSOS?|LANDING)\b/, takeoff = /\b(TKOF|DECOLAGE[MN]S?|DEP|TAKEOFF)\b/
  // "Closed for maintenance" gives the reason, "closed to all traffic" is everybody.
  if (/^(?:FOR|TO|PARA|P\/) (?:ALL|ANY|TODOS?|TODAS?|OPS|TFC|TRAFFIC|TRAFEGO|WIP|WORKS?|MAINT|MNT|MAINTENANCE|MANUTENCAO|OBRAS?|SER|SERVICOS?|INSPECTION|INSPECAO|CONSTRUCTION|REPAIRS?|RESURFACING|REPAVING)\b/.test(t)) return {}
  if (/^[^.]*\bEXC (?:XNG|CROSSINGS?|INT|CRUZAMENTOS?)\b/.test(t)) return { taxiable: true }
  const scope = /^(?:FOR|TO|PARA|P\/)? ?([^.]*?)(?= DUE | EXC |\.|$)/.exec(t)?.[1] ?? ''
  if (landing.test(scope) || takeoff.test(scope)) return landing.test(scope) && takeoff.test(scope) ? { taxiable: true } : { limited: true }
  return /^(?:FOR|TO|PARA|P\/) /.test(t) || /^(?:IFR|VFR|ACFT|WINGSPAN|NGT|EXC (?:ACFT|AERONAVE|HEL))\b/.test(t) ? { limited: true } : {}
}

export function readClosures(text: string): Closure[] {
  const found: Closure[] = []
  // Remarks explain the closure, they do not add one. A dot inside a number is not the end of a sentence.
  const body = normalize(text).split(/ (?:RMK|REF|OBSERVACAO|OBSERVACOES|OBS)\b/)[0]
  for (const sentence of body.split(/\.(?=\s|$)|;/)) {
    // "RWY 10/28 CLSD AND TWY A CLSD" has two; each one owns the words before it.
    const pieces = ` ${sentence.trim()} `.split(/ CLSD(?= |,)/)
    for (let i = 0; i < pieces.length - 1; i++) {
      let before = pieces[i], after = pieces[i + 1]
      if (/\b(NOT|NAO|NO LONGER)$/.test(before)) continue
      // A reason given earlier has nothing to close: "OBST REMOVED, RWY 10/28 CLSD".
      if (i > 0) before = before.replace(/^.*?(?= (?:RWY|TWY|APN|AD|STAND) )/, '')
      let between: Closure['between']
      const range = / BTN (.+?) AND ((?:(?:AS?|OS?|THE) )?(?:(?:THR|RWY|TWY|APN)(?: RWY| TWY)?(?: ?[A-Z0-9/]+)?|[A-Z0-9/]+))(?=[ ,]|$)/
      const cut = (s: string) => {
        const m = range.exec(s)
        if (!m) return s
        const a = reference(m[1]), b = reference(m[2])
        // Not understood: say so by leaving the closure without a place, never by closing all of it.
        between = a && b ? [a, b] : [{ kind: 'apron', name: '?' }, { kind: 'apron', name: '?' }]
        return s.slice(0, m.index) + ' ' + s.slice(m.index + m[0].length)
      }
      before = cut(before)
      if (!between && i === pieces.length - 2) after = cut(after)
      const away = / (?:(?:TO THE )?(?:N|S|E|W|NE|NW|SE|SW|NORTH|SOUTH|EAST|WEST|NORTE|SUL|LESTE|OESTE|ABM|ABEAM|ADJ|NEAR|PROX|PROXIMO|BEYOND|BEFORE|AFTER|APOS|ANTES)(?: SIDE)? (?:OF|TO|DAS?|DOS?|DE|AS?|AO)|ABM|ABEAM|ADJ|NEAR|BEYOND|BEFORE|AFTER|APOS|INT(?: OF| WITH)?|AT|EXC) (?:RWY|TWY|APN|THR) ?[A-Z0-9/]*/g
      // "West of RWY 04/22" says where, and does not close that runway. Which stretch it is, we cannot tell.
      const partly = (s: string) => new RegExp(away.source).test(s) || / (?:PART OF|PARTIALLY|PARTLY|PARTE D[AEO]|PARCIALMENTE|PARCIAL|PORTION OF|SECTION OF|SEGMENT|TRECHO D[AEO]|(?:N|S|E|W|NORTH|SOUTH|EAST|WEST)(?:ERN)? (?:PART|SIDE|HALF|END))\b/.test(s)
      if (!between && (partly(before) || partly(after.split(' DUE ')[0].replace(/ EXC .*/, '')))) between = [{ kind: 'apron', name: '?' }, { kind: 'apron', name: '?' }]
      before = before.replace(away, ' ')
      const extra = { ...(between && { between }), ...restriction(after) }
      const add = (kind: Closure['kind'], names: string) => {
        for (const name of names.match(/[A-Z0-9/]+/g)?.filter((n) => n !== 'AND') ?? ['']) found.push({ kind, name, ...extra })
      }

      const parts = [...before.matchAll(/RWY (\d{2}[LRC]?) (FST|LAST) (\d+)M\b/g)]
      if (parts.length) {
        for (const [, direction, which, metres] of parts) found.push({ kind: 'runway', name: direction, part: { direction, which: which === 'FST' ? 'first' : 'last', metres: Number(metres) }, ...extra })
        continue
      }
      const rest = before.replace(new RegExp(` RWY (${list(DESIGNATOR).source})(?= |,|$)`, 'g'), (_, names: string) => { add('runway', names); return ' ' })
        .replace(new RegExp(` TWY (${list(TAXI_NAME).source})(?= |,|$)`, 'g'), (_, names: string) => { add('taxiway', names); return ' ' })
      const stand = / STAND ((?:[A-Z]?\d+[A-Z]?)(?:(?: ?, ?| AND )[A-Z]?\d+[A-Z]?)*)/.exec(rest)
      if (stand) add('stand', stand[1])
      else if (/ APN(?: |$)/.test(rest)) found.push({ kind: 'apron', name: '', ...extra })
      if (/ RWY *$/.test(rest)) found.push({ kind: 'runway', name: '', ...extra })
      if (/ AD(?: [A-Z]{4})? *$/.test(rest)) found.push({ kind: 'aerodrome', name: '', ...extra })
    }
  }
  return found
}

/** Hours written in the text instead of in item D: "CLSD DLY 0200-0800", "EXC MON WED 1400-1600". */
export function hoursInText(text: string): { when: 'only' | 'except'; schedule: string } | null {
  const body = normalize(text).split(' RMK')[0]
  const days = '(?:DLY|DIARIAMENTE|(?:MON|TUE|WED|THU|FRI|SAT|SUN|SEG|TER|QUA|QUI|SEX|SAB|DOM)\\b)'
  const m = new RegExp(` CLSD\\b.*? (EXC )?((?:${days}[A-Z\\d ,-]*?)?\\b\\d{4}-\\d{4}(?: \\d{4}-\\d{4})*)(?=[ .,;]|$)`).exec(body)
  return m && { when: m[1] ? 'except' : 'only', schedule: m[2] }
}
