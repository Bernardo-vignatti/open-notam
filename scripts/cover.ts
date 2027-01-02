// The tarp of a lorry, rolled out over its load. In the model it is a stiff sheet that is there or not, and that does from afar. From near, each row of it waits in the roll until that comes to its place.
import { keysOf, sampled } from './acts.ts'
import type { Gltf, Model, Piece } from './lods.ts'
import { type Joint, type Moves, valueAt } from './moves.ts'

const NEAR = 0.15, COVER = 'cover', ROLL = 'roll'
const boneOf = (row: number) => `fold_${row}`

/** The rows of the sheet, from where it waits to the other side: the middle of each. */
function rowsOf(piece: Piece): number[][] {
  const { POSITION: p } = piece.attributes, rows = new Map<number, number[][]>()
  for (let i = 0; i < p.length; i += 3) { const x = Math.round(p[i] * 200); rows.set(x, [...(rows.get(x) ?? []), [p[i], p[i + 1], p[i + 2]]]) }
  return [...rows].sort(([a], [b]) => b - a).map(([, all]) => all.reduce((sum, v) => sum.map((s, k) => s + v[k] / all.length), [0, 0, 0]))
}

/** The sheet of a model as it was made, and the joints of its rows, if it has one that the moves roll out. */
export function foldsOf(model: Model, moves: Moves): { rows: number[][]; joints: Joint[] } | undefined {
  const sheet = model.pieces.find((p) => model.gltf.nodes[p.node].joint === COVER), roll = moves.joints.find((j) => j.name === ROLL), carrier = moves.joints.find((j) => j.name === roll?.parent)
  if (!sheet || !roll?.slide || !carrier || keysOf(roll.slide).every(([, v], _, [[, first]]) => Math.hypot(...v.map((x, k) => x - first[k])) < 0.01)) return
  const rows = rowsOf(sheet), { slide } = roll
  /** Where the sheet leaves the roll: never past the last row. */
  const edge = (t: number) => {
    const x = valueAt(slide, t)[0] + carrier.at[0], n = Math.max(0, rows.findIndex((r) => r[0] <= x)), a = rows[Math.max(0, n - 1)], b = x < rows.at(-1)![0] ? rows.at(-1)! : rows[n], s = a[0] === b[0] ? 0 : Math.min(1, Math.max(0, (a[0] - x) / (a[0] - b[0])))
    return a.map((v, k) => v + (b[k] - v) * s)
  }
  const joints = rows.map((at, i): Joint => ({ name: boneOf(i), parent: carrier.name, at, stays: true, slide: sampled((t) => { const e = edge(t); return (e[0] < at[0] ? at : e).map((v, k) => v - carrier.at[k]) }, moves.seconds, 0.004) }))
  return { rows, joints }
}

/** The same model with the sheet in those rows, if it is near enough. */
export function unrolled(model: Model, folds: { rows: number[][]; joints: Joint[] }, size: number): Model {
  if (size < NEAR) return model
  const nodes: Gltf['nodes'] = [...model.gltf.nodes], carrier = folds.joints[0].parent!
  const pieces = model.pieces.map((piece): Piece => {
    if (nodes[piece.node].joint !== COVER) return piece
    const { POSITION: p } = piece.attributes, count = p.length / 3, joints = new Uint8Array(count * 4), weights = new Float32Array(count * 4)
    // A simpler version has fewer rows, and each of its points goes with the two that it is between.
    for (let i = 0; i < count; i++) {
      const after = folds.rows.findIndex((r) => r[0] <= p[i * 3] + 1e-3), n = after < 0 ? folds.rows.length - 1 : after, m = Math.max(0, n - 1), a = folds.rows[m][0], b = folds.rows[n][0], s = m === n ? 0 : Math.min(1, Math.max(0, (a - p[i * 3]) / (a - b)))
      joints.set(s < 1 ? [m, n, 0, 0] : [n, 0, 0, 0], i * 4); weights.set(s < 1 ? [1 - s, s, 0, 0] : [1, 0, 0, 0], i * 4)
    }
    nodes.push({ ...nodes[piece.node], name: 'tarp', joint: carrier, bones: folds.joints.map((j) => j.name), extensions: { ASOBO_unique_id: { id: 'tarp' } } })
    return { ...piece, node: nodes.length - 1, attributes: { ...piece.attributes, JOINTS_0: joints, WEIGHTS_0: weights } }
  })
  return { pieces, gltf: { ...model.gltf, nodes, scenes: [{ ...model.gltf.scenes[0], nodes: nodes.map((_, i) => i) }] } }
}
