import { describe, expect, it } from 'vitest'
import { lightsOf, turnsOf, withLights } from '../scripts/lights.ts'
import { writeModel, type Model } from '../scripts/lods.ts'
import { busy, fewer, WORK, type Joint, type Moves } from '../scripts/moves.ts'

const half = Math.SQRT1_2
/** An arm that goes up a quarter of a turn in 2 s and down again, with a hand at its end that slides out, and soil that comes and goes. */
const MOVES: Moves = { seconds: 4, joints: [
  { name: 'arm', parent: null, at: [0, 1, 0], turn: { times: [0, 2, 4], values: [0, 0, 0, 1, 0, 0, half, half, 0, 0, 0, 1] } },
  { name: 'hand', parent: 'arm', at: [2, 1, 0], slide: { times: [0, 2, 4], values: [2, 0, 0, 2.1, 0, 0, 2, 0, 0] } },
  { name: 'soil', parent: 'hand', at: [2, 0, 0], size: { times: [0, 1, 4], values: [1, 1, 1, 0.01, 0.01, 0.01, 1, 1, 1] } },
] }
const PARTS: [string, string | undefined, number, number[]][] = [['body', undefined, 0, [0, 0, 0]], ['body_arm', 'arm', 0, [1, 1, 0]], ['glass_arm', 'arm', 1, [1, 1.2, 0]], ['body_hand', 'hand', 0, [2, 1, 0]], ['body_soil', 'soil', 0, [2, 0, 0]]]

/** A small triangle in each place. */
const machine = (): Model => ({
  gltf: { nodes: PARTS.map(([name, joint], mesh) => ({ name, joint, mesh })), meshes: PARTS.map(() => ({ primitives: [] })), accessors: [], bufferViews: [], buffers: [], scenes: [{ nodes: PARTS.map((_, i) => i) }], materials: [{}, {}] },
  pieces: PARTS.map(([, , material, [x, y, z]], node) => ({ node, material, indices: Uint32Array.from([0, 1, 2]), attributes: { POSITION: Float32Array.from([x, y, z, x + 0.1, y, z, x, y + 0.1, z]), NORMAL: Float32Array.from([0, 0, 1, 0, 0, 1, 0, 0, 1]) } })),
})
const named = ({ gltf, pieces }: Model) => pieces.map((p) => [gltf.nodes[p.node].name, p.indices.length / 3])

/** Where the first corner of each part is at the time of a key, as any reader of glTF would put it. */
function shown(files: Record<string, string | Buffer>, key: number) {
  const gltf = JSON.parse(files['X.gltf'] as string), bin = files['X.bin'] as Buffer, [animation] = gltf.animations
  const read = (accessor: number, i: number, width: number) => Array.from({ length: width }, (_, k) => bin.readFloatLE(gltf.bufferViews[gltf.accessors[accessor].bufferView].byteOffset + (i * width + k) * 4))
  const now = gltf.nodes.map((n: { translation?: number[] }, i: number) => {
    const value = (path: string, width: number) => { const c = animation.channels.find((o: { target: { node: number; path: string } }) => o.target.node === i && o.target.path === path); return c && read(animation.samplers[c.sampler].output, key, width) }
    return { t: value('translation', 3) ?? n.translation ?? [0, 0, 0], r: value('rotation', 4) ?? [0, 0, 0, 1], s: value('scale', 3) ?? [1, 1, 1] }
  })
  const places: Record<string, number[]> = {}
  const walk = (n: number, place: (p: number[]) => number[]) => {
    const { t, r: [x, y, z, w], s } = now[n], { name, mesh, children = [] } = gltf.nodes[n]
    const here = (p: number[]) => {
      const [a, b, c] = p.map((v, k) => v * s[k]), [i, j, k] = [2 * (y * c - z * b), 2 * (z * a - x * c), 2 * (x * b - y * a)]
      return place([a + w * i + y * k - z * j + t[0], b + w * j + z * i - x * k + t[1], c + w * k + x * j - y * i + t[2]])
    }
    if (mesh !== undefined || name.startsWith('light')) places[name] = here(mesh === undefined ? [0, 0, 0] : read(gltf.meshes[mesh].primitives[0].attributes.POSITION, 0, 3)).map((v) => Math.round(v * 1000) / 1000 + 0)
    for (const child of children) walk(child, here)
  }
  for (const n of gltf.scenes[0].nodes) walk(n, (p) => p)
  return places
}

describe('a machine that moves', () => {
  it('is as it was when it starts, and each part goes with what carries it', () => {
    const files = writeModel(machine(), 'X', undefined, MOVES)
    expect(shown(files, 0)).toEqual(Object.fromEntries(PARTS.map(([name, , , at]) => [name, at])))
    // The arm points up, and the hand is a little further out.
    expect(shown(files, 1)).toMatchObject({ body: [0, 0, 0], body_arm: [0, 2, 0], glass_arm: [-0.2, 2, 0], body_hand: [0, 3.1, 0], body_soil: [1, 3.1, 0] })
    const gltf = JSON.parse(files['X.gltf'] as string)
    expect(files['X.gltf']).not.toContain('"joint"')
    expect(gltf.scenes[0].nodes).toHaveLength(2)
    expect(gltf.animations.map((a: { name: string }) => a.name)).toEqual([WORK])
    expect(gltf.accessors[gltf.animations[0].samplers[0].input]).toMatchObject({ min: [0], max: [4], count: 3, type: 'SCALAR' })
  })

  it('takes its lights along', () => {
    const lamps = [{ part: 'b', finish: 'lamp_beacon', low: [0.9, 1, 0], high: [1.1, 1, 0] }, { part: 'b', finish: 'lamp_beacon', low: [0.9, 1, 0.1], high: [1.1, 1, 0.1] }].map((l, i) => ({ ...l, ...(i && { joint: 'arm' }) })) as never[], lights = lightsOf('roller', lamps)
    // As near as they are, one goes and the other stays.
    expect(lights.map((l) => l.joint)).toEqual([undefined, 'arm'])
    expect(turnsOf(lights).map((t) => [t.name, t.joint])).toEqual([['flash_0', undefined], ['flash_1', 'arm']])
    const files = writeModel(withLights(machine(), lights), 'X', undefined, MOVES)
    expect(shown(files, 0)).toMatchObject({ light_0: [1, 1.03, 0], light_1: [1, 1.03, 0.1] })
    expect(shown(files, 1)).toMatchObject({ light_0: [1, 1.03, 0], light_1: [-0.03, 2, 0.1] })
  })

  it('moves in fewer pieces from afar: first without the soil, then with the small parts still', () => {
    expect(named(fewer(machine(), MOVES, 5))).toEqual(PARTS.map(([name]) => [name, 1]))
    expect(named(fewer(machine(), MOVES, 4))).toEqual([['body', 1], ['body_arm', 1], ['glass_arm', 1], ['body_hand', 1]])
    // What does nothing goes with what carries it, and its light as well. Otherwise a light stays with its part in all of them.
    const lit = (m: Model): Model => ({ ...m, gltf: { ...m.gltf, nodes: [...m.gltf.nodes, { name: 'light_0', joint: 'hand' }] } }), onOf = (m: Model) => m.gltf.nodes.at(-1)!.joint, quiet: Moves = { ...MOVES, joints: MOVES.joints.map((j): Joint => (j.name === 'hand' ? { name: j.name, parent: j.parent, at: j.at } : j)) }, calm = busy(lit(machine()), quiet)
    expect([calm.moves.joints.some((j) => j.name === 'hand'), onOf(calm.model), onOf(fewer(lit(machine()), MOVES, 2))]).toEqual([false, MOVES.joints.find((j) => j.name === 'hand')!.parent, 'hand'])
    const three = fewer(machine(), MOVES, 3)
    expect(named(three)).toEqual([['body', 1], ['body_arm', 2], ['glass_arm', 1]])
    expect([...three.pieces[1].indices]).toEqual([0, 1, 2, 3, 4, 5])
    expect([...three.pieces[1].attributes.POSITION.subarray(9, 12)]).toEqual([2, 1, 0])
    // In the end nothing moves, but it is all there, and so are the joints that the animation looks for.
    const still = fewer(machine(), MOVES, 2), files = writeModel(still, 'X', undefined, MOVES)
    expect(named(still)).toEqual([['body', 3], ['glass_arm', 1]])
    expect(shown(files, 1)).toEqual({ body: [0, 0, 0], glass_arm: [1, 1.2, 0] })
    expect(JSON.parse(files['X.gltf'] as string).animations[0].channels).toHaveLength(3)
  })

  it('keeps what flashes apart', () => {
    const model = machine()
    model.gltf.nodes[1].name = 'flash_0'
    expect(named(fewer(model, { ...MOVES, joints: MOVES.joints.map((j): Joint => ({ ...j })) }, 3))).toEqual([['body', 2], ['flash_0', 1], ['glass_arm', 1]])
  })
})

/** A trunk that goes a metre ahead, and an arm on it that goes up a quarter of a turn. */
const PERSON: Moves = { seconds: 4, bends: true, joints: [
  { name: 'trunk', parent: null, at: [0, 1, 0], slide: { times: [0, 2, 4], values: [0, 1, 0, 0, 1, 1, 0, 1, 0] } },
  { name: 'arm', parent: 'trunk', at: [0.2, 1.4, 0], turn: { times: [0, 2, 4], values: [0, 0, 0, 1, 0, 0, half, half, 0, 0, 0, 1] } },
] }
/** One triangle of skin: a point of the trunk, one at the shoulder that follows both, and the hand. */
const person = (pieces = 1): Model => ({
  gltf: { nodes: [{ name: 'body', mesh: 0 }], meshes: [{ primitives: [] }], accessors: [], bufferViews: [], buffers: [], scenes: [{ nodes: [0] }], materials: [{}] },
  pieces: Array.from({ length: pieces }, () => ({ node: 0, material: 0, indices: Uint32Array.from([0, 1, 2]), attributes: {
    POSITION: Float32Array.from([0, 1, 0, 0.4, 1.4, 0, 0.8, 1.4, 0]),
    // Four bones, and how much it follows each.
    _BONE_A: Float32Array.from([0, 7, 7, 0, 1, 0, 1, 0, 0]), _BONE_B: Float32Array.from([7, 1, 0, 0, 1, 1, 0, 1, 0]), _BONE_C: Float32Array.from([0, 0, 0, 0, 0, 0, 0, 0, 0]),
  } })),
})

describe('somebody who moves', () => {
  const files = writeModel(person(), 'X', undefined, PERSON), gltf = JSON.parse(files['X.gltf'] as string), bin = files['X.bin'] as Buffer
  const numbers = (i: number) => { const { bufferView, count, type, componentType } = gltf.accessors[i], from = gltf.bufferViews[bufferView].byteOffset; return Array.from({ length: count * ({ VEC3: 3, VEC4: 4, MAT4: 16 } as Record<string, number>)[type] }, (_, k) => (componentType === 5121 ? bin[from + k] : bin.readFloatLE(from + k * 4))) }

  it('is a skin over its bones, all under one node, made where the bones are at rest', () => {
    const [{ joints, skeleton, inverseBindMatrices }] = gltf.skins
    expect(gltf.scenes[0].nodes).toEqual([skeleton])
    expect(joints.map((n: number) => gltf.nodes[n].name)).toEqual(['trunk', 'arm'])
    expect(gltf.nodes[skeleton].children).toEqual([0, joints[0]])
    expect(gltf.nodes[0]).toMatchObject({ name: 'body', mesh: 0, skin: 0 })
    expect(numbers(inverseBindMatrices).filter((_, i) => i % 16 > 11).map((v) => Math.round(v * 1000) / 1000 + 0)).toEqual([0, -1, 0, 1, -0.2, -1.4, 0, 1])
  })

  it('gives each point its bones, as the simulator wants them', () => {
    const { attributes } = gltf.meshes[0].primitives[0]
    expect(Object.keys(attributes)).toEqual(['POSITION', 'JOINTS_0', 'WEIGHTS_0'])
    expect(gltf.accessors[attributes.JOINTS_0]).toMatchObject({ componentType: 5121, type: 'VEC4', count: 3 })
    // What a point does not follow is number 0, and what it follows adds up to 1.
    expect(numbers(attributes.JOINTS_0)).toEqual([0, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0])
    expect(numbers(attributes.WEIGHTS_0)).toEqual([1, 0, 0, 0, 0.5, 0.5, 0, 0, 1, 0, 0, 0])
    expect(() => writeModel({ ...person(), pieces: person().pieces.map((p) => ({ ...p, attributes: { POSITION: p.attributes.POSITION } })) }, 'X', undefined, PERSON)).toThrow('follows no bone')
  })

  it('moves the same in every version, and never falls apart', () => {
    expect(busy(person(3), PERSON).moves).toBe(PERSON)
    expect(fewer(person(3), PERSON, 2).pieces.map((p) => p.indices.length / 3)).toEqual([3])
    expect(gltf.animations[0].channels.map((c: { target: { node: number; path: string } }) => `${gltf.nodes[c.target.node].name} ${c.target.path}`)).toEqual(['trunk translation', 'arm rotation'])
  })
})
