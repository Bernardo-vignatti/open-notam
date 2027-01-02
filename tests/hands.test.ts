import { existsSync, readFileSync } from 'node:fs'
import { join } from 'node:path'
import { describe, expect, it } from 'vitest'
import { acted, taken } from '../scripts/acts.ts'
import { foldsOf, unrolled } from '../scripts/cover.ts'
import { armsIn, CREW, manned } from '../scripts/crew.ts'
import { type Arms, bonesOf, freed, handling, HANDS, type Held, wheelOf } from '../scripts/hands.ts'
import { boxOf, type Model, writeModel } from '../scripts/lods.ts'
import { type Joint, type Moves, valueAt } from '../scripts/moves.ts'
import { ACTS, ALWAYS, doing, secondsOf, spotAt } from '../src/shared/notam/acts.ts'
import type { ObjectKind } from '../src/shared/types.ts'
import { somebody } from './fixtures/somebody.ts'

const less = (a: number[], b: number[]) => a.map((v, k) => v - b[k]), far = (a: number[], b: number[]) => Math.hypot(...less(a, b))
const C = Math.SQRT1_2
/** A wheel half way from lying flat, and somebody behind it. It looks along Z, and its left is X. */
const WHEEL = { at: [0.5, 2, 3], up: [0, C, -C], r: 0.2 }, ARMS: Arms = { right: [[0.3, 2.3, 2.5], [0.2, 2.05, 2.6], [0.3, 2, 2.95]], left: [[0.7, 2.3, 2.5], [0.8, 2.05, 2.6], [0.7, 2, 2.95]] }
const LORRY: Moves = { seconds: 30, joints: [] }
const all = (moves: Moves, hands: Joint[]): Moves => ({ seconds: moves.seconds, joints: [...moves.joints, ...hands] })

describe('the hands of who drives', () => {
  const act = doing('dump-truck', 'haul')!, own = acted('dump-truck', act, LORRY), hands = handling('dump-truck', act, own, { wheel: WHEEL, levers: {} }, ARMS, 0, null), moves = all(own, hands)
  const at = (name: string, point: number[], t: number) => { const { joints } = moves, way = joints.find((j) => j.name === 'way')!; return taken({ ...moves, joints: joints.map((j) => (j === way ? { ...j, turn: undefined, slide: undefined } : j)) }, name, point, t) }
  it('turn the wheel the way the lorry goes', () => {
    const turn = hands.find((j) => j.name === wheelOf(0))!.turn!
    let most = 0
    for (let t = 0; t < secondsOf(act); t += 0.5) {
      const q = valueAt(turn, t), { bend } = spotAt('dump-truck', act, t), angle = 2 * Math.atan2(-(q[0] * WHEEL.up[0] + q[1] * WHEEL.up[1] + q[2] * WHEEL.up[2]), q[3]), round = Math.atan2(Math.sin(angle), Math.cos(angle))
      most = Math.max(most, Math.abs(bend))
      // To the right is clockwise, for who sits there.
      if (Math.abs(bend) > 1e-4 && Math.abs(bend) < 0.05) expect(Math.sign(round)).toBe(Math.sign(bend))
      if (!bend) expect(round).toBeCloseTo(0, 1)
    }
    expect(most).toBeGreaterThan(0.1)
  })
  it('stay on the rim, and arms are as long as they are', () => {
    for (let t = 0; t < secondsOf(act); t += 0.25) for (const side of ['right', 'left'] as const) {
      const [shoulder, elbow, wrist] = ARMS[side], bones = ['upper', 'fore', 'hand'].map((b) => `${b}_${side}_0`), now = at(bones[2], wrist, t), bend = at(bones[0], elbow, t)
      // As far from the middle of the wheel as at rest, and as far out of it.
      expect(Math.abs(far(now, WHEEL.at) - far(wrist, WHEEL.at))).toBeLessThan(0.02)
      expect(far(bend, shoulder)).toBeCloseTo(far(elbow, shoulder), 2)
      expect(far(at(bones[1], elbow, t), bend)).toBeLessThan(0.005)
      expect(Math.abs(far(now, bend) - far(wrist, elbow))).toBeLessThan(0.01)
      expect(far(at(bones[0], shoulder, t), shoulder)).toBeLessThan(1e-3)
    }
  })
  it('one of them always holds it while it turns', () => {
    const rim = (name: string, t: number, d: number) => far(at(name, ARMS[name.includes('right') ? 'right' : 'left'][2], t + d), at(name, ARMS[name.includes('right') ? 'right' : 'left'][2], t)) / d
    let turning = 0, held = 0
    for (let t = 0; t < secondsOf(act) - 1; t += 0.1) {
      const mark = [0.5, 2 + 0.2 * C, 3 + 0.2 * C], speed = far(at(wheelOf(0), mark, t + 0.05), at(wheelOf(0), mark, t)) / 0.05
      if (speed < 0.05) continue
      turning++
      const [right, left] = ['right', 'left'].map((s) => rim(`hand_${s}_0`, t, 0.05))
      held += Number(Math.max(right, left) > speed * 0.7)
      expect(Math.max(right, left)).toBeLessThan(2.5)
    }
    expect(turning).toBeGreaterThan(60)
    // At the moment that they change, neither does.
    expect(held / turning).toBeGreaterThan(0.85)
  })
  it('do nothing where nothing turns', () => {
    expect(handling('dump-truck', undefined, LORRY, { wheel: WHEEL, levers: {} }, ARMS, 0, null)).toEqual([])
    expect(handling('crane-lorry', undefined, { seconds: 10, joints: [] }, { wheel: WHEEL, levers: {} }, ARMS, 0, null)).toEqual([])
  })
})

describe('the hands on levers', () => {
  const lever = (x: number) => ({ at: [x, 1.9, 2.8], foot: [x, 1.72, 2.8] }), held: Held = { levers: { right: lever(0.3), left: lever(0.7) } }
  const swing = (name: string, axis: number[], parent: string | null = 'house'): Joint => ({ name, parent, at: [0, 1, 1], turn: { times: [0, 4, 8, 12], values: [0, 0, 0, 1, ...axis.map((v) => v * Math.sin(0.4)), Math.cos(0.4), ...axis.map((v) => v * Math.sin(0.4)), Math.cos(0.4), 0, 0, 0, 1] } })
  const moves: Moves = { seconds: 12, joints: [swing('house', [0, 1, 0], null), swing('boom', [1, 0, 0])] }, hands = handling('excavator', undefined, moves, held, ARMS, 0, 'house')
  it('lean while something moves and come back when it stops, each way as it goes', () => {
    const lean = (side: string, t: number) => valueAt(hands.find((j) => j.name === `holds_${side}_0`)!.turn!, t)
    // The boom with the right hand, ahead and back. The house with the left one, to the sides.
    expect(lean('right', 2)[0] * lean('right', 10)[0]).toBeLessThan(-0.005)
    expect(Math.abs(lean('left', 2)[2])).toBeGreaterThan(0.07)
    for (const side of ['right', 'left']) expect(Math.abs(lean(side, 6)[3])).toBeCloseTo(1, 3)
    expect(hands.every((j) => j.stays)).toBe(true)
    expect(hands.find((j) => j.name === bonesOf(0)[0])!.parent).toBe('house')
  })
  it('have a lever for each thing that a machine does, by names that are there', () => {
    for (const kind of Object.keys(CREW) as ObjectKind[]) {
      const title = `OpenNOTAM_${kind.split('-').map((w) => w[0].toUpperCase() + w.slice(1)).join('')}`, file = join('.models/msfs', `${title}_MOVES.json`), crew = [...'Cap Bun Helmet Stand'.split(' ')].map((w) => join('.models/msfs', `OpenNOTAM_Crew${w}_MOVES.json`))
      if (!existsSync(file) || !crew.every(existsSync)) continue
      const own = JSON.parse(readFileSync(file, 'utf8')) as Moves, people = crew.map((f) => JSON.parse(readFileSync(f, 'utf8')) as Parameters<typeof armsIn>[0])
      for (const name of [undefined, ...Object.keys(ACTS[kind] ?? {})]) {
        if (!manned(kind, name) || (!name && ALWAYS.includes(kind))) continue
        const act = doing(kind, name), ready = act ? acted(kind, act, own) : own, who = people.find((p) => p.seats.some((s) => s.name === CREW[kind]![0]))!, seat = who.seats.find((s) => s.name === CREW[kind]![0])!
        const made = handling(kind, act, ready, seat, armsIn(who, seat.name), 0, seat.on).map((j) => j.name)
        if (/excavator|loader$|crane$|skid/.test(kind) && kind !== 'crane-lorry') expect(made, `${kind} ${name}`).toContain('holds_right_0')
      }
    }
  }, 30_000)
})

describe('what they hold', () => {
  it('comes out of the machine in a piece of its own, and only that', () => {
    const car = somebody('OpenNOTAM_Pickup'), { high } = boxOf(car.pieces), joint = (name: string): Joint => ({ name, parent: null, at: [0, 1.35, 0], stays: true })
    // The smaller of its two boxes is within the wheel.
    const wheel = { at: [0, 1.35, 0], up: [1, 0, 0], r: 0.3 }, held = { wheel, levers: {}, on: null }
    const out = freed(car, [joint(wheelOf(0))], { ...held, wheel: { ...wheel, up: [0, 1, 0], at: [0, 1.25, 0] } }, 0, true)
    expect(out.pieces).toHaveLength(1)
    expect(() => freed(car, [joint(wheelOf(0))], { ...held, wheel: { ...wheel, at: [9, 9, 9] } }, 0)).toThrow('steers_0')
    expect(high[1]).toBeCloseTo(1.5)
    expect(HANDS).toBeLessThan(0.18)
  })
})

describe('the tarp of a lorry', () => {
  // Three rows of two points, from one side of the body to the other.
  const rows = [1, 0, -1].flatMap((x) => [[x, 3 - Math.abs(x) * 0.4, 0], [x, 3 - Math.abs(x) * 0.4, -5]]).flat()
  const model: Model = {
    gltf: { nodes: [{ name: 'sheet', mesh: 0, joint: 'cover' }], meshes: [{ primitives: [] }], accessors: [], bufferViews: [], buffers: [], scenes: [{ nodes: [0] }], materials: [{}] },
    pieces: [{ node: 0, material: 0, indices: Uint32Array.from([0, 1, 2, 1, 3, 2, 2, 3, 4, 3, 5, 4]), attributes: { POSITION: Float32Array.from(rows), NORMAL: Float32Array.from(rows.map((_, i) => Number(i % 3 === 1))) } }],
  }
  const at = [1, 2.6, 0], moves: Moves = { seconds: 10, joints: [
    { name: 'body', parent: null, at: [0, 1, -4] },
    { name: 'roll', parent: 'body', at, slide: { times: [0, 4, 6, 10], values: [1, 1.6, 4, -1, 1.6, 4, -1, 1.6, 4, 1, 1.6, 4] } },
    { name: 'cover', parent: 'body', at, size: { times: [0, 10], values: [0.02, 0.02, 0.02, 0.02, 0.02, 0.02] } },
  ] }
  it('comes off its roll row by row, and every row stops at its place', () => {
    const folds = foldsOf(model, moves)!, x = (row: number, t: number) => taken({ seconds: 10, joints: [...moves.joints, ...folds.joints] }, `fold_${row}`, folds.rows[row], t)[0]
    expect(folds.rows.map((r) => r[0])).toEqual([1, 0, -1])
    expect([0, 1, 2].map((r) => x(r, 0))).toEqual([expect.closeTo(1), expect.closeTo(1), expect.closeTo(1)])
    expect([0, 1, 2].map((r) => x(r, 3))).toEqual([expect.closeTo(1), expect.closeTo(0), expect.closeTo(-0.5)])
    expect([0, 1, 2].map((r) => x(r, 5))).toEqual([expect.closeTo(1), expect.closeTo(0), expect.closeTo(-1)])
  })
  it('is a skin from near, a stiff sheet from afar, and nothing for a lorry that never rolls it out', () => {
    const folds = foldsOf(model, moves)!, near = unrolled(model, folds, 0.4), gltf = JSON.parse(writeModel(near, 'X', undefined, { ...moves, joints: [...moves.joints, ...folds.joints] })['X.gltf'] as string)
    expect(near.pieces[0].attributes.JOINTS_0).toHaveLength(6 * 4)
    const mesh = gltf.nodes.find((n: { skin?: number }) => n.skin !== undefined), skin = gltf.skins[0]
    expect(skin.joints.map((j: number) => gltf.nodes[j].name)).toEqual(['fold_0', 'fold_1', 'fold_2'])
    // All of a skin under one node, and nothing of ours in the file.
    expect(gltf.nodes[skin.skeleton].children).toEqual(expect.arrayContaining([gltf.nodes.indexOf(mesh), ...skin.joints]))
    expect(JSON.stringify(gltf.nodes)).not.toMatch(/"(?:joint|bones)"/)
    expect(unrolled(model, folds, 0.1)).toBe(model)
    expect(foldsOf(model, { ...moves, joints: moves.joints.map((j) => (j.name === 'roll' ? { ...j, slide: { times: [0, 10], values: [1, 1.6, 4, 1, 1.6, 4] } } : j)) })).toBeUndefined()
  })
})
