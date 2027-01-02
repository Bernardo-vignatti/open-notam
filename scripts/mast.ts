// A tower crane of another height: whole sections of its mast more or fewer, as on a real one. Nothing is stretched but the posts of the simple versions, which are one piece from the foot to the top.
import { compact, type Model, type Numbers, type Piece } from './lods.ts'
import type { Moves } from './moves.ts'

/** In metres: where the sections of the mast start, how tall each one is, and where the last one of the same kind ends. The next one has the platform, and stays on top. */
const MAST = { from: 1, each: 3, top: 34, most: 30 }, NEAR = 0.03

/** One slice of the mast: everything above it goes up by `metres`, and when that is more than zero the slice comes once more on top of itself. */
function slice(piece: Piece, metres: number): Piece {
  const { POSITION: p } = piece.attributes, count = p.length / 3, low = MAST.top - Math.abs(metres), high = (i: number) => p[i * 3 + 1], inside = (i: number) => high(i) > low - NEAR && high(i) < MAST.top + NEAR
  const all = piece.indices, slices: number[] = [], rest: number[] = []
  for (let t = 0; t < all.length; t += 3) (inside(all[t]) && inside(all[t + 1]) && inside(all[t + 2]) ? slices : rest).push(all[t], all[t + 1], all[t + 2])
  if (metres < 0) {
    // Without the slice. What goes through all of it ends where that started.
    const places = Float32Array.from(p, (v: number, i: number) => (i % 3 !== 1 ? v : v > MAST.top - NEAR ? v + metres : Math.min(v, low)))
    return compact({ ...piece, indices: Uint32Array.from(rest), attributes: { ...piece.attributes, POSITION: places } })
  }
  // Twice as many points: those of the slice once more, higher up. The others are as they were, or went up with the top.
  const twice = (values: Numbers): Numbers => { const out = new (values.constructor as Float32ArrayConstructor)(values.length * 2); out.set(values); out.set(values, values.length); return out }
  const attributes = Object.fromEntries(Object.entries(piece.attributes).map(([name, values]) => [name, twice(values)])), places = attributes.POSITION
  for (let i = 0; i < count; i++) places[(count + i) * 3 + 1] += metres
  const above = (i: number) => (high(i) > MAST.top - NEAR ? i + count : i)
  return compact({ ...piece, attributes, indices: Uint32Array.from([...rest.map(above), ...slices, ...slices.map((i) => i + count)]) })
}

/** The same crane, and what moves of it, with so many metres more of mast. */
export function stacked(model: Model, moves: Moves | undefined, metres: number): { model: Model; moves: Moves | undefined } {
  if (metres % MAST.each || metres <= MAST.from - MAST.top) throw new Error(`A mast has whole sections of ${MAST.each} m`)
  const up = (at: number[]) => (at[1] > MAST.top - NEAR ? [at[0], at[1] + metres, at[2]] : at), { nodes } = model.gltf
  const pieces = model.pieces.map((piece): Piece => {
    let made = piece
    // What a joint carries is all above the mast.
    if (nodes[piece.node].joint) return { ...piece, attributes: { ...piece.attributes, POSITION: Float32Array.from(piece.attributes.POSITION, (v: number, i: number) => (i % 3 === 1 ? v + metres : v)) } }
    for (let left = metres; left; left -= Math.sign(metres) * Math.min(Math.abs(left), MAST.most)) made = slice(made, Math.sign(metres) * Math.min(Math.abs(left), MAST.most))
    return made
  }).filter((p) => p.indices.length)
  return {
    model: { pieces, gltf: { ...model.gltf, nodes: nodes.map((n) => (n.translation ? { ...n, translation: up(n.translation) } : n)) } },
    moves: moves && { ...moves, joints: moves.joints.map((j) => ({ ...j, at: up(j.at), ...(!j.parent && j.slide && { slide: { ...j.slide, values: j.slide.values.map((v, i) => (i % 3 === 1 ? v + metres : v)) } }) })) },
  }
}
