// Who works the machines. Somebody is in there while a machine works or drives, and nobody in one that only stands or is switched off.
// Each of them is painted once (models/seats.py), and here they take the pose for a seat and become a piece of the machine, and one more for the head, which looks around.
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { type Act, actOf } from '../src/shared/notam/acts.ts'
import type { Crew, ObjectKind } from '../src/shared/types.ts'
import { taken } from './acts.ts'
import { type Arms, asSkin, bonesOf, freed, handling, HANDS, type Held } from './hands.ts'
import { compact, mostDraws, mostVertices, readModel, simplify, verticesOf, type Gltf, type Model, type Numbers, type Piece } from './lods.ts'
import type { Joint, Moves, Track } from './moves.ts'
import { open, shrink, used, type Raw } from './pictures.ts'

/** The seats that are taken in each of them, by their names in models/seats.py. */
export const CREW: Partial<Record<ObjectKind, string[]>> = {
  'dump-truck': ['lorry'], 'tipping-truck': ['lorry_b'], 'concrete-mixer': ['lorry'], 'crane-lorry': ['lorry_b'], sweeper: ['lorry_b'], 'hood-truck': ['hood'], 'water-truck': ['hood_b'],
  // One drives, and the other one looks after the guns from behind.
  'paint-truck': ['hood_b', 'painter'],
  mower: ['tractor'], tug: ['tug'], 'fire-truck': ['fire'], pickup: ['pickup'], van: ['van'], 'utility-cart': ['cart'], 'wheel-loader': ['loader'], roller: ['roller'], 'backhoe-loader': ['backhoe'], excavator: ['excavator'], 'mini-excavator': ['mini'], 'skid-steer': ['skid'],
  // The lorry under a crane stands still: who works it is in the cab that turns.
  crane: ['crane'], 'tower-crane': ['tower'], paver: ['paver'], 'milling-machine': ['desk'],
}
/** By themselves these only stand somewhere with their lamps on. They drive when they have somewhere to go. */
const STANDS: ObjectKind[] = ['pickup', 'utility-cart']
/** Whether it works, and so has somebody in it. */
export function manned(kind: ObjectKind, name?: string): boolean {
  const act = actOf(kind, name)
  return !!CREW[kind] && (name ? !!act && ('way' in act || 'taller' in act) : !STANDS.includes(kind))
}

const WHO: Crew[] = ['crew-cap', 'crew-bun', 'crew-helmet', 'crew-stand']
/** Behind glass nobody sees more than half of the detail. */
const WIDTH: Record<Crew, number> = { 'crew-cap': 512, 'crew-bun': 512, 'crew-helmet': 1024, 'crew-stand': 1024 }, SMALL = 256
export const titleOf = (who: Crew) => `OpenNOTAM_${who.split('-').map((w) => w[0].toUpperCase() + w.slice(1)).join('')}`
/** Those that are in some machine of this kind. */
export const whoIn = (models: string, kind: ObjectKind): Crew[] => (CREW[kind] ? WHO.filter((who) => posesOf(models, who).seats.some((s) => CREW[kind]!.includes(s.name))) : [])

interface Seat extends Held { name: string; at: number[]; middle: number[]; size: number; back: boolean; on: string | null }
const posesOf = (models: string, who: Crew): Moves & { seats: Seat[] } => JSON.parse(readFileSync(join(models, `${titleOf(who)}_MOVES.json`), 'utf8'))

const BONES = ['_BONE_A', '_BONE_B', '_BONE_C']
/** The points of a piece, each with the four bones it follows and how much. */
const bonesAt = ({ attributes }: Piece, i: number) => { const nine = BONES.flatMap((b) => [...attributes[b].subarray(i * 3, i * 3 + 3)]); return { bones: nine.slice(0, 4).map(Math.round), shares: nine.slice(4, 8) } }

/** For each point of a piece, one that stands for all of the part it is in: what hangs together, also where the paint is cut. */
export function parts({ indices, attributes: { POSITION: p } }: Piece): Int32Array {
  const count = p.length / 3, first = new Map<string, number>(), of = Int32Array.from({ length: count }, (_, i) => i)
  const root = (i: number): number => { while (of[i] !== i) i = of[i] = of[of[i]]; return i }
  for (let i = 0; i < count; i++) { const key = `${p[i * 3].toFixed(4)} ${p[i * 3 + 1].toFixed(4)} ${p[i * 3 + 2].toFixed(4)}`, same = first.get(key); if (same === undefined) first.set(key, i); else of[root(i)] = root(same) }
  for (let t = 0; t < indices.length; t += 3) { const a = root(indices[t]); of[root(indices[t + 1])] = a; of[root(indices[t + 2])] = root(a) }
  return of.map((_, i) => root(i))
}

const PANE = 0.35, CLEAR = 0.5
/** The glass of a cab as clear as it has to be to see who is behind it. The lenses of the lamps are small or have a colour of their own, and stay as they are. */
export function cleared(picture: Raw, { pieces }: Model, material: number): Raw {
  const panes = pieces.filter((p) => p.material === material).map((piece): Piece => {
    const of = parts(piece), room = new Map<number, number[]>(), { POSITION: p } = piece.attributes
    of.forEach((r, i) => { const b = room.get(r) ?? [Infinity, Infinity, Infinity, -Infinity, -Infinity, -Infinity]; for (let k = 0; k < 3; k++) { b[k] = Math.min(b[k], p[i * 3 + k]); b[k + 3] = Math.max(b[k + 3], p[i * 3 + k]) } room.set(r, b) })
    const large = new Set([...room].filter(([, b]) => Math.hypot(b[3] - b[0], b[4] - b[1], b[5] - b[2]) > PANE).map(([r]) => r)), kept: number[] = []
    for (let t = 0; t < piece.indices.length; t += 3) if (large.has(of[piece.indices[t]])) kept.push(...piece.indices.subarray(t, t + 3))
    return { ...piece, indices: Uint32Array.from(kept) }
  })
  const mask = used({ pieces: panes } as Model, material, picture.width), data = Uint8Array.from(picture.data)
  for (let i = 0; i < mask.length; i++) if (mask[i] && data[i * 4] - data[i * 4 + 2] < 90) data[i * 4 + 3] *= CLEAR
  return { ...picture, data }
}

/** The head, with the neck and all that it wears, and the rest: whole parts, so that no gap opens when it turns. The neck ends inside the collar. */
export function beheaded(model: Model, joints: Joint[]): Model {
  const above = new Set(joints.flatMap((j, i) => (/_(head|neck)$/.test(j.name) ? [i] : []))), nodes: Gltf['nodes'] = [...model.gltf.nodes], pieces = model.pieces.flatMap((piece): Piece[] => {
    const of = parts(piece), count = of.length
    const share = new Map<number, [up: number, all: number]>()
    for (let i = 0; i < count; i++) { const at = of[i], sum = share.get(at) ?? [0, 0], { bones, shares } = bonesAt(piece, i); shares.forEach((s, k) => { sum[1] += s; if (above.has(bones[k])) sum[0] += s }); share.set(at, sum) }
    const up = (t: number) => { const [a, b] = share.get(of[piece.indices[t]])!; return a > b / 2 }, head: number[] = [], rest: number[] = []
    for (let t = 0; t < piece.indices.length; t += 3) (up(t) ? head : rest).push(...piece.indices.subarray(t, t + 3))
    nodes.push({ ...nodes[piece.node], name: 'head' })
    return [{ ...piece, indices: Uint32Array.from(rest) }, { ...piece, node: nodes.length - 1, indices: Uint32Array.from(head) }].filter((x) => x.indices.length).map(compact)
  })
  return { pieces, gltf: { ...model.gltf, nodes, scenes: [{ ...model.gltf.scenes[0], nodes: nodes.map((_, i) => i) }] } }
}

/** Where the shoulders, the elbows and the wrists of somebody are in a seat. */
export function armsIn(poses: Moves & { seats: Seat[] }, name: string): Arms {
  const second = poses.seats.findIndex((s) => s.name === name), { at, middle, size, back } = poses.seats[second], sign = back ? -1 : 1
  const there = (bone: string) => { const { name: own, at: rest } = poses.joints.find((j) => j.name.endsWith(`_${bone}`))!, [x, y, z] = taken(poses, own, rest, second).map((v, k) => (v - middle[k]) * size); return [at[0] + sign * x, at[1] + y, at[2] + sign * z] }
  const arm = (k: string): Arms['right'] => [there(`arm_${k}`), there(`forearm_${k}`), there(`hand_${k}`)]
  return { right: arm('r'), left: arm('l') }
}

/** Somebody with the pose for a seat, and in it: every point where its bones take it, and then to the vehicle. `arms`: as a skin that still follows its arms. */
export function seated(model: Model, poses: Moves & { seats: Seat[] }, name: string, arms = false): Model {
  const second = poses.seats.findIndex((s) => s.name === name), { at, middle, size, back } = poses.seats[second], sign = back ? -1 : 1
  const frames = poses.joints.map((j) => { const origin = taken(poses, j.name, [0, 0, 0], second); return { origin, axes: [[1, 0, 0], [0, 1, 0], [0, 0, 1]].map((a) => taken(poses, j.name, a, second).map((v, k) => v - origin[k])) } })
  const pieces = model.pieces.map((piece): Piece => {
    const { POSITION, NORMAL, TANGENT } = piece.attributes, count = POSITION.length / 3, place = new Float32Array(count * 3), normal = new Float32Array(count * 3), tangent = TANGENT && Float32Array.from(TANGENT)
    for (let i = 0; i < count; i++) {
      const { bones, shares } = bonesAt(piece, i), sum = shares.reduce((a, b) => a + b, 0), m = Array<number>(12).fill(0)
      shares.forEach((s, k) => { if (s > 0) { const { origin, axes } = frames[bones[k]]; for (let r = 0; r < 3; r++) { for (let c = 0; c < 3; c++) m[c * 3 + r] += (axes[c][r] * s) / sum; m[9 + r] += (origin[r] * s) / sum } } })
      const turned = (v: Numbers, w: number) => [0, 1, 2].map((r) => m[r] * v[i * w] + m[3 + r] * v[i * w + 1] + m[6 + r] * v[i * w + 2]), one = (v: number[]) => { const l = Math.hypot(...v) || 1; return [(sign * v[0]) / l, v[1] / l, (sign * v[2]) / l] }
      const p = turned(POSITION, 3).map((v, r) => (v + m[9 + r] - middle[r]) * size)
      place.set([at[0] + sign * p[0], at[1] + p[1], at[2] + sign * p[2]], i * 3)
      normal.set(one(turned(NORMAL, 3)), i * 3)
      tangent?.set(one(turned(TANGENT, 4)), i * 4)
    }
    const rest = Object.fromEntries(Object.entries(piece.attributes).filter(([key]) => !BONES.includes(key)))
    return { ...piece, attributes: { ...rest, POSITION: place, NORMAL: normal, ...(tangent && { TANGENT: tangent }), ...(arms && asSkin(count, poses.joints.map((j) => j.name), (i) => bonesAt(piece, i))) } }
  })
  return { ...model, pieces }
}

/** One model with the pieces, the paint and the pictures of both. */
export function together(model: Model, other: Model): Model {
  const { gltf: a } = model, { gltf: b } = other, images = a.images?.length ?? 0, textures = a.textures?.length ?? 0, materials = a.materials?.length ?? 0, nodes = a.nodes.length
  /** The numbers of the textures, wherever a material has one. */
  const moved = (value: unknown): unknown => (Array.isArray(value) ? value.map(moved) : value && typeof value === 'object' ? Object.fromEntries(Object.entries(value).map(([k, v]) => [k, /Texture$/.test(k) ? { ...(v as object), index: (v as { index: number }).index + textures } : moved(v)])) : value)
  return {
    gltf: {
      ...a, nodes: [...a.nodes, ...b.nodes.map((n) => (n.mesh === undefined ? n : { ...n, mesh: n.mesh + a.meshes.length }))], meshes: [...a.meshes, ...b.meshes],
      materials: [...(a.materials ?? []), ...(b.materials ?? []).map((m) => moved(m) as object)], textures: [...(a.textures ?? []), ...(b.textures ?? []).map((t) => ({ ...t, source: t.source + images }))], images: [...(a.images ?? []), ...(b.images ?? [])],
      scenes: [{ ...a.scenes[0], nodes: [...a.scenes[0].nodes, ...b.scenes[0].nodes.map((n) => n + nodes)] }], extensionsUsed: [...new Set([...(a.extensionsUsed ?? []), ...(b.extensionsUsed ?? [])])],
    },
    pieces: [...model.pieces, ...other.pieces.map((p) => ({ ...p, node: p.node + nodes, material: p.material + materials }))],
  }
}

const EASE = [0, 0.16, 0.5, 0.84, 1]
/** Where they look, over and over: to each mirror and at the instruments when they drive, or at what the machine does. Never in a hurry, and never twice for the same time. */
export function looks(seconds: number, drives: boolean, seed: number, back = false): Track {
  const each = drives ? 4.5 : 6, n = Math.max(2, Math.round(seconds / each)), step = seconds / n, goes = Math.min(drives ? 0.5 : 0.9, 0.3 * step)
  // Ahead, then somewhere else, and ahead again.
  const aside = drives ? [[34, 3], [-32, 3], [-4, 10]] : [[9, 4], [-11, -2], [7, -5]], ahead = drives ? [[0, 0], [2, -1]] : [[0, 0], [-2, 2]]
  const at = Array.from({ length: n }, (_, i) => { const r = Math.abs(Math.sin((i + seed) * 12.9898) * 43758.5453) % 1, of = i % 2 ? aside : ahead; return { spot: i ? of[((i >> 1) + seed) % of.length] : [0, 0], late: (r - 0.5) * step * 0.35 } })
  const turn = ([aside, down]: number[]) => { const a = (aside * Math.PI) / 360, d = ((back ? -down : down) * Math.PI) / 360; return [Math.cos(a) * Math.sin(d), Math.sin(a) * Math.cos(d), -Math.sin(a) * Math.sin(d), Math.cos(a) * Math.cos(d)] }
  const times = [0], values = [...turn(at[0].spot)]
  for (let i = 1; i <= n; i++) {
    const from = at[i - 1].spot, { spot, late } = i < n ? at[i] : { spot: at[0].spot, late: -0.05 * step - goes }, begins = i * step + late
    for (const s of EASE) { const k = s * s * (3 - 2 * s); times.push(begins + goes * s); values.push(...turn(from.map((v, c) => v + (spot[c] - v) * k))) }
  }
  times.push(seconds); values.push(...turn(at[0].spot))
  return { times: times.map((t) => Math.round(t * 1e4) / 1e4), values: values.map((v) => Math.round(v * 1e6) / 1e6) }
}

/** About how many points somebody needs to look right in a machine of this size on the screen, and from where on nobody can tell. */
const wanted = (size: number) => Math.min(7000, Math.round(30_000 * size ** 1.9)), LEAST = 0.05, TURNS = 0.1

/** The people for a machine: what to add to each of its versions, to its moves, and to its pictures. */
export async function crewOf(kind: ObjectKind, models: string) {
  const people = whoIn(models, kind).map((who) => { const title = titleOf(who), poses = posesOf(models, who), read = (lod: number) => beheaded(readModel(join(models, `${title}_LOD${lod}.gltf`)), poses.joints); return { who, title, poses, whole: read(0), near: read(1) } })
  const seats = (CREW[kind] ?? []).map((name, i) => { const person = people.find((p) => p.poses.seats.some((s) => s.name === name))!, seat = person.poses.seats.find((s) => s.name === name)!; return { name, person, seat, joint: `look_${i}` } })
  const pivots = seats.map(({ name, person: { near, poses } }) => {
    // The bottom of the neck, a little in front of its back.
    const { attributes: { POSITION: p } } = seated(near, poses, name).pieces.find((x) => near.gltf.nodes[x.node].name === 'head')!
    let low = Infinity
    for (let i = 1; i < p.length; i += 3) low = Math.min(low, p[i])
    const sum = [0, 0, 0]
    for (let i = 0; i < p.length; i += 3) if (p[i + 1] < low + 0.05) { sum[0] += p[i]; sum[1] += p[i + 2]; sum[2]++ }
    return [sum[0] / sum[2], low + 0.03, sum[1] / sum[2]]
  })
  const made = new Map<string, Promise<Model>>()
  const fewerOf = (person: (typeof people)[number], room: number) => { const key = `${person.who} ${room}`, from = verticesOf(person.near) > room * 1.6 ? person.near : person.whole; if (!made.has(key)) made.set(key, verticesOf(from) <= room ? Promise.resolve(from) : simplify(from, room)); return made.get(key)! }
  const pictures = new Map<string, { full: Raw; small: Raw }>()
  for (const { who, whole } of people) for (const { uri } of whole.gltf.images ?? []) {
    const picture = await open(join(models, uri)), mask = picture.channels < 4 ? used(whole, 0, picture.width) : undefined
    pictures.set(uri, { full: shrink(picture, Math.min(WIDTH[who], picture.width), mask), small: shrink(picture, SMALL, mask) })
  }
  return {
    pictures,
    joints: (seconds: number): Joint[] => seats.map(({ seat, joint }, i) => ({ name: joint, parent: seat.on, at: pivots[i], turn: looks(seconds, !!seat.wheel, i * 2 + kind.length, seat.back) })),
    /** What they hold and how their arms go with it, for moves that are ready. */
    hands: (act: Act | undefined, moves: Moves): Joint[] => seats.flatMap(({ name, person, seat }, i) => handling(kind, act, moves, seat, armsIn(person.poses, name), i, seat.on)),
    /** A version of the machine with them inside, if it is large enough on the screen for anybody to see them. `hands`: what they do there. */
    async add(model: Model, size: number, hands: Joint[] = []): Promise<Model> {
      if (size < LEAST) return model
      // Two specks may still come to it: see reachOf.
      const room = Math.min(wanted(size), Math.floor((mostVertices(size) - verticesOf(model) - 12) / seats.length)), turns = size > TURNS && model.pieces.length + 2 * seats.length <= mostDraws(size)
      if (room < 60 || model.pieces.length + seats.length > mostDraws(size)) return model
      for (const [i, { name, person, seat, joint }] of seats.entries()) {
        const near = size > HANDS && turns, bones = near && hands.some((j) => j.name === bonesOf(i)[0]) ? bonesOf(i) : undefined
        if (near) model = freed(model, hands, seat, i, size < 0.3)
        const whole = seated(await fewerOf(person, room), person.poses, name, !!bones), isHead = (n: number) => whole.gltf.nodes[n].name === 'head'
        // The head turns as one piece, and has no arms.
        const one = bones ? { ...whole, pieces: whole.pieces.map((p) => { const { JOINTS_0: _, WEIGHTS_0: __, ...rest } = p.attributes; return isHead(p.node) ? { ...p, attributes: rest } : p }) } : whole, named = (n: Gltf['nodes'][number]) => `${n.name}_${joint}`
        model = together(model, { ...one, gltf: { ...one.gltf, nodes: one.gltf.nodes.map((n) => ({ ...n, name: named(n), ...(bones && n.name !== 'head' ? { bones, joint: bones[0] } : { joint: turns && n.name === 'head' ? joint : seat.on ?? undefined }), extensions: { ASOBO_unique_id: { id: named(n) } } })) } })
      }
      return model
    },
  }
}
