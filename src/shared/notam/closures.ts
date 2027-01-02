// What a notice closes, from its text in English, Portuguese, Spanish or the usual mix of them.
//
// A sentence is read word by word, as a list of places ("TWY A, B BTN C AND D, RWY 10/28") up to a word that closes them (CLSD). When only a part of a place
// is closed and it is not clear which, the closure says so, as `between` two unknown places. It never closes more than what was written.
import type { Closure, Reference } from '../types.ts'
import { inEnglish, sunWords, TIME } from './schedule.ts'
import { normalize } from './words.ts'

type Kind = Closure['kind']
type Between = NonNullable<Closure['between']>
interface Place { kind: Kind; name: string; /** Written together, as in "TWY A, B AND C". */ group: number; between?: Between; partly?: boolean; part?: Closure['part']; /** An apron without a name, in a list with others. */ joined?: boolean }

const SOMEWHERE: Reference = { kind: 'apron', name: '?' }
const UNKNOWN: Between = [SOMEWHERE, SOMEWHERE]
const KINDS: Record<string, Kind> = { RWY: 'runway', TWY: 'taxiway', STAND: 'stand', APN: 'apron', AD: 'aerodrome' }

const words = (...all: string[]) => new Set(all.join(' ').split(' '))
const JOIN = words(', AND +'), UP_TO = words('- TO THRU UNTIL A AO')
const SIDES = words('N S E W NE NW SE SW NORTH SOUTH EAST WEST NORTHEAST NORTHWEST SOUTHEAST SOUTHWEST NORTHERN SOUTHERN EASTERN WESTERN NORTE SUL SUR LESTE ESTE OESTE NORDESTE NORESTE NOROESTE SUDESTE SURESTE SUDOESTE SUROESTE')
const BESIDE = words('BESIDE ALONGSIDE ABREAST ABM ABEAM ADJ ADJACENT NEAR PROX PROXIMO BEYOND BEFORE AFTER APOS ANTES BEHIND OPPOSITE INT AT FACING')
const PORTIONS = words('PORTION PORTIONS PART PARTS SECTION SECTIONS SEGMENT SEGMENTS TRECHO TRECHOS PARTE PARTES HALF SIDE END ENDS EDGE PARTIALLY PARTLY PARCIALMENTE PARCIAL PARTIAL')
/** Beside a runway or taxiway, and not the pavement itself. */
const ATTACHED = words('STRIP SWY STOPWAY CWY CLEARWAY SHOULDER SHOULDERS RUNUP AREA PAD ENTRY ENTRANCE EXIT XNG CROSSING CROSSINGS POINT POSITION PSN HOLD HLDG HOLDING')
const LINKS = words('OF TO WITH FM DE DO DA DOS DAS COM THE ITS AS OS O')
/** What comes after these is where something is, and not what is closed. */
const TOWARDS = words('ON TO VIA FOR INTO ONTO IN OF NO NA NOS NAS')
const WHEN = words('WHEN WHENEVER WHILE IF DURING DRG UNLESS ONCE QUANDO DURANTE CASE')
const QUIET = words(', AND ( ) : FST LAST THE A O AS OS ACFT MAIN RAPID HIGH SPEED EXIT FLW FOLLOWING ALL AIRCRAFT IS ARE WILL BE ESTA ESTAN ESTAO ESTARA ESTARAN ESTARAO SE ENCUENTRA ENCUENTRAN PERMANECE PERMANECEN PERMANECERA PERMANECERAN PERMANECERAO QUEDA TEMPORALMENTE TEMPORARIAMENTE TEMPO TEMPORARILY TEMPORARY CURRENTLY NOW PARALLEL BOTH ALSO GA GENERAL AVIATION CARGO MIL TERMINAL')
/** Short words that could pass for the name of a taxiway. */
const NOT_NAMES = words('AD AT BY DO FM IF IN IS NO OF ON OR TO UP VIA WI WO AND BTN DUE EXC THE FOR NOT LGT WIP CLSD OPN ALL ARE NR CL')

const isRunway = (w = '') => /^\d{2}[LRCW]?(\/\d{2}[LRCW]?)?$/.test(w) && parseInt(w, 10) > 0 && parseInt(w, 10) <= 36
const isStand = (w = '') => /^[A-Z]{0,3}\d{1,4}[A-Z]{0,2}$/.test(w) && !/^\d{2,}(?:M|FT|KG|KT|T|MIN|HR|Z)$/.test(w)
const isNumbered = (w = '') => /^[A-Z]{1,4}\d{1,3}[A-Z]?$/.test(w)
/** `sure`: it comes right after TWY, or in a list with commas. */
const isTaxiway = (w = '', sure = false) => isNumbered(w) || (/^[A-Z]{1,2}$/.test(w) && !NOT_NAMES.has(w) && (sure || /^[A-DF-MP-RT-VX-Z]$/.test(w)))

/** A stand that is only a letter, as in "STANDS 1, 2, D AND E": it stands alone between commas, or at the end. */
const isLetter = (all: string[], i: number) => /^[A-Z]$/.test(all[i] ?? '') && (!all[i + 1] || JOIN.has(all[i + 1]))

/** '5' to '8' is 5, 6, 7 and 8, 'A1' to 'A3' or to '3' is A1, A2 and A3, and '13A' to '15A' is 13A, 14A and 15A. Null when that makes no sense. */
function series(from: string, to: string): string[] | null {
  const a = /^([A-Z]*)(\d+)([A-Z]?)$/.exec(from), b = /^([A-Z]*)(\d+)([A-Z]?)$/.exec(to)
  if (!a || !b || (b[1] && a[1] !== b[1]) || (a[3] && a[3] !== b[3])) return null
  const first = Number(a[2]), count = Number(b[2]) - first + 1
  if (count < 2 || count > 40) return null
  const all = Array.from({ length: count }, (_, i) => a[1] + String(first + i).padStart(a[2].length, '0') + a[3])
  return b[3] === a[3] ? all : [...all, a[1] + b[2] + b[3]]
}

/** The names after RWY, TWY or STAND. `unclear`: there is a range that cannot be told, as 'A' to 'C'. */
function namesAt(kind: Kind, all: string[], start: number): { names: string[]; next: number; unclear: boolean } {
  const is = (w: string | undefined, sure: boolean) => (kind === 'runway' ? isRunway(w) : kind === 'stand' ? isStand(w) : isTaxiway(w, sure))
  const names: string[] = []
  let i = start + Number(kind === 'stand' && all[start] === 'FM' && isStand(all[start + 1]) && UP_TO.has(all[start + 2])), unclear = false
  if (!is(all[i], true) && !(kind === 'taxiway' && /^\d{1,2}$/.test(all[i] ?? '')) && !(kind === 'stand' && isLetter(all, i))) return { names, next: i, unclear }
  names.push(all[i++])
  while (i < all.length) {
    const last = names[names.length - 1]
    let j = i
    while (JOIN.has(all[j])) j++
    if (j > i && all[j] !== 'H24' && (is(all[j], true) || (kind === 'stand' && isLetter(all, j)))) { names.push(all[j]); i = j + 1; continue }
    if (UP_TO.has(all[i]) && kind !== 'runway' && is(all[i + 1], all[i] !== 'A')) {
      const more = series(last, all[i + 1])
      // "K11 - K12 - K22" is a list, and no range would be written like that.
      if (all[i] === '-' && (all[i + 2] === '-' || all[i - 2] === '-')) names.push(all[i + 1])
      else if (more) names.push(...more.slice(1))
      else if (all[i] === 'A') break
      else unclear = true
      i += 2
      continue
    }
    // Lists without commas: "STANDS 1 2 3", "TWY L1 L2 L3".
    if (kind !== 'runway' && all[i] !== 'H24' && is(all[i], false)) { names.push(all[i++]); continue }
    break
  }
  return { names, next: i, unclear }
}

/** One place, used to say where another is: "TWY B", "THR 15", "INT WITH RWY 10/28", "THE APN". */
function referenceIn(given: string[], bare = true): Reference | null {
  const all = given.filter((w, i) => !LINKS.has(w) && !(w === 'APN' && KINDS[given[i + 1]]) && w !== 'INT' && !(w === 'A' && given[i - 1] !== 'TWY' && given.length > 1)), [first, second, third] = all
  if (!first || all.some((w) => w === 'STAND' || SIDES.has(w) && w !== first && w !== second || /^\d+M$/.test(w))) return null
  if (first === 'THR') return { kind: 'threshold', name: (isRunway(second) ? second : isRunway(third) ? third : '') }
  if (first === 'APN') return { kind: 'apron', name: '' }
  if (first === 'RWY') return isRunway(second) ? { kind: 'runway', name: second } : { kind: 'runway', name: '' }
  if (first === 'TWY') return isTaxiway(second, true) || /^\d{1,2}$/.test(second ?? '') ? { kind: 'taxiway', name: second } : null
  if (!bare || all.length > 1) return null
  return isRunway(first) ? { kind: 'runway', name: first } : isTaxiway(first, true) ? { kind: 'taxiway', name: first } : null
}

/** Is there a RWY, a TWY or so, after nothing but words that tell which apron or terminal it is? */
const ahead = (all: string[], i: number) => KINDS[all[i]] !== undefined || (/^[A-Z\d]$/.test(all[i] ?? '') && KINDS[all[i + 1]] !== undefined)

/** Goes past one place, as in "N OF TWY B" after OF. */
function past(all: string[], start: number): number {
  let i = start
  while (LINKS.has(all[i]) || all[i] === 'INT' || all[i] === 'THR' || ((APRONS.has(all[i]) || all[i] === 'A' || all[i] === 'E' || (all[i] === 'APN' && KINDS[all[i + 1]])) && ahead(all, i + 1))) i++
  if (KINDS[all[i]]) {
    const kind = KINDS[all[i++]], { next } = namesAt(kind, all.slice(0, i + 1), i)
    // "ABM STAND 11 AND STAND 12" is one place, next to two stands.
    if (kind !== 'stand') return next
    if (UP_TO.has(all[next]) && isStand(all[next + 1])) return next + 2
    return all[next] === 'AND' && all[next + 1] === 'STAND' ? namesAt(kind, all.slice(0, next + 3), next + 2).next : next
  }
  return isRunway(all[i]) || isTaxiway(all[i], true) || isStand(all[i]) ? i + 1 : i
}

/** "BTN a AND b" or "FM a TO b", from the word after BTN or FM. Null when it is not about places, as "FM 0800 TO 1200". */
function stretchAt(all: string[], start: number, ends: Set<string>, bare: boolean): { between: Between; next: number } | null {
  let middle = -1
  for (let i = start + 1; i < Math.min(all.length, start + 12); i++) {
    if (all[i] === '(' ) { while (i < all.length && all[i] !== ')') i++; continue }
    if (ends.has(all[i]) && !(all[i] === 'TO' && SIDES.has(all[i - 1]))) { middle = i; break }
  }
  if (middle < 0) return null
  const open = (from: number, to: number) => { const out: string[] = []; for (let i = from, deep = 0; i < to; i++) { if (all[i] === '(') deep++; if (!deep) out.push(all[i]); if (all[i] === ')') deep-- } return out }
  const first = open(start, middle)
  let next = middle + 1
  const a = referenceIn(first, bare || isNumbered(first[0]))
  while (LINKS.has(all[next]) || all[next] === 'INT' || /^\d+M$/.test(all[next] ?? '') || (SIDES.has(all[next]) && LINKS.has(all[next + 1]))) next++
  const from = next
  next = past(all, next)
  const b = referenceIn(all.slice(from, next), bare || isNumbered(all[from]))
  if (!bare && !a && !b && !first.some((w) => KINDS[w] || w === 'THR' || w === 'INT' || w === 'HOLD')) return null
  const plain = !/^\d+M$/.test(all[middle + 1] ?? '') && !(SIDES.has(all[middle + 1]) && LINKS.has(all[middle + 2]))
  return { between: a && b && plain ? [a, b] : UNKNOWN, next }
}

/** The places of a sentence, up to the word that closes them. `bare`: nothing but those places is there, so "TWY A" counts and "LGT ON TWY A" does not. */
function placesIn(all: string[]): { places: Place[]; bare: boolean } {
  let places: Place[] = [], group = 0, partly = false, everywhere = false, loose = false, when = false, other = ''
  const spare: Place[] = []
  const own = () => { const last = places[places.length - 1]; return last ? places.filter((p) => p.group === last.group) : [] }
  const limit = (where: Place[], between: Between) => { for (const p of where) if (!p.between || p.between === UNKNOWN) p.between = between }
  for (let i = 0; i < all.length;) {
    const word = all[i], inside = all.slice(0, i).lastIndexOf('(') > all.slice(0, i).lastIndexOf(')')
    const target = inside ? places.slice(-1) : own()
    // These are fine, and the ones before too.
    if (word === 'OPN' || word === 'AVBL') { places = []; partly = loose = when = false; i++; continue }
    if (WHEN.has(word)) { when = true; i++; continue }
    if (word === ',' && when) { when = false; places = []; i++; continue }
    if (word === 'EXC') { i = past(all, i + 1); continue }
    if (word === 'BTN' && target.length) {
      const s = stretchAt(all, i + 1, words('AND TO UNTIL THRU -'), true)
      limit(target, s?.between ?? UNKNOWN)
      i = s?.next ?? i + 1
      continue
    }
    if (word === 'FM' && target.length) {
      const s = stretchAt(all, i + 1, words('TO UNTIL THRU'), false)
      if (s) { limit(target, s.between); i = s.next; continue }
    }
    if ((SIDES.has(word) && (LINKS.has(all[i + 1]) || (all[i + 1] === 'SIDE' && LINKS.has(all[i + 2])))) || BESIDE.has(word)) {
      const next = past(all, i + 1 + Number(all[i + 1] === 'SIDE'))
      if (word === 'INT' && !target.length) {
        // "INT OF TWY A AND TWY B": where the two meet.
        const at = all.slice(i + 1).findIndex((w) => KINDS[w])
        if (at >= 0) { partly = true; i += at + 1; const { names, next: end } = namesAt(KINDS[all[i]], all, i + 1); if (names[0]) places.push({ kind: KINDS[all[i]], name: names[0], group: ++group, between: UNKNOWN }); partly = false; i = end; while (JOIN.has(all[i]) || LINKS.has(all[i]) || all[i] === '/') i++; if (names.length < 2) i = past(all, i); continue }
      }
      if (target.length && (next > i + 1 || word !== 'AT')) limit(target, UNKNOWN)
      i = Math.max(next, i + 1)
      continue
    }
    // "TWY INT WITH RWY 16/34 NORTH TWY B8" tells where.
    if (SIDES.has(word) && target.length && KINDS[all[i + 1]] && !JOIN.has(all[i - 1]) && all[i - 1] !== '(') { limit(target, UNKNOWN); i = past(all, i + 1); continue }
    if (PORTIONS.has(word) || (SIDES.has(word) && PORTIONS.has(all[i + 1]))) {
      if (/^PAR(?:TIALLY|TLY|CIALMENTE|CIAL)$/.test(word)) everywhere = true
      else if (target.length && !LINKS.has(all[i + 1] === 'OF' || all[i + 1] === 'DE' || all[i + 1] === 'DA' || all[i + 1] === 'DO' ? all[i + 1] : '')) limit(target, UNKNOWN)
      else partly = true
      i++
      continue
    }
    if (/^\d{2,4}M$/.test(word)) {
      const which = all[i - 1], [only] = target
      if (only && only.kind === 'runway' && !only.name.includes('/') && (which === 'FST' || which === 'LAST')) { only.part = { direction: only.name, which: which === 'FST' ? 'first' : 'last', metres: parseInt(word, 10) } }
      else if (target.length) limit(target, UNKNOWN)
      i++
      continue
    }
    // The list goes on after what was said about one of them: "TWY A (BTN B AND C), D, E (BTN F AND G)".
    const last = places[places.length - 1]
    if (!inside && last && JOIN.has(word) && all[i - 1] === ')') {
      let j = i
      while (JOIN.has(all[j])) j++
      const { names, next } = namesAt(last.kind, all, j)
      for (const name of names) places.push({ kind: last.kind, name, group: last.group })
      if (names.length) { i = next; continue }
    }
    // "RWY 14R/32L OPN AND 14L/32R CLSD".
    if (isRunway(word) && word.includes('/') && (JOIN.has(all[i - 1]) || !i)) { places.push({ kind: 'runway', name: word, group: ++group }); i++; continue }
    const kind = KINDS[word]
    if (kind) {
      const before = all[i - 1] ?? '', away = TOWARDS.has(before) && !PORTIONS.has(all[i - 2] ?? '') && !(before === 'OF' && /^(?:ALL|CLOSURE)$/.test(all[i - 2] ?? '')), into = away ? spare : places
      // "HOLDING POINT RWY 10" is on a taxiway, and "ACCESS TO RWY 10 VIA TWY C" closes only the way there.
      if (kind === 'runway' && ((/^(?:POINT|POSITION|PSN)$/.test(before) && /^HOLD/.test(all[i - 2] ?? '')) || (before === 'TO' && all[i - 2] === 'ACCESS'))) { i = Math.max(namesAt(kind, all, i + 1).next, i + 1); continue }
      const { names, next, unclear } = kind === 'aerodrome' || kind === 'apron' ? { names: [], next: i + 1, unclear: false } : namesAt(kind, all, i + 1)
      group++
      let end = next
      if (names.length) for (const name of names) into.push({ kind, name, group, ...((partly || unclear) && { between: UNKNOWN }) })
      else if (kind === 'apron') {
        const name = /^(?:[A-Z]{1,2}|\d{1,3}[A-Z]?|[A-Z]\d{1,2})$/.test(all[end] ?? '') && !NOT_NAMES.has(all[end]) && !LINKS.has(all[end]) || /^(?:PRINCIPAL|CENTRAL|NORTE|SUL|SUR|LESTE|ESTE|OESTE|MAIN)$/.test(all[end] ?? '') ? all[end++] : APRONS.has(before) ? before : ''
        // "Apron 2, stand 51" and "commercial apron, stands 3 and 4" are where the stand is.
        let on = end + Number(WHOSE.has(all[end]))
        while (all[on] === ',' || all[on] === '-' || LINKS.has(all[on])) on++
        if (all[on] === 'STAND') { i = on; continue }
        into.push({ kind, name, group, joined: !before || JOIN.has(before), ...(partly && { between: UNKNOWN }) })
      } else into.push({ kind, name: kind === 'taxiway' || kind === 'stand' ? '?' : '', group, ...(partly && { between: UNKNOWN }) })
      if (kind === 'aerodrome' && /^[A-Z]{4}$/.test(all[end] ?? '') && !KINDS[all[end]]) end++
      if (other && !QUIET.has(other)) loose = true
      partly = false
      i = end
      continue
    }
    // A place beside the one named, as "RWY 10/28 STRIP".
    if (ATTACHED.has(word) && target.length && !inside) limit(target, UNKNOWN)
    // The north side of it, or a taxiway of its own? "TWY A N" does not say.
    if (SIDES.has(word) && target.length && all[i - 1] === target[target.length - 1].name) limit(target, UNKNOWN)
    if (word === ',' || word === ':') other = ''
    else if (!QUIET.has(word) && !SIDES.has(word) && !LINKS.has(word)) { other = word; if (places.length && !inside && !ATTACHED.has(word)) loose = true }
    i++
  }
  if (when) return { places: [], bare: false }
  // "Painting on TWY B, TWY CLSD" has the name before.
  const said = spare.filter((p) => p.name && p.name !== '?' && p.kind === places[0]?.kind)
  if (!places.length || (said.length && places.every((p) => p.kind === said[0].kind && (!p.name || p.name === '?') && p.kind !== 'apron'))) { places = places.length ? said : spare; loose = true }
  if (everywhere) limit(places, UNKNOWN)
  // "The south runway (RWY 07R/25L)" is one, and not two.
  const named = places.filter((p) => (p.name && p.name !== '?') || (p.kind === 'apron' && p.joined))
  return { places: named.length ? named : places.slice(-1), bare: !loose }
}
/** Whose apron it is. Not a name that a map has. */
const WHOSE = words('COMERCIAL COMMERCIAL INTERNACIONAL INTERNATIONAL DOMESTICO DOMESTICA DOMESTIC NACIONAL INDUSTRIAL MILITAR')
const APRONS = words('MAIN NORTH SOUTH EAST WEST GA CARGO MIL HANGAR N S E W NE NW SE SW TERMINAL REMOTE CENTRAL')

/** After CLSD: is it closed to everybody, or only for some? */
function restriction(after: string): Pick<Closure, 'taxiable' | 'limited'> {
  const t = after.replace(/^[ ,]+/, '').trim().replace(/^(?:ONLY|SOLO|SOLAMENTE|UNICAMENTE|SOMENTE|APENAS) /, '')
  const landing = /\b(?:LDG|LDGS|POUSOS?|LANDINGS?|ARR|ARRIVALS?)\b/, takeoff = /\b(?:TKOF|TKOFF|TAKE-?OFFS?|DECOLAGE[MN]S?|DEP|DEPARTURES?)\b|\bTAKE OFF/
  // "CLSD WHEN RWY 09/27 IN USE" and "CLSD DRG TOWING" are not closed all the time. But "DRG 0200-0500" are hours.
  if (/^(?:WHEN|WHENEVER|WHILE|IF|ONCE|DURING|DRG|QUANDO|DURANTE) (?!(?:THE |O |A )?(?:\d+|MON|TUE|WED|THU|FRI|SAT|SUN|SEG|TER|QUA|QUI|SEX|SAB|DOM|\d{4}-\d{4}|DLY|DAILY|DAY|NIGHT|NGT|H[NJ]|PERIOD|WIP|WORKS?|MAINT|OBRAS?)\b)/.test(t)) return { limited: true }
  // "Closed for maintenance" gives the reason, "closed to all traffic" is everybody.
  if (/^(?:FOR|TO|PARA|P\/) (?:ALL|ANY|TODOS?|TODAS?|(?:OPS|OPERATIONS?)(?! (?:IFR|VFR))|USE|TFC|TRAFFIC|TRAFEGO|TRAFICO|WIP|WORKS?|TRABAJOS?|MAINT|MNT|MAINTENANCE|MANUTENCAO|MANTENIMIENTO|REPARACION(?:ES)?|OBRAS?|SER|SERVICOS?|INSPECTION|INSPECAO|CONSTRUCTION|REPAIRS?|RESURFACING|REPAVING|ESSENTIAL|ROUTINE|SCHEDULED|SNOW|SN|ACFT OPS|AIRCRAFT OPERATIONS)\b/.test(t)) return {}
  if (/^[^.]*\bEXC (?:(?:FOR|PARA) )?(?:TWY )?(?:XNG|CROSSINGS?|INT|CRUZAMENTOS?|TAX|TAXI|TAXIING)\b/.test(t)) return { taxiable: true }
  const scope = /^(?:FOR|TO|PARA|P\/)? ?([^.]*?)(?= DUE | EXC |\.|$)/.exec(t)?.[1] ?? ''
  if (/^(?:FOR|TO|PARA|P\/)? ?(?:ACFT |ALL )?(?:LDG|LDGS|POUSOS?|LANDINGS?|ARR|TKOF|TKOFF|TAKE|DECOLAGE|DEP)/.test(scope)) return landing.test(scope) && takeoff.test(scope) ? { taxiable: true } : { limited: true }
  // Open to a few is closed to the others: "EXC ACFT WITH PRIOR PERMISSION". But "EXC ACFT CODE A" may be half of them.
  if (/^EXC (?:ACFT|AERONAVE|AIRCRAFT)\b(?!.*\b(?:PERMISSION|PPR|EMERG|EMERGENCY|MEDEVAC|HOSP|STATE|TOW|TOWED|TOWING|BASED)\b)/.test(t)) return { limited: true }
  return /^(?:FOR|TO|PARA|P\/) /.test(t) || /^(?:IFR|VFR|ACFT|WINGSPAN|NGT)\b/.test(t) ? { limited: true } : {}
}

const split = (text: string): string[] => text.match(/\d+\.\d+|[A-Z0-9]+(?:\/[A-Z0-9]+)*|[(),:+-]/g) ?? []

/** Where it is closed, when that comes after: "TWY C CLSD BTN TWY B AND RWY 15/33", "TWY L CLSD S OF TWY B". */
function whereAfter(after: string): Between | undefined {
  const all = split(after.replace(/ EXC .*/, '')), at = all.indexOf('BTN'), due = all.indexOf('DUE'), end = due < 0 ? all.length : due
  if (at >= 0 && !all.slice(0, at).some((w) => KINDS[w])) return stretchAt(all, at + 1, words('AND TO UNTIL THRU -'), true)?.between ?? UNKNOWN
  const fm = all.indexOf('FM')
  if (fm >= 0 && fm < end) { const s = stretchAt(all, fm + 1, words('TO UNTIL THRU'), false); if (s) return s.between }
  for (let i = 0; i < end; i++) {
    const side = SIDES.has(all[i]) && (LINKS.has(all[i + 1]) || PORTIONS.has(all[i + 1])), beside = BESIDE.has(all[i]) && past(all, i + 1) > i + 1
    if (side || beside || (PORTIONS.has(all[i]) && i < 2) || ((all[i] === 'FST' || all[i] === 'LAST') && /^\d/.test(all[i + 1] ?? ''))) return UNKNOWN
  }
  return undefined
}

/** "BTN TWY B AND TWY C", anywhere in a sentence. Nothing when it is not clear which places those are. */
export function stretchOf(sentence: string): Between | undefined {
  const all = split(sentence), at = all.indexOf('BTN'), between = at < 0 ? undefined : stretchAt(all, at + 1, words('AND TO UNTIL THRU -'), true)?.between
  return between === UNKNOWN ? undefined : between
}

/** How many words say where, right after CLSD: "BTN TWY B AND TWY C". */
function whereLength(all: string[]): number {
  const s = all[0] === 'BTN' ? stretchAt(all, 1, words('AND TO UNTIL THRU -'), true) : all[0] === 'FM' ? stretchAt(all, 1, words('TO UNTIL THRU'), false) : null
  return s?.next ?? 0
}

export function readClosures(text: string): Closure[] {
  const found: Closure[] = []
  const put = (places: Place[], after: string) => {
    const where = whereAfter(after), how = restriction(after)
    for (const { kind, name, part, ...of } of places) {
      // "TWY A BTN TWY B AND A HLDG" ends at a place on TWY A itself.
      const own = (b?: Between) => (kind === 'taxiway' && b?.some((r) => r.kind === kind && r.name === name) ? UNKNOWN : b)
      const between = own(of.between), limits = between ?? own(where) ?? (name === '?' ? UNKNOWN : undefined), same = found.some((c) => c.kind === kind && c.name === name && JSON.stringify(c.between ?? null) === JSON.stringify(part ? null : limits ?? null) && !c.part && !part)
      if (!same) found.push({ kind, name, ...(part ? { part } : limits && { between: limits }), ...how })
    }
  }
  // Remarks explain the closure, they do not add one. References to other documents have names that look like places.
  const body = normalize(text).split(/ (?:RMKS?|REMARKS?|OBSERVACAO|OBSERVACOES|OBSERVACION(?:ES)?|OBS)\b/)[0]
    .replace(/\b(?:REF|REFER|SEE|VIDE) (?:TO )?(?:AIP|AIRAC|SUPP?|NOTAM|ENR|AD 2|AIC|METHOD|SNOWTAM|SUPLEMENTO)\b.*?(?=[.,:;)]|$| (?:RWY|TWY|STAND|APN|INT|THE CLOSURE)\b)/g, ' ')
  // "The following are closed: …" has them all after it.
  const colon = /^([^.;]*?) CLSD\b([^.:;]*):(.*)$/.exec(body), names = / (RWY|TWY|STAND|APN)$/.exec(colon?.[1] ?? '')
  // "TWY CLSD: A, B AND C" says the word only before.
  if (colon && names && !/\b(?:RWY|TWY|STAND|APN|INT)\b/.test(colon[3])) colon[3] = `${names[0]}${colon[3]}`
  const list = colon ?? /^([^.;]*?\b(?:FLW|FOLLOWING)\b[^.;]*?) CLSD\b([^.;]*?)( (?:RWY|TWY|STAND|APN|INT) .*)$/.exec(body) ?? /^([^.;]*?) CLSD\b([^.;]*?\b(?:BELOW|FLW|FOLLOWING|FOLLOWS))\b(.*)$/.exec(body)
  if (list && !/ CLSD\b/.test(list[1]) && !placesIn(split(list[1])).places.some((p) => p.name && p.name !== '?') && /\b(?:RWY|TWY|STAND|APN)\b/.test(list[3])) {
    const rest = list[3].split(/ (?:CLSD|NAVBL|AVBL|OPN)\b/)[0], { places } = placesIn(split(rest.replace(/[.;]/g, ',')))
    if (places.some((p) => p.name && p.name !== '?')) { put(places, list[2]); return found }
  }
  // A dot inside a number is not the end of a sentence.
  for (const sentence of body.split(/\.(?=\s|$)|;/)) {
    // "RWY 10/28 CLSD AND TWY A CLSD" has two, and each one owns the words before it.
    const pieces = ` ${sentence.trim()} `.split(/ (CLSD|NAVBL|BLOCKED)(?=[ ,:)])/)
    for (let i = 0; i + 2 < pieces.length; i += 2) {
      const before = pieces[i], closing = pieces[i + 1], after = pieces[i + 2], last = i + 4 >= pieces.length
      if (/\b(?:NOT|NAO|NO LONGER)$/.test(before)) continue
      // "TWY A CLSD BTN TWY B AND TWY C STAND 5 CLSD": the stretch belongs to TWY A.
      const all = split(before), next = split(after), { places, bare } = placesIn(i ? all.slice(whereLength(all)) : all), named = places.filter((p) => p.name !== '?')
      // "TWY A LGT NAVBL" is about the lights, and one direction of a runway may be out of use while the other is fine.
      if (closing !== 'CLSD' && (!bare || !named.length || named.some((p) => p.kind === 'aerodrome' || (p.kind === 'runway' && !p.part && !p.name.includes('/'))))) continue
      if (places.length) put(places, last ? after : next.slice(0, whereLength(next)).join(' ') || after.replace(/ (?:RWY|TWY|STAND|APN|AD) .*/, ''))
      // "CLSD RWY 10/28".
      else if (closing === 'CLSD' && last && /^ (?:PORTION OF )?(?:RWY|TWY|STAND|APN|AD) /.test(after)) put(placesIn(split(after.split(/ (?:DUE|FOR|PARA|EXC) /)[0])).places, / (?:FOR|PARA|EXC) .*/.exec(after)?.[0] ?? '')
    }
  }
  const blocking = /\b(?:BLOCKING|OBSTRUCTING|BLOQUEANDO|OBSTRUINDO|OBSTRUYENDO) (?:(?:AS?|OS?|THE) )?((?:RWY|TWY|STAND|APN)\b[^.;]*)/.exec(body)
  if (blocking && !found.length) put(placesIn(split(blocking[1])).places, '')
  // "Rubber removal on RWY 09/27, runway closed": the one with a name says it better.
  return found.filter((c) => c.name || !found.some((o) => o.kind === c.kind && o.name && o.name !== '?'))
}

/** Hours written in the text instead of in item D: "CLSD DLY 0200-0800", "EXC MON WED 1400-1600", "CLSD SS-SR". */
export function hoursInText(text: string): { when: 'only' | 'except'; schedule: string } | null {
  const body = inEnglish(normalize(text).split(' RMK')[0]).replace(/ EXC (?:DE|DAS|DOS|AOS|ON|NOS|NAS) /g, ' EXC ')
  const day = '(?:MON|TUE|WED|THU|FRI|SAT|SUN|SEG|TER|QUA|QUI|SEX|SAB|DOM)', days = `(?:DLY|${day}\\b)`
  const find = (t: string, between: string, hours = '\\d{4}-\\d{4}') => new RegExp(` (?:CLSD|NAVBL|BLOCKED)\\b${between} (EXC )?((?:${days}[A-Z\\d ,-]*?)?\\b${hours}(?: ${hours})*)(?=[ .,;]|$)`).exec(t)
  // "De 0300 a 0800" and "from 03:00 to 08:00", in the same sentence.
  const hour = '((?:[01]\\d|2[0-4])[0-5]\\d|(?:SR|SS|BCMT|ECET)(?:[PM]\\d{1,3})?)(?:Z| ?UTC)?', range = new RegExp(`(?: (?:FM|DE|DAS|DO|BTN))?(?: (?:AS|LAS))? ${hour} ?(?:-|A|AS|AO|TO|UNTIL|Y|E|AND)(?: (?:AS|LAS|O))? ?${hour}(?=[ .,;]|$)`, 'g')
  const spoken = (t: string) => t.replace(/\b(\d\d):(\d\d)\b/g, '$1$2').replace(range, ' $1-$2')
  // The sun counts only right after CLSD, or after the reason: HN and SS are also taxiways, and the lights of other places have hours too.
  const sun = find(spoken(sunWords(body)), `(?: DUE(?: (?!(?:DLY|EXC|BTN|FM|AND|RWY|TWY|STAND|APN|AD|${day})\\b)[A-Z]+){1,6}?)?(?: (?:ONLY|DURING|DRG|DURANTE|PERIODO|HORARIO|HR|NO|O|DO|DE))*`, `${TIME}-${TIME}`)
  const m = (sun && /[A-Z]-|-[A-Z]/.test(sun[2]) ? sun : null) ?? find(body, '.*?') ?? find(spoken(body), '[^.;]*?')
  return m && { when: m[1] ? 'except' : 'only', schedule: m[2] }
}
