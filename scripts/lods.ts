// Versions of a model for each distance, and the size on the screen from which MSFS may show each one.
import { readFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { MeshoptSimplifier } from 'meshoptimizer'
import { onBones, rig, type Moves } from './moves.ts'

await MeshoptSimplifier.ready

// "LOD Limits" of MSFS: it hides a version with more vertices than this for the size it has on the screen (1 = as tall as it).
// The documentation gives some of the numbers and a curve of y = x^1.6, and this gives all of those numbers.
const curve = (size: number) => Math.max(0, (size - 0.01) / 0.99) ** 1.6
export const mostVertices = (size: number) => (size < 0.01 ? 150 : 300 + 249_700 * curve(size))
export const mostDraws = (size: number) => (size < 0.01 ? 2 : Math.round(2 + 498 * curve(size)))
/** The smallest size on the screen at which the simulator accepts this many vertices. */
export const smallestSize = (vertices: number) => (vertices <= 150 ? 0 : 0.01 + 0.99 * (Math.max(0, vertices - 300) / 249_700) ** (1 / 1.6))

export type Numbers = Uint8Array | Uint16Array | Uint32Array | Float32Array
export interface Gltf {
  /** `joint`: what carries it, for the parts of a machine that move. `bones`: the joints that a skin follows, by the numbers in its JOINTS_0. Neither is part of glTF, and both are gone once it is written. */
  nodes: { mesh?: number; skin?: number; name?: string; joint?: string; bones?: string[]; translation?: number[]; extensions?: object }[]
  meshes: { primitives: { material: number; indices: number; attributes: Record<string, number> }[] }[]
  accessors: { bufferView: number; byteOffset?: number; componentType: number; count: number; type: string }[]
  bufferViews: { byteOffset?: number; byteStride?: number }[]
  buffers: { uri: string }[]
  scenes: { nodes: number[] }[]
  images?: { uri: string }[]
  textures?: { source: number }[]
  materials?: object[]
  extensionsUsed?: string[]
}
export interface Piece { node: number; material: number; indices: Uint32Array; attributes: Record<string, Numbers> }
export interface Model { gltf: Gltf; pieces: Piece[] }

const KINDS = { 5121: Uint8Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array } as const, WIDTHS: Record<string, number> = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 }
const countOf = (p: Piece) => p.attributes.POSITION.length / 3
export const verticesOf = (model: Model) => model.pieces.reduce((sum, p) => sum + countOf(p), 0)
export const trianglesOf = (model: Model) => model.pieces.reduce((sum, p) => sum + p.indices.length / 3, 0)

/** A .gltf with the numbers of its .bin taken apart: for each piece, its triangles and what each vertex has. */
export function readModel(file: string): Model {
  const gltf: Gltf = JSON.parse(readFileSync(file, 'utf8')), bytes = readFileSync(join(dirname(file), gltf.buffers[0].uri))
  const read = (i: number): Numbers => {
    const { bufferView, byteOffset = 0, componentType, count, type } = gltf.accessors[i], view = gltf.bufferViews[bufferView], Kind = KINDS[componentType as keyof typeof KINDS]
    if (view.byteStride || !Kind) throw new Error(`${file} keeps its numbers in a way this does not expect`)
    const start = bytes.byteOffset + (view.byteOffset ?? 0) + byteOffset
    return new Kind(bytes.buffer.slice(start, start + count * WIDTHS[type] * Kind.BYTES_PER_ELEMENT))
  }
  const pieces = gltf.nodes.flatMap((node, n) => (node.mesh === undefined ? [] : gltf.meshes[node.mesh].primitives.map((p): Piece => ({
    node: n, material: p.material, indices: Uint32Array.from(read(p.indices)), attributes: Object.fromEntries(Object.entries(p.attributes).map(([name, i]) => [name, read(i)])),
  }))))
  // What moves has its joint in its name: body@boom.
  for (const node of gltf.nodes) {
    const [, label, joint] = /^(.+)@(.+)$/.exec(node.name ?? '') ?? []
    if (joint) Object.assign(node, { joint, name: `${label}_${joint}`, extensions: { ...node.extensions, ASOBO_unique_id: { id: `${label}_${joint}` } } })
  }
  return { gltf, pieces }
}

/** Only the vertices some triangle still uses. */
export function compact(piece: Piece): Piece {
  const [order, count] = MeshoptSimplifier.compactMesh(piece.indices), before = countOf(piece)
  const attributes = Object.fromEntries(Object.entries(piece.attributes).map(([name, values]) => {
    const width = values.length / before, out = new (values.constructor as Float32ArrayConstructor)(count * width)
    order.forEach((to, from) => { if (to !== 0xffffffff) for (let i = 0; i < width; i++) out[to * width + i] = values[from * width + i] })
    return [name, out]
  }))
  return { ...piece, attributes }
}

/**
 * The same model with at most this many vertices, and its own paint. It gives up first what changes the least.
 * A metre out of place counts 1, and next to that a bent normal counts a little, and a wrong spot on the picture (1 = its whole width) counts `paint`.
 */
export async function simplify(model: Model, vertices: number, paint = 2, bent = 0.3): Promise<Model> {
  const extras = model.pieces.map((piece) => {
    const { NORMAL, TEXCOORD_0 } = piece.attributes, extra = new Float32Array(countOf(piece) * 5)
    for (let i = 0; i < countOf(piece); i++) extra.set([...NORMAL.subarray(i * 3, i * 3 + 3), ...TEXCOORD_0.subarray(i * 2, i * 2 + 2)], i * 5)
    return extra
  })
  // The same error, in metres, for every piece, so that a pane and the body around it lose detail together.
  const upTo = (error: number): Model => ({ ...model, pieces: model.pieces.map((piece, i) => {
    const [indices] = MeshoptSimplifier.simplifyWithAttributes(piece.indices, piece.attributes.POSITION as Float32Array, 3, extras[i], 5, [bent, bent, bent, paint, paint], null, 0, error, ['Prune', 'Permissive', 'ErrorAbsolute'])
    return compact({ ...piece, indices })
  }).filter((p) => p.indices.length) })
  let low = 1e-5, high = 10, best = upTo(high)
  while (high / low > 1.02) {
    const error = Math.sqrt(low * high), made = upTo(error)
    if (verticesOf(made) <= vertices) [best, high] = [made, error]
    else low = error
  }
  if (!best.pieces.length || verticesOf(best) > vertices) throw new Error(`Nothing is left of it with ${vertices} vertices`)
  return best
}

/**
 * The same model with a speck this far to each side of it, too small to see. The simulator hides what takes less than 0.5% of the screen, going by the sphere around all of it,
 * and an X of four metres would be gone two kilometres away. The documentation suggests something larger around the object for this.
 */
export function seenFromFar(model: Model, metres: number): Model {
  const which = model.pieces.findIndex((p) => { const { joint, name } = model.gltf.nodes[p.node]; return !joint && !name?.startsWith('flash_') }), { low, high } = boxOf([model.pieces[which]])
  const [x, y, z] = low.map((v, k) => (v + high[k]) / 2)
  return withDust(model, which, [[x - metres, y, z], [x + metres, y, z]])
}

/** From where to where these go, in metres. */
export function boxOf(pieces: Piece[]) {
  const low = [Infinity, Infinity, Infinity], high = [-Infinity, -Infinity, -Infinity]
  for (const { attributes: { POSITION: p } } of pieces) for (let i = 0; i < p.length; i++) { low[i % 3] = Math.min(low[i % 3], p[i]); high[i % 3] = Math.max(high[i % 3], p[i]) }
  return { low, high }
}

/** One of its pieces with a speck in each of these places. */
export function withDust(model: Model, which: number, places: number[][]): Model {
  const piece = model.pieces[which], count = countOf(piece), more = places.length * 3
  const attributes = Object.fromEntries(Object.entries(piece.attributes).map(([name, values]) => {
    const width = values.length / count, out = new (values.constructor as Float32ArrayConstructor)(values.length + more * width)
    out.set(values)
    for (let i = 0; i < more; i++) { const at = places[Math.floor(i / 3)]; out.set(name === 'POSITION' ? [at[0] + (i % 3 === 1 ? 1e-3 : 0), at[1] + (i % 3 === 2 ? 1e-3 : 0), at[2]] : values.subarray(0, width), values.length + i * width) }
    return [name, out]
  }))
  return { ...model, pieces: model.pieces.map((p, i) => (i === which ? { ...p, attributes, indices: Uint32Array.from([...p.indices, ...Array.from({ length: more }, (_, n) => count + n)]) } : p)) }
}

/** Back to a .gltf and its .bin. `address` says where each picture is. */
export function writeModel({ gltf, pieces: given }: Model, name: string, address = (uri: string) => uri, moves?: Moves): Record<string, string | Buffer> {
  const pieces = moves?.bends ? given.map(onBones) : given
  const parts: Buffer[] = [], bufferViews: object[] = [], accessors: object[] = []
  let size = 0
  const add = (values: Numbers, width: number, target?: number, extra = {}) => {
    bufferViews.push({ buffer: 0, byteOffset: size, byteLength: values.byteLength, ...(target && { target }) })
    accessors.push({ bufferView: bufferViews.length - 1, componentType: Number(Object.entries(KINDS).find(([, Kind]) => values instanceof Kind)![0]), count: values.length / width, type: Object.keys(WIDTHS).find((t) => WIDTHS[t] === width), ...extra })
    parts.push(Buffer.from(values.buffer, values.byteOffset, values.byteLength), Buffer.alloc(-values.byteLength & 3))
    size += values.byteLength + (-values.byteLength & 3)
    return accessors.length - 1
  }
  const ends = (values: Numbers, width = 3) => {
    const min = Array<number>(width).fill(Infinity), max = Array<number>(width).fill(-Infinity)
    values.forEach((v: number, i: number) => { min[i % width] = Math.min(min[i % width], v); max[i % width] = Math.max(max[i % width], v) })
    return { min, max }
  }
  // The parts of a joint are measured from the point it turns about.
  const placed = ({ node, attributes }: Piece) => {
    const { joint, bones } = gltf.nodes[node], at = bones ? undefined : moves?.joints.find((j) => j.name === joint)?.at
    return Object.entries(at ? { ...attributes, POSITION: attributes.POSITION.map((v: number, i: number) => v - at[i % 3]) } : attributes)
  }
  const meshes: object[] = [], gone = new Set<number>()
  let nodes: Gltf['nodes'] = gltf.nodes.map(({ mesh, ...node }, n) => {
    if (mesh === undefined) return node
    const own = pieces.filter((p) => p.node === n)
    if (!own.length) { gone.add(n); return node }
    meshes.push({ ...gltf.meshes[mesh], primitives: own.map((piece) => ({
      attributes: Object.fromEntries(placed(piece).map(([key, values]) => [key, add(values, values.length / countOf(piece), 34962, key === 'POSITION' ? ends(values) : {})])),
      indices: add(countOf(piece) > 65535 ? piece.indices : Uint16Array.from(piece.indices), 1, 34963), material: piece.material,
    })) })
    return { ...node, mesh: meshes.length - 1 }
  })
  let scenes = gltf.scenes.map((s) => ({ ...s, nodes: s.nodes.filter((n) => !gone.has(n)) })), animations, skins
  if (moves) {
    const made = rig(nodes, scenes[0].nodes, moves, (values, width) => add(values, width, undefined, width === 1 ? ends(values, 1) : {}))
    ;[nodes, animations, skins, scenes] = [made.nodes, made.animations, made.skins, [{ ...scenes[0], nodes: made.roots }]]
  }
  const images = gltf.images?.map((i) => ({ ...i, uri: address(i.uri) }))
  return { [`${name}.gltf`]: JSON.stringify({ ...gltf, scenes, nodes, ...(animations && { animations }), ...(skins && { skins }), meshes, accessors, bufferViews, buffers: [{ byteLength: size, uri: `${name}.bin` }], ...(images && { images }) }), [`${name}.bin`]: Buffer.concat(parts) }
}
