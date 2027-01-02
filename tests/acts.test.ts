import { describe, expect, it } from 'vitest'
import { acted, carriedBy, crooked, darker, reachOf, scaled, still, unlit, WAY } from '../scripts/acts.ts'
import { writeModel, type Model } from '../scripts/lods.ts'
import { busy, type Joint, type Moves } from '../scripts/moves.ts'
import { MODELS, modelOf } from '../src/shared/engine.ts'
import { delta } from '../src/shared/geo.ts'
import { ACTS, baseOf, doing, GEAR, middleOf, objectAt, secondsOf, spotAt, type Act, towerOf } from '../src/shared/notam/acts.ts'
import { propAt } from '../src/shared/notam/room.ts'
import { aroundTower, mowing, standWork, workSite } from '../src/shared/notam/site.ts'
import { AROUND_AIRCRAFT, FIGHTS, TOWS, prop, type Prop } from '../src/shared/notam/works.ts'
import type { Job, ObjectKind, PlannedObject, Stage } from '../src/shared/types.ts'

const RAD = Math.PI / 180, all = (Object.keys(ACTS) as ObjectKind[]).flatMap((kind) => Object.keys(ACTS[kind]!).map((name) => ({ kind, name, act: doing(kind, name) })))
const going = all.filter((a): a is { kind: ObjectKind; name: string; act: Act } => !!a.act && a.act.way.some(([, ...legs]) => legs.length))
/** How far something is ahead of somewhere, and to its right. */
const seen = (p: Prop, { ahead, right }: { ahead: number; right: number }) => { const [a, r, h] = [ahead - p.ahead, right - p.right, p.heading * RAD]; return { ahead: a * Math.cos(h) + r * Math.sin(h), right: r * Math.cos(h) - a * Math.sin(h) } }
const site = (job: Job, stage: Stage, size: 'small' | 'medium' | 'large' = 'medium') => workSite(job, size, 45, 'days', stage, 'B').front
const find = (props: Prop[], kind: ObjectKind, act?: string) => props.find((p) => p.kind === kind && (!act || p.act === act))!

describe('the ways of what goes about', () => {
  it.each(going)('$kind $name ends where it starts, as calmly as a real one, and turns no tighter than it can', ({ kind, act }) => {
    const total = secondsOf(act), step = 0.05, gear = GEAR[kind]!
    let before = spotAt(kind, act, 0)
    const end = spotAt(kind, act, total - 1e-6), round = Math.round(end.heading / 360)
    // What goes all the way around has rolled on meanwhile.
    for (const [k, v] of Object.entries({ ...end, heading: end.heading - 360 * round, ...(round && { gone: 0 }) })) expect(v, k).toBeCloseTo(before[k as keyof typeof before], 3)
    for (let t = step; t <= total; t += step) {
      const now = spotAt(kind, act, t), speed = Math.abs(now.gone - before.gone) / step
      // 12 km/h at most: there are people around.
      expect(speed).toBeLessThan(3.5)
      expect(Math.hypot(now.ahead - before.ahead, now.right - before.right)).toBeLessThan(0.25)
      expect(Math.atan(Math.abs(now.bend) * gear.base) / RAD).toBeLessThan(40)
      before = now
    }
  })
  it('are all of some use, and each one has a model', () => {
    const used = new Set<string>()
    for (const job of ['general', 'repair', 'slab', 'trench', 'lights', 'resurfacing', 'painting', 'cleaning'] as Job[]) for (const size of ['small', 'medium', 'large'] as const) for (const width of [15, 45]) for (const stage of [1, 2, 3, 4] as Stage[]) {
      const s = workSite(job, size, width, 'days', stage)
      for (const p of [...s.isolation, ...s.front, ...s.stock, ...s.support, ...[12, 24].flatMap((radius) => standWork(radius, 'days', job)), ...aroundTower(), ...mowing(), ...AROUND_AIRCRAFT.props, TOWS, ...Object.values(FIGHTS)]) { expect(MODELS).toContain(modelOf(p)); if (p.act) used.add(modelOf(p)) }
    }
    for (const height of [20, 36, 60, 75, 95]) used.add(modelOf({ kind: 'tower-crane', act: towerOf(height) }))
    expect([...used].sort()).toEqual(all.map((a) => modelOf({ kind: a.kind, act: a.name })).sort())
    expect(new Set(MODELS).size).toBe(MODELS.length)
    expect([modelOf({ kind: 'dump-truck' }), modelOf({ kind: 'dump-truck', act: 'haul' })]).toEqual(['OpenNOTAM_DumpTruck', 'OpenNOTAM_DumpTruck_Haul'])
  })
  it('are around the object that the simulator has', () => {
    const o: PlannedObject = { kind: 'dump-truck', act: 'haul', lat: -23.4, lon: -46.4, heading: 250 }, base = baseOf(o), act = doing('dump-truck', 'haul')!
    const far = Array.from({ length: 288 }, (_, i) => { const { east, north } = delta(base, objectAt(o, i / 2)); return east * Math.sin(250 * RAD) + north * Math.cos(250 * RAD) })
    expect(Math.max(...far)).toBeCloseTo(-Math.min(...far), 1)
    expect(base.heading).toBe(250)
    expect(Math.hypot(...Object.values(middleOf('dump-truck', act)))).toBeCloseTo(Math.hypot(...Object.values(delta(o, base))), 2)
    expect(baseOf({ ...o, act: 'off' })).toEqual({ ...o, act: 'off' })
  })
})

describe('what they do together', () => {
  it.each(['general', 'trench'] as Job[])('the excavator of %s always has a lorry under its bucket when that opens, and lorries tip on their own heaps', (job) => {
    const props = site(job, 2), digger = find(props, 'excavator'), lorries = [find(props, 'dump-truck', job === 'trench' ? 'far' : 'haul'), find(props, 'hood-truck', 'haul')], heaps = props.filter((p) => p.kind === 'soil-heap')
    // Where the bucket opens: to its left, and somewhat back.
    const way = (digger.heading - 82) * RAD, opens = { ahead: digger.ahead + 6.2 * Math.cos(way), right: digger.right + 6.2 * Math.sin(way) }
    for (let t = 0; t < 1440; t += 72) for (const second of [11, 29, 47]) {
      const under = lorries.filter((l) => { const s = seen(propAt(l, t + second), opens); return s.ahead > -4.6 && s.ahead < 2.2 && Math.abs(s.right) < 1.4 })
      expect(under, `at ${t + second} s`).toHaveLength(1)
    }
    const tips = lorries.map((l) => { const act = doing(l.kind, l.act)!, [from] = act.work!.at(-1)!, now = propAt(l, from + 10 - (act.ahead ?? 0)); return heaps.findIndex((h) => { const s = seen(now, h); return s.ahead < -5 && s.ahead > -8 && Math.abs(s.right) < 1 }) })
    expect([...tips].sort()).toEqual([0, 1])
  })
  it('the paver always has a lorry in front of it while that tips, and the milling machine one under its conveyor while it mills', () => {
    const props = site('resurfacing', 2), paver = find(props, 'paver'), two = props.filter((p) => p.kind === 'tipping-truck' && p.act !== 'mill'), mill = find(props, 'milling-machine'), lorry = find(props, 'tipping-truck', 'mill')
    for (let t = 0; t < 1800; t += 90) for (const second of [3, 25, 47]) expect(two.filter((l) => Math.abs(seen(paver, propAt(l, t + second)).ahead - 7.9) < 0.1 && Math.abs(propAt(l, t + second).right - paver.right) < 0.1)).toHaveLength(1)
    for (let t = 0; t < 1240; t += 124) for (const second of [1, 30, 57]) expect(seen(mill, propAt(lorry, t + second)).ahead).toBeCloseTo(12, 1)
  })
  it('one of two mixers is always at the boards, or about to change with the other', () => {
    const props = site('slab', 2), slab = find(props, 'new-slab'), two = props.filter((p) => p.kind === 'concrete-mixer')
    for (let t = 0; t < 900; t += 90) for (const second of [0, 20, 50]) expect(two.filter((l) => Math.abs(propAt(l, t + second).ahead - slab.ahead - 7.32) < 0.1)).toHaveLength(1)
  })
  it('the loader takes gravel from its heap, and opens its bucket over the hole', () => {
    const props = site('general', 3), loader = find(props, 'wheel-loader', 'carry'), heap = find(props, 'gravel-heap'), pit = find(props, 'pit')
    for (const [second, what] of [[2, heap], [30, pit]] as const) { const s = seen(propAt(loader, second), what); expect(s.ahead).toBeGreaterThan(6.5); expect(s.ahead).toBeLessThan(8.5); expect(Math.abs(s.right)).toBeLessThan(0.6) }
  })
  it('the small excavator opens its bucket while the skid steer is at the other heap', () => {
    const props = site('general', 2, 'small'), digger = find(props, 'mini-excavator'), skid = find(props, 'skid-steer', 'carry'), heap = find(props, 'soil-heap', 'small')
    for (const second of [13, 14, 27, 28]) expect(Math.hypot(propAt(skid, second).ahead - heap.ahead, propAt(skid, second).right - heap.right)).toBeGreaterThan(5.5)
    expect(seen(digger, heap).right).toBeLessThan(-1.5)
  })
})

/** A box on each joint, a metre up, and the point of it that each one is measured by. */
function boxes(joints: (string | undefined)[], at: number[][]): Model {
  const pieces = joints.map((_, node) => { const [x, y, z] = at[node]; return { node, material: 0, indices: Uint32Array.from([0, 1, 2]), attributes: { POSITION: Float32Array.from([x, y, z, x + 0.1, y, z, x, y, z + 0.1]), NORMAL: Float32Array.from([0, 1, 0, 0, 1, 0, 0, 1, 0]), TEXCOORD_0: new Float32Array(6) } } })
  return { pieces, gltf: { nodes: joints.map((joint, n) => ({ mesh: n, name: `p${n}`, joint })), meshes: joints.map((_, n) => ({ primitives: [{ material: 0, indices: 0, attributes: {} }], name: `m${n}` })), accessors: [], bufferViews: [], buffers: [{ uri: '' }], scenes: [{ nodes: joints.map((_, n) => n) }], materials: [{ name: 'paint', emissiveFactor: [1, 1, 1], emissiveTexture: { index: 0 } }] } }
}
/** Where the simulator would draw the first point of each part: the nodes of the file, one inside of the other, at a second of its animation. */
function drawn(model: Model, moves: Moves, now: number) {
  const files = writeModel(model, 'a', undefined, moves), g = JSON.parse(String(files['a.gltf'])), bin = files['a.bin'] as Buffer
  const read = (i: number) => { const { bufferView, count, type } = g.accessors[i], wide = ({ SCALAR: 1, VEC3: 3, VEC4: 4 } as Record<string, number>)[type], from = g.bufferViews[bufferView].byteOffset ?? 0; return Array.from({ length: count }, (_, k) => Array.from({ length: wide }, (_, n) => bin.readFloatLE(from + 4 * (k * wide + n)))) }
  const pose = new Map<number, Record<string, number[]>>()
  for (const { sampler, target } of g.animations[0].channels) {
    const { input, output } = g.animations[0].samplers[sampler], times = read(input).flat(), values = read(output), i = Math.max(1, times.findIndex((t) => t >= now - 1e-9)), s = (now - times[i - 1]) / (times[i] - times[i - 1])
    const v = values[i - 1].map((a, k) => a + (values[i][k] - a) * s), size = target.path === 'rotation' ? Math.hypot(...v) : 1
    pose.set(target.node, { ...pose.get(target.node), [target.path]: v.map((x) => x / size) })
  }
  const places: Record<string, number[]> = {}
  const walk = (n: number, above: (p: number[]) => number[]) => {
    const node = g.nodes[n], { translation = node.translation ?? [0, 0, 0], rotation: [x, y, z, w] = [0, 0, 0, 1], scale = [1, 1, 1] } = pose.get(n) ?? {}
    const here = (p: number[]) => { const v = p.map((a, k) => a * scale[k]), t = [2 * (y * v[2] - z * v[1]), 2 * (z * v[0] - x * v[2]), 2 * (x * v[1] - y * v[0])]; return above([v[0] + w * t[0] + y * t[2] - z * t[1], v[1] + w * t[1] + z * t[0] - x * t[2], v[2] + w * t[2] + x * t[1] - y * t[0]].map((a, k) => a + translation[k])) }
    if (node.mesh !== undefined) places[node.name] = here(read(g.meshes[node.mesh].primitives[0].attributes.POSITION)[0])
    for (const c of node.children ?? []) walk(c, here)
  }
  for (const n of g.scenes[0].nodes) walk(n, (p) => p)
  return places
}

describe('as an animation', () => {
  const R = 0.535, joints: Joint[] = [
    { name: 'body', parent: null, at: [0, 1, -4], turn: { times: [0, 10, 20, 30], values: [0, 0, 0, 1, 0, 0, 0, 1, -Math.sin(0.3), 0, 0, Math.cos(0.3), 0, 0, 0, 1] } },
    { name: 'wheel_l', parent: null, at: [1, R, 2.35] }, { name: 'wheels_1', parent: null, at: [0, R, -2] }, { name: 'spin_0', parent: 'body', at: [0, 2, 0], turn: { times: Array.from({ length: 151 }, (_, i) => i / 5), values: Array.from({ length: 151 }, (_, i) => [0, Math.sin((i * Math.PI) / 4), 0, Math.cos((i * Math.PI) / 4)]).flat() } },
  ], moves: Moves = { seconds: 30, joints }
  // The frame, the end of the body, the lowest point of two wheels, and a mirror.
  const model = boxes([undefined, 'body', 'wheel_l', 'wheels_1', 'spin_0'], [[0, 1, 5], [0, 1, 3], [1, 0, 2.35], [0, 0, -2], [0, 2, 0.3]]), act = doing('dump-truck', 'haul')!, made = acted('dump-truck', act, moves), middle = middleOf('dump-truck', act)
  const fixed = busy(carriedBy(model, made), made)
  it('takes the whole of it along its way with the clock, as the plan has it', () => {
    expect(made.seconds).toBe(144)
    expect(made.joints.map((j) => `${j.parent} > ${j.name}`)).toEqual([`null > ${WAY}`, `${WAY} > body`, `${WAY} > wheel_l`, `${WAY} > wheels_1`, 'body > spin_0'])
    for (const t of [0, 20, 60, 69.3, 75, 80, 104, 120, 140.5]) {
      // In the file it looks along Z, and its left is X.
      const { p0: [x, y, z] } = drawn(fixed.model, fixed.moves, t), at = propAt(prop('dump-truck', -middle.ahead, -middle.right, 0, 'haul'), t), h = at.heading * RAD
      expect([z, -x, y].map((v) => Math.round(v * 100) / 100), `${t} s`).toEqual([at.ahead + 5 * Math.cos(h), at.right + 5 * Math.sin(h), 1].map((v) => expect.closeTo(v, 1)))
    }
  })
  it('has wheels that roll and steer, and never slide', () => {
    // What touches the ground stands still on it: the lowest point of a wheel, from one moment to the next.
    const touches = (name: string, axle: number[], t: number) => {
      const turned = { ...moves, joints: fixed.moves.joints }, hub = (now: number) => drawn(boxes([WAY], [axle]), turned, now).p0, a = hub(t), b = hub(t + 0.05), wheel = (now: number) => drawn(boxes([name], [[axle[0], axle[1] - R, axle[2]]]), turned, now).p0
      const gone = Math.hypot(b[0] - a[0], b[2] - a[2]), from = wheel(t).map((v, k) => v - a[k]), to = wheel(t + 0.05).map((v, k) => v - b[k]), dot = from.reduce((sum, v, k) => sum + v * to[k], 0) / (R * R)
      return { gone, rolled: Math.acos(Math.min(1, dot)) * R }
    }
    for (const t of [60, 64, 71.5, 74, 101, 104]) { const { gone, rolled } = touches('wheels_1', [0, R, -2], t); expect(gone).toBeGreaterThan(0.01); expect(Math.abs(rolled - gone)).toBeLessThan(0.02) }
    // The ones in front look where they go.
    for (const t of [73, 75, 103]) { const s = spotAt('dump-truck', act, t), turn = drawn(boxes(['wheel_l'], [[2, R, 2.35]]), fixed.moves, t).p0, hub = drawn(boxes([WAY], [[1, R, 2.35]]), fixed.moves, t).p0, looks = Math.atan2(turn[2] - hub[2], turn[0] - hub[0]) / RAD; expect(looks - s.heading).toBeCloseTo(Math.atan(4.385 * s.bend) / RAD, 0) }
  })
  it('is not made when a wheel turns about somewhere else than its own middle, or is of another size', () => {
    const wheel = (joint: string, [x, y, z]: number[], r = R): Model => ({ gltf: { asset: { version: '2.0' }, nodes: [{ name: joint, joint }] } as unknown as Model['gltf'], pieces: [{ node: 0, material: 0, indices: new Uint32Array([0, 1, 2]), attributes: { POSITION: new Float32Array([x, y - r, z, x, y + r, z, x, y, z - r, x, y, z + r]) } }] })
    const van = (r?: number, z = 2): string[] => { const many = [wheel('wheel_l', [1, 0.352, z], r ?? 0.352), wheel('wheel_r', [-1, 0.352, 2], 0.352), wheel('wheels_1', [0, 0.352, -1.7], 0.352)]; return crooked('van', { gltf: { ...many[0].gltf, nodes: many.flatMap((m) => m.gltf.nodes) }, pieces: many.map((m, node) => ({ ...m.pieces[0], node })) }, { seconds: 1, joints: [{ name: 'wheel_l', parent: null, at: [1, 0.352, 2] }, { name: 'wheel_r', parent: null, at: [-1, 0.352, 2] }, { name: 'wheels_1', parent: null, at: [0, 0.352, -1.7] }] }) }
    expect([van(), van(undefined, 3.3), van(0.45)]).toEqual([[], ['wheel_l is 1.30 m from where it turns'], ['wheel_l is 0.450 m, not 0.352']])
    expect(crooked('van', model, moves)).toContain('wheel_r has no wheel')
  })
  it('has its body go up when it is at its heap, and lets the lamps go on', () => {
    // The end of the body is higher while it tips, for 19 seconds.
    const high = Array.from({ length: 144 }, (_, t) => drawn(fixed.model, fixed.moves, t).p1[1] > 1.1)
    expect([high.indexOf(true) >= 79, high.lastIndexOf(true) <= 99, high.filter(Boolean).length > 10]).toEqual([true, true, true])
    expect(made.joints.at(-1)!.turn!.times.at(-1)).toBe(144)
    expect(made.joints.at(-1)!.turn!.times.length).toBe(5 * 150 + 1)
  })
  it('knows how much room that takes', () => {
    const { low, high } = reachOf(model, 'dump-truck', act)
    expect(high[2] - low[2]).toBeGreaterThan(30)
    expect(high[2]).toBeGreaterThan(18)
    expect(high[0] - low[0]).toBeGreaterThan(4)
  })
  it('hides what falls while there is no work, and goes back through a movement', () => {
    const falls: Moves = { seconds: 20, joints: [{ name: 'drop0', parent: null, at: [0, 1, 0], size: { times: [0, 20], values: [1, 1, 1, 1, 1, 1] } }] }, [drop] = acted('milling-machine', doing('milling-machine', 'loads')!, falls).joints
    const size = drop.size!, at = (t: number) => size.values[3 * size.times.findIndex((x) => x >= t)]
    expect([at(30), at(70), at(124)]).toEqual([1, 0.01, 0.01])
    const arm: Moves = { seconds: 18, joints: [{ name: 'arm', parent: null, at: [0, 1, 0], turn: { times: [0, 2.3, 9, 18], values: [0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1] } }] }, [digs] = acted('excavator', doing('excavator', 'loads')!, arm).joints
    const key = (t: number) => { const i = digs.turn!.times.findIndex((x) => Math.abs(x - t) < 1e-3); return Math.abs(digs.turn!.values[4 * i]) }
    expect([key(2.3), key(20.3), key(38.3), key(54), key(58.5), key(63), key(67.5), key(72)]).toEqual([1, 1, 1, 0, 1, 0, 1, 0])
  })
})

describe('switched off', () => {
  const moves: Moves = { seconds: 10, joints: [{ name: 'arm', parent: null, at: [0, 1, 0], turn: { times: [0, 10], values: [1, 0, 0, 0, 1, 0, 0, 0] } }, { name: 'soil', parent: 'arm', at: [0, 1, 0], size: { times: [0, 10], values: [0.01, 0.01, 0.01, 0.01, 0.01, 0.01] } }, { name: 'deep', parent: null, at: [0, 0, 0], slide: { times: [0, 10], values: [0, -5, 0, 0, -5, 0] } }] }
  const model = boxes([undefined, 'arm', 'soil', 'deep'], [[0, 0, 0], [0, 1, 2], [0, 1, 0], [0, 1, 0]])
  it('stays as it is at that moment, in one piece, and without what nobody would see', () => {
    const { pieces } = still(model, moves, 0), p = pieces[0].attributes
    expect(pieces).toHaveLength(1)
    expect(p.POSITION.length).toBe(18)
    // Half a turn about a point a metre up: what was ahead of it is behind it, and what looked up looks down.
    expect([...p.POSITION.slice(9, 12)].map((v) => Math.round(v * 1e4) / 1e4 + 0)).toEqual([0, 1, -2])
    expect([...p.NORMAL.slice(9, 12)].map((v) => Math.round(v * 1e4) / 1e4 + 0)).toEqual([0, -1, 0])
  })
  it('has no lamp on', () => expect(unlit(model).gltf.materials).toEqual([{ name: 'paint', emissiveFactor: [0, 0, 0] }]))
  it('may be darker, as it is where that has its own colour', () => expect(darker({ ...model, gltf: { ...model.gltf, materials: [{}, { pbrMetallicRoughness: { baseColorFactor: [1, 0.5, 0, 0.8], metallicFactor: 0 } }] } } as Model, 0.5).gltf.materials).toEqual([{ pbrMetallicRoughness: { baseColorFactor: [0.5, 0.5, 0.5, 1] } }, { pbrMetallicRoughness: { baseColorFactor: [0.5, 0.25, 0, 0.8], metallicFactor: 0 } }]))
  it('may be smaller', () => expect([...scaled(model, 0.5).pieces[1].attributes.POSITION.slice(0, 3)]).toEqual([0, 0.5, 1]))
})
