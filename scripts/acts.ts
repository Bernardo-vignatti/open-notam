// What an object does on a site, as an animation of its own: the same model with its way, its wheels and its arms on one clock, or switched off.
import { type Act, GEAR, middleOf, secondsOf, spotAt } from '../src/shared/notam/acts.ts'
import type { ObjectKind } from '../src/shared/types.ts'
import { boxOf, type Gltf, type Model, type Numbers, type Piece } from './lods.ts'
import { carried, gathered, type Joint, type Moves, type Track, valueAt } from './moves.ts'

/** The joint that takes all of the object along its way. */
export const WAY = 'way'
const FPS = 30, TURN = 0.0015, SLIDE = 0.002 // how often a way is measured, and what may be lost when a straight line says the same: radians and metres
const LITTLE = 0.01 // of something that is not there now

const less = (a: number[], b: number[]) => a.map((v, k) => v - b[k])
const times4 = ([x, y, z, w]: number[], [a, b, c, d]: number[]) => [w * a + x * d + y * c - z * b, w * b - x * c + y * d + z * a, w * c + x * b - y * a + z * d, w * d - x * a - y * b - z * c]
const dot = (a: number[], b: number[]) => a.reduce((sum, v, k) => sum + v * b[k], 0)
const along = (a: number[], b: number[], s: number) => { const v = a.map((x, k) => x + (b[k] - x) * s), size = v.length === 4 ? Math.hypot(...v) : 1; return v.map((x) => x / size) }
/** How far two values are from one another: radians for a turn, or else the unit of the value. */
const off = (a: number[], b: number[]) => (a.length === 4 ? 2 * Math.min(Math.hypot(...less(a, b)), Math.hypot(...a.map((v, k) => v + b[k]))) : Math.hypot(...less(a, b)))

export type Key = [at: number, value: number[]]
export const keysOf = ({ times, values }: Track): Key[] => { const width = values.length / times.length; return times.map((t, i) => [t, values.slice(i * width, (i + 1) * width)]) }
/** Turns go the short way from each key to the next, and no moment has two of them. */
function trackOf(keys: Key[]): Track {
  const kept: Key[] = []
  for (const [at, value] of keys) {
    const last = kept.at(-1)
    if (last && at - last[0] < 1e-4) continue
    kept.push([at, last && value.length === 4 && dot(last[1], value) < 0 ? value.map((v) => -v) : value])
  }
  const round = (v: number, digits: number) => Math.round(v * 10 ** digits) / 10 ** digits
  return { times: kept.map(([t]) => round(t, 4)), values: kept.flatMap(([, v]) => v.map((x) => round(x, 6))) }
}
/** Without the keys that a straight line between two others already gives. */
function thin(keys: Key[], loss: number): Key[] {
  const keep = new Set([0, keys.length - 1]), todo = [[0, keys.length - 1]]
  while (todo.length) {
    const [a, b] = todo.pop()!
    if (b - a < 2) continue
    const from = keys[a], to = keys[b], wide = from[1].length === 4 && dot(from[1], to[1]) < 0.5
    let worst = (a + b) >> 1, most = 0
    if (!wide) for (let i = a + 1; i < b; i++) { const miss = off(keys[i][1], along(from[1], to[1], (keys[i][0] - from[0]) / (to[0] - from[0]))); if (miss > most) { most = miss; worst = i } }
    if (wide || most > loss) { keep.add(worst); todo.push([a, worst], [worst, b]) }
  }
  return keys.filter((_, i) => keep.has(i))
}

/** A value at every moment of so many seconds that come again and again, without what a straight line says as well. */
export const sampled = (of: (clock: number) => number[], total: number, loss: number) => trackOf(thin(Array.from({ length: Math.round(total * FPS) + 1 }, (_, i): Key => { const t = Math.min(total, i / FPS); return [t, of(t % total)] }), loss))

/** What a joint does by itself, as often as it fits in the time of the act. */
function over(track: Track, seconds: number, total: number): Track {
  const often = Math.max(1, Math.round(total / seconds)), each = total / often, keys = keysOf(track)
  return trackOf(Array.from({ length: often }, (_, n) => keys.map(([t, v]): Key => [(n + t / seconds) * each, v])).flat())
}

/** What a joint does while the act has work for it, and where it waits in between. */
function during(track: Track, seconds: number, { work = [], ahead = 0 }: Act, total: number, gone: boolean): Track {
  const at = (clip: number) => valueAt(track, clip - seconds * Math.floor(clip / seconds + 1e-9)), rest = at(work.length ? work.at(-1)![3] : 0), own = track.times.slice(0, -1)
  const keys: Key[] = [], hidden = (v: number[]) => v.map((x) => x * LITTLE)
  if (!work.length || work[0][0] > 0) keys.push([0, gone ? hidden(rest) : rest])
  for (const [from, to, clip, until] of work) {
    const when = (c: number) => from + ((c - clip) / (until - clip)) * (to - from), low = Math.min(clip, until), high = Math.max(clip, until), marks: number[] = []
    for (let n = Math.floor(low / seconds); n * seconds < high; n++) for (const t of own) { const c = n * seconds + t; if (c > low + 1e-6 && c < high - 1e-6) marks.push(c) }
    if (gone && from > 0) keys.push([from - 0.2, hidden(at(clip))])
    keys.push([from, at(clip)], ...marks.sort((a, b) => (until > clip ? a - b : b - a)).map((c): Key => [when(c), at(c)]), [to, at(until)])
    if (gone && to < total) keys.push([to + 0.2, hidden(at(until))])
  }
  if (keys.at(-1)![0] < total) keys.push([total, keys.at(-1)![1]])
  // From the clock of the act to that of the simulator.
  const whole = trackOf(keys), cut = ahead % total
  if (!cut) return whole
  const all = keysOf(whole)
  return trackOf([[0, valueAt(whole, cut)], ...all.filter(([t]) => t > cut).map(([t, v]): Key => [t - cut, v]), ...all.filter(([t]) => t < cut).map(([t, v]): Key => [t - cut + total, v]), [total, valueAt(whole, cut)]])
}

/** The moves of a model as it does this. In the axes of glTF it looks along Z, its left is X, and something that goes ahead turns its wheels about X. */
export function acted(kind: ObjectKind, act: Act, moves: Moves): Moves {
  const total = secondsOf(act), { joints, seconds } = moves, gear = GEAR[kind], middle = middleOf(kind, act), goes = act.way.some(([, ...legs]) => legs.length)
  const clip = (track: Track, name: string, what: string) => (act.always || /^(?:spin|look)_/.test(name) ? over(track, seconds, total) : during(track, seconds, act, total, what === 'size' && !!act.hides && name.startsWith(act.hides)))
  /** Nothing at all, if that is where it is at rest. */
  const ever = (track: Track | undefined, rest: number[]) => (track && keysOf(track).some(([, v]) => off(v, rest) > 1e-3) ? track : undefined)
  const made = joints.map((joint): Joint => {
    const turn = ever(joint.turn && clip(joint.turn, joint.name, 'turn'), [0, 0, 0, 1]), slide = ever(joint.slide && clip(joint.slide, joint.name, 'slide'), less(joint.at, joints.find((j) => j.name === joint.parent)?.at ?? [0, 0, 0])), size = ever(joint.size && clip(joint.size, joint.name, 'size'), [1, 1, 1])
    const rolls = goes && gear && [...gear.rolls, ...gear.steers].includes(joint.name), steers = rolls && gear.steers.includes(joint.name)
    const wheel = rolls && sampled((t) => {
      const { gone, bend } = spotAt(kind, act, t), radius = typeof gear.radius === 'number' ? gear.radius : gear.radius[joint.name], round = gone / radius / 2, aside = steers ? -Math.atan(gear.base * bend) / 2 : 0
      const own = times4([0, Math.sin(aside), 0, Math.cos(aside)], [Math.sin(round), 0, 0, Math.cos(round)])
      return turn ? times4(own, valueAt(turn, t)) : own
    }, total, 0.01)
    return { name: joint.name, parent: joint.parent ?? (goes ? WAY : null), at: joint.at, ...((wheel || turn) && { turn: wheel || turn }), ...(slide && { slide }), ...(size && { size }) }
  })
  if (!goes) return { seconds: total, joints: made }
  const way: Joint = {
    name: WAY, parent: null, at: [0, 0, 0], stays: true,
    turn: ever(sampled((t) => { const half = (-spotAt(kind, act, t).heading * Math.PI) / 360; return [0, Math.sin(half), 0, Math.cos(half)] }, total, TURN), [0, 0, 0, 1]),
    slide: sampled((t) => { const s = spotAt(kind, act, t); return [middle.right - s.right, 0, s.ahead - middle.ahead] }, total, SLIDE),
  }
  return { seconds: total, joints: [way, ...made] }
}

/** The wheels that do not turn about their own middle, or are not as large as the ground that goes by under them: they would jump, or slide. */
export function crooked(kind: ObjectKind, model: Model, moves: Moves): string[] {
  const gear = GEAR[kind]
  return [...(gear?.rolls ?? []), ...(gear?.steers ?? [])].flatMap((name) => {
    const pieces = model.pieces.filter((p) => model.gltf.nodes[p.node].joint === name), at = moves.joints.find((j) => j.name === name)?.at
    if (!pieces.length || !at) return [`${name} has no wheel`]
    const { low, high } = boxOf(pieces), radius = typeof gear!.radius === 'number' ? gear!.radius : gear!.radius[name], away = Math.hypot((low[1] + high[1]) / 2 - at[1], (low[2] + high[2]) / 2 - at[2])
    return [...(away > 0.02 ? [`${name} is ${away.toFixed(2)} m from where it turns`] : []), ...(Math.abs((high[2] - low[2]) / 2 - radius) > 0.05 ? [`${name} is ${((high[2] - low[2]) / 2).toFixed(3)} m, not ${radius}`] : [])]
  })
}

const named = (model: Model, of: (joint?: string) => string | undefined): Model => ({ ...model, gltf: { ...model.gltf, nodes: model.gltf.nodes.map((n) => ({ ...n, joint: of(n.joint) })) } })
/** What stands still goes with what carries it, and then the way takes the rest. */
export function carriedBy(model: Model, moves: Moves): Model {
  const way = moves.joints.some((j) => j.name === WAY)
  return gathered(named(model, (joint) => joint ?? (way ? WAY : undefined)))
}

/** Where a joint has taken a point of the model by then, and how large it is. */
export function taken(moves: Moves, name: string | null | undefined, point: number[], now: number): number[] {
  const joint = moves.joints.find((j) => j.name === name)
  if (!joint) return point
  const at = moves.joints.find((j) => j.name === joint.parent)?.at ?? [0, 0, 0]
  return taken(moves, joint.parent, carried(moves, joint, point, now).map((v, k) => v + at[k]), now)
}
const sizeAt = (moves: Moves, name: string | null | undefined, now: number): number => { const joint = moves.joints.find((j) => j.name === name); return joint ? (joint.size ? valueAt(joint.size, now)[0] : 1) * sizeAt(moves, joint.parent, now) : 1 }

/** Everything where it is at a second of its movement, for good. */
export function still(model: Model, moves: Moves, now: number): Model {
  const { nodes } = model.gltf, pieces = model.pieces.flatMap((piece): Piece[] => {
    const { joint } = nodes[piece.node]
    if (!joint) return [piece]
    if (sizeAt(moves, joint, now) < 0.06) return []
    const origin = taken(moves, joint, [0, 0, 0], now), axes = [[1, 0, 0], [0, 1, 0], [0, 0, 1]].map((a) => less(taken(moves, joint, a, now), origin)), scale = sizeAt(moves, joint, now)
    /** Places, or with no origin the ways that something looks. */
    const turned = (values: Numbers, width: number, [x, y, z]: number[], by: number) => Float32Array.from(values, (v: number, i: number) => {
      const k = i % width, at = i - k
      return k > 2 ? v : [x, y, z][k] + (values[at] * axes[0][k] + values[at + 1] * axes[1][k] + values[at + 2] * axes[2][k]) / by
    })
    const { POSITION, NORMAL, TANGENT } = piece.attributes, places = turned(POSITION, 3, origin, 1)
    // What a bucket takes up waits under the ground.
    if (places.every((v, i) => i % 3 !== 1 || v < 0)) return []
    return [{ ...piece, attributes: { ...piece.attributes, POSITION: places, NORMAL: turned(NORMAL, 3, [0, 0, 0], scale), ...(TANGENT && { TANGENT: turned(TANGENT, 4, [0, 0, 0], scale) }) } }]
  })
  return gathered(named({ ...model, pieces }, () => undefined))
}

/** Switched off: no lamp shines, and those that flashed are like the rest of it. */
export function unlit({ gltf, pieces }: Model): Model {
  const nodes: Gltf['nodes'] = gltf.nodes.map((n) => (n.name?.startsWith('flash_') ? { ...n, name: `dark_${n.name}` } : n))
  return gathered({ pieces, gltf: { ...gltf, nodes, materials: gltf.materials?.map((m) => { const { emissiveTexture: _, ...rest } = m as { emissiveTexture?: object }; return { ...rest, emissiveFactor: [0, 0, 0] } }) } })
}

/** A smaller or a larger one. */
export const scaled = (model: Model, size: number): Model => ({ ...model, pieces: model.pieces.map((p) => ({ ...p, attributes: { ...p.attributes, POSITION: p.attributes.POSITION.map((v: number) => v * size) as Float32Array } })) })

/** The same thing in a darker colour. It needs no pictures of its own. */
export const darker = ({ gltf, pieces }: Model, much: number): Model => ({ pieces, gltf: { ...gltf, materials: gltf.materials?.map((m) => { const paint = (m as { pbrMetallicRoughness?: { baseColorFactor?: number[] } }).pbrMetallicRoughness, [r, g, b, a] = paint?.baseColorFactor ?? [1, 1, 1, 1]; return { ...m, pbrMetallicRoughness: { ...paint, baseColorFactor: [r * much, g * much, b * much, a] } } }) } })

/** All the room that it takes along its way, from its middle. */
export function reachOf({ pieces }: Model, kind: ObjectKind, act: Act): { low: number[]; high: number[] } {
  const { low, high } = boxOf(pieces), middle = middleOf(kind, act), total = secondsOf(act)
  const corners = [[low[0], low[2]], [low[0], high[2]], [high[0], low[2]], [high[0], high[2]]], far = { low: [Infinity, low[1], Infinity], high: [-Infinity, high[1], -Infinity] }
  for (let t = 0; t < total; t += 0.25) {
    const s = spotAt(kind, act, t), a = (-s.heading * Math.PI) / 180, [c, d] = [Math.cos(a), Math.sin(a)]
    for (const [x, z] of corners) for (const [k, v] of [[0, x * c + z * d + middle.right - s.right], [2, z * c - x * d + s.ahead - middle.ahead]]) { far.low[k] = Math.min(far.low[k], v); far.high[k] = Math.max(far.high[k], v) }
  }
  return far
}
