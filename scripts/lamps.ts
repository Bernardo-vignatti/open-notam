// Where the lamps of a model are, from the file it has before it is painted, where each part still has its name.
import { readFileSync } from 'node:fs'

type Point = [number, number, number]
/** The box around the glass, in metres, as in glTF: Y up, and the front of the model towards +Z. `joint`: what carries it, on a machine that moves. */
export interface Lamp { part: string; finish: string; low: Point; high: Point; joint?: string }

interface Box { low: number[]; high: number[] }

const GAP = 0.03 // pieces of glass closer than this are one lamp
const around = (a: Box, b: Box): Box => ({ low: a.low.map((v, k) => Math.min(v, b.low[k])), high: a.high.map((v, k) => Math.max(v, b.high[k])) })
const round = (p: number[]) => p.map((v) => Math.round(v * 1000) / 1000 + 0) as Point

/** What a GLB keeps in a mesh, with the place of each vertex in the whole model. */
function* partsOf(file: string) {
  const bytes = readFileSync(file), length = bytes.readUInt32LE(12), gltf = JSON.parse(bytes.toString('utf8', 20, 20 + length)), start = 28 + length
  const read = (i: number) => {
    const { bufferView, byteOffset = 0, componentType, count, type } = gltf.accessors[i], view = gltf.bufferViews[bufferView], width = type === 'VEC3' ? 3 : 1, wide = componentType === 5123 ? 2 : componentType === 5121 ? 1 : 4
    const at = (n: number) => start + (view.byteOffset ?? 0) + byteOffset + Math.floor(n / width) * (view.byteStride ?? wide * width) + (n % width) * wide
    return Array.from({ length: count * width }, (_, n) => (componentType === 5126 ? bytes.readFloatLE(at(n)) : bytes.readUIntLE(at(n), wide)))
  }
  const turn = ([x, y, z, w]: number[], [a, b, c]: number[]) => { // by a quaternion
    const [i, j, k] = [2 * (y * c - z * b), 2 * (z * a - x * c), 2 * (x * b - y * a)]
    return [a + w * i + y * k - z * j, b + w * j + z * i - x * k, c + w * k + x * j - y * i]
  }
  const walk = function* (n: number, place: (p: number[]) => number[]): Generator<{ part: string; finish: string; joint?: string; points: number[][]; indices: number[] }> {
    const { mesh, name, extras, children = [], matrix, translation: t = [0, 0, 0], rotation: r = [0, 0, 0, 1], scale: s = [1, 1, 1] } = gltf.nodes[n]
    const here = (p: number[]) => place(matrix ? [0, 1, 2].map((i) => matrix[i] * p[0] + matrix[4 + i] * p[1] + matrix[8 + i] * p[2] + matrix[12 + i]) : turn(r, p.map((v, i) => v * s[i])).map((v, i) => v + t[i]))
    for (const p of mesh === undefined ? [] : gltf.meshes[mesh].primitives) {
      const flat = read(p.attributes.POSITION)
      yield { part: name ?? gltf.meshes[mesh].name, finish: gltf.materials?.[p.material]?.name ?? '', joint: extras?.moves, points: Array.from({ length: flat.length / 3 }, (_, i) => here(flat.slice(i * 3, i * 3 + 3))), indices: read(p.indices) }
    }
    for (const child of children) yield* walk(child, here)
  }
  for (const n of gltf.scenes[gltf.scene ?? 0].nodes) yield* walk(n, (p) => p)
}

export function lampsOf(file: string): Lamp[] {
  const lamps: Lamp[] = []
  for (const { part, finish, joint, points, indices } of partsOf(file)) {
    if (!finish.startsWith('lamp_')) continue
    // Triangles that share a corner are one piece of glass.
    const first = new Map<string, number>(), root = points.map((p, i) => { const key = round(p).join(); if (!first.has(key)) first.set(key, i); return first.get(key)! })
    const find = (i: number): number => (root[i] === i ? i : (root[i] = find(root[i])))
    for (let i = 0; i < indices.length; i += 3) for (const j of [1, 2]) root[find(indices[i + j])] = find(indices[i])
    const pieces = new Map<number, Box>()
    for (const i of indices) {
      const { low, high } = pieces.get(find(i)) ?? { low: [1e9, 1e9, 1e9], high: [-1e9, -1e9, -1e9] }
      pieces.set(find(i), around({ low, high }, { low: points[i], high: points[i] }))
    }
    const whole: Box[] = []
    for (let next of pieces.values()) {
      for (let near = -1; (near = whole.findIndex((o) => o.low.every((v, k) => v - GAP < next.high[k] && o.high[k] + GAP > next.low[k]))) >= 0;) next = around(next, whole.splice(near, 1)[0])
      whole.push(next)
    }
    for (const { low, high } of whole) lamps.push({ part, finish, low: round(low), high: round(high), ...(joint && { joint }) })
  }
  return lamps
}
