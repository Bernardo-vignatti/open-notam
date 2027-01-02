// Scenes seen from above: what touches what, what a machine reaches as it works, and the small disorder of a real place.
import type { ObjectKind } from '../types.ts'
import { doing, isStill, spotAt, stopsOf, wayOf, type Spot } from './acts.ts'
import { FLAT, roomOf, SWEPT, UNDER, type Prop } from './works.ts'

/** A rectangle on the ground: metres ahead of its point, behind it and to each side. */
interface Box { ahead: number; right: number; heading: number; front: number; back: number; side: number }
const RAD = Math.PI / 180

/** Metres to the left and right of a line in that direction that a box takes. */
function shadow({ ahead, right, heading, front, back, side }: Box, way: number): [number, number] {
  const at = ahead * Math.cos(way) + right * Math.sin(way), turn = heading * RAD - way, [c, s] = [Math.cos(turn), Math.abs(Math.sin(turn))]
  return [at + Math.min(front * c, -back * c) - side * s, at + Math.max(front * c, -back * c) + side * s]
}
/** Whether two of them are less than `gap` metres apart. */
const overlap = (a: Box, b: Box, gap = 0) => [a.heading, a.heading + 90, b.heading, b.heading + 90].every((h) => {
  const [p, q] = [shadow(a, h * RAD), shadow(b, h * RAD)]
  return p[1] + gap > q[0] && q[1] + gap > p[0]
})
const boxOf = (p: Prop, room = roomOf(p, p.kind)): Box => ({ ahead: p.ahead, right: p.right, heading: p.heading, ...room })
/** All that the arms of a machine go over as it works. */
const swept = (p: Prop): Box[] => (SWEPT[p.kind] ?? []).map(({ turn, from, to, side, about = 0 }) => ({ ahead: p.ahead + about * Math.cos(p.heading * RAD), right: p.right + about * Math.sin(p.heading * RAD), heading: p.heading + turn, front: to, back: -from, side }))
/** Somewhere on its way. */
const moved = (p: Prop, { ahead, right, heading }: Spot): Prop => { const [c, s] = [Math.cos(p.heading * RAD), Math.sin(p.heading * RAD)]; return { ...p, ahead: p.ahead + ahead * c - right * s, right: p.right + ahead * s + right * c, heading: p.heading + heading } }
/** Where it is at a second of the clock that all of them follow. */
export const propAt = (p: Prop, clock: number): Prop => { const act = doing(p.kind, p.act); return act ? moved(p, spotAt(p.kind, act, clock)) : p }
/** All that it goes over: with its arms, and with the whole of it where it goes about. */
function reachOf(p: Prop): Box[] {
  const act = doing(p.kind, p.act)
  if (!act) return isStill(p.kind, p.act) ? [] : swept(p)
  return [...wayOf(p.kind, act).map((s) => boxOf(moved(p, s))), ...stopsOf(p.kind, act).flatMap((s) => swept(moved(p, s)))]
}
const far = new Map<string, number>()
/** No point of all that is further from it than this. */
function farOf(p: Prop) {
  const key = `${p.kind} ${p.act}`, known = far.get(key)
  if (known) return known
  const o = { ...p, ahead: 0, right: 0, heading: 0 }, most = Math.max(...[boxOf(o), ...reachOf(o)].map((b) => Math.hypot(b.ahead, b.right) + Math.hypot(Math.max(b.front, b.back), b.side)))
  far.set(key, most)
  return most
}

/** From where to where it goes across, metres to the right. */
export const spanOf = (p: Prop) => shadow(boxOf(p), Math.PI / 2)

/** What closes a site is low, and the bucket of a hoe passes over it. */
const LOW: ObjectKind[] = ['cone', 'barrier', 'concrete-barrier', 'fence', 'traffic-drum', 'red-cone', 'red-flag'], HIGH: ObjectKind[] = ['excavator', 'backhoe-loader']
/** Whether two things are in the way of each other, at rest or at any moment of what they do. Machines may stand on what is flat. */
export function collide(a: Prop, b: Prop, gap: number) {
  if (Math.hypot(a.ahead - b.ahead, a.right - b.right) > farOf(a) + farOf(b) + gap) return false
  if (FLAT.includes(a.kind) || FLAT.includes(b.kind)) return FLAT.includes(a.kind) && FLAT.includes(b.kind) && overlap(boxOf(a), boxOf(b), gap)
  if (overlap(boxOf(a, roomOf(a, b.kind)), boxOf(b, roomOf(b, a.kind)), gap)) return true
  return [[a, b], [b, a]].some(([m, o]) => !UNDER[m.kind]?.includes(o.kind) && !(HIGH.includes(m.kind) && LOW.includes(o.kind)) && reachOf(m).some((r) => [boxOf(o), ...reachOf(o)].some((x) => overlap(r, x, gap))))
}

/** Where to look from one place to see another. */
export const look = (ahead: number, right: number, toAhead: number, toRight: number) => (Math.round(Math.atan2(toRight - right, toAhead - ahead) / RAD) + 360) % 360
/** Things that stay as they are next to one another: everything turned, and moved to where the first place now is. */
export const together = (ahead: number, right: number, turn: number, props: Prop[]): Prop[] => {
  const [c, s] = [Math.cos(turn * RAD), Math.sin(turn * RAD)]
  return props.map((p) => ({ ...p, ahead: ahead + p.ahead * c - p.right * s, right: right + p.ahead * s + p.right * c, heading: (Math.round((p.heading + turn) * 10) / 10 + 360) % 360 }))
}

/** How far each thing may be from where the plan has it, in metres, and how much it may turn, in degrees. Nobody parks with a ruler. */
const LOOSE: Partial<Record<ObjectKind, [number, number]>> = {
  cone: [0.3, 180], 'traffic-drum': [0.25, 180], barrier: [0.15, 5], 'concrete-barrier': [0.06, 1.5], fence: [0.08, 2], barricade: [0.12, 6],
  pickup: [0.6, 14], van: [0.5, 10], 'dump-truck': [0.4, 7], 'hood-truck': [0.4, 7], 'water-truck': [0.3, 3], sweeper: [0.25, 3], mower: [0.5, 4], tug: [0.3, 4], 'fire-truck': [0.6, 9], 'tipping-truck': [0.2, 3], 'crane-lorry': [0.3, 5], 'utility-cart': [0.5, 14], 'skid-steer': [0.25, 5], 'mini-excavator': [0.2, 5], generator: [0.4, 14], 'light-tower': [0.4, 9], container: [0.2, 4], 'arrow-board': [0.3, 7],
  'soil-heap': [0.4, 40], 'gravel-heap': [0.3, 40], pipes: [0.3, 12], pallets: [0.4, 25], 'cable-drum': [0.5, 60], 'portable-toilet': [0.2, 8], roller: [0.2, 2.5],
  workers: [0.35, 18], 'workers-survey': [0.3, 15], 'workers-kneel': [0.25, 15], 'workers-rake': [0.3, 12], 'workers-guide': [0.4, 15], 'workers-talk': [0.5, 40], 'workers-walk': [0.3, 5], cracks: [0.4, 180], patch: [0.15, 4],
}
/** What goes a long way would end up somewhere else with a small turn. */
const TOGETHER: [number, number] = [0.35, 5], GOING: [number, number] = [0.25, 0.8]
/** These follow the pavement itself. */
const STRAIGHT: ObjectKind[] = ['paver', 'new-slab', 'white-line', 'yellow-line']

/** Numbers from 0 to 1 that are always the same for the same words. */
function dice(words: string) {
  let seed = 2166136261
  for (const c of words) seed = Math.imul(seed ^ c.charCodeAt(0), 16777619)
  return () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296 }
}

/**
 * The same things, each a little out of its place, and in another way for other words. Nothing comes closer to anything else than a hand,
 * unless it already was, and none leaves `within`. What comes together in the plan stays together.
 */
export function loosen(units: Prop[][], words: string, within: (p: Prop) => boolean = () => true): Prop[][] {
  const next = dice(words), made = [...units], way = (most: number) => (2 * next() - 1) * most
  for (const [i, unit] of made.entries()) {
    const [metres, degrees] = unit.some((p) => STRAIGHT.includes(p.kind)) ? [0, 0] : unit.some((p) => doing(p.kind, p.act)) ? GOING : unit.length > 1 ? TOGETHER : LOOSE[unit[0].kind] ?? [0, 0], others = made.flatMap((u, j) => (j === i ? [] : u)), [first] = unit
    if (!metres) continue
    for (let much = 1; much > 0.2; much *= 0.75) {
      const next_ = together(first.ahead + way(metres * much), first.right + way(metres * much), way(degrees * much), unit.map((p) => ({ ...p, ahead: p.ahead - first.ahead, right: p.right - first.right })))
      if (!next_.every((p) => within(p) && !others.some((o) => collide(p, o, 0.1)))) continue
      made[i] = next_
      break
    }
  }
  return made
}
