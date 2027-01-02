// What each country does in its own way. A site is planned with what the Americas have, and in the end some of it gives its place to what is used there.
import { regionOf } from '../regions.ts'
import type { Airport, ObjectKind, PlannedObject } from '../types.ts'

/** Who changes: one of every so many, from which one on, and into what. */
interface Swap { from: ObjectKind[]; to: ObjectKind; every?: number }
interface Style { at: (icao: string) => boolean; swaps: Swap[] }
const starting = (...codes: string[]) => (icao: string) => codes.some((code) => icao.startsWith(code))

const STYLES: Style[] = [
  // Canadian Aviation Regulations, 301.04: red flags or red cones along the edge of what may not be used. Those that flash amber on the road are not enough there.
  { at: starting('C'), swaps: [{ from: ['cone'], to: 'red-cone' }, { from: ['traffic-drum'], to: 'red-flag' }, { from: ['barrier', 'barricade'], to: 'red-flag', every: 3 }] },
  // Part 139 Manual of Standards: white cones with a red band, and barriers in red and white, or in orange and white as the American barricades are.
  { at: starting('Y'), swaps: [{ from: ['cone', 'traffic-drum'], to: 'white-cone' }, { from: ['barrier'], to: 'striped-barrier' }] },
  // Guide to works in restricted areas, of the Japanese ministry of transport: barricades, and cones with a lamp inside.
  { at: starting('RJ', 'RO'), swaps: [{ from: ['cone', 'traffic-drum'], to: 'lit-cone' }, { from: ['barrier', 'barricade'], to: 'a-barricade' }] },
  // ICAO Annex 14, and CS ADR-DSN.R.870 in Europe: cones in red, orange or yellow, with white or without it, and boards with upright stripes. Their red lamps stay on. Everyone follows it outside the Americas until they have a style of their own.
  { at: (icao) => ![undefined, 'americas'].includes(regionOf(icao)?.id), swaps: [{ from: ['cone'], to: 'red-cone' }, { from: ['traffic-drum', 'barricade'], to: 'marker-board' }, { from: ['barrier'], to: 'striped-barrier' }] },
]

const styleOf = (icao: string) => STYLES.find((s) => s.at(icao.trim().toUpperCase()))

/** The same objects as that country has them. */
export function inStyle(airport: Airport, objects: PlannedObject[]): PlannedObject[] {
  const style = styleOf(airport.icao), seen = new Map<Swap, number>()
  if (!style) return objects
  // Runways are built along the wind, so that is where it comes from: a flag looks at it, and all of them wave the same way.
  const wind = Math.round((airport.runways.toSorted((a, b) => b.length - a.length)[0]?.heading ?? 270) + 15) % 360
  return objects.map((o) => {
    const swap = style.swaps.find((s) => s.from.includes(o.kind)), count = swap ? (seen.get(swap) ?? 0) : 0
    if (!swap) return o
    seen.set(swap, count + 1)
    return count % (swap.every ?? 1) === (swap.every ? 1 : 0) ? { ...o, kind: swap.to, ...(swap.to === 'red-flag' && { heading: wind }) } : o
  })
}
