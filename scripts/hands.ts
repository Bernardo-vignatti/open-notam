// What the hands do in a cab, and what they hold: the steering wheel turns with the wheels on the ground and passes from hand to hand, and a lever leans as far as what it moves is fast.
// The arms bend for that, so they are a skin over a few bones, and only where somebody is close enough to see it. Everything else of the machine stays in stiff pieces.
import { type Act, GEAR, secondsOf, spotAt } from '../src/shared/notam/acts.ts'
import type { ObjectKind } from '../src/shared/types.ts'
import { sampled, WAY } from './acts.ts'
import { parts } from './crew.ts'
import { compact, type Gltf, type Model, type Numbers, type Piece } from './lods.ts'
import { type Joint, type Moves, type Track, valueAt } from './moves.ts'

type Vec = number[]
/** Of a seat, by models/seats.py: the wheel in front of it, and the levers on both sides. */
export interface Held { wheel?: { at: Vec; up: Vec; r: number }; levers: { right?: { at: Vec; foot: Vec }; left?: { at: Vec; foot: Vec } } }
/** Somebody in a seat: where their shoulders, elbows and wrists are then, in the axes of the vehicle. */
export interface Arms { right: [Vec, Vec, Vec]; left: [Vec, Vec, Vec] }

const less = (a: Vec, b: Vec) => a.map((v, k) => v - b[k]), plus = (a: Vec, b: Vec) => a.map((v, k) => v + b[k]), by = (a: Vec, s: number) => a.map((v) => v * s)
const dot = (a: Vec, b: Vec) => a.reduce((sum, v, k) => sum + v * b[k], 0), long = (a: Vec) => Math.hypot(...a), unit = (a: Vec) => by(a, 1 / (long(a) || 1))
const cross = ([a, b, c]: Vec, [x, y, z]: Vec) => [b * z - c * y, c * x - a * z, a * y - b * x]
const join = ([x, y, z, w]: Vec, [a, b, c, d]: Vec) => [w * a + x * d + y * c - z * b, w * b - x * c + y * d + z * a, w * c + x * b - y * a + z * d, w * d - x * a - y * b - z * c]
const back = ([x, y, z, w]: Vec) => [-x, -y, -z, w]
const about = (axis: Vec, angle: number) => [...by(axis, Math.sin(angle / 2)), Math.cos(angle / 2)]
const turned = (q: Vec, v: Vec) => { const t = by(cross(q, v), 2); return plus(plus(v, by(t, q[3])), cross(q, t)) }
/** The shortest turn from one way to another. */
const onto = (from: Vec, to: Vec) => { const [a, b] = [unit(from), unit(to)], q = [...cross(a, b), 1 + dot(a, b)]; return by(q, 1 / long(q)) }

/** How many times the steering wheel turns while the wheels on the ground turn once: fewer than in a real one, as nobody in there is in a hurry. */
const GEARED = 6, REGRIP = 0.62, LEAN = 0.2
/** How large a machine is on the screen when anybody can see what its hands do. */
export const HANDS = 0.15
/** Those that bend in the middle or brake one side steer as if they were this long. */
const BENDS = 2.2
/** What each lever does: with which joint it goes ahead and back, and with which one aside. Most of them as on any excavator. */
const LEVERS: Partial<Record<ObjectKind, { left?: [ahead?: string, aside?: string]; right?: [ahead?: string, aside?: string] }>> = {
  excavator: { left: ['arm', 'house'], right: ['boom', 'bucket'] }, 'mini-excavator': { left: ['arm', 'house'], right: ['boom', 'bucket'] }, 'backhoe-loader': { left: ['dipper', 'king'], right: ['boom', 'scoop'] },
  'wheel-loader': { right: ['arms', 'crank'] }, crane: { left: [undefined, 'top'], right: ['hook'] }, 'tower-crane': { left: ['trolley', 'top'], right: ['hook'] },
  'skid-steer': { left: [WAY], right: [WAY] }, roller: { right: [WAY] },
}

/** From zero up, down to the same below it, and back: each step as long as that of the value. One hand holds the wheel while the other one slides along it, and then they change. */
const handed = (angle: number) => { const s = (((angle + REGRIP) % (4 * REGRIP)) + 4 * REGRIP) % (4 * REGRIP); return s < 2 * REGRIP ? s - REGRIP : 3 * REGRIP - s }

/** The elbow, for a hand somewhere else: as far from both as it was, and on the same side. */
function bent([shoulder, elbow, wrist]: [Vec, Vec, Vec], hand: Vec): Vec {
  const upper = long(less(elbow, shoulder)), fore = long(less(wrist, elbow)), way = less(hand, shoulder), far = Math.min(long(way), (upper + fore) * 0.999), ahead = unit(way)
  const along = (upper ** 2 - fore ** 2 + far ** 2) / (2 * far), aside = Math.sqrt(Math.max(0, upper ** 2 - along ** 2)), was = less(elbow, shoulder)
  return plus(shoulder, plus(by(ahead, along), by(unit(less(was, by(ahead, dot(was, ahead)))), aside)))
}

/** How fast a joint is at a moment, and which way: with a sign, as it goes to and fro. The most is 1. */
function speedOf(joint: Joint | undefined, total: number): ((now: number) => number) | undefined {
  const track = joint?.turn ?? joint?.slide
  if (!joint || !track) return
  const turns = track === joint.turn, step = 0.25, at = (t: number) => valueAt(track, ((t % total) + total) % total)
  const rates = Array.from({ length: Math.ceil(total / step) }, (_, i) => {
    const [a, b] = [at(i * step - step), at(i * step + step)]
    if (!turns) return less(b, a)
    const q = join(b, back(a)); return by(q.slice(0, 3), q[3] < 0 ? -2 : 2)
  })
  const main = rates.reduce((a, b) => (long(b) > long(a) ? b : a)), axis = unit(main)
  if (long(main) < 1e-3) return
  const most = [...rates.map((r) => Math.abs(dot(r, axis)))].sort((a, b) => a - b)[Math.floor(rates.length * 0.97)] || long(main), values = rates.map((r) => Math.max(-1, Math.min(1, dot(r, axis) / most)))
  const smooth = values.map((_, i) => [-1, 0, 1].reduce((sum, d) => sum + values.at((i + d) % values.length)! / 3, 0))
  return (now) => { const i = (((now % total) + total) % total) / step, n = Math.floor(i), s = i - n; return smooth[n % smooth.length] * (1 - s) + smooth[(n + 1) % smooth.length] * s }
}

/** How fast all of it goes ahead, or back. */
function going(kind: ObjectKind, act: Act | undefined, total: number): ((now: number) => number) | undefined {
  if (!act?.way.some(([, ...legs]) => legs.length)) return
  const at = (t: number) => { const s = ((t % total) + total) % total, [a, b] = [spotAt(kind, act, Math.max(0, s - 0.4)), spotAt(kind, act, Math.min(total - 1e-6, s + 0.4))]; return b.gone - a.gone }
  const most = Math.max(...Array.from({ length: Math.ceil(total * 2) }, (_, i) => Math.abs(at(i / 2))))
  return (now) => at(now) / most
}

const SIDES = ['right', 'left'] as const, PARTS = ['upper', 'fore', 'hand'] as const
/** The bones of the one in a seat, in the order that the skin has them: what stays, and each arm. */
export const bonesOf = (seat: number) => [`sits_${seat}`, ...SIDES.flatMap((side) => PARTS.map((part) => `${part}_${side}_${seat}`))]
export const wheelOf = (seat: number) => `steers_${seat}`, leverOf = (side: string, seat: number) => `holds_${side}_${seat}`

/**
 * The joints of what is held and of the arms, for the moves that the machine has in the end: on its way, or by itself with no act. `on`: what carries the seat.
 * Nothing if nothing there moves: then the hands rest where they are.
 */
export function handling(kind: ObjectKind, act: Act | undefined, moves: Moves, { wheel, levers }: Held, arms: Arms, seat: number, on: string | null): Joint[] {
  const total = act ? secondsOf(act) : moves.seconds, gear = GEAR[kind], goes = !!act?.way.some(([, ...legs]) => legs.length), root = on ?? (goes ? WAY : null)
  const joints: Joint[] = [], place: Partial<Record<string, (now: number) => { turn: Vec; hand: Vec }>> = {}
  const joint = (name: string, parent: string | null, at: Vec, turn?: Track): Joint => ({ name, parent, at, stays: true, ...(turn && { turn }) })
  if (wheel && goes && gear) {
    const angle = (t: number) => GEARED * Math.atan((gear.base || BENDS) * spotAt(kind, act!, t).bend)
    // To the right is clockwise for who looks down on it, and its axis points at them.
    const turn = sampled((t) => about(wheel.up, -angle(t)), total, 0.012)
    joints.push(joint(wheelOf(seat), root, wheel.at, turn))
    for (const [side, way] of [['right', -1], ['left', 1]] as const) if (!levers[side]) place[side] = (t) => { const q = about(wheel.up, way * handed(angle(t))); return { turn: q, hand: plus(wheel.at, turned(q, less(arms[side][2], wheel.at))) } }
  }
  for (const side of SIDES) {
    const lever = levers[side], names = LEVERS[kind]?.[side]
    if (!lever || !names) continue
    const [ahead, aside] = names.map((name) => (name === WAY ? going(kind, act, total) : speedOf(moves.joints.find((j) => j.name === name), total)))
    if (!ahead && !aside) continue
    const lean = (t: number) => join(about([1, 0, 0], LEAN * (ahead?.(t) ?? 0)), about([0, 0, 1], LEAN * (aside?.(t) ?? 0)))
    joints.push(joint(leverOf(side, seat), root, lever.foot, sampled(lean, total, 0.012)))
    place[side] = (t) => { const q = lean(t); return { turn: q, hand: plus(lever.foot, turned(q, less(arms[side][2], lever.foot))) } }
  }
  if (!Object.keys(place).length) return joints
  const [sits, ...bones] = bonesOf(seat), middle = by(plus(arms.right[0], arms.left[0]), 0.5)
  joints.push(joint(sits, root, middle))
  for (const [i, side] of SIDES.entries()) {
    const [shoulder, elbow, wrist] = arms[side], [upper, fore, hand] = bones.slice(i * 3, i * 3 + 3)
    const at = (t: number) => { const { turn, hand: to } = place[side]!(t), now = bent(arms[side], to), q = onto(less(elbow, shoulder), less(now, shoulder)), r = onto(less(wrist, elbow), less(to, now)); return { q, r: join(back(q), r), s: join(back(r), turn) } }
    const all = place[side] && { q: sampled((t) => at(t).q, total, 0.006), r: sampled((t) => at(t).r, total, 0.006), s: sampled((t) => at(t).s, total, 0.01) }
    joints.push(joint(upper, sits, shoulder, all?.q), joint(fore, upper, elbow, all?.r), joint(hand, fore, wrist, all?.s))
  }
  return joints
}

/** What each point of a body follows of these few bones, from the four of all its bones that it has: the arm, the forearm with the cuff, the hand, and the rest of it stays. */
export function asSkin(count: number, names: string[], bonesAt: (i: number) => { bones: number[]; shares: number[] }): Record<string, Numbers> {
  const few = names.map((name) => { const [, part, side] = /_(arm|forearm|cuff|hand)_([rl])$/.exec(name) ?? []; return part ? 1 + (side === 'l' ? 3 : 0) + { arm: 0, forearm: 1, cuff: 1, hand: 2 }[part as 'arm'] : 0 })
  const joints = new Uint8Array(count * 4), weights = new Float32Array(count * 4)
  for (let i = 0; i < count; i++) {
    const { bones, shares } = bonesAt(i), to = new Map<number, number>()
    shares.forEach((s, k) => { if (s > 0) to.set(few[bones[k]], (to.get(few[bones[k]]) ?? 0) + s) })
    const all = [...to], sum = all.reduce((x, [, s]) => x + s, 0)
    all.forEach(([bone, s], k) => { joints[i * 4 + k] = bone; weights[i * 4 + k] = s / sum })
  }
  return { JOINTS_0: joints, WEIGHTS_0: weights }
}

/** The wheel and the levers of a seat as pieces of their own, on the joints that turn them. `simple`: a version that may have lost the levers, as thin as they are. */
export function freed(model: Model, hands: Joint[], { wheel, levers, on }: Held & { on: string | null }, seat: number, simple = false): Model {
  const has = (name: string) => hands.some((j) => j.name === name), cuts: { name: string; holds: (p: Vec) => boolean }[] = []
  if (wheel && has(wheelOf(seat))) cuts.push({ name: wheelOf(seat), holds: (p) => { const d = less(p, wheel.at), along = dot(d, wheel.up); return along > -0.09 && along < 0.06 && long(less(d, by(wheel.up, along))) < wheel.r + 0.03 } })
  for (const side of SIDES) {
    const lever = levers[side]
    if (!lever || !has(leverOf(side, seat))) continue
    const way = less(lever.at, lever.foot), high = long(way), up = unit(way)
    cuts.push({ name: leverOf(side, seat), holds: (p) => { const d = less(p, lever.foot), along = dot(d, up); return along > -0.04 && along < high + 0.09 && long(less(d, by(up, along))) < 0.062 } })
  }
  if (!cuts.length) return model
  const nodes: Gltf['nodes'] = [...model.gltf.nodes], found = new Set<string>()
  const pieces = model.pieces.flatMap((piece): Piece[] => {
    const node = nodes[piece.node], { POSITION: p } = piece.attributes
    if (node.bones || (node.joint ?? null) !== on) return [piece]
    const of = parts(piece), out = cuts.map(() => new Set<number>()), last = cuts.map(() => new Set<number>())
    for (let i = 0; i < of.length; i++) cuts.forEach(({ holds }, c) => (holds([p[i * 3], p[i * 3 + 1], p[i * 3 + 2]]) ? last : out)[c].add(of[i]))
    const whose = (t: number) => cuts.findIndex((_, c) => last[c].has(of[piece.indices[t]]) && !out[c].has(of[piece.indices[t]])), groups = new Map<number, number[]>()
    for (let t = 0; t < piece.indices.length; t += 3) { const c = whose(t); const all = groups.get(c); if (all) all.push(t); else groups.set(c, [t]) }
    if (groups.size === 1 && groups.has(-1)) return [piece]
    return [...groups].map(([c, all]) => {
      const indices = Uint32Array.from(all.flatMap((t) => [...piece.indices.subarray(t, t + 3)]))
      if (c < 0) return compact({ ...piece, indices })
      const { name } = cuts[c]
      found.add(name)
      nodes.push({ ...node, name: `held_${name}`, joint: name, extensions: { ASOBO_unique_id: { id: `held_${name}` } } })
      return compact({ ...piece, node: nodes.length - 1, indices })
    })
  })
  const lost = cuts.filter((c) => !found.has(c.name))
  if (lost.length && !simple) throw new Error(`Nothing there for ${lost.map((c) => c.name).join(', ')}`)
  return { pieces, gltf: { ...model.gltf, nodes, scenes: [{ ...model.gltf.scenes[0], nodes: nodes.map((_, i) => i) }] } }
}
