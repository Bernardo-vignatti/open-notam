// What moves about on a site, and when: lorries that take turns under an excavator, a loader that goes from the gravel to the hole.
// Every one of them follows the clock of the simulator, so they wait for each other without a word between them, and nobody has to move them:
// each way is part of the animation of the object (scripts/acts.ts). Here is where it goes, for that, for the plan of the site and for the tests.
import { offset } from '../geo.ts'
import type { ObjectKind, PlannedObject } from '../types.ts'

/** So many metres ahead, or back when below zero, and so many degrees to its right meanwhile. */
type Leg = [metres: number, turn?: number]
/** How many seconds something takes, and where it goes in that time. With nowhere to go, it waits. All of its legs go the same way: ahead or back. */
type Stretch = [seconds: number, ...legs: Leg[]]
export interface Act {
  way: Stretch[]
  /** Seconds that it is ahead of the clock: two that do the same are half a turn apart. */
  ahead?: number
  /** What its arms, its body or its belts do meanwhile: from which second of its own movement to which, for each of these. Between them they stay as they are. */
  work?: [from: number, to: number, clip: number, until: number][]
  /** What it has does not wait for where it is, like the brooms of a sweeper: it goes on all the time. */
  always?: true
  /** What falls, by the start of the name of its joints: when there is no work, it is not in the air. */
  hides?: string
}
/** Switched off, with its lamps out, as it is at this second of its movement. */
export interface Parked { parked: number }
/** The same thing in another size, or so much darker. */
export interface Scaled { size: number; dark?: number }

/** The same crane with so many metres of mast more, or fewer when below zero. */
export interface Stacked { taller: number }

/** How a vehicle turns: metres from its origin back to the axle that does not steer, from there to the one that does, and its wheels: their joints, and how large each is. */
export interface Gear { back: number; base: number; steers: string[]; rolls: string[]; radius: number | Record<string, number> }
const LORRY: Gear = { back: 2.035, base: 4.385, radius: 0.535, steers: ['wheel_l', 'wheel_r'], rolls: ['wheels_1', 'wheels_2'] }, SMALL = { steers: ['wheel_l', 'wheel_r'], rolls: ['wheels_1'] }, FOUR = { back: 0, base: 0, steers: [], rolls: ['wheels_f', 'wheels_r'] }
export const GEAR: Partial<Record<ObjectKind, Gear>> = {
  'dump-truck': LORRY, 'hood-truck': { ...LORRY, base: 5.715 }, 'tipping-truck': LORRY, sweeper: LORRY, 'paint-truck': { ...LORRY, base: 5.715 }, 'concrete-mixer': LORRY, 'water-truck': { ...LORRY, base: 5.715 },
  mower: { back: 0.95, base: 2.37, radius: { wheel_l: 0.52, wheel_r: 0.52, wheels_1: 0.8 }, ...SMALL },
  pickup: { back: 1.485, base: 3.085, radius: 0.372, ...SMALL }, van: { back: 1.72, base: 3.58, radius: 0.352, ...SMALL }, 'utility-cart': { back: 1.23, base: 2.35, radius: 0.292, ...SMALL },
  'wheel-loader': { ...FOUR, radius: 0.8 }, 'skid-steer': { ...FOUR, radius: 0.415 }, roller: { back: 0, base: 0, radius: { drum: 0.765, wheels: 0.8 }, steers: [], rolls: ['drum', 'wheels'] },
}

/** From under the excavator ahead to where it turns, back to a heap, where it tips, and all the way back to where it waits for the other one to leave. `side`: which way its tail goes, 1 is its right. `more`: metres that it goes on. */
const haul = (side: number, ahead = 0, more = 0): Act => ({
  ahead,
  way: [[55], [13 + more / 6, [26 + more]], [2], [9, [-9.6, -50 * side], [-2.4]], [20], [7, [2.4], [9.6, 50 * side]], [2], [12 + more / 6, [-12 - more]], [10 - more / 3], [14, [-14]]],
  // Three buckets fall into it, and later its body goes up.
  work: [[10.3, 11.6, 0, 3.3], [28.3, 29.6, 3.3, 6.6], [46.3, 47.6, 6.6, 10], [79.5 + more / 6, 98.5 + more / 6, 10, 30]],
})
/** Two take turns at a place: one is there while the other waits beside the way, on its own side. */
const turns = (side: number, seconds: number, ahead: number, work: Act['work']): Act => ({ ahead, way: [[seconds / 2 - 34], [19, [8], [9, 38 * side], [9, -38 * side], [2]], [seconds / 2 - 7], [22, [-2], [-9, 38 * side], [-9, -38 * side], [-8]]], work })
/** Along the lane, a stop where it is needed, and back. */
const rounds = (metres: number, going: number, there: number, back: number, here: number, ahead = 0): Act => ({ ahead, way: [[here], [going, [metres]], [there], [back, [-metres]]] })
const OFF: Parked = { parked: 0 }

export const ACTS: Partial<Record<ObjectKind, Record<string, Act | Parked | Scaled | Stacked>>> = {
  // Three times from the ground to the lorry, and then it clears the bottom of the hole until the next one is there.
  excavator: { loads: { way: [[72]], work: [[0, 54, 0, 54], [54, 58.5, 0, 2.3], [58.5, 63, 2.3, 0], [63, 67.5, 0, 2.3], [67.5, 72, 2.3, 0]] } },
  'dump-truck': { haul: haul(1), far: haul(1, 0, 12), off: OFF },
  'hood-truck': { haul: haul(-1, 72), off: OFF },
  'milling-machine': { loads: { way: [[124]], work: [[0, 60, 0, 60]], hides: 'drop' } },
  // It fills the hopper of the paver, and waits for its next turn. Meanwhile a tarp keeps its asphalt warm, and under that it is full again.
  'tipping-truck': {
    // Under the conveyor of the milling machine, and then to a heap of what that took off.
    mill: { way: [[60], [12, [8], [9, -28], [9, 28]], [1], [9, [-9.6, -50], [-2.4]], [20], [7, [2.4], [9.6, 50]], [1], [14, [-9, -28], [-9, 28], [-8]]], work: [[1, 57, 30, 58], [82.5, 101.5, 0, 28]] },
    left: turns(-1, 180, 90, [[2, 48, 0, 28], [78, 148, 62, 90]]), right: turns(1, 180, 0, [[2, 48, 0, 28], [78, 148, 62, 90]]), feeds: { way: [[96]], work: [[2, 48, 0, 28], [51, 93, 62, 90]] },
  },
  'concrete-mixer': { left: { ...turns(-1, 180, 90, undefined), always: true }, right: { ...turns(1, 180, 0, undefined), always: true } },
  // From a heap on its right to a hole ahead, with the bucket low on the way.
  'wheel-loader': {
    carry: { way: [[6.5], [7, [-4.5, -45]], [1], [11, [2.6], [8, -45]], [10], [11, [-8, 45], [-2.6]], [1], [7, [4.5, 45]], [5.5]], work: [[0, 5.8, 0, 5.8], [25.8, 34.5, 5.8, 14.5], [56.5, 59, 14.5, 17]] },
    off: OFF,
  },
  'skid-steer': {
    carry: { way: [[5.5], [5, [-3.4, -55]], [0.5], [5, [5, -35]], [8], [5, [-5, 35]], [0.5], [5, [3.4, 55]], [5.5]], work: [[0, 4.9, 0, 4.9], [16, 23.6, 4.9, 12.5], [36.5, 39, 12.5, 15]] },
    clears: { way: [[3], [7, [6]], [4], [7, [-6]], [3]], work: [[3, 4, 0, 0.4], [20, 21, 0.4, 0]] },
  },
  // It waits with its bucket over the hole while the skid steer takes what it left.
  'mini-excavator': { digs: { way: [[40]], work: [[6, 34, 0, 28]] } },
  roller: { passes: { way: [[3], [17, [15]], [4], [17, [-15]], [3]] }, off: OFF },
  sweeper: { sweeps: { way: [[5], [24, [22]], [5], [20, [-22]]], always: true }, off: OFF },
  // Against the dust: on the way there, and shut on the way back.
  'water-truck': { waters: { way: [[5], [20, [16]], [5], [17, [-16]]], work: [[5, 6, 1.6, 2.6], [6, 14.2, 2.6, 10.8], [14.2, 22.4, 10.8, 2.6], [22.4, 23.6, 2.6, 3.8], [23.6, 24.4, 10.8, 11.6]], hides: 'water' } },
  // Up one strip of grass, round, and down the next one.
  mower: { mows: { way: [[90, [17], [20, 180], [34], [20, 180], [17]]], always: true } },
  'paint-truck': { lines: { way: [[16], [34, [24]], [10], [24, [-24]]] } },
  pickup: { rounds: rounds(18, 11, 36, 14, 47, 30), off: OFF }, van: { rounds: rounds(14, 10, 44, 12, 50), off: OFF }, 'utility-cart': { rounds: rounds(16, 11, 24, 13, 30, 15), off: OFF },
  // As tall as the notice says, more or less: every section of its mast is three metres.
  'tower-crane': { lowest: { taller: -24 }, low: { taller: -12 }, tall: { taller: 12 }, taller: { taller: 27 }, tallest: { taller: 42 } },
  // What the small excavator has dug so far.
  'soil-heap': { small: { size: 0.4 } },
  // What the milling machine takes off is old asphalt.
  'gravel-heap': { milled: { size: 1, dark: 0.3 } },
}
/** These always have one of them: no scene has them do what they would by themselves, so there is no model for that. */
export const ALWAYS: ObjectKind[] = ['excavator', 'roller', 'dump-truck', 'hood-truck', 'tipping-truck', 'milling-machine', 'wheel-loader', 'skid-steer', 'paint-truck', 'sweeper', 'van', 'water-truck', 'mower']

export const actOf = (kind: ObjectKind, name?: string) => (name ? ACTS[kind]?.[name] : undefined)
/** What it does on its way, for what has one or keeps to the clock. */
export const doing = (kind: ObjectKind, name?: string): Act | undefined => { const act = actOf(kind, name); return act && 'way' in act ? act : undefined }
/** Whether it stands there with nothing of it moving. */
export const isStill = (kind: ObjectKind, name?: string) => { const act = actOf(kind, name); return !!act && !('way' in act) && !('taller' in act) }
/** From the ground to the top of the tower crane as it was made, in metres. */
const TOWER = 48.2
/** The one that comes closest to a height. */
export const towerOf = (height?: number): string | undefined => {
  const all = [[undefined, 0] as const, ...Object.entries(ACTS['tower-crane']!).map(([name, act]) => [name, (act as Stacked).taller] as const)], off = (more: number) => Math.abs(TOWER + more - (height ?? TOWER))
  return all.reduce((a, b) => (off(b[1]) < off(a[1]) ? b : a))[0]
}
export const scaleOf = (kind: ObjectKind, name?: string) => { const act = actOf(kind, name); return act && 'size' in act ? act.size : 1 }
export const secondsOf = ({ way }: Act) => way.reduce((sum, [s]) => sum + s, 0)

/** Where something is: metres ahead of where it starts and to the right of it, and degrees to the right. `gone`: how far its wheels have rolled. `bend`: how sharply it turns, in radians for each metre. */
export interface Spot { ahead: number; right: number; heading: number; gone: number; bend: number }
const RAD = Math.PI / 180, STEP = 0.1, EASE = 0.3
/** Nobody turns the wheel at once: from straight to the whole turn and back again, as a share of the leg. */
const wheel = (u: number) => Math.max(0, Math.min(1, u / EASE, (1 - u) / EASE)) / (1 - EASE)

/** From standing to standing in so many seconds, as soon as comfort allows: how far it is by then. */
function rolled(metres: number, seconds: number, now: number): number {
  const most = 0.9, lasts = seconds * seconds - (4 * metres) / most
  // In a hurry it speeds up half the way and brakes the other half.
  const rise = lasts > 0 ? (seconds - Math.sqrt(lasts)) / 2 : seconds / 2, top = metres / (seconds - rise), t = Math.max(0, Math.min(seconds, now))
  return t < rise ? (top * t * t) / (2 * rise) : t > seconds - rise ? metres - (top * (seconds - t) ** 2) / (2 * rise) : top * (t - rise / 2)
}

const made = new Map<Act, { stretches: { from: number; seconds: number; metres: number; spots: Spot[] }[]; seconds: number }>()
/** Every tenth of a metre of the way, once for each act. */
function trackOf(kind: ObjectKind, act: Act) {
  const known = made.get(act)
  if (known) return known
  const { back } = GEAR[kind] ?? { back: 0 }
  let x = -back, y = 0, heading = 0, gone = 0, from = 0
  const spot = (bend: number): Spot => ({ ahead: x + back * Math.cos(heading), right: y + back * Math.sin(heading), heading: heading / RAD, gone, bend })
  const stretches = act.way.map(([seconds, ...legs]) => {
    const spots = [spot(0)]
    for (const [metres, turn = 0] of legs) {
      const n = Math.max(1, Math.round(Math.abs(metres) / STEP)), step = metres / n
      for (let i = 0; i < n; i++) {
        const bend = (turn * RAD * wheel((i + 0.5) / n)) / n
        // Half of the turn before the step and half after it keeps the way the same in both directions.
        heading += bend / 2; x += step * Math.cos(heading); y += step * Math.sin(heading); heading += bend / 2; gone += step
        spots.push(spot(bend / step))
      }
    }
    const made_ = { from, seconds, metres: legs.reduce((sum, [m]) => sum + Math.abs(m), 0), spots }
    from += seconds
    return made_
  })
  const track = { stretches, seconds: from }
  made.set(act, track)
  return track
}

/** Where it is at a second of the clock. */
export function spotAt(kind: ObjectKind, act: Act, clock: number): Spot {
  const { stretches, seconds } = trackOf(kind, act), now = (((clock + (act.ahead ?? 0)) % seconds) + seconds) % seconds
  const s = stretches.find((x) => now < x.from + x.seconds) ?? stretches.at(-1)!
  if (!s.metres) return s.spots[0]
  const at = (rolled(s.metres, s.seconds, now - s.from) / s.metres) * (s.spots.length - 1), i = Math.min(s.spots.length - 2, Math.floor(at)), k = at - i, a = s.spots[i], b = s.spots[i + 1]
  const between = (of: (p: Spot) => number) => of(a) + (of(b) - of(a)) * k
  return { ahead: between((p) => p.ahead), right: between((p) => p.right), heading: between((p) => p.heading), gone: between((p) => p.gone), bend: between((p) => p.bend) }
}

const ways = new Map<Act, Spot[]>()
/** All the places it goes through, a metre and a half apart, each of them once. */
export function wayOf(kind: ObjectKind, act: Act): Spot[] {
  const known = ways.get(act)
  if (known) return known
  const all: Spot[] = []
  for (const { spots } of trackOf(kind, act).stretches) for (const [i, s] of spots.entries()) {
    if ((i % 15 === 0 || i === spots.length - 1) && !all.some((o) => Math.hypot(o.ahead - s.ahead, o.right - s.right) < 0.7 && Math.abs(o.heading - s.heading) < 6)) all.push(s)
  }
  ways.set(act, all)
  return all
}
/** Where it stands while its arms or its body do something. */
export const stopsOf = (kind: ObjectKind, act: Act): Spot[] => (act.work ?? []).map(([from, to]) => spotAt(kind, act, (from + to) / 2 - (act.ahead ?? 0)))

/** From where its way starts to somewhere else on it. */
const from = (o: PlannedObject, { ahead, right, heading = 0 }: { ahead: number; right: number; heading?: number }): PlannedObject => {
  const way = o.heading * RAD
  return { ...o, ...offset(o, ahead * Math.sin(way) + right * Math.cos(way), ahead * Math.cos(way) - right * Math.sin(way)), heading: (o.heading + heading + 360) % 360 }
}
/** Where one of them is at a second of the clock. */
export const objectAt = (o: PlannedObject, clock: number) => { const act = doing(o.kind, o.act); return act ? from(o, spotAt(o.kind, act, clock)) : o }
/** Everywhere that it goes. */
export const placesOf = (o: PlannedObject) => { const act = doing(o.kind, o.act); return act ? wayOf(o.kind, act).map((s) => from(o, s)) : [o] }
/** Where the simulator has it: what goes about is part of an object that stays in the middle of its way. */
export const baseOf = (o: PlannedObject) => { const act = doing(o.kind, o.act); return act ? from(o, middleOf(o.kind, act)) : o }

/** The middle of all that, where the object itself is: the ground there is as near as it gets to the ground anywhere on the way. */
export function middleOf(kind: ObjectKind, act: Act): { ahead: number; right: number } {
  const all = trackOf(kind, act).stretches.flatMap((s) => s.spots), middle = (of: (p: Spot) => number) => { const v = all.map(of); return (Math.min(...v) + Math.max(...v)) / 2 }
  return { ahead: middle((p) => p.ahead), right: middle((p) => p.right) }
}
