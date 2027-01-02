// How the parts of a machine move: what models/moves.py wrote for each joint, for every version of the model.
import type { Gltf, Model, Numbers, Piece } from './lods.ts'

/** Values at some moments, in the axes of glTF and next to the joint that carries it. Between two of them, a straight line. */
export interface Track { times: number[]; values: number[] }
/** `at` is the point it turns about, in the model at rest. What it does not have, it does not do. `stays`: no version may go without it. */
export interface Joint { name: string; parent: string | null; at: number[]; turn?: Track; slide?: Track; size?: Track; stays?: true }
/** `bends`: the joints are bones, and each point of what is drawn follows up to four of them. */
export interface Moves { seconds: number; joints: Joint[]; bends?: boolean }

/** The name of the animation, the same in every version: one that lacks it could stop it in the others. */
export const WORK = 'work'
const MOMENTS = 24
const BEHIND = 0.15, SMALL = 0.04 // what is further than this from its place, in metres, and less than this of all there is to see, is better not there
const away = (a: number[], b: number[]) => a.map((v, k) => v - b[k])
const restOf = ({ joints }: Moves, { at, parent }: Joint) => away(at, joints.find((j) => j.name === parent)?.at ?? [0, 0, 0])

export function valueAt({ times, values }: Track, now: number) {
  const width = values.length / times.length, next = Math.max(1, times.findIndex((t) => t >= now)), s = (now - times[next - 1]) / (times[next] - times[next - 1])
  const made = Array.from({ length: width }, (_, k) => values[(next - 1) * width + k] * (1 - s) + values[next * width + k] * s), size = Math.hypot(...made)
  return width === 4 ? made.map((v) => v / size) : made
}

/** Where a joint takes a point of the model, as seen from the joint that carries it. */
export function carried(moves: Moves, joint: Joint, point: number[], now: number) {
  const [x, y, z, w] = joint.turn ? valueAt(joint.turn, now) : [0, 0, 0, 1], size = joint.size ? valueAt(joint.size, now)[0] : 1
  const [a, b, c] = away(point, joint.at).map((v) => v * size), [i, j, k] = [2 * (y * c - z * b), 2 * (z * a - x * c), 2 * (x * b - y * a)]
  const moved = [a + w * i + y * k - z * j, b + w * j + z * i - x * k, c + w * k + x * j - y * i], slide = joint.slide ? valueAt(joint.slide, now) : restOf(moves, joint)
  return moved.map((v, n) => v + slide[n])
}

/** How far the parts of a joint go, how large they are, and how much there is to see of them. */
function measure(moves: Moves, joint: Joint, pieces: Piece[]) {
  if (!pieces.length) return { far: 0, size: 0, area: 0 }
  const low = [Infinity, Infinity, Infinity], high = [-Infinity, -Infinity, -Infinity]
  for (const { attributes: { POSITION } } of pieces) POSITION.forEach((v: number, i: number) => { low[i % 3] = Math.min(low[i % 3], v); high[i % 3] = Math.max(high[i % 3], v) })
  const corners = Array.from({ length: 8 }, (_, n) => [0, 1, 2].map((k) => ((n >> k) & 1 ? high[k] : low[k]))), rest = corners.map((p) => away(p, moves.joints.find((j) => j.name === joint.parent)?.at ?? [0, 0, 0]))
  const far = Array.from({ length: MOMENTS }, (_, m) => corners.map((p, n) => Math.hypot(...away(carried(moves, joint, p, (moves.seconds * m) / MOMENTS), rest[n]))))
  return { far: Math.max(...far.flat()), size: Math.hypot(...away(high, low)), area: areaOf(pieces) }
}

const areaOf = (pieces: Piece[]) => pieces.reduce((sum, { indices, attributes: { POSITION: p } }) => {
  for (let t = 0; t < indices.length; t += 3) {
    const [a, b, c] = [0, 1, 2].map((k) => [0, 1, 2].map((n) => p[indices[t + k] * 3 + n])), [u, v] = [away(b, a), away(c, a)]
    sum += Math.hypot(u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]) / 2
  }
  return sum
}, 0)

/** One piece out of several with the same paint. */
function fuse(pieces: Piece[]): Piece {
  const counts = pieces.map((p) => p.attributes.POSITION.length / 3), joined = (of: (p: Piece, i: number) => ArrayLike<number>, Kind: new (n: number) => Numbers) => {
    const parts = pieces.map(of), out = new Kind(parts.reduce((sum, p) => sum + p.length, 0))
    parts.reduce((at, p) => { out.set(p, at); return at + p.length }, 0)
    return out
  }
  const shift = counts.map((_, i) => counts.slice(0, i).reduce((a, b) => a + b, 0))
  return {
    ...pieces[0], indices: joined((p, i) => p.indices.map((v) => v + shift[i]), Uint32Array) as Uint32Array,
    attributes: Object.fromEntries(Object.entries(pieces[0].attributes).map(([name, values]) => [name, joined((p) => p.attributes[name], values.constructor as new (n: number) => Numbers)])),
  }
}

/** The same model with one piece for all that goes together in the same paint. */
export function gathered(model: Model): Model {
  const { nodes } = model.gltf, groups = new Map<string, Piece[]>()
  for (const p of model.pieces) {
    const { joint, bones, name = '' } = nodes[p.node], key = [joint, bones, p.material, name.startsWith('flash_') && name, Object.keys(p.attributes)].join()
    groups.set(key, [...(groups.get(key) ?? []), p])
  }
  return groups.size < model.pieces.length ? { ...model, pieces: [...groups.values()].map((g) => (g.length > 1 ? fuse(g) : g[0])) } : model
}

/** Without the joints that do nothing: what they have goes with what carries them. */
export function busy(model: Model, moves: Moves): { model: Model; moves: Moves } {
  const idle = new Map(moves.joints.filter((j) => !j.turn && !j.slide && !j.size && !j.stays).map((j) => [j.name, j.parent]))
  // The points of a skin say which bone they follow by its number.
  if (!idle.size || moves.bends) return { model, moves }
  const on = (name?: string | null): string | null => { let at = name ?? null; while (at !== null && idle.has(at)) at = idle.get(at)!; return at }
  return {
    moves: { ...moves, joints: moves.joints.filter((j) => !idle.has(j.name)).map((j) => ({ ...j, parent: on(j.parent) })) },
    model: gathered({ ...model, gltf: { ...model.gltf, nodes: model.gltf.nodes.map((n) => ({ ...n, joint: on(n.joint) ?? undefined })) } }),
  }
}

/**
 * The same model in at most this many pieces, as MSFS limits them by size on the screen. What is missed the least stops moving by itself
 * and goes along with what carries it. Left out is what comes and goes, like the soil in a bucket, and what is small and would stay behind, like a rod in the air.
 */
export function fewer(model: Model, moves: Moves, most: number): Model {
  const nodes = model.gltf.nodes.map((n) => ({ ...n })), left = new Set(moves.joints)
  let { pieces } = model
  const whole = areaOf(pieces)
  const ofJoint = ({ name }: Joint) => pieces.filter((p) => nodes[p.node].joint === name)
  while (pieces.length > most) {
    const before = pieces.length
    pieces = gathered({ gltf: { ...model.gltf, nodes }, pieces }).pieces
    if (pieces.length < before) continue
    // The first one may be the way of the whole thing, and then it stays: without it that would be somewhere else.
    // Bones with no skin here are in nobody's way.
    const ends = [...left].filter((j) => !j.stays).filter((j) => ![...left].some((o) => o.parent === j.name && !(o.stays && !ofJoint(o).length))).map((joint) => ({ joint, ...measure(moves, joint, ofJoint(joint)) }))
    // Of a skin nothing stays behind: there is no more to gain.
    if (!ends.length || moves.bends) break
    const { joint, far, area } = ends.reduce((a, b) => (b.far * b.size < a.far * a.size ? b : a))
    left.delete(joint)
    if (joint.size || (far > BEHIND && area < SMALL * whole)) { const gone = ofJoint(joint); pieces = pieces.filter((p) => !gone.includes(p)) }
    // Lights weigh nothing, and have to be the same in every version.
    for (const n of nodes) if (n.joint === joint.name && n.mesh !== undefined) n.joint = joint.parent ?? undefined
  }
  return { gltf: { ...model.gltf, nodes }, pieces }
}

/** What models/moves.py wrote for each point, in the nine numbers of three attributes: four bones, and how much it follows each. */
const BONES = ['_BONE_A', '_BONE_B', '_BONE_C']

/** The same as glTF has it. The shares of a point add up to 1. */
export function onBones(piece: Piece): Piece {
  const [a, b, c] = BONES.map((name) => piece.attributes[name]), rest = Object.fromEntries(Object.entries(piece.attributes).filter(([name]) => !BONES.includes(name)))
  if (!a || !b || !c) throw new Error('A part of somebody follows no bone')
  const count = a.length / 3, joints = new Uint8Array(count * 4), shares = new Float32Array(count * 4)
  for (let i = 0; i < count; i++) {
    const nine = [a, b, c].flatMap((v) => [...v.subarray(i * 3, i * 3 + 3)]), share = nine.slice(4, 8), sum = share.reduce((x, y) => x + y, 0)
    // A bone it does not follow is number 0, as glTF asks.
    joints.set(nine.slice(0, 4).map((n, k) => (share[k] > 0 ? Math.round(n) : 0)), i * 4)
    shares.set(share.map((v) => v / sum), i * 4)
  }
  return { ...piece, attributes: { ...rest, JOINTS_0: joints, WEIGHTS_0: shares } }
}

/** The nodes of the joints, one inside the other, with what each one carries, and the animation that moves them. */
export function rig(nodes: Gltf['nodes'], roots: number[], moves: Moves, add: (values: Float32Array, width: number) => number) {
  const first = nodes.length, number = (name: string | null) => first + moves.joints.findIndex((j) => j.name === name)
  const within = (name: string) => [...roots.filter((n) => nodes[n].joint === name), ...moves.joints.flatMap((j, i) => (j.parent === name ? [first + i] : []))]
  const made = moves.joints.map((joint) => {
    const children = within(joint.name)
    return { name: joint.name, translation: restOf(moves, joint), ...(children.length && { children }), extensions: { ASOBO_unique_id: { id: joint.name } } }
  })
  // A skin for each part that has bones of its own. At rest every bone is where its node is, with no turn. MSFS wants all of a skin under one node, and that is the joint that carries it.
  const skins: object[] = [], skinOf = (joint: string, bones: string[]) => {
    const all = bones.map((name) => moves.joints.findIndex((j) => j.name === name))
    if (all.includes(-1)) throw new Error(`A skin follows ${bones[all.indexOf(-1)]}, and there is no such joint`)
    return skins.push({ name: `skin_${joint}`, skeleton: number(joint), joints: all.map((i) => first + i), inverseBindMatrices: add(Float32Array.from(all.flatMap((i) => { const [x, y, z] = moves.joints[i].at; return [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, -x, -y, -z, 1] })), 16) }) - 1
  }
  const kept = nodes.map(({ joint, bones, ...node }) => {
    if (bones && joint && node.mesh !== undefined) return { ...node, skin: skinOf(joint, bones) }
    const at = moves.joints.find((j) => j.name === joint)?.at
    return at && node.translation ? { ...node, translation: away(node.translation, at) } : node
  })
  const seen = new Map<string, number>(), samplers: object[] = [], channels: object[] = []
  for (const joint of moves.joints) for (const [what, path] of [['turn', 'rotation'], ['slide', 'translation'], ['size', 'scale']] as const) {
    const track = joint[what]
    if (!track) continue
    const times = track.times.join()
    if (!seen.has(times)) seen.set(times, add(Float32Array.from(track.times), 1))
    channels.push({ sampler: samplers.length, target: { node: number(joint.name), path } })
    samplers.push({ input: seen.get(times), output: add(Float32Array.from(track.values), path === 'rotation' ? 4 : 3), interpolation: 'LINEAR' })
  }
  const animations = [{ name: WORK, channels, samplers }]
  if (moves.bends) {
    // At rest every bone is where its node is, with no turn, and the simulator takes that for the way the skin was made. It wants all of a skin under one node.
    const turned = moves.joints.flatMap(({ at: [x, y, z] }) => [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, -x, -y, -z, 1]), people = first + made.length
    const children = [...roots, ...moves.joints.flatMap((j, i) => (j.parent ? [] : [first + i]))]
    return {
      nodes: [...kept.map((n) => (n.mesh === undefined ? n : { ...n, skin: 0 })), ...made, { name: 'people', children, extensions: { ASOBO_unique_id: { id: 'people' } } }], roots: [people], animations,
      skins: [{ name: 'people', skeleton: people, joints: moves.joints.map((_, i) => first + i), inverseBindMatrices: add(Float32Array.from(turned), 16) }],
    }
  }
  return { nodes: [...kept, ...made], roots: [...roots.filter((n) => !nodes[n].joint), ...moves.joints.flatMap((j, i) => (j.parent ? [] : [first + i]))], animations, ...(skins.length && { skins }) }
}
