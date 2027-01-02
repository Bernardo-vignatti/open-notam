// A make-believe person for the seats of the machines: a box for the body, and a smaller one for the head.
import type { Model } from '../../scripts/lods.ts'
import type { Moves } from '../../scripts/moves.ts'

function box(low: number[], high: number[]) {
  const places: number[] = [], normals: number[] = [], uvs: number[] = [], indices: number[] = []
  for (const k of [0, 1, 2]) for (const side of [0, 1]) {
    const first = places.length / 3, [a, b] = [(k + 1) % 3, (k + 2) % 3]
    for (const [i, j] of [[0, 0], [1, 0], [1, 1], [0, 1]]) {
      const p = [0, 0, 0], n = [0, 0, 0]
      p[k] = (side ? high : low)[k]; p[a] = (i ? high : low)[a]; p[b] = (j ? high : low)[b]; n[k] = side ? 1 : -1
      places.push(...p); normals.push(...n); uvs.push(i, j)
    }
    indices.push(...(side ? [0, 1, 2, 0, 2, 3] : [0, 2, 1, 0, 3, 2]).map((v) => v + first))
  }
  return { places, normals, uvs, indices }
}

/** Two bones: the hips at the origin, and the head a metre up. */
export function somebody(title: string): Model {
  const body = box([-0.2, 0, -0.2], [0.2, 1, 0.4]), head = box([-0.1, 1.2, -0.1], [0.1, 1.5, 0.1]), count = [body, head].map((b) => b.places.length / 3)
  const bone = (n: number, which: number) => Array.from({ length: n }, () => [which, 0, 0]).flat(), share = (n: number) => Array.from({ length: n }, () => [0, 1, 0]).flat()
  return {
    gltf: {
      nodes: [{ name: 'body', mesh: 0 }], meshes: [{ primitives: [] }], accessors: [], bufferViews: [], buffers: [], scenes: [{ nodes: [0] }], images: [{ uri: `${title}_ALBEDO.png` }], textures: [{ source: 0 }],
      materials: [{ pbrMetallicRoughness: { baseColorTexture: { index: 0 } } }], extensionsUsed: [],
    },
    pieces: [{
      node: 0, material: 0, indices: Uint32Array.from([...body.indices, ...head.indices.map((v) => v + count[0])]),
      attributes: {
        POSITION: Float32Array.from([...body.places, ...head.places]), NORMAL: Float32Array.from([...body.normals, ...head.normals]), TEXCOORD_0: Float32Array.from([...body.uvs, ...head.uvs]),
        _BONE_A: Float32Array.from([...bone(count[0], 0), ...bone(count[1], 1)]), _BONE_B: Float32Array.from([...share(count[0]), ...share(count[1])]), _BONE_C: new Float32Array((count[0] + count[1]) * 3),
      },
    }],
  }
}

const Q = Math.SQRT1_2
const arm = (side: string, x: number) => [{ name: `a_arm_${side}`, parent: 'a_hips', at: [x, 0.9, 0] }, { name: `a_forearm_${side}`, parent: `a_arm_${side}`, at: [x, 0.65, 0] }, { name: `a_hand_${side}`, parent: `a_forearm_${side}`, at: [x, 0.65, 0.25] }]
/** Two seats: one as they were made, and one with the head bent ahead, looking behind and half as large. */
export const POSES: Moves & { seats: { name: string; at: number[]; middle: number[]; size: number; back: boolean; on: string | null; levers: object }[] } = {
  seconds: 2, bends: true,
  joints: [{ name: 'a_hips', parent: null, at: [0, 0, 0] }, { name: 'a_head', parent: 'a_hips', at: [0, 1, 0], turn: { times: [0, 0.5, 0.6, 2], values: [0, 0, 0, 1, 0, 0, 0, 1, Q, 0, 0, Q, Q, 0, 0, Q] } }, ...arm('r', -0.2), ...arm('l', 0.2)],
  seats: [{ name: 'pickup', at: [3, 2, 4], middle: [0, 0.4, 0], size: 1, back: false, on: null, levers: {} }, { name: 'paver', at: [0, 0, 0], middle: [0, 0, 0], size: 0.5, back: true, on: null, levers: {} }],
}
