// A work site, put together from the outside in, like a real one: what closes it off, what warns from afar, the work itself,
// the material for it and, off the pavement, what serves the people. The work goes along the pavement in stations, one
// after the other: lorries wait on one side, the machines work in the middle, earth and gravel lie on the other.
import type { Closure, Job, ObjectKind, Stage } from '../types.ts'
import { look, loosen, spanOf, together } from './room.ts'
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

/** Part of the work: how many metres it takes along the pavement, counted from where it starts. What is in a list of its own stays together. */
interface Station { length: number; props: (Prop | Prop[])[]; stock?: true }
/** `lane` is how far from the middle the lorries wait, and the earth lies. Too far away to be there at all, where there is a single line. */
type Plan = (lane: number) => Station
const single = (lane: number) => lane > 20
/** Somebody, or a light, that looks at a place. */
const facing = (kind: ObjectKind, ahead: number, right: number, toAhead: number, toRight: number) => prop(kind, ahead, right, look(ahead, right, toAhead, toRight))
/** An excavator with the lorry it fills, which waits on its left, as far as it reaches. */
const loading = (more: Prop[] = [], turned = false) => [prop('excavator', 0, 0), ...more, turned ? prop('dump-truck', 0.8, -5.9, 187) : prop('dump-truck', 3.6, -6.05, 355)]

/** Before anything is broken: people look at what is wrong with the pavement. */
const survey: Plan = (lane) => ({
  length: 13.4,
  props: [prop('cracks', 3, 0.4, 20), prop('cracks', 9, -0.8, 330), facing('workers-survey', 4.4, 3.4, 3.4, 0.4), facing('workers-talk', 6.2, -3.4, 9, -0.8), prop('pickup', 4.6, -lane - 0.3, 14), facing('light-tower', 10.8, lane, 6, 0)],
})
/** The excavator opens the cracked pavement, and fills the lorry on its left. */
const dig: Plan = (lane) => ({
  length: 16.8,
  props: [
    together(4.4, 0.9, 350, single(lane) ? [prop('excavator', 0, 0), prop('cracks', 6.3, 0, 30)] : loading([prop('cracks', 6.3, 0, 30)])), prop('soil-heap', 13.2, lane - 0.2, 60), facing('workers', single(lane) ? 11.4 : 7.6, 4.25, single(lane) ? 12.6 : 10.4, -0.3), facing('workers-guide', 1, -2.9, 3, -5),
    facing('light-tower', 2.6, lane + 0.3, 9.6, -0.6),
  ],
})
/** A small one: the mini excavator opens a hole, and the skid steer puts its earth on a heap. */
const spade: Plan = (lane) => ({
  length: 16.2,
  props: [
    together(3.2, -1, 6, [prop('mini-excavator', 0, 0), prop('pothole', 2.6, 0)]), prop('cracks', 10.4, -0.9, 30), together(5, lane - 0.2, 0, [prop('skid-steer', 0, 0), prop('soil-heap', 7.3, 0, 90)]), facing('workers', 7.9, 1.5, 6, -0.8), facing('workers-guide', 9, -3, 5.8, -0.8),
    prop('hood-truck', 10.4, -lane - 0.2, 353), facing('light-tower', 2.4, -lane, 5.8, -1),
  ],
})
/** Gravel goes in where the earth came out, and the roller comes up to it from the other side. */
const refill: Plan = (lane) => ({
  length: 22,
  props: [
    together(4, -0.3, 4, [prop('wheel-loader', 0, 0), prop('patch', 7.3, 0)]), prop('patch', 15.4, 0.4, 356), prop('roller', 18.6, 0.3, 183), prop('hood-truck', 7.2, -lane - 0.2, 352), prop('gravel-heap', 4.4, lane, 25),
    facing('workers-rake', 12.6, 3.8, 11.8, 0.6), facing('light-tower', 16.4, lane, 10.5, 0),
  ],
})
/** The roller goes over what was just filled. */
const patching: Plan = (lane) => ({
  length: 14.4,
  props: [prop('patch', 2.8, -0.7, 5), prop('patch', 6.9, 0.5, 354), prop('roller', 10.9, 0.2, 184), prop('pickup', 4.6, -lane, 348), facing('workers-rake', 3.6, 3.5, 3, 0), facing('light-tower', 12.2, lane, 5.6, 0)],
})
/** Nearly done: the big machines are gone, and a small one clears up. */
const finish: Plan = (lane) => ({
  length: 14.6,
  props: [prop('patch', 2.6, -0.4, 4), prop('patch', 7, 0.4, 355), prop('patch', 11.3, -0.1, 2), facing('workers-kneel', 4, 3.1, 3, 0), facing('workers-talk', 9.4, -3.3, 7, 0), prop('skid-steer', 3.8, lane + 0.2, 6), prop('utility-cart', 3.8, -lane, 15), prop('van', 11, -lane - 0.1, 350)],
})
/** The hoe opens what is broken, and leaves it on its right. The lorry takes it away later. */
const hole: Plan = (lane) => ({
  length: 16.6,
  props: [
    together(9.8, -0.3, 353, [prop('backhoe-loader', 0, 0), prop('pothole', -5.5, 0), prop('cracks', 0.1, 0.3, 200), ...(single(lane) ? [] : [prop('soil-heap', -3.5, 4.9, 80)])]), facing('workers', 2.9, -3.2, 4.4, 0), facing('workers-guide', 11.5, -3.1, 6, -0.4),
    prop('dump-truck', 6.4, -lane - 0.2, 8), facing('light-tower', 13.8, lane - 0.4, 5, 0.3),
  ],
})
/** The mixer backs up to the boards, its chute over them. */
const pouring: Plan = (lane) => ({
  length: 15.6,
  props: [
    [prop('new-slab', 3.1, 0), prop('concrete-mixer', 10.42, 0.5, 5)], ...(single(lane) ? [] : [facing('workers-rake', 2, 4.4, 2.8, 1)]), facing('workers-guide', 4.6, -3.8, 7, -0.6), prop('pickup', 4.4, -lane - 0.2, 346), prop('generator', 3.6, lane + 0.4, 152),
    facing('light-tower', 11.4, lane, 3.6, 0),
  ],
})
/** The mixer is gone, and what it left is levelled by hand. */
const levelling: Plan = (lane) => ({
  length: 10.8,
  props: [prop('new-slab', 3.1, 0), facing('workers-kneel', 2, 3.6, 2.6, 0), facing('workers-talk', 4.4, -3.8, 3, 0), prop('pickup', 4, -lane - 0.3, 13), prop('van', 7.4, lane, 164)],
})
/** The pipes arrive, and the ground is not open yet. */
const marking: Plan = (lane) => ({
  length: 15.6,
  props: [
    prop('pipes', 2, -lane + 0.3, 9), prop('pipes', 5, -lane - 0.5, 345), prop('crane-lorry', 11, -lane + 0.2, 4), facing('workers-survey', 3.4, 0.6, 7, 2), facing('workers-guide', 8.4, -0.6, 10, -4), prop('pickup', 4.6, lane, 197),
    facing('light-tower', 11.6, lane, 7, 0),
  ],
})
/** The machine backs away as it digs, and fills the lorry. The pipes wait on the other side of what is open. A short one is opened with the hoe of a loader, which leaves the earth beside it. */
const trench = (small: boolean): Plan => (lane) => ({
  length: 22.6,
  props: [
    prop('pipes', 2.2, -lane, 352), prop('pipes', 5.3, -lane - 0.4, 14), facing('workers', 6.6, -3.9, 8.4, 0), facing('workers-talk', 10.8, -4, 11, 0),
    together(3, -0.4, 2, [prop('trench', 0, 0, 180), prop('trench', 5.8, 0, 180),
      ...(small ? [prop('backhoe-loader', 13.6, 0), ...(single(lane) ? [] : [prop('soil-heap', 10.1, 4.9, 80)])] : single(lane) ? [prop('excavator', 14.8, 0, 180)] : together(14.8, 0, 180, loading([], true)))]),
    ...(small ? [prop('dump-truck', 16.4, -lane - 0.1, 352), facing('light-tower', 19.8, lane, 12, 0)] : [facing('light-tower', 18.8, -lane, 11.5, 0)]),
  ],
})
/** Only the last part is open, and the hoe takes gravel from the heap behind it to close it. Over the rest there is pavement again. */
const closing: Plan = (lane) => ({
  length: 23,
  props: [
    ...(single(lane) ? [prop('trench', 5, 0, 180)] : [[prop('trench', 5, 0, 180), prop('backhoe-loader', 9.5, -3.3), prop('gravel-heap', 3.2, -5)]]), prop('patch', 10.4, 0.1, 3), prop('patch', 14.5, -0.1, 357), prop('patch', 18.5, 0.1, 2), prop('roller', 17.6, 0.1, 182),
    facing('workers', 6, 3.4, 5, 0), facing('workers-rake', 16.4, 3.6, 15.6, 0.6), prop('pipes', 2.8, lane, 8), prop('pipes', 6.2, lane + 0.3, 340), prop('hood-truck', 18.6, -lane - 0.1, 353), facing('light-tower', 20.6, lane, 12, 0),
  ],
})
/** Each light has its base open and its cable half laid. At every other one, a hoe or the mini excavator is still opening the ground for it. */
const lights = (turn: number): Plan => (lane) => turn % 4 === 1 ? {
  length: 12.4,
  props: [
    together(3.4, 0, 4, [prop('mini-excavator', 0, 0), prop('cable-cut', 2.9, 0)]), facing('workers', 7.6, 2, 6.6, 0), facing('workers-guide', 8.6, -2.2, 6, 0), prop('cable-drum', 10.4, 1.8, 30), prop('utility-cart', 8.4, -lane, 352),
  ],
} : turn % 2 ? {
  length: 14.4,
  props: [
    together(9.4, 0, 356, [prop('backhoe-loader', 0, 0), prop('cable-cut', -5.9, 0), ...(single(lane) ? [] : [prop('soil-heap', -3.5, 4.9, 80)])]), facing('workers', 3.2, -3.2, 4, 0), prop('van', 10, -lane, 349),
  ],
} : {
  length: 14,
  props: [
    prop('cable-cut', 2.6, 0), prop('cable-cut', 10.2, 0), facing('workers-kneel', 3.4, 2.3, 3, 0), facing('workers-talk', 11.4, -2.6, 10.4, 0), prop('cable-drum', 7.4, 2.8, 25), prop('van', 5, -lane, 349), facing('light-tower', 8, lane, 3.6, 0),
  ],
}
/** New asphalt on one end, the old surface gone on the other, and the paver where they meet, fed by the lorry in front of it.
 * Further on, the milling machine loads the next one. Each piece has 6 metres. */
const paving = (fresh: number, milled: number): Plan => (lane) => {
  const meet = 6 * fresh, end = meet + 6 * milled, each = (n: number) => Array.from({ length: n }, (_, i) => 6 * i + 3)
  const mills = milled > 3, fed = meet + 9.9, last = mills ? end + 16 : Math.max(end, fed + 4)
  return {
    length: last + 0.2,
    props: [
      // These go one behind the other, and in the same line.
      [
        prop('paver', meet + 2, 0), ...each(fresh).map((a) => prop('fresh-asphalt', a, 0)), ...each(milled).flatMap((a) => [prop('milled-strip', meet + a, -1.04), prop('milled-strip', meet + a, 1.04)]), prop('tipping-truck', fed, 0),
        ...(mills ? [prop('milling-machine', end, 0), prop('dump-truck', end + 12, 0)] : []),
      ],
      prop('roller', meet - 7.3, single(lane) ? -0.4 : 0.5, 358), ...(fresh > 3 ? [prop('roller', meet - 16, -0.8, 2)] : []),
      facing('workers-rake', meet - 3.4, 4, meet - 4.8, 1.6), facing('workers-talk', meet - 3.2, -3.7, meet, 0), prop('pickup', 3.8, -lane - 0.1, 13), facing('light-tower', Math.max(4.6, meet - 8), lane, meet - 1, 0),
      ...(mills ? [facing('workers-guide', end - 1, 3.2, end + 3, 0), facing('light-tower', end + 6, lane, end, 0), prop('hood-truck', end - 4, -lane - 0.2, 351), ...(milled > 5 ? [prop('sweeper', fed + 9, 0, 2)] : [])]
        : [together(last - 10.9, -lane + 0.5, 357, [prop('wheel-loader', 0, 0), prop('gravel-heap', 8.1, 0, 8)])]),
    ],
  }
}
/** The lorry draws the new line beside itself. What is wet has a cone next to it, and somebody looks along it. Yellow is for taxiways, which are narrower. */
const lining = (pieces: number, line: ObjectKind): Plan => (lane) => {
  const end = 6 * pieces, lines = Array.from({ length: pieces }, (_, i) => prop(line, 6 * i + 3, 1.4))
  return {
    length: end + 11.8,
    props: [
      [...lines, prop('paint-truck', end + 4.5, 0)], ...lines.map((l) => prop('cone', l.ahead - 1, 0.1)), facing('workers-kneel', 2.6, 3.7, 2.8, 1.4), facing('workers-survey', end - 2, 3.9, end - 3, 1.4),
      prop('utility-cart', 4.4, -lane, 6), prop('pallets', 8.6, -lane + 0.2, 80), prop('pickup', end + 3, -lane - 0.4, 12), facing('light-tower', end + 5.4, lane, end - 2, 1.4),
    ],
  }
}
/** Before the paint: the brooms go over it, and people measure where the line goes. */
const measuring: Plan = (lane) => ({
  length: 16.4, props: [prop('sweeper', 11.6, -0.6, 2), facing('workers-survey', 2, 0.4, 5, 1.2), facing('workers-kneel', 5.2, 2.2, 5.2, 1.2), prop('cone', 3.6, 1.3), prop('cone', 6.6, 1.3), prop('pickup', 4.6, -lane - 0.2, 349), prop('utility-cart', 11, lane, 8)],
})
/** It dries, and the cones go away one by one. */
const drying = (line: ObjectKind): Plan => (lane) => ({
  length: 18.4, props: [...[3, 9, 15].flatMap((a) => [prop(line, a, 1.4), prop('cone', a - 1, 0.1)]), facing('workers-talk', 6.4, -2.4, 8, 0.6), prop('workers-walk', 13.4, -2, 182), prop('utility-cart', 11.6, 4.9, 3), prop('pickup', 4.8, -lane, 14)],
})
/** One goes over the pavement, and another beside and behind it takes what it left. */
const sweeping: Plan = (lane) => ({
  length: 20, props: [prop('sweeper', 4.9, 1.9, 1), prop('sweeper', 14.6, -1.5, 359), ...(single(lane) ? [] : [prop('pickup', 4.2, -lane - 0.3, 11), facing('workers-talk', 9.6, -lane + 1, 14, -2), facing('light-tower', 14.2, lane, 10, 0)])],
})
/** When the machines are gone: nothing that an engine may draw in stays behind. */
const sweep: Plan = (lane) => ({ length: 11, props: [prop('sweeper', 4.6, 0.4, 2), facing('workers-guide', 9.6, -1.9, 5, 0), prop('pickup', 5, -lane - 0.2, 170)] })
/** The loader takes from the gravel. The middle stays free, for machines to come and go. */
const stock = (stage: Stage, job: Job): Plan => (lane) => { const digs = !['resurfacing', 'slab'].includes(job); return {
  length: 16, stock: true,
  props: [
    // What goes underground comes before the digging starts.
    ...(digs && stage === 1 && job !== 'trench' ? [prop('crane-lorry', 11.6, -lane + 0.2, 356)] : []),
    ...(stage > 1 ? [together(4.2, lane + 0.3, 354, [prop('wheel-loader', 0, 0), prop('gravel-heap', 8.1, 0, 8)])] : [prop('gravel-heap', 11.8, lane, 30)]), prop('pallets', 2.6, -lane + 0.3, 22), prop('workers-walk', 7, -0.2, 176), ...(digs ? [prop('pipes', 5.6, -lane - 0.2, 70)] : []),
    // The earth goes away as the hole is filled.
    ...(digs && stage === 2 ? [prop('soil-heap', 12, -lane, 65)] : []),
  ],
} }

/** What goes on at each stage: getting ready, opening, building again and finishing. */
const WORK: Record<Exclude<Job, 'resurfacing' | 'painting' | 'cleaning'>, [Plan[], Plan[], Plan[], Plan[]]> = {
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

function plansFor(job: Job, size: Size, stage: Stage, width: number | null): Plan[] {
  if (job === 'painting') {
    const line = (width ?? 0) < 30 ? 'yellow-line' : 'white-line', n = { small: 2, medium: 3, large: 5 }[size]
    return [[measuring], [lining(n, line), measuring], [lining(n, line)], [drying(line)]][stage - 1].slice(0, size === 'small' ? 1 : 2)
  }
  if (job === 'cleaning') return { small: [sweep], medium: [sweeping], large: [sweeping, sweep] }[size]
  const material = size === 'small' || stage === 4 ? [] : [stock(stage, job)]
  if (job === 'resurfacing') {
    const fresh = Math.min(PIECES[size] - 1, Math.max(2, Math.round(PIECES[size] * RELAID[stage - 1])))
    return [...(stage === 1 ? [survey, survey] : [paving(fresh, PIECES[size] - fresh)]), ...(size === 'large' || stage === 1 ? material : [])]
  }
  const handy = size === 'small' && stage === 2
  const main = handy && job === 'trench' ? [trench(true)] : handy && job === 'general' ? [spade, patching] : WORK[job][stage - 1]
  if (job === 'lights') return Array.from({ length: { small: 1, medium: 2, large: 4 }[size] }, (_, i) => lights(i))
  // A large one works in two places at a time.
  return [...main, ...material, ...(size === 'large' ? main.slice(0, 1) : []), ...(size !== 'small' && stage === 4 ? [sweep] : [])]
}
const SUPPORT = [prop('generator', -15.4, 6.6, 12), prop('container', -9, 6.8, 2), prop('portable-toilet', -3.4, 5.8, 262), prop('van', 3.2, 6.4, 348), prop('workers-walk', 4.4, 3.5, 176), prop('pickup', 10.4, 6.6, 17), prop('utility-cart', 15.8, 6.3, 352)]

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

/** `width` is that of the pavement; null is beside it, on the ground. Everything counts from the middle of the site. Other `words`, and everything is a little out of its place in another way. */
export function workSite(job: Job, size: Size, width: number | null, lasts: Lasts = 'days', stage: Stage = 2, words = ''): WorkSite {
  // Pavement with room for three lanes. Anything narrower gets a single line, with the lorry and the light at its end.
  const lane = width === null || width < 21 ? 0 : width < 40 ? 6 : 8, side = lane ? lane + 3.8 : 5
  const line: Plan[] = [() => (job === 'lights' ? { length: 6, props: [prop('van', 3.1, 0.3, 356)] } : { length: 8.8, props: [prop('dump-truck', 4.6, -0.3, 4)] }), () => ({ length: 4.4, props: [prop('light-tower', 1.6, 0.4, 176)] })]
  const all = plansFor(job, size, stage, width), plans = lane ? all : [...all, ...(job === 'cleaning' ? [] : (job === 'resurfacing' || job === 'painting') && stage > 1 ? line.slice(1) : line)]
  const kept = (x: Prop) => Math.abs(x.right) < side && (width !== null || !FLAT.includes(x.kind) && x.kind !== 'trench' && x.kind !== 'new-slab')
  // By the cones, and not among them.
  const inside = (x: Prop) => { const [from, to] = spanOf(x), most = side - 0.7; return { ...x, right: x.right + Math.max(0, -most - from) - Math.max(0, to - most) } }
  const stations = plans.map((p) => p(lane || 50)).filter((s) => lane || !s.stock).map((s) => ({ ...s, units: s.props.map((u) => (Array.isArray(u) ? u.filter(kept) : [u].filter(kept).map(inside))).filter((u) => u.length) }))
  const GAP = 2, half = (stations.reduce((sum, s) => sum + s.length + GAP, 0) + GAP) / 2
  const units: Prop[][] = [], stocked = new Set<number>()
  let at = GAP - half
  for (const s of stations) {
    for (const unit of s.units) { if (s.stock) stocked.add(units.length); units.push(unit.map((p) => ({ ...p, ahead: p.ahead + at }))) }
    at += s.length + GAP
  }
  // The arrow board faces outwards, beside the gate.
  const board = size !== 'small' && lane ? [prop('arrow-board', half + 3.8, 5.2, 4)] : []
  const closed = [...closeOff(half, side, lasts, lane > 0), ...board], edge = side + 0.5
  // Nothing leaves what is closed, and what closes it stays at its edge.
  const loose = loosen([...units, ...closed.map((p) => [p])], `${job} ${size} ${stage} ${words}`, (p) => Math.abs(p.ahead) < half + 4.5 && spanOf(p).every((v) => Math.abs(v) < edge))
  return {
    half: half + (board.length ? 5 : 0.5), side: edge, isolation: loose.slice(units.length).flat(), front: loose.slice(0, units.length).filter((_, i) => !stocked.has(i)).flat(), stock: loose.slice(0, units.length).filter((_, i) => stocked.has(i)).flat(),
    support: size === 'large' ? loosen(SUPPORT.map((p) => [p]), words).flat() : [],
  }
}

/** Around the foot of a tower crane: a fence with a gate at the back, and outside it what runs the crane and who works there. */
const FOOT: Prop[] = [
  ...[-1.85, 1.85].flatMap((a) => [prop('fence', 4.3, a), prop('fence', a, 4.3, 90), prop('fence', a, -4.3, 270)]), prop('fence', -4.3, 1.85, 180),
  prop('workers-guide', -3.4, -1.9, 195), prop('workers-talk', -6.6, -1.2, 25), prop('container', -2.4, 7.4, 2), prop('generator', 4.8, 7, 164), prop('pallets', 2.6, -6.6, 75), prop('pallets', -0.6, -6.5, 102), prop('pickup', -10, 2.6, 72),
]
export const aroundTower = (words = ''): Prop[] => loosen([prop('tower-crane', 0, 0), ...FOOT].map((p) => [p]), words, (p) => Math.hypot(p.ahead, p.right) < 13).flat().slice(1)

/** Inside a stand, and around it where there is room for more. The hoe opens one end of it, and the other has its new pavement. */
const STAND: (Prop | Prop[])[] = [
  together(2.7, -2.8, 4, [prop('backhoe-loader', 0, 0), prop('cracks', -5.5, 0, 20), prop('soil-heap', -3.5, 4.95, 75)]), facing('workers-guide', -5.9, -4.2, -3, -3), prop('patch', 5, 5.3, 4), facing('workers-rake', 5.2, 2.3, 5, 5), facing('workers-kneel', 2, 5.9, 4, 5.4), prop('pallets', -6.3, 4, 24),
]
/** The same with a slab of concrete instead: the mixer backs up to it. */
const STAND_SLAB: (Prop | Prop[])[] = [[prop('new-slab', -3, -3.3), prop('concrete-mixer', 4.3, -2.9, 4)], facing('workers-kneel', -3.4, 0.6, -3, -3), facing('workers-guide', 1.8, 0.6, 0, -2), prop('generator', -1.4, 5.2, 14), prop('pallets', 5.2, 4.6, 333)]
/** Its lines are painted by hand, and one sweeper is enough to clean it. */
const STAND_PAINT: (Prop | Prop[])[] = [prop('yellow-line', -3.2, 0), prop('yellow-line', 2.8, 0), facing('workers-kneel', 4.6, 1.9, 4.4, 0), facing('workers-survey', -5, -2.2, -3, 0), prop('cone', -4.4, 1.3), prop('cone', 0.6, 1.3), prop('pallets', -1.6, 4.4, 70), prop('utility-cart', 1.6, -4.4, 8)]
const STAND_CLEAN: (Prop | Prop[])[] = [prop('sweeper', 0.4, -2.2, 3), facing('workers-guide', 3.6, 2.8, 0, 0)]
const STAND_FENCE = [-3.7, 0, 3.7].flatMap((a) => [prop('fence', a, -7.4, 270), prop('fence', a, 7.6, 90)])
const STAND_MORE = [prop('utility-cart', -9.8, 7, 196), prop('van', -10, -3.2, 12), prop('generator', -10.4, 2.6, 345), prop('gravel-heap', 10.8, -3.6, 20), facing('light-tower', 10, 4.8, -2, -2)]
/** Inside a closed stand, as far as it has room. The cones at its entrance are already there. */
export const standWork = (radius: number, lasts: Lasts = 'days', job: Job = 'general', words = '', light = job === 'painting' || job === 'cleaning'): Prop[] => (radius < 10 ? [] : loosen([
  ...(job === 'slab' ? STAND_SLAB : job === 'painting' ? STAND_PAINT : job === 'cleaning' ? STAND_CLEAN : STAND), ...(light ? [] : radius >= 13 && lasts !== 'hours' ? STAND_FENCE : []), ...(radius >= 18 && !light ? STAND_MORE.filter((p) => job !== 'slab' || p.kind !== 'gravel-heap') : []),
].map((u) => [u].flat()), words, (p) => Math.hypot(p.ahead, p.right) < radius - 1).flat())
