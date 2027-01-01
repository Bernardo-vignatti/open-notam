// A work site, put together from the outside in, like a real one: what closes it off, what warns from afar, the work itself,
// the material for it and, off the pavement, what serves the people. The work goes along the pavement in stations, one
// after the other: lorries wait on one side, the machines work in the middle, earth and gravel lie on the other.
import type { Closure, Job, Stage } from '../types.ts'
import { FLAT, prop, SIZE, type Prop } from './works.ts'

/** Small: a single repair, or the work of some hours. Medium: a stretch. Large: a whole runway, for days. */
export type Size = 'small' | 'medium' | 'large'
type Lasts = NonNullable<Closure['lasts']>

export interface WorkSite {
  /** Metres from its middle to either end, and to either side. */
  half: number
  side: number
  isolation: Prop[]
  front: Prop[]
  stock: Prop[]
  /** Off the pavement: `right` counts from its edge outwards. */
  support: Prop[]
}

/** Part of the work: how many metres it takes along the pavement, counted from where it starts. */
interface Station { length: number; props: Prop[]; stock?: true }
/** `lane` is how far from the middle the lorries wait, and the earth lies. Too far away to be there at all, where there is a single line. */
type Plan = (lane: number) => Station
/** No further than an excavator reaches: the lorry it fills. */
const near = (lane: number) => (lane > 20 ? lane : Math.min(lane, 6))

/** Before anything is broken: people look at what is wrong with the pavement. */
const survey: Plan = (lane) => ({
  length: 11.4,
  props: [prop('cracks', 2.4, 0), prop('cracks', 7.4, 0.4), prop('workers-survey', 2.6, 3.2, 270), prop('workers-talk', 7.6, -3, 90), prop('pickup', 4, -lane), prop('light-tower', 9, lane, 270)],
})
/** The excavator opens the cracked pavement, and fills the lorry on its left. */
const dig: Plan = (lane) => ({
  length: 12.4,
  props: [prop('excavator', 3, 0), prop('cracks', 9, 0), prop('dump-truck', 6.6, -near(lane)), prop('soil-heap', 4.6, lane + 0.4, 90), prop('workers', 9.7, 3.4, 270), prop('workers-guide', 1.4, -lane)],
})
/** Gravel goes in where the earth came out, and the roller comes up to it from the other side. */
const refill: Plan = (lane) => ({
  length: 20.9,
  props: [prop('wheel-loader', 3.8, 0), prop('patch', 11, 0), prop('patch', 15, 0), prop('roller', 18, 0, 180), prop('dump-truck', 6.6, -lane), prop('gravel-heap', 4.2, lane), prop('workers-rake', 11, 3.4, 270), prop('light-tower', 12, lane, 270)],
})
/** The roller goes over what was just filled. */
const patching: Plan = (lane) => ({
  length: 12.6,
  props: [prop('patch', 2.4, -0.2), prop('patch', 6.4, 0.3), prop('roller', 9.4, 0, 180), prop('pickup', 4, -lane), prop('workers-rake', 3.4, 3.2, 270), prop('light-tower', 9, lane, 270)],
})
/** Nearly done: the big machines are gone. */
const finish: Plan = (lane) => ({
  length: 13.6,
  props: [prop('patch', 2.4, -0.2), prop('patch', 6.4, 0.3), prop('patch', 10.4, 0), prop('workers-kneel', 3.4, 3.2, 270), prop('workers-talk', 9.6, -3, 90), prop('pickup', 3.2, -lane), prop('van', 10, -lane)],
})
/** The hoe opens what is broken, and leaves it on its right. The lorry takes it away later. */
const hole: Plan = (lane) => ({
  length: 12.9,
  props: [prop('pothole', 3.2, 0), prop('cracks', 8.8, 0.4), prop('backhoe-loader', 8.7, 0), prop('workers', 2.2, -3, 90), prop('workers-guide', 7.4, -3, 90), prop('dump-truck', 5.6, -lane), ...(lane > 20 ? [] : [prop('soil-heap', 5.2, 4.7, 90)])],
})
/** The mixer backs up to the boards, its chute over them. */
const pouring: Plan = (lane) => ({
  length: 14.2,
  props: [prop('new-slab', 3.1, 0), prop('concrete-mixer', 10.14, 0), prop('workers-rake', 2.4, 3.8, 270), prop('workers-guide', 3.2, -3.2), prop('pickup', 4, -lane), prop('generator', 3.4, lane, 180), prop('light-tower', 10.5, lane, 270)],
})
/** The mixer is gone, and what it left is levelled by hand. */
const levelling: Plan = (lane) => ({
  length: 9.4,
  props: [prop('new-slab', 3.1, 0), prop('workers-kneel', 1.8, 3.6, 270), prop('workers-talk', 3.8, -3.6, 90), prop('pickup', 3.2, -lane), prop('van', 6.2, lane, 180)],
})
/** The pipes arrive, and the ground is not open yet. */
const marking: Plan = (lane) => ({
  length: 14.8,
  props: [prop('pipes', 2, -lane), prop('pipes', 5, -lane), prop('crane-lorry', 10.6, -lane), prop('workers-survey', 3.4, 0.4, 90), prop('workers-guide', 8.6, 0.2, 270), prop('pickup', 4.4, lane, 180), prop('light-tower', 10.5, lane, 270)],
})
/** The machine backs away as it digs, and fills the lorry. The pipes wait on the other side of what is open. A short one is opened with the hoe of a loader, which leaves the earth beside it. */
const trench = (small: boolean): Plan => (lane) => ({
  length: 21,
  props: [
    prop('trench', 3, 0, 180), prop('trench', 8.8, 0, 180), prop('pipes', 2, -lane), prop('pipes', 5, -lane), prop('workers', 6, -3.2, 90), prop('workers-talk', 12.6, -3.4, 90),
    ...(small ? [prop('backhoe-loader', 16.6, 0), prop('dump-truck', 15.4, -lane), ...(lane > 20 ? [] : [prop('soil-heap', 13.1, 4.7, 90)]), prop('light-tower', 18.7, lane, 270)]
      : [prop('excavator', 17.8, 0, 180), prop('dump-truck', 17, near(lane)), prop('light-tower', 18, -lane, 90)]),
  ],
})
/** Only the last part is open, and the hoe takes gravel from the heap behind it to close it. Over the rest there is pavement again. */
const closing: Plan = (lane) => ({
  length: 22.6,
  props: [
    prop('trench', 5, 0, 180), prop('patch', 10.2, 0), prop('patch', 14.1, 0), prop('patch', 18, 0), prop('roller', 17, 0, 180), prop('workers', 5.4, 3.2, 270), prop('workers-rake', 15.6, 3.2, 270),
    ...(lane > 20 ? [] : [prop('backhoe-loader', 9.5, -3.3), prop('gravel-heap', 3.2, -5)]), prop('pipes', 3, lane), prop('pipes', 6, lane), prop('dump-truck', 18.2, -lane), prop('light-tower', 18, lane, 270),
  ],
})
/** Each light has its base open and its cable half laid. At every other one, somebody else. */
const lights = (turn: number): Plan => (lane) => ({
  length: 14,
  props: [
    prop('cable-cut', 2.6, 0), prop('cable-cut', 10.2, 0), prop('workers-kneel', 3.4, 2.3, 270), prop(turn % 2 ? 'workers' : 'workers-talk', 11.8, -2.3, 90), prop('cable-drum', 7.6, 2.6), prop('van', 5, -lane), ...(turn % 2 ? [] : [prop('generator', 7, lane, 180)]),
  ],
})
/** New asphalt on one end, the old surface gone on the other, and the paver where they meet, fed by the lorry in front of it.
 * Further on, the milling machine loads the next one. Each piece has 6 metres. */
const paving = (fresh: number, milled: number): Plan => (lane) => {
  const meet = 6 * fresh, end = meet + 6 * milled, each = (n: number) => Array.from({ length: n }, (_, i) => 6 * i + 3)
  const mills = milled > 3, fed = meet + 9.9, last = mills ? end + 16 : Math.max(end, fed + 4)
  return {
    length: last + 0.2,
    props: [
      ...each(fresh).map((a) => prop('fresh-asphalt', a, 0)), ...each(milled).flatMap((a) => [prop('milled-strip', meet + a, -1.04), prop('milled-strip', meet + a, 1.04)]),
      prop('paver', meet + 2, 0), prop('dump-truck', fed, 0), prop('roller', meet - 7.1, 0.7), ...(fresh > 3 ? [prop('roller', meet - 15.6, -0.7)] : []),
      prop('workers-rake', meet - 2, 3.8, 270), prop('workers-talk', meet + 0.6, -3.6, 90), prop('pickup', 3.2, -lane), prop('light-tower', 4, lane, 270),
      ...(mills ? [prop('milling-machine', end, 0), prop('dump-truck', end + 12, 0), prop('workers-guide', end - 1, 3, 270), prop('light-tower', end + 3, lane, 270), prop('dump-truck', end - 4, -lane)]
        : [prop('wheel-loader', last - 10.9, -lane), prop('gravel-heap', last - 2.8, -lane)]),
    ],
  }
}
/** The loader takes from the gravel. The middle stays free, for machines to come and go. */
const stock = (stage: Stage, job: Job): Plan => (lane) => { const digs = !['resurfacing', 'slab'].includes(job); return {
  length: 15, stock: true,
  props: [
    // What goes underground comes before the digging starts.
    ...(digs && stage === 1 && job !== 'trench' ? [prop('crane-lorry', 10.9, -lane)] : []),
    prop('gravel-heap', 12.1, lane), prop('pallets', 3, -lane), prop('workers-walk', 7.8, -1.2, 180), ...(digs ? [prop('pipes', 5.6, -lane, 90)] : []), ...(stage > 1 ? [prop('wheel-loader', 4, lane)] : []),
    // The earth goes away as the hole is filled.
    ...(digs && stage === 2 ? [prop('soil-heap', 11.4, -lane - 0.2, 90)] : []),
  ],
} }

/** What goes on at each stage: getting ready, opening, building again and finishing. */
const WORK: Record<Exclude<Job, 'resurfacing'>, [Plan[], Plan[], Plan[], Plan[]]> = {
  general: [[survey], [dig, patching], [refill, patching], [finish]],
  repair: [[survey], [hole, patching], [refill], [finish]],
  // Slab after slab: what one machine breaks, the next one pours.
  slab: [[survey], [hole, pouring], [pouring, hole], [levelling]],
  trench: [[marking], [trench(false)], [closing], [finish]],
  // Lamp after lamp, always the same.
  lights: [[lights(0)], [lights(0)], [lights(0)], [lights(0)]],
}
/** Pieces of 6 metres, and how many of them have new asphalt by then. */
const PIECES: Record<Size, number> = { small: 4, medium: 7, large: 10 }
const RELAID = [0, 0.35, 0.65, 0.9]

function plansFor(job: Job, size: Size, stage: Stage): Plan[] {
  const material = size === 'small' || stage === 4 ? [] : [stock(stage, job)]
  if (job === 'resurfacing') {
    const fresh = Math.min(PIECES[size] - 1, Math.max(2, Math.round(PIECES[size] * RELAID[stage - 1])))
    return [...(stage === 1 ? [survey, survey] : [paving(fresh, PIECES[size] - fresh)]), ...(size === 'large' || stage === 1 ? material : [])]
  }
  const main = job === 'trench' && stage === 2 && size === 'small' ? [trench(true)] : WORK[job][stage - 1]
  if (job === 'lights') return Array.from({ length: { small: 1, medium: 2, large: 4 }[size] }, (_, i) => lights(i))
  // A large one works in two places at a time.
  return [...main, ...material, ...(size === 'large' ? main.slice(0, 1) : [])]
}
const SUPPORT = [prop('generator', -15.4, 6.4), prop('container', -9, 6.6), prop('portable-toilet', -3.4, 5.8, 270), prop('van', 3.2, 6.2), prop('workers-walk', 6.8, 5.2, 180), prop('pickup', 10.4, 6.2)]

const spread = (from: number, to: number, count: number) => Array.from({ length: count }, (_, i) => from + ((to - from) * i) / (count - 1))

/** Cones where it goes away the same day, barriers at the ends for days, and drums and concrete for months. A gate stays open ahead. */
function closeOff(half: number, side: number, lasts: Lasts, lanes: boolean): Prop[] {
  const post = lasts === 'months' ? 'traffic-drum' : 'cone', block = lasts === 'months' ? 'concrete-barrier' : 'barrier'
  const end = (at: number) => {
    const gate = lanes && at > 0
    if (lasts === 'hours') return spread(-side, side, Math.ceil((2 * side) / 4) + 1).filter((r) => !gate || Math.abs(r) > 2.4).map((r) => prop('cone', at, r))
    // An odd number, to have one in the middle.
    const long = SIZE[block].side, count = Math.max(3, 2 * Math.round((side / 2.1 - 1) / 2) + 1)
    return spread(long - side, side - long, count).filter((r) => !gate || Math.abs(r) > 1).map((r) => prop(block, at, r, at > 0 ? 0 : 180))
  }
  const inset = lasts === 'hours' ? 0 : 2.2, along = spread(inset - half, half - inset, Math.ceil((2 * (half - inset)) / 5.5) + 1)
  // Where it stays for days, a fence beside the lorries.
  const panels = lanes && lasts !== 'hours' ? [-7.4, -3.7, 0, 3.7, 7.4].filter((a) => Math.abs(a) < half - 3.5) : []
  return [
    ...end(-half), ...end(half), ...panels.map((a) => prop('fence', a, -side, 270)),
    ...(inset ? along : along.slice(1, -1)).flatMap((a) => [...(panels.some((p) => Math.abs(p - a) < 2.3) ? [] : [prop(post, a, -side)]), prop(post, a, side)]),
  ]
}

/** `width` is that of the pavement; null is beside it, on the ground. Everything counts from the middle of the site. */
export function workSite(job: Job, size: Size, width: number | null, lasts: Lasts = 'days', stage: Stage = 2): WorkSite {
  // Pavement with room for three lanes. Anything narrower gets a single line, with the lorry and the light at its end.
  const lane = width === null || width < 21 ? 0 : width < 40 ? 6 : 8, side = lane ? lane + 3.8 : 5
  const line: Plan[] = [() => (job === 'lights' ? { length: 6, props: [prop('van', 3.1, 0)] } : { length: 8.6, props: [prop('dump-truck', 4.5, 0)] }), () => ({ length: 4.2, props: [prop('light-tower', 2.9, 0)] })]
  const all = plansFor(job, size, stage), plans = lane ? all : [...all, ...(job === 'resurfacing' && stage > 1 ? line.slice(1) : line)]
  const stations: Station[] = plans.map((p) => p(lane || 50)).filter((s) => lane || !s.stock).map((s) => { return { ...s, props: s.props.filter((x) => Math.abs(x.right) < side && (width !== null || !FLAT.includes(x.kind) && x.kind !== 'trench' && x.kind !== 'new-slab')) } })
  const GAP = 2, half = (stations.reduce((sum, s) => sum + s.length + GAP, 0) + GAP) / 2
  const front: Prop[] = [], material: Prop[] = []
  let at = GAP - half
  for (const s of stations) {
    (s.stock ? material : front).push(...s.props.map((p) => ({ ...p, ahead: p.ahead + at })))
    at += s.length + GAP
  }
  // The arrow board faces outwards, beside the gate.
  const board = size !== 'small' && lane ? [prop('arrow-board', half + 3.8, 5.2)] : []
  return { half: half + (board.length ? 5 : 0.5), side: side + 0.5, isolation: [...closeOff(half, side, lasts, lane > 0), ...board], front, stock: material, support: size === 'large' ? SUPPORT : [] }
}

/** Around the foot of a tower crane: a fence with a gate at the back, and outside it what runs the crane and who works there. */
export const aroundTower: Prop[] = [
  ...[-1.85, 1.85].flatMap((a) => [prop('fence', 4.3, a), prop('fence', a, 4.3, 90), prop('fence', a, -4.3, 270)]), prop('fence', -4.3, 1.85, 180),
  prop('workers-guide', -3.4, -1.9, 180), prop('workers-talk', -6.6, -1.2), prop('container', -2.4, 7.4), prop('generator', 4.6, 6.8, 180), prop('pallets', 2.6, -6.4, 90), prop('pallets', -0.6, -6.4, 90), prop('pickup', -9.8, 2.6, 90),
]

/** Inside a stand, and around it where there is room for more. The hoe opens one end of it, and the other has its new pavement. */
const STAND = [prop('cracks', -2.9, -3), prop('backhoe-loader', 2.6, -3), prop('soil-heap', -0.9, 1.7, 90), prop('workers-guide', -5.8, -3), prop('patch', 4.8, 5.2), prop('workers-rake', 4.8, 2.3, 90), prop('workers-kneel', 1.9, 5.5), prop('pallets', -6.2, 4)]
/** The same with a slab of concrete instead: the mixer backs up to it. */
const STAND_SLAB = [prop('new-slab', -3, -3.3), prop('concrete-mixer', 4.04, -3.3), prop('workers-kneel', -3, 0.6, 270), prop('workers-guide', 1.6, 0.4, 270), prop('generator', -1.2, 5), prop('pallets', 5.2, 4.6)]
const STAND_FENCE = [-3.7, 0, 3.7].flatMap((a) => [prop('fence', a, -7.4, 270), prop('fence', a, 7.6, 90)])
const STAND_MORE = [prop('van', -9.6, -3.2), prop('generator', -10, 2.4), prop('gravel-heap', 10.4, -3.4), prop('light-tower', 9.6, 4.6)]
/** Inside a closed stand, as far as it has room. The cones at its entrance are already there. */
export const standWork = (radius: number, lasts: Lasts = 'days', job: Job = 'general'): Prop[] => (radius < 10 ? [] : [
  ...(job === 'slab' ? STAND_SLAB : STAND), ...(radius >= 13 && lasts !== 'hours' ? STAND_FENCE : []), ...(radius >= 18 ? STAND_MORE.filter((p) => job !== 'slab' || p.kind !== 'gravel-heap') : []),
])
