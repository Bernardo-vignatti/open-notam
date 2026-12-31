// Works and cranes: what a notice says about them, and what a work site looks like.
import type { ObjectKind, Point, Site } from '../types.ts'
import { readClosures } from './closures.ts'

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

/** Cranes, and works that close nothing. A place the notice does not give is null. */
export function readSites(text: string): Site[] {
  const t = plain(text), kind = CRANE.test(t) ? 'crane' : WORKS.test(t) && !readClosures(text).length ? 'works' : null
  if (!kind || GONE.test(t)) return []
  const places = readPositions(t)
  if (!places.length) return [{ kind, at: null }]
  // The corners of an area are not one crane each.
  if (/\b(?:AREA|BOUNDED|POLYGON|POLIGONO|DELIMITAD[AO]|LIMITAD[AO])\b/.test(t) || kind === 'works') {
    const middle = (of: (p: Point) => number) => places.reduce((sum, p) => sum + of(p), 0) / places.length
    return [{ kind, at: { lat: middle((p) => p.lat), lon: middle((p) => p.lon) } }]
  }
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
}

/** Something in a work site: metres ahead of its centre, metres to the right, and where it points. */
export interface Prop { kind: ObjectKind; ahead: number; right: number; heading: number }
export interface Scene { radius: number; side: number; props: Prop[] }

const prop = (kind: ObjectKind, ahead: number, right: number, heading = 0): Prop => ({ kind, ahead, right, heading })
const cones = (ends: number[], across: number[], sides: number, along: number[]) => [
  ...ends.flatMap((a) => across.map((r) => prop('cone', a, r))), ...along.flatMap((a) => [prop('cone', a, -sides), prop('cone', a, sides)]),
]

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
