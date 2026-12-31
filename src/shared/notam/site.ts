// A work site, put together from the outside in, like a real one: what closes it off, what warns from afar, the work itself,
// the material for it and, off the pavement, what serves the people. How many of these there are depends on how big the closure is.
import type { Closure, ObjectKind } from '../types.ts'
import { prop, SIZE, type Prop } from './works.ts'

/** Small: a taxiway or a single repair. Medium: a stretch of runway, or all of it for some hours. Large: a whole runway for days. */
export type Size = 'small' | 'medium' | 'large'
type Lasts = NonNullable<Closure['lasts']>

export interface WorkSite {
  /** Metres from its middle to either end, and to either side. */
  half: number
  side: number
  isolation: Prop[]
  warning: Prop[]
  front: Prop[]
  stock: Prop[]
  /** Off the pavement: `right` counts from its edge outwards. */
  support: Prop[]
}

/** Pavement this wide has room for two machines side by side. Metres. */
export const TWO_ABREAST = 30
/** Nothing of these stands up from the ground: without pavement they make no sense. */
const DAMAGE: ObjectKind[] = ['cracks', 'pothole', 'patch', 'milled-strip', 'trench', 'cable-cut']

// The excavator loads the lorry from the side, people look at the cracks, and the roller has just finished a patch.
const WIDE_FRONT = [
  prop('excavator', 0, -6, 90), prop('dump-truck', -0.8, 4.5), prop('cracks', 9.5, -5), prop('workers', 9.5, -1.2, 270),
  prop('patch', 8.5, 5), prop('roller', 15, 5, 180), prop('light-tower', 2, 10.4, 270),
]
// The loader takes from the gravel, and the earth lies behind the machine that digs it.
const WIDE_STOCK = [prop('soil-heap', -9.5, -7.4, 90), prop('gravel-heap', -10.5, 5.5), prop('wheel-loader', -19.5, 5.5), prop('pipes', -16.5, -9.2), prop('pallets', -16.5, -5.2)]
// The same in a single line.
const LINE_FRONT = [
  prop('excavator', 0, 0), prop('dump-truck', 11, 0), prop('cracks', -8.5, 1.8), prop('workers', -8.5, -1.5, 90), prop('light-tower', -14.5, -2.4), prop('patch', -14.5, 2.2),
]
const LINE_STOCK = [prop('soil-heap', -21.8, 0, 90), prop('gravel-heap', -28.6, 0), prop('pipes', -33.8, -2), prop('pallets', -33.8, 1.8)]
const SUPPORT = [prop('container', -9, 6.6), prop('portable-toilet', -3.4, 5.8, 270), prop('van', 3.2, 6.2), prop('pickup', 10.4, 6.2)]

/** How far it reaches along the site, both ways. */
const reach = ({ kind, ahead, heading }: Prop): [number, number] => {
  const { front, back, side } = SIZE[kind], a = (heading * Math.PI) / 180, across = Math.abs(side * Math.sin(a)), tips = [front * Math.cos(a), -back * Math.cos(a)]
  return [ahead + Math.min(...tips) - across, ahead + Math.max(...tips) + across]
}
const spread = (from: number, to: number, count: number) => Array.from({ length: count }, (_, i) => from + ((to - from) * i) / (count - 1))

/** Cones where it goes away the same day, barriers at the ends for days, and drums and concrete for months. A gate stays open ahead. */
function closeOff(from: number, to: number, side: number, lasts: Lasts, wide: boolean): Prop[] {
  const post = lasts === 'months' ? 'traffic-drum' : 'cone', block = lasts === 'months' ? 'concrete-barrier' : 'barrier'
  const end = (at: number, gate: boolean) => {
    if (lasts === 'hours') return spread(-side, side, Math.ceil((2 * side) / 4) + 1).filter((r) => !gate || Math.abs(r) > 2.4).map((r) => prop('cone', at, r))
    // An odd number, to have one in the middle.
    const long = SIZE[block].side, count = Math.max(3, 2 * Math.round((side / 2.1 - 1) / 2) + 1)
    return spread(long - side, side - long, count).filter((r) => !gate || Math.abs(r) > 1).map((r) => prop(block, at, r, at > 0 ? 0 : 180))
  }
  const along = lasts === 'hours' ? spread(from, to, Math.ceil((to - from) / 5.5) + 1).slice(1, -1) : spread(from + 2.2, to - 2.2, Math.ceil((to - from - 4.4) / 5.5) + 1)
  // Beside the excavator, a fence.
  const panels = wide && lasts !== 'hours' ? [-7.4, -3.7, 0, 3.7, 7.4] : []
  return [
    ...end(from, false), ...end(to, wide), ...panels.map((a) => prop('fence', a, -side, 270)),
    ...along.flatMap((a) => [...(panels.some((p) => Math.abs(p - a) < 2.3) ? [] : [prop(post, a, -side)]), prop(post, a, side)]),
  ]
}

/** `width` is that of the pavement; null is beside it, on the ground. Everything counts from the middle of the site. */
export function workSite(size: Size, width: number | null, lasts: Lasts = 'days'): WorkSite {
  const wide = width !== null && width >= TWO_ABREAST, side = wide ? 14 : 5
  const front = (wide ? WIDE_FRONT : LINE_FRONT).filter((p) => width !== null || !DAMAGE.includes(p.kind)), stock = size === 'small' ? [] : wide ? WIDE_STOCK : LINE_STOCK
  const ends = [...front, ...stock].map(reach), from = Math.min(...ends.map((e) => e[0])) - 2.5, to = Math.max(...ends.map((e) => e[1])) + 2.5
  // It faces outwards, beside the gate.
  const warning = size === 'small' ? [] : [prop('arrow-board', to + 3.8, wide ? 5.2 : 3)]
  const last = Math.max(to, ...warning.map((p) => reach(p)[1])), middle = (from + last) / 2
  const centred = (props: Prop[]) => props.map((p) => ({ ...p, ahead: p.ahead - middle }))
  return {
    half: (last - from) / 2 + 0.5, side: side + 0.5,
    isolation: centred(closeOff(from, to, side, lasts, wide)), warning: centred(warning), front: centred(front), stock: centred(stock), support: size === 'large' ? SUPPORT : [],
  }
}
