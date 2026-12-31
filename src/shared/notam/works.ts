// Works, cranes and things in the way: what a notice says about them, and what stands there.
import type { ObjectKind, Point, Reference, Site } from '../types.ts'
import { normalize, readClosures } from './closures.ts'

const WORKS = /\b(?:WIP|WORKS? IN PROGRESS|OBRAS?|CONSTRUCTION|CONSTRUCAO)\b/
/** Reasons that bring machines to a closed pavement. A hole or an inspection does not. */
const REPAIRS = /\b(?:MAINT|MNT|MAINTENANCE|MANUTENCAO|REPAIRS?|REPAROS?|RESURFACING|REPAVING|REHABILITATION|RECAPEAMENTO|PAVIMENTACAO|REFORMA|WORKS)\b/
const CRANE = /\b(?:CRANES?|GUINDASTES?|GRUAS?)\b/
const GONE = /\b(?:REMOVED|WITHDRAWN|DISMANTLED|COMPLETED|CONCLUID[AO]S?|RETIRAD[AO]S?|REMOVID[AO]S?|DESMONTAD[AO]S?)\b/
const plain = (text: string) => text.toUpperCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '')

export const hasWorks = (text: string) => { const t = plain(text); return (WORKS.test(t) || REPAIRS.test(t)) && !GONE.test(t) }

/** Positions to the second: 232614S0462830W, 23 26 14.5S 046 28 30W, S232614 W0462830. To the minute is a kilometre off, and is left out. */
export function readPositions(text: string): Point[] {
  const number = (digits: string) => `(\\d{${digits}})[ °º]?([0-5]\\d)[ '’′]?([0-5]\\d(?:[.,]\\d+)?)["”″'’]*`
  const forms: [RegExp, number[]][] = [
    [new RegExp(`(?<![\\d.])${number('2')} ?([NS])[ ,/-]*${number('3')} ?([EW])\\b`, 'g'), [1, 2, 3, 4, 5, 6, 7, 8]],
    [new RegExp(`\\b([NS]) ?${number('2')}[ ,/-]*([EW]) ?${number('3')}(?!\\d)`, 'g'), [2, 3, 4, 1, 6, 7, 8, 5]],
  ]
  const found: Point[] = []
  for (const [form, [a, b, c, ns, d, e, f, ew]] of forms) {
    for (const m of plain(text).matchAll(form)) {
      const angle = (i: number, j: number, k: number) => Number(m[i]) + Number(m[j]) / 60 + Number(m[k].replace(',', '.')) / 3600
      const at = { lat: angle(a, b, c) * (m[ns] === 'S' ? -1 : 1), lon: angle(d, e, f) * (m[ew] === 'W' ? -1 : 1) }
      if (Math.abs(at.lat) <= 90 && Math.abs(at.lon) <= 180) found.push(at)
    }
  }
  return found
}

const MACHINE = '(?:ACFT|AIRCRAFT|AEROPLANE|AIRPLANE|HELICOPTER|VEHICLE|AERONAVES?|AVIAO|HELICOPTERO|VEICULO)'
/** An aircraft that cannot leave by itself. */
const STRANDED = new RegExp(`\\b(?:(?:DISABLED|STRANDED|STUCK|IMMOBILI[SZ]ED|CRASHED|DAMAGED|BROKEN DOWN) ${MACHINE}|${MACHINE} (?:IS |ESTA )?(?:DISABLED|STRANDED|STUCK|IMMOBILI[SZ]ED|CRASHED|BROKEN DOWN|ACIDENTAD[AO]|AVARIAD[AO]|DANIFICAD[AO]|INOPERANTE|IMOBILIZAD[AO]|ATOLAD[AO]|ENGUICAD[AO]|SINISTRAD[AO]|EM PANE)|${MACHINE} (?:PARKED|STOPPED|PARAD[AO]|ESTACIONAD[AO]) (?:ON|NA|NO) (?:THE )?(?:TWY|TAXIWAY|RWY|RUNWAY|PISTA))\\b`)
/** Small things on the pavement. An obstacle beside the airport is a mast or a building, and does not count. */
const HAZARD = /\b(?:POT ?HOLES?|HOLES?|SINK ?HOLES?|BURACOS?|CRATERAS?|DEBRIS|DETRITOS|STANDING WATER|FLOOD(?:ED|ING)|ALAGAD[AO]S?|ALAGAMENTO|POCAS? D(?:E |['’])?AGUA|(?:OIL|FUEL|HYDRAULIC FLUID) SPILL(?:AGE)?|(?:DERRAMAMENTO|VAZAMENTO) DE \w+|(?:OBST|OBSTACLES?|OBSTACULOS?|OBJECTS?|OBJETOS?) (?:ON|NA|NO) (?:THE )?(?:TWY|TAXIWAY|RWY|RUNWAY|PISTA|APN|APRON|PATIO))\b/
const HOLE = /\b(?:(?:POT|SINK)? ?HOLES?|BURACOS?|CRATERAS?)\b/
const BLOCKS = /\b(?:BLOCK(?:ED|ING|S)|BLKD|OBSTRUCTING|BLOQUEAD[AO]S?|BLOQUEANDO|OBSTRUID[AO]S?|OBSTRUINDO)\b/

/** Where two of them meet: "INT TWY A AND TWY B", "TWY A AT INT RWY 10/28", "TWY A ABM TWY C". */
function readMeeting(text: string): [Reference, Reference] | undefined {
  const RWY = '(\\d{2}[LRC]?(?:/\\d{2}[LRC]?)?)', TWY = '([A-Z]{1,2}\\d{0,2})', place = `(?:RWY ${RWY}|TWY ${TWY})(?![A-Z\\d])`, end = '(?![\\w/])'
  const crossing = '(?:INT|INTXN|INTERSECTION|JUNCTION|CRUZAMENTO|INTERSEC?CAO|JUNCAO)', link = '(?: (?:OF|WITH|COM|DAS?|DOS?|DE|AS?|O|THE|BTN))*'
  const t = normalize(text)
  const m = new RegExp(` ${crossing}${link} ${place}(?: ?/ ?| (?:AND|WITH|COM|E|X)${link} )(?:RWY ${RWY}|(?:TWY )?${TWY})${end}`).exec(t)
    ?? new RegExp(` ${place}(?:(?!RWY|TWY)[^.;]){0,60}? (?:${crossing}|ABM|ABEAM|AT|ALTURA)${link} ${place}${end}`).exec(t)
  if (!m) return undefined
  const one = (rwy?: string, twy?: string): Reference => (rwy ? { kind: 'runway', name: rwy } : { kind: 'taxiway', name: twy! })
  return [one(m[1], m[2]), one(m[3], m[4])]
}

/** Something in the way. Where people already work on it, the work site shows it. */
function readBlocked(text: string): Site[] {
  const t = plain(text), wide = STRANDED.test(t)
  if (GONE.test(t) || hasWorks(text) || (!wide && !HAZARD.test(t))) return []
  const places = readPositions(t), meets = readMeeting(text), stand = / (?:ON|AT|IN|NO|NA|EM) (?:THE )?STAND ([A-Z]{0,2}\d{1,3}[A-Z]?)(?!\w)/.exec(normalize(text))?.[1]
  const more = { ...(wide && { wide }), ...(BLOCKS.test(t) && { shut: true }), ...(!wide && HOLE.test(t) && { hole: true }) }
  if (places.length) return [{ kind: 'blocked', at: middleOf(places), ...more }]
  // The cones at a closed stand already say it.
  if (!meets && !stand && readClosures(text).some((c) => c.kind === 'stand')) return []
  return [{ kind: 'blocked', at: null, ...(meets ? { meets } : stand && { stand }), ...more }]
}

const middleOf = (places: Point[]): Point => {
  const mean = (of: (p: Point) => number) => places.reduce((sum, p) => sum + of(p), 0) / places.length
  return { lat: mean((p) => p.lat), lon: mean((p) => p.lon) }
}

/** Cranes, works that close nothing, and things in the way. A place the notice does not give is null. */
export function readSites(text: string): Site[] {
  const t = plain(text), kind = CRANE.test(t) ? 'crane' : WORKS.test(t) && !readClosures(text).length ? 'works' : null
  if (!kind) return readBlocked(text)
  if (GONE.test(t)) return []
  const places = readPositions(t)
  if (!places.length) return [{ kind, at: null }]
  // The corners of an area are not one crane each.
  if (/\b(?:AREA|BOUNDED|POLYGON|POLIGONO|DELIMITAD[AO]|LIMITAD[AO])\b/.test(t) || kind === 'works') return [{ kind, at: middleOf(places) }]
  return places.map((at) => ({ kind, at }))
}

/** Metres each model takes ahead of its origin, behind it, and to each side. Measured on the models. */
export const SIZE: Record<ObjectKind, { front: number; back: number; side: number }> = {
  'runway-x': { front: 1.25, back: 3.2, side: 2.6 }, barrier: { front: 0.45, back: 0.45, side: 1.55 }, cone: { front: 0.25, back: 0.25, side: 0.25 }, fence: { front: 0.4, back: 0.4, side: 1.8 },
  excavator: { front: 5.9, back: 2.85, side: 1.7 }, roller: { front: 2.55, back: 2.85, side: 1.25 }, 'dump-truck': { front: 3.9, back: 4.4, side: 1.6 }, crane: { front: 12.4, back: 5.7, side: 3.6 },
  'light-tower': { front: 1.25, back: 2.75, side: 1.6 }, pickup: { front: 2.85, back: 2.85, side: 1.15 }, workers: { front: 0.75, back: 0.45, side: 1.1 },
  van: { front: 2.8, back: 3, side: 1.3 }, 'wheel-loader': { front: 4.4, back: 3.45, side: 1.4 }, 'soil-heap': { front: 2.6, back: 2.8, side: 3.4 }, 'gravel-heap': { front: 2.7, back: 2.7, side: 3 },
  'traffic-drum': { front: 0.4, back: 0.4, side: 0.4 }, 'concrete-barrier': { front: 0.3, back: 0.3, side: 1.6 }, pipes: { front: 1.25, back: 1.25, side: 1 }, pallets: { front: 0.45, back: 0.5, side: 1.35 },
  container: { front: 3.15, back: 3.05, side: 1.35 }, 'portable-toilet': { front: 0.65, back: 0.65, side: 0.6 }, 'cable-drum': { front: 1.25, back: 0.75, side: 0.5 }, 'arrow-board': { front: 0.75, back: 2.7, side: 1.25 },
  cracks: { front: 2, back: 2, side: 2 }, pothole: { front: 1.6, back: 1.6, side: 1.6 }, patch: { front: 1.9, back: 1.9, side: 1.4 }, 'milled-strip': { front: 3, back: 3, side: 1.4 },
  trench: { front: 2.8, back: 2.8, side: 1.85 }, 'cable-cut': { front: 2.3, back: 2.3, side: 0.8 },
}

/** Something in a work site: metres ahead of its centre, metres to the right, and where it points. */
export interface Prop { kind: ObjectKind; ahead: number; right: number; heading: number }
export interface Scene { radius: number; side: number; props: Prop[] }

const prop = (kind: ObjectKind, ahead: number, right: number, heading = 0): Prop => ({ kind, ahead, right, heading })
const cones = (ends: number[], across: number[], sides: number, along: number[]) => [
  ...ends.flatMap((a) => across.map((r) => prop('cone', a, r))), ...along.flatMap((a) => [prop('cone', a, -sides), prop('cone', a, sides)]),
]

/** Cones around a point, wider ahead than across, and the operations car next to them, its beacons on. */
const around = (long: number, wide: number, count: number, car: number): Scene => ({
  radius: car + 3, side: wide,
  props: [
    ...Array.from({ length: count }, (_, i) => { const a = ((i + 0.5) / count) * 2 * Math.PI; return prop('cone', long * Math.cos(a), wide * Math.sin(a)) }),
    prop('pickup', -car, 0, 12),
  ],
})
/** Water, something that fell. */
export const AROUND_SPOT = around(3.2, 3.2, 8, 8)
/** A hole has its own model inside the cones. */
export const AROUND_HOLE: Scene = { ...AROUND_SPOT, props: [prop('pothole', 0, 0), ...AROUND_SPOT.props] }
/** An aircraft that cannot leave by itself. */
export const AROUND_AIRCRAFT = around(13, 8, 14, 18)

/** On a runway: the excavator loads the lorry from the side. */
export const WIDE: Scene = {
  radius: 28, side: 15,
  props: [
    prop('excavator', 0, -6, 90), prop('dump-truck', -0.8, 4.5), prop('workers', 7, 0, 180), prop('roller', 14, -6), prop('pickup', 14, 7, 180), prop('light-tower', -10, 10.5, 270),
    ...[-7.4, -3.7, 0, 3.7, 7.4].map((a) => prop('fence', a, -11.5, 270)),
    ...cones([-22, 22], [-12, -7.2, -2.4, 2.4, 7.2, 12], 14, [-16, -8, 0, 8, 16]),
  ],
}

/** On a taxiway or beside the pavement: everything in a line. */
export const NARROW: Scene = {
  radius: 21, side: 5.5,
  props: [
    prop('excavator', 0, 0), prop('dump-truck', 11, 0), prop('workers', 1, 3.4, 270), prop('light-tower', -7, -2.6), prop('pickup', -8, 2.4, 180),
    ...cones([-15, 19.5], [-3.6, 0, 3.6], 5, [-10, -3.5, 3.5, 10, 16]),
  ],
}
