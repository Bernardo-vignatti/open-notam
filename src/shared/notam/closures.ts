// What a notice closes, from its text in English, Portuguese or the usual mix of both.
import type { Closure, Reference } from '../types.ts'

const DESIGNATOR = /\d{2}[LRC]?(?:\/\d{2}[LRC]?)?/
const TAXI_NAME = /[A-Z]{1,2}\d{0,2}/
const STAND_NAME = /[A-Z]{0,2}\d{1,3}[A-Z]?/
const list = (name: RegExp) => new RegExp(`(?:${name.source})(?:(?: ?, ?(?:AND )?| AND )(?:${name.source})(?![\\w/]))*`)
/** Only when it is the thing itself: "TWY A NOT AVBL" closes it, "TWY A LGT NOT AVBL" and "LGT ON TWY A NOT AVBL" do not. */
const NAMED = `(?:TWY ${list(TAXI_NAME).source}|STANDS? ${list(STAND_NAME).source}|APN(?: [A-Z\\d]{1,2})?|RWY ${list(DESIGNATOR).source})(?![\\w/])`
const SHUT = new RegExp(`( (?:AT|ON|IN|OF|TO|FOR|VIA|FM|DE|D[AO]S?|N[AO]S?|PARA)(?: THE)? )?(\\b${NAMED})(?: IS| ARE| ESTA| ESTAO)? (?:BLOCKED|BLKD|BLOQUEAD[AO]S?|OBSTRUID[AO]S?|OUT OF SER(?:VICE)?|FORA DE SERVICO|(NOT AVBL|NOT AVAILABLE|UNAVBL|UNAVAILABLE|(?:NAO DISPONIVE|INDISPONIVE)(?:L|IS)))\\b`, 'g')
const SHUTTING = new RegExp(`\\b(?:BLOCKING|OBSTRUCTING|BLOQUEANDO|OBSTRUINDO) (?:(?:AS?|OS?|THE) )?(${NAMED})`, 'g')

const LETTERS: Record<string, string> = {
  ALPHA: 'A', ALFA: 'A', BRAVO: 'B', CHARLIE: 'C', DELTA: 'D', ECHO: 'E', FOXTROT: 'F', FOXTROTT: 'F', GOLF: 'G', HOTEL: 'H', INDIA: 'I', JULIETT: 'J', JULIET: 'J', JULIETTE: 'J',
  KILO: 'K', LIMA: 'L', MIKE: 'M', NOVEMBER: 'N', OSCAR: 'O', PAPA: 'P', QUEBEC: 'Q', ROMEO: 'R', SIERRA: 'S', TANGO: 'T', UNIFORM: 'U', VICTOR: 'V', WHISKEY: 'W', XRAY: 'X', YANKEE: 'Y', ZULU: 'Z',
}

/** One vocabulary for the rest of the file: RWY, TWY, APN, STAND, AD, THR, CLSD, BTN, AND, EXC, DUE. */
export function normalize(text: string): string {
  return ` ${text.toUpperCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/X-RAY/g, 'XRAY')} `
    .replace(/\b(PISTAS?|FAIXAS?) DE (TAXI|TAXIAMENTO|ROLAMENTO)\b|\bTAXI ?(?:WAY|LANE)S?\b|\bTWYS\b|\bTXL\b/g, 'TWY')
    .replace(/\bRUNWAYS?\b|\bPISTAS?\b|\bRWYS\b/g, 'RWY')
    .replace(/\b(?:PATIOS?|APRONS?|RAMPAS?|RAMPS?)\b/g, 'APN')
    .replace(/\b(?:(?:ACFT |PRKG |PARKING )?STANDS?|(?:PRKG|PARKING) (?:PSN|POSITIONS?|SPOTS?)|(?:POSICAO|POSICOES)(?: DE (?:ESTACIONAMENTO|PARADA))?|GATES?|BOX(?:ES)?)\b(?: (?:NR|N|NUMEROS?|NUMBERS?)\b)?/g, 'STAND')
    .replace(/\b(AERODROMO|AERODROME|AEROPORTO|AIRPORT|AP)\b/g, 'AD')
    .replace(/\b(CABECEIRAS?|THRESHOLDS?)\b/g, 'THR')
    .replace(/\b(FECHAD[AO]S?|INTERDITAD[AO]S?|IMPRATICAVE(?:L|IS)|CLOSED)\b/g, 'CLSD')
    .replace(/\b(INTERSECTIONS?|INTERSEC?CAO|INTERSEC?COES)\b/g, 'INT')
    .replace(/\b(ENTRE|BETWEEN)\b/g, 'BTN')
    .replace(/\b(DEVIDO|DUE TO|DUE)\b/g, 'DUE')
    .replace(/\b(EXCETO|EXCEPT|EXCP)\b/g, 'EXC')
    .replace(/\b(PRIMEIROS|FIRST)\b/g, 'FST').replace(/\b(ULTIMOS)\b/g, 'LAST')
    .replace(/\b(\d+) ?(METROS|METRES|METERS|MTS)\b/g, '$1M').replace(/\b(FST|LAST) (\d+) M\b/g, '$1 $2M')
    .replace(/\b(\d+) ?(?:FT|FEET|PES)\b/g, (_, feet: string) => `${Math.round(Number(feet) * 0.3048)}M`)
    // "First 400 m of RWY 27" is "RWY 27 first 400 m".
    .replace(/\b(FST|LAST) (\d+M) (?:OF|FM|D[AEO]|N[AO]) (?:THE )?RWY (\d{2}[LRC]?)(?![\w/])/g, 'RWY $3 $1 $2')
    .replace(new RegExp(`\\b(${Object.keys(LETTERS).join('|')})\\b(?: (\\d{1,2})\\b)?`, 'g'), (_, word: string, n?: string) => LETTERS[word] + (n ?? ''))
    // "E" is "and" in Portuguese, but also a taxiway: only between two things that can be joined.
    .replace(/([\w)]) (?:E|&) (?=(?:A |AS |O |OS )?(?:RWY|TWY|APN|STAND|THR|AD|TKOF|LDG|DECOLAGEM|POUSO|\d|[A-Z]\d{0,2}\b))/g, '$1 AND ')
    .replace(/\s+/g, ' ')
    .replace(SHUTTING, '. $1 CLSD')
    // One direction of a runway may be out of use while the other is fine.
    .replace(SHUT, (all, on: string | undefined, what: string, idle?: string) => (on || (idle && /^RWY (?!.*\/)/.test(what)) ? all : `${what} CLSD`))
}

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

const TO = ' ?(?:-|TO|A|ATE|THRU|THROUGH) ?'
const STANDS = `${STAND_NAME.source}(?:(?: ?, ?(?:AND )?| AND |${TO})${STAND_NAME.source})*`

/** '1 TO 3, A5' is 1, 2, 3 and A5. A range that makes no sense is '?'. */
function standNames(text: string): string[] {
  return text.split(/ ?, ?(?:AND )?| AND /).flatMap((part) => {
    const m = new RegExp(`^([A-Z]*)(\\d+)${TO}([A-Z]*)(\\d+)$`).exec(part)
    if (!m) return new RegExp(`^${STAND_NAME.source}$`).test(part) ? [part] : ['?']
    const [, letter, first, other, last] = m, count = Number(last) - Number(first) + 1
    if ((other && other !== letter) || count < 2 || count > 40) return ['?']
    return Array.from({ length: count }, (_, i) => letter + (Number(first) + i))
  })
}

const NOWHERE: Closure['between'] = [{ kind: 'apron', name: '?' }, { kind: 'apron', name: '?' }]

/** 'TWY A1 THRU A3' and 'TWY L1 L2 L3' as lists with commas. Some lists cannot be told: 'TWY A THRU C', or 'TWY A N', which is its north side. */
function lanes(text: string): { text: string; unclear: boolean } {
  let unclear = false
  const isName = (w?: string): w is string => /^[A-Z]{1,2}\d{0,2}$/.test(w ?? ''), numbered = (w?: string) => /^[A-Z]{1,2}\d{1,2}$/.test(w ?? ''), parts = (w: string) => [w.replace(/\d/g, ''), Number(w.replace(/\D/g, ''))] as const
  const out = text.replace(/ TWY ([^.;]*)/g, (all, tail: string) => {
    const words = tail.split(/ TWY /)[0].match(/[A-Z0-9/]+|[^A-Z0-9/\s]/g) ?? []
    if (!isName(words[0])) return all
    const names = [words[0]]
    let i = 1
    for (; i < words.length;) {
      const word = words[i], next = words[i + 1], last = names[names.length - 1]
      if (/^(?:-|TO|THRU|THROUGH|ATE|A)$/.test(word) && numbered(last) && (numbered(next) || /^\d{1,2}$/.test(next ?? ''))) {
        const [letter, first] = parts(last), [other, end] = parts(next)
        if ((other && other !== letter) || end <= first || end - first > 20) unclear = true
        else for (let n = first + 1; n <= end; n++) names.push(letter + n)
        i += 2
      } else if (/^(?:-|TO|THRU|THROUGH|ATE)$/.test(word) && isName(next)) { unclear = true; i += 2 }
      else if (/^(?:,|AND)$/.test(word) && isName(next) && !/^(?:AD|AT|ON|IN|OF|TO|BY|IS)$/.test(next)) { names.push(next); i += 2 }
      else if (word === ',' && next === 'AND' && isName(words[i + 2])) { names.push(words[i + 2]); i += 3 }
      else if (numbered(word) || /^[A-DF-MO-RT-VX-Z]$/.test(word)) { names.push(word); i++ }
      else break
    }
    if (i === words.length - 1 && /^[NSEW]$/.test(words[i])) { unclear = true; i++ }
    const more = tail.indexOf(' TWY ')
    return ` TWY ${names.join(', ')} ${words.slice(i).join(' ')}${more < 0 ? '' : lanes(tail.slice(more)).text}`
  })
  return { text: out.replace(/ , /g, ', ').replace(/ *$/, ''), unclear }
}

/** What tells one apron from another: '2', 'NORTE', 'MAIN'. Empty when the notice just says the apron. */
function apronName(before: string): string {
  const [, ahead, behind] = /(?:^|[ ,])([A-Z]*) ?APN(.*)$/.exec(before.trim()) ?? []
  const name = (behind ?? '').replace(/\b(?:DE|DO|DA|DOS|DAS|ESTACIONAMENTO|MANOBRAS?|AERONAVES?|ACFT|PRKG|PARKING|AREA|AD|AND|TWY|RWY|ESTA|IS)\b|[ ,]+/g, ' ').trim()
  return name || (/^(?:MAIN|NORTH|SOUTH|EAST|WEST|GA|CARGO|MIL|N|S|E|W|NE|NW|SE|SW|TERMINAL|REMOTE|CENTRAL)$/.test(ahead ?? '') ? ahead : '')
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
      const already = found.length
      // A reason given earlier has nothing to close: "OBST REMOVED, RWY 10/28 CLSD".
      if (i > 0) before = before.replace(/^.*?(?= (?:RWY|TWY|APN|AD|STAND) )/, '')
      let between: Closure['between']
      const range = / BTN (.+?) AND ((?:(?:AS?|OS?|THE) )?(?:(?:THR|RWY|TWY|APN)(?: RWY| TWY)?(?: ?[A-Z0-9/]+)?|[A-Z0-9/]+))(?=[ ,]|$)/
      const cut = (s: string) => {
        const m = range.exec(s)
        if (!m) return s
        const a = reference(m[1]), b = reference(m[2])
        // Not understood: say so by leaving the closure without a place, never by closing all of it.
        between = a && b ? [a, b] : NOWHERE
        return s.slice(0, m.index) + ' ' + s.slice(m.index + m[0].length)
      }
      before = cut(before)
      if (!between && i === pieces.length - 2) after = cut(after)
      const away = / (?:(?:TO THE )?(?:N|S|E|W|NE|NW|SE|SW|NORTH|SOUTH|EAST|WEST|NORTE|SUL|LESTE|OESTE|ABM|ABEAM|ADJ|NEAR|PROX|PROXIMO|BEYOND|BEFORE|AFTER|APOS|ANTES)(?: SIDE)? (?:OF|TO|DAS?|DOS?|DE|AS?|AO)|ABM|ABEAM|ADJ|NEAR|BEYOND|BEFORE|AFTER|APOS|INT(?: OF| WITH)?|AT|EXC) (?:RWY|TWY|APN|THR) ?[A-Z0-9/]*/g
      // "West of RWY 04/22" says where, and does not close that runway. Which stretch it is, we cannot tell.
      const partly = (s: string) => new RegExp(away.source).test(s) || / (?:PART OF|PARTIALLY|PARTLY|PARTE D[AEO]|PARCIALMENTE|PARCIAL|PORTION OF|SECTION OF|SEGMENT|TRECHO D[AEO]|(?:N|S|E|W|NORTH|SOUTH|EAST|WEST)(?:ERN)? (?:PART|SIDE|HALF|END))\b/.test(s)
      if (!between && (partly(before) || partly(after.split(' DUE ')[0].replace(/ EXC .*/, '')))) between = NOWHERE
      before = before.replace(away, ' ')
      const lane = lanes(before)
      before = lane.text
      // A length of it, and not the whole of it: "RWY 09/27 LAST 500M CLSD" does not say from which end.
      const parts = [...before.matchAll(/RWY (\d{2}[LRC]?) (FST|LAST) (\d+)M\b/g)]
      if (!between && (lane.unclear || (!parts.length && (/ (?:RWY|TWY) [A-Z0-9/]+ (?:[A-Z]+ ){0,2}\d{2,4}M\b/.test(before) || /^(?: (?:ON|IN|AT|THE|N[AO]S?))* (?:FST|LAST) \d/.test(after))))) between = NOWHERE
      const extra = { ...(between && { between }), ...restriction(after) }
      const add = (kind: Closure['kind'], names: string) => {
        for (const name of names.match(/[A-Z0-9/]+/g)?.filter((n) => n !== 'AND') ?? ['']) found.push({ kind, name, ...extra })
      }

      if (parts.length) {
        for (const [, direction, which, metres] of parts) found.push({ kind: 'runway', name: direction, part: { direction, which: which === 'FST' ? 'first' : 'last', metres: Number(metres) }, ...extra })
        continue
      }
      const rest = before.replace(new RegExp(` RWY (${list(DESIGNATOR).source})(?= |,|$)`, 'g'), (_, names: string) => { add('runway', names); return ' ' })
        .replace(new RegExp(` TWY (${list(TAXI_NAME).source})(?= |,|$)`, 'g'), (_, names: string) => { add('taxiway', names); return ' ' })
      const stand = new RegExp(` STAND (${STANDS})(?= |,|$)`).exec(rest)
      if (stand) for (const name of standNames(stand[1])) found.push({ kind: 'stand', name, ...(name === '?' && { between: NOWHERE }), ...extra })
      else if (/ APN(?: |$)/.test(rest)) found.push({ kind: 'apron', name: apronName(rest), ...extra })
      if (/ RWY *$/.test(rest)) found.push({ kind: 'runway', name: '', ...extra })
      if (/ AD(?: [A-Z]{4})? *$/.test(rest)) found.push({ kind: 'aerodrome', name: '', ...extra })
      // Something is closed and we do not know what: better to say so than to stay quiet.
      if (found.length === already && / (?:TWY|STAND|RWY)(?: |$)/.test(before)) found.push({ kind: 'taxiway', name: '?', between: NOWHERE })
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
