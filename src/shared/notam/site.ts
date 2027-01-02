// A work site, put together from the outside in, like a real one: what closes it off, what warns from afar, the work itself,
// the material for it and, off the pavement, what serves the people. The work goes along the pavement in stations, one
// after the other: lorries wait on one side, the machines work in the middle, earth and gravel lie on the other.
import type { Closure, Job, ObjectKind, Stage } from '../types.ts'
import { ACTS, type Act, middleOf } from './acts.ts'
import { look, loosen, propAt, spanOf, together } from './room.ts'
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
/** Parked, with the engine off and its lamps out. */
const off = (kind: ObjectKind, ahead: number, right: number, heading = 0) => prop(kind, ahead, right, heading, 'off')
/** A heap this far from the middle of something, ahead or behind, as it stands at a second of its routine: where its bucket opens, or its body tips. */
const heapAt = (heap: ObjectKind, by: Prop, second: number, metres: number, turn: number, act?: string): Prop => {
  const p = propAt(by, second), way = (p.heading * Math.PI) / 180
  return prop(heap, p.ahead + metres * Math.cos(way), p.right + metres * Math.sin(way), (p.heading + turn + 720) % 360, act)
}
/**
 * An excavator at its hole, and two lorries that take turns on its left. Each one backs in, gets three buckets, goes its own way to its own heap,
 * tips, and waits for the other one to leave. `far`: the first one goes past a trench before it turns.
 */
const team = (holes: Prop[], far = false): Prop[] => {
  const first = prop('dump-truck', 3.6, -6.05, 0, far ? 'far' : 'haul'), second = prop('hood-truck', 0.8, -5.65, 180, 'haul')
  return [prop('excavator', 0, 0, 0, 'loads'), ...holes, first, second, heapAt('soil-heap', first, 90, -6.7, 54), heapAt('soil-heap', second, 18, -6.7, 306)]
}
/** The small one digs, and leaves a little heap on its left. */
const spading = (act?: string): Prop[] => [prop('mini-excavator', 0, 0, 0, act), prop('pothole', 2.05, 0), prop('soil-heap', 0.75, -2.1, 90, 'small')]

/** Before anything is broken: people look at what is wrong with the pavement. What they came in is parked. */
const survey: Plan = (lane) => ({
  length: 22,
  props: [
    prop('cracks', 4, 0.4, 20), prop('cracks', 12, -0.8, 330), facing('workers-survey', 5.4, 3.4, 4.4, 0.4), facing('workers-talk', 9.2, -3.4, 12, -0.8), prop('workers-walk', 14.4, 3.3, 2), off('pickup', 4.6, -lane - 0.3, 14), off('van', 13.8, -lane - 0.4, 352),
    prop('utility-cart', 2.8, lane + 0.6, 0, 'rounds'), facing('light-tower', 18.6, 0.2, 12, -0.4),
  ],
})
/** The excavator opens the pavement, and two lorries take the earth away. What comes later waits on the other side. */
const dig: Plan = (lane) => (single(lane) ? spade(lane) : {
  length: 63,
  props: [
    together(31, 0.45, 0.3, team([prop('pit', 6.2, 0)])), facing('workers', 41.2, 3.2, 38.6, 1.2), facing('workers-guide', 42.6, -1.9, 38, -1), prop('workers-walk', 30.8, 4.3, 180), off('roller', 27, lane + 1.3, 184), facing('light-tower', 40.5, lane + 1.1, 39.6, 0.2),
    off('pickup', 57.4, lane + 0.6, 192), facing('workers-talk', 54, 2.6, 46, 3),
  ],
})
/** A small one: the mini excavator opens a hole, and the skid steer carries what it leaves to the heap on the other side. */
const spade: Plan = (lane) => {
  if (single(lane)) return { length: 12, props: [together(3.2, -0.3, 3, spading()), prop('cracks', 9.6, -0.4, 30), facing('workers', 7.8, 1.6, 6, -0.2), facing('workers-guide', 8.6, -2.6, 5.4, -0.6)] }
  const skid = prop('skid-steer', 4.75, -2.1, 180, 'carry')
  return {
    length: 24.2,
    props: [
      together(3.4, -1.7, 0, [...spading('digs'), skid, heapAt('soil-heap', skid, 20, 6.5, 90)]), prop('cracks', 14.6, -0.9, 30), facing('workers', 5.7, 0.9, 5.5, -0.6), facing('workers-guide', 2.6, 1.7, 5, -1),
      off('hood-truck', 19, -lane - 1.9, 358), facing('light-tower', 3.2, lane + 0.4, 5.8, -1),
    ],
  }
}
/** Gravel goes in where the earth came out: the loader drives to and fro between its heap and the hole. */
const refill: Plan = (lane) => {
  if (single(lane)) return { length: 21.6, props: [prop('patch', 5, 0.2, 2), prop('patch', 12.4, -0.1, 356), prop('roller', 3.2, 0, 0, 'passes'), facing('workers-rake', 12, 4.4, 11.6, 0.6)] }
  const loader = prop('wheel-loader', 0, 0, 90, 'carry')
  return {
    length: 30.4,
    props: [
      together(7.4, -1.95, 0, [loader, heapAt('gravel-heap', loader, 2, 8.1, 8), heapAt('pit', loader, 30, 7.24, 0)]), facing('workers-rake', 26.4, 1.7, 23.6, -1.2), facing('workers-guide', 15.4, 3.9, 18, 0), off('hood-truck', 19, -lane - 1.1, 354), off('roller', 27, lane + 0.7, 176),
      facing('light-tower', 19.4, lane + 0.6, 21, -1.5),
    ],
  }
}
/** The roller goes up and down over what was just filled. `wet`: where there is a lot of earth about, a lorry waters the lane against the dust. */
const patching = (wet = false): Plan => (lane) => ({
  length: wet && !single(lane) ? 26.6 : 23.4,
  props: [
    prop('patch', 4.4, -0.3, 5), prop('patch', 9.2, 0.3, 354), prop('patch', 14, -0.2, 2), prop('roller', 4, 0, 0, 'passes'), ...(single(lane) ? [] : [wet ? prop('water-truck', 5, -lane - 0.6, 0, 'waters') : prop('pickup', 3.4, -lane - 0.5, 0, 'rounds'), off('van', 5, lane + 0.9, 186)]), facing('workers-rake', 9.8, 4.4, 9.2, 0),
    facing('workers-talk', 20, 4.2, 16, 0), facing('light-tower', 14.4, lane + 0.9, 9, 0),
  ],
})
/** Nearly done: the big machines are gone, and a small one clears up. */
const finish: Plan = (lane) => ({
  length: 23,
  props: [
    prop('patch', 3.2, -0.4, 4), prop('patch', 8, 0.4, 355), prop('patch', 13, -0.1, 2), facing('workers-kneel', 4.4, 3.1, 3.4, 0), prop('workers-walk', 12.6, -2.8, 181), facing('workers-talk', 9.6, 2.7, 8, 0), prop('skid-steer', 4, lane + 0.6, 0, 'clears'),
    prop('utility-cart', 2.8, -lane - 0.5, 0, 'rounds'), off('van', 17.4, lane + 0.4, 350),
  ],
})
/** The hoe opens what is broken, and leaves it on its right. The lorry takes it away later. */
const hole: Plan = (lane) => ({
  length: 20.4,
  props: [
    together(14.6, -0.5, 356, [prop('backhoe-loader', 0, 0), prop('pit', -6.1, 0, 180), single(lane) ? prop('soil-heap', -4.6, 3.66, 90, 'small') : prop('soil-heap', -3.2, 5.7, 84)]), facing('workers', 5.6, -4.4, 7.4, -1),
    facing('workers-guide', 16.4, -3.3, 9, -0.8), off('dump-truck', 7, -lane - 1.2, 4), off('pickup', 16.4, -lane - 1.2, 352), facing('light-tower', 3.6, lane - 0.6, 7.6, -0.3),
  ],
})
/** Two mixers take turns at the boards: one backs up to them, its chute over the slab, while the other waits beside the way. */
const pouring: Plan = (lane) => {
  const mixers = single(lane) ? [prop('concrete-mixer', 10.42, 0.3, 3)] : [prop('concrete-mixer', 10.42, 0.1, 0, 'right'), prop('concrete-mixer', 10.42, 0.1, 0, 'left')]
  return {
    length: single(lane) ? 15.6 : 41.6,
    props: [
      [prop('new-slab', 3.1, 0), ...mixers], facing('workers-guide', 5.6, -4, 8, -0.6), ...(single(lane) ? [] : [facing('workers-rake', 2, 4.3, 2.8, 1), facing('workers-kneel', 1.4, -3.9, 2, -1)]), off('pickup', 7.2, -lane - 0.9, 346), prop('generator', 3.6, lane + 0.9, 152),
      facing('light-tower', 11.4, lane + 0.9, 3.6, 0), off('van', 15.4, -lane - 0.8, 5),
    ],
  }
}
/** The mixers are gone, and what they left is levelled by hand. */
const levelling: Plan = (lane) => ({
  length: 22,
  props: [
    prop('new-slab', 3.1, 0), facing('workers-kneel', 2, 3.6, 2.6, 0), facing('workers-talk', 4.4, -3.65, 3.9, 0), prop('workers-walk', 14.2, 2.2, 182), prop('utility-cart', 2.8, -lane - 0.9, 0, 'rounds'), off('pickup', 4, lane + 0.7, 13), off('van', 12.4, lane + 0.6, 174),
  ],
})
/** The pipes arrive, and the ground is not open yet. */
const marking: Plan = (lane) => ({
  length: 25,
  props: [
    prop('pipes', 2, -lane + 0.3, 9), prop('pipes', 5.4, -lane - 0.5, 345), prop('crane-lorry', 12.2, -lane + 0.2, 4), facing('workers-survey', 3.4, 0.6, 7, 2), facing('workers-guide', 9.6, -0.6, 11.4, -4), prop('workers-walk', 15, 1.9, 1),
    prop('pickup', 3.6, lane + 0.7, 0, 'rounds'), facing('light-tower', 20.8, -lane, 15, -1),
  ],
})
/** The machine backs away as it digs, and two lorries take the earth. The pipes wait on the other side of what is open. A short one is opened with the hoe of a loader, which leaves the earth beside it. */
const trench = (small: boolean): Plan => (lane) => (small || single(lane) ? {
  length: 25,
  props: [
    prop('pipes', 2.2, -lane, 352), prop('pipes', 5.7, -lane - 0.4, 14), facing('workers', 6.6, -3.9, 8.4, 0), facing('workers-talk', 11.6, -3.6, 11, 0), off('dump-truck', 17.8, -lane - 1, 356), facing('light-tower', 20, lane + 0.3, 12, 0),
    together(3, -0.4, 1, [prop('trench', 0, 0, 180), prop('trench', 5.8, 0, 180), prop('backhoe-loader', 13.6, 0), prop('soil-heap', 10.1, 4.9, 80)].filter((p) => !single(lane) || p.kind !== 'soil-heap')),
  ],
} : {
  length: 79.5,
  props: [
    together(46.9, -0.3, 179.7, team([prop('trench', 7.6, 0), prop('trench', 13.4, 0)], true)), prop('pipes', 27.2, -lane - 0.4, 352), prop('pipes', 30.8, -lane - 0.8, 14), facing('workers', 34.4, -3.5, 36, 0), facing('workers-guide', 37.6, -3.4, 38.6, -0.6), prop('workers-walk', 45.2, -4.8, 1),
    facing('light-tower', 35, -lane - 1, 38, -1), off('roller', 46, -lane - 1.5, 3), off('pickup', 7.4, -lane - 0.9, 8), off('wheel-loader', 73, -lane - 0.9, 176), facing('workers-talk', 24, -4.2, 32, -1),
  ],
})
/** Only the last part is open, and the hoe takes gravel from the heap behind it to close it. Over the rest there is pavement again, and the roller goes over that. */
const closing: Plan = (lane) => ({
  length: 36.6,
  props: [
    ...(single(lane) ? [prop('trench', 5, 0, 180)] : [[prop('trench', 5, 0, 180), prop('backhoe-loader', 9.5, -3.3), prop('gravel-heap', 3.2, -5)]]), prop('patch', 10.4, 0.1, 3), prop('patch', 14.9, -0.1, 357), prop('patch', 19.4, 0.1, 2), prop('roller', 18.4, 0.1, 0, 'passes'),
    facing('workers', 6, 3.4, 5, 0), facing('workers-rake', 17.4, 4.4, 16.6, 0.6), prop('pipes', 2.8, lane + 0.3, 8), prop('pipes', 6.6, lane + 0.7, 340), off('hood-truck', 21.6, -lane - 0.5, 356), facing('light-tower', 12, lane + 0.8, 12, 0), off('van', 27.6, lane + 0.3, 184),
  ],
})
/** Each light has its base open and its cable half laid. At every other one, a hoe or the mini excavator is still opening the ground for it. The van goes from one to the next. */
const lights = (turn: number): Plan => (lane) => turn % 4 === 1 ? {
  length: 13,
  props: [
    together(3.4, 0, 4, [prop('mini-excavator', 0, 0), prop('cable-cut', 2.4, 0), prop('soil-heap', 0.75, -2.1, 90, 'small')]), facing('workers', 7.9, 2, 6.9, 0), facing('workers-guide', 8.6, -2.4, 6, 0), prop('cable-drum', 11, 1.8, 30), off('utility-cart', 9, -lane, 352),
  ],
} : turn % 2 ? {
  length: 15.4,
  props: [
    together(10, 0, 356, [prop('backhoe-loader', 0, 0), prop('cable-cut', -5.9, 0), ...(single(lane) ? [] : [prop('soil-heap', -4.7, 3.7, 80, 'small')])]), facing('workers', 3.2, -3.2, 4, 0), off('van', 10, -lane - 0.5, 349),
  ],
} : {
  length: 22,
  props: [
    prop('cable-cut', 3, 0), prop('cable-cut', 16.6, 0), facing('workers-kneel', 3.8, 2.3, 3.4, 0), facing('workers-talk', 19.6, 2.6, 17, 0), prop('cable-drum', 8.4, 2.8, 25), facing('light-tower', 11, lane + 0.3, 4.6, 0), prop('van', 3.4, -lane - 0.3, 0, 'rounds'), prop('workers-walk', 9.8, -2, 1),
  ],
}
/** New asphalt on one end, the old surface gone on the other, and the paver where they meet. Two lorries take turns in front of it, and two rollers go up and down behind it.
 * Further on, the milling machine loads the next lorry. Each piece has 6 metres. */
const paving = (fresh: number, milled: number): Plan => (lane) => {
  const lone = single(lane), start = Math.max(0, (lone ? 26 : 25) - 6 * fresh), meet = start + 6 * fresh, end = meet + 6 * milled, each = (n: number) => Array.from({ length: n }, (_, i) => 6 * i + 3)
  const mills = milled > 6 && !lone, fed = meet + 9.9, waits = milled > 2 && !lone, last = mills ? end + 45 : Math.max(end, fed + (waits ? 31 : 4)), lorry = prop('tipping-truck', end + 12, 0, 0, 'mill')
  const tippers = waits ? [prop('tipping-truck', fed, 0, 0, 'right'), prop('tipping-truck', fed, 0, 0, 'left')] : [prop('tipping-truck', fed, 0, 0, 'feeds')]
  return {
    length: last + 0.2,
    props: [
      // These go one behind the other, and in the same line.
      [
        prop('paver', meet + 2, 0), ...each(fresh).map((a) => prop('fresh-asphalt', start + a, 0)), ...each(milled).flatMap((a) => [prop('milled-strip', meet + a, -1.04), prop('milled-strip', meet + a, 1.04)]), ...tippers,
        ...(mills ? [prop('milling-machine', end, 0, 0, 'loads'), lorry, heapAt('gravel-heap', lorry, 92, -6.9, -40, 'milled')] : []),
      ],
      ...(lone ? [prop('roller', meet - 22.6, 0, 0, 'passes'), facing('workers-rake', meet - 3.4, 4, meet - 4.8, 1.6), facing('workers-talk', meet - 3.2, -3.7, meet, 0)] : [[prop('roller', meet - 21.9, 1.7, 0, 'passes'), prop('roller', meet - 7.2, -1.7, 180, 'passes')], facing('workers-rake', meet - 1.5, 4.4, meet - 2.6, 1.9), facing('workers-talk', meet - 5.4, 5.6, meet - 3.6, 1)]),
      facing('workers-guide', meet + 4.6, -3.9, meet + 6, -1), facing('light-tower', meet + 3.6, lane + 0.6, meet + 0.4, 0), off('pickup', meet - 18, -lane - 0.6, 13), off('van', meet - 9, -lane - 0.7, 352),
      ...(mills ? [facing('workers-guide', end + 2, -3.8, end + 5, 0), facing('light-tower', end + 7, -lane - 0.6, end, 0), off('hood-truck', end + 10.6, lane + 1, 183), ...(milled > 7 ? [off('sweeper', meet + 46, 4.6, 2)] : [])]
        : waits ? [prop('workers-walk', fed + 24, 0.2, 1)] : []),
      ...(mills || lone ? [] : [[off('wheel-loader', meet + 4.4, -lane - 0.8, 2)]]),
    ],
  }
}
/** The lorry draws the new line beside itself, and backs up to give it a second coat. What is wet has a cone next to it, and somebody looks along it. Yellow is for taxiways, which are narrower. */
const LINES = 4
const lining = (line: ObjectKind): Plan => (lane) => {
  const end = 6 * LINES, lines = Array.from({ length: LINES }, (_, i) => prop(line, 6 * i + 3, 1.4))
  return {
    length: end + 12.4,
    props: [
      [...lines, prop('paint-truck', 4.5, 0, 0, 'lines')], ...lines.map((l) => prop('cone', l.ahead - 1, 2.4)), facing('workers-kneel', 5, 4.2, 5, 1.4), facing('workers-survey', end - 2, 4.6, end - 3, 1.4), prop('workers-walk', 15, -3.7, 1),
      prop('utility-cart', 9.6, -lane - 0.9, 0, 'rounds'), prop('pallets', 3.2, -lane - 0.4, 80), off('pickup', end + 8, lane + 0.5, 12), facing('light-tower', 13, lane + 0.9, 8, 1.4), off('van', 5, lane + 0.8, 184),
    ],
  }
}
/** Before the paint: the brooms go over it, and people measure where the line goes. */
const measuring: Plan = (lane) => ({
  length: 31,
  props: [
    prop('sweeper', 4.6, -1.8, 0, 'sweeps'), facing('workers-survey', 3, 2.6, 7, 3), facing('workers-kneel', 9.2, 4, 9.2, 2.8), prop('cone', 5.6, 3.1), prop('cone', 11.6, 3.1), prop('cone', 17.6, 3.1), off('pickup', 5, lane + 1.2, 349), prop('utility-cart', 12, lane + 1.2, 0, 'rounds'),
    prop('workers-walk', 20, 2, 2),
  ],
})
/** It dries, and the cones go away one by one. */
const drying = (line: ObjectKind): Plan => (lane) => ({
  length: 24, props: [...[3, 9, 15, 21].flatMap((a) => [prop(line, a, 1.4), prop('cone', a - 1, 0.1)]), facing('workers-talk', 6.4, -2.4, 8, 0.6), prop('workers-walk', 15.6, -3.4, 182), prop('utility-cart', 3, 5.2, 0, 'rounds'), off('pickup', 4.8, -lane - 0.3, 14), off('van', 14.4, -lane - 0.5, 353)],
})
/** Two of them go up and down beside one another, each way at once. */
const sweeping: Plan = (lane) => {
  const from = single(lane) ? 4.6 : 10.4
  return {
    length: from + 26.8, props: [prop('sweeper', from, 2.5, 0, 'sweeps'), prop('sweeper', from + 22.2, -2.5, 180, 'sweeps'), ...(single(lane) ? [] : [facing('light-tower', 2.8, lane - 1, 14, 0), off('pickup', from - 0.4, -lane - 1.6, 4), facing('workers-talk', from + 5, -lane - 1.3, from + 6.4, -2)])],
  }
}
/** Water takes off what the brooms leave. */
const rinse: Plan = (lane) => ({ length: 26.4, props: [prop('water-truck', 5, 0.3, 0, 'waters'), facing('workers-guide', 25, -4.6, 18, 0), ...(single(lane) ? [] : [off('pickup', 7, lane + 0.8, 11)])] })
/** When the machines are gone: nothing that an engine may draw in stays behind. */
const sweep: Plan = (lane) => ({ length: 31, props: [prop('sweeper', 4.6, 0.2, 0, 'sweeps'), facing('workers-guide', 24, -4, 18, 0), off('pickup', 5, -lane - 0.6, 170), prop('workers-walk', 14, 4.2, 181)] })
/** The material for it. What is not in use yet stands here with the engine off, and the middle stays free for the cart that brings things.
 * Each kind of lorry costs the simulator some 40 MB of pictures, so the ones parked here are of a kind that the work has already. */
const stock = (stage: Stage, job: Job): Plan => (lane) => {
  const digs = !['resurfacing', 'slab'].includes(job), own = digs && stage === 1 && job !== 'trench', hauls = stage === 2 && (job === 'general' || job === 'trench'), lorry = job === 'resurfacing' || (stage === 3 && job !== 'slab') ? 'hood-truck' : 'dump-truck'
  return {
  length: 25.6, stock: true,
  props: [
    // What goes underground comes before the digging starts.
    ...(own ? [prop('crane-lorry', 15.4, -lane + 0.2, 356)] : [off(lorry, 11.6, -lane - 0.7, 3), off('pickup', 22, -lane - 0.7, 352)]),
    ...(stage > 1 ? [together(4.6, lane + 0.3, 358, [hauls ? off('hood-truck', 0, 0, 180) : off('wheel-loader', 0, 0), prop('gravel-heap', 8.6, 0, 8)]), off('van', 20.6, lane + 0.6, 183)] : [prop('gravel-heap', 12.8, lane, 30), off('roller', 4, lane + 0.7, 4)]),
    prop('pallets', 2.6, -lane + 0.3, 22), prop('utility-cart', 2.8, 0.2, 0, 'rounds'), ...(digs ? [prop('pipes', 5.2, -lane - 0.3, 70)] : []),
  ],
  }
}

/** What goes on at each stage: getting ready, opening, building again and finishing. */
const WORK: Record<Exclude<Job, 'resurfacing' | 'painting' | 'cleaning' | 'mowing'>, [Plan[], Plan[], Plan[], Plan[]]> = {
  general: [[survey], [dig, patching()], [refill, patching(true)], [finish]],
  repair: [[survey], [hole, patching()], [refill], [finish]],
  // Slab after slab: what one machine breaks, the next one pours.
  slab: [[survey], [hole, pouring], [pouring, hole], [levelling]],
  trench: [[marking], [trench(false)], [closing], [finish]],
  // Lamp after lamp, always the same.
  lights: [[lights(0)], [lights(0)], [lights(0)], [lights(0)]],
}
/** Pieces of 6 metres, and how many of them have new asphalt by then. */
const PIECES: Record<Size, number> = { small: 4, medium: 10, large: 13 }
const RELAID = [0, 0.3, 0.65, 0.9]

/** The same the other way round. */
const back = (plan: Plan): Plan => (lane) => { const s = plan(lane), turned = (p: Prop) => ({ ...p, ahead: s.length - p.ahead, right: -p.right, heading: (p.heading + 180) % 360 }); return { ...s, props: s.props.map((u) => (Array.isArray(u) ? u.map(turned) : turned(u))) } }

function plansFor(job: Job, size: Size, stage: Stage, width: number | null): Plan[] {
  if (job === 'painting') {
    const line = (width ?? 0) < 30 ? 'yellow-line' : 'white-line'
    const all = [[measuring], [lining(line), measuring], [lining(line), drying(line)], [drying(line)]][stage - 1]
    return size === 'small' ? all.slice(0, 1) : size === 'medium' ? all : [...all, back(all[0])]
  }
  // Nobody cuts grass on the pavement: see mowing().
  if (job === 'mowing') return []
  if (job === 'cleaning') return { small: [sweep], medium: [sweeping], large: [sweeping, rinse, sweep] }[size]
  const material = size === 'small' || stage === 4 ? [] : [stock(stage, job)]
  if (job === 'resurfacing') {
    const fresh = Math.min(PIECES[size] - 1, Math.max(2, Math.round(PIECES[size] * RELAID[stage - 1])))
    return [...(stage === 1 ? [survey, survey] : [paving(fresh, PIECES[size] - fresh)]), ...(size === 'large' || stage === 1 ? material : [])]
  }
  const handy = size === 'small' && stage === 2
  const main = handy && job === 'trench' ? [trench(true)] : handy && job === 'general' ? [spade, patching()] : WORK[job][stage - 1]
  if (job === 'lights') return Array.from({ length: { small: 1, medium: 2, large: 4 }[size] }, (_, i) => lights(i))
  // A large one works in two places at a time, the second one from the other end.
  return [...main, ...material, ...(size === 'large' ? main.slice(0, 1).map(back) : []), ...(size !== 'small' && stage === 4 ? [sweep] : [])]
}
const SUPPORT = [prop('generator', -15.4, 6.6, 12), prop('container', -9, 6.8, 2), prop('portable-toilet', -3.4, 5.8, 262), off('van', 3.2, 6.6, 348), prop('workers-walk', 4.4, 3.5, 176), off('pickup', 11, 6.6, 17), off('utility-cart', 16.6, 6.3, 352)]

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
  // The longer it is, the further they are from one another.
  const inset = lasts === 'hours' ? 0 : 2.2, along = spread(inset - half, half - inset, Math.ceil((2 * (half - inset)) / Math.min(12, Math.max(5.5, half / 6))) + 1)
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
  const lane = width === null || width < 21 ? 0 : width < 40 ? 6 : 8, side = lane ? lane + 3.8 : (width ?? 0) >= 14 ? 6 : 5
  const line: Plan[] = [() => (job === 'lights' ? { length: 6, props: [off('van', 3.1, 0.3, 356)] } : { length: 8.8, props: [off('dump-truck', 4.6, -0.3, 4)] }), () => ({ length: 4.4, props: [prop('light-tower', 1.6, 0.4, 176)] })]
  const all = plansFor(job, size, stage, width), plans = lane ? all : [...all, ...(job === 'cleaning' ? [] : (job === 'resurfacing' || job === 'painting') && stage > 1 ? line.slice(1) : line)]
  const kept = (x: Prop) => Math.abs(x.right) < side && (width !== null || !FLAT.includes(x.kind) && !['trench', 'pit', 'new-slab'].includes(x.kind))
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

/** A tractor that goes round and round, and as it has to, its way around the middle. */
export const mowing = (): Prop[] => { const act = ACTS.mower!.mows as Act, { ahead, right } = middleOf('mower', act); return [prop('mower', -ahead, -right, 0, 'mows')] }

/** Around the foot of a tower crane: a fence with a gate at the back, and outside it what runs the crane and who works there. */
const FOOT: Prop[] = [
  ...[-1.85, 1.85].flatMap((a) => [prop('fence', 4.3, a), prop('fence', a, 4.3, 90), prop('fence', a, -4.3, 270)]), prop('fence', -4.3, 1.85, 180),
  prop('workers-guide', -3.4, -1.9, 195), prop('workers-talk', -6.6, -1.2, 25), prop('container', -2.4, 7.4, 2), prop('generator', 4.8, 7, 164), prop('pallets', 2.6, -6.6, 75), prop('pallets', -0.6, -6.5, 102), prop('pickup', -10, 2.6, 72),
]
export const aroundTower = (words = ''): Prop[] => loosen([prop('tower-crane', 0, 0), ...FOOT].map((p) => [p]), words, (p) => Math.hypot(p.ahead, p.right) < 13).flat().slice(1)

/** Inside a stand, and around it where there is room for more. The hoe opens one end of it, and the other has its new pavement. */
const STAND: (Prop | Prop[])[] = [
  together(3.6, -2.8, 4, [prop('backhoe-loader', 0, 0), prop('pit', -6.1, 0, 180), prop('soil-heap', -4.4, 5.7, 84)]), facing('workers-guide', 1.6, -6.2, -2, -4), prop('patch', 6, 5, 4), facing('workers-rake', 6.4, 2, 6, 5), facing('workers-kneel', 3.6, 5.6, 5, 5.2), prop('pallets', -6.3, 4, 24),
]
/** The same with a slab of concrete instead: the mixer backs up to it. */
const STAND_SLAB: (Prop | Prop[])[] = [[prop('new-slab', -3, -3.3), prop('concrete-mixer', 4.3, -2.9, 4)], facing('workers-kneel', -3.4, 0.6, -3, -3), facing('workers-guide', 1.8, 0.6, 0, -2), prop('generator', -1.4, 5.2, 14), prop('pallets', 5.2, 4.6, 333)]
/** Its lines are painted by hand, and one sweeper is enough to clean it. */
const STAND_PAINT: (Prop | Prop[])[] = [prop('yellow-line', -3.2, 0), prop('yellow-line', 2.8, 0), facing('workers-kneel', 4.6, 1.9, 4.4, 0), facing('workers-survey', -5, -2.2, -3, 0), prop('cone', -4.4, 1.3), prop('cone', 0.6, 1.3), prop('pallets', -1.6, 4.4, 70), off('utility-cart', 1.6, -4.4, 8)]
const STAND_CLEAN: (Prop | Prop[])[] = [off('sweeper', -0.6, -3.4, 3), facing('workers-rake', 2.2, 1.6, 4.6, 2.4), facing('workers-guide', -1.4, 2.4, 2, 1.4)]
/** And where it has room for that, it goes up and down. */
const STAND_SWEEP: (Prop | Prop[])[] = [prop('sweeper', -11.2, -0.6, 0, 'sweeps'), facing('workers-guide', 2.4, 5.2, 0, 0)]
const STAND_FENCE = [-3.7, 0, 3.7].flatMap((a) => [prop('fence', a, -7.4, 270), prop('fence', a, 7.6, 90)])
const STAND_MORE = [off('utility-cart', -9.8, 7, 196), off('van', -10, -3.2, 12), prop('generator', -10.4, 2.6, 345), prop('gravel-heap', 11.7, -3.6, 20), facing('light-tower', 10, 4.8, -2, -2)]
/** Inside a closed stand, as far as it has room. The cones at its entrance are already there. */
export const standWork = (radius: number, lasts: Lasts = 'days', job: Job = 'general', words = '', light = job === 'painting' || job === 'cleaning'): Prop[] => (radius < 10 ? [] : loosen([
  ...(job === 'slab' ? STAND_SLAB : job === 'painting' ? STAND_PAINT : job === 'cleaning' ? (radius < 18 ? STAND_CLEAN : STAND_SWEEP) : STAND), ...(light ? [] : radius >= 13 && lasts !== 'hours' ? STAND_FENCE : []), ...(radius >= 18 && !light ? STAND_MORE.filter((p) => job !== 'slab' || p.kind !== 'gravel-heap') : []),
].map((u) => [u].flat()), words, (p) => Math.hypot(p.ahead, p.right) < radius - 1).flat())
