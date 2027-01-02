import { existsSync, readdirSync, readFileSync } from 'node:fs'
import { join } from 'node:path'
import { describe, expect, it } from 'vitest'
import { beheaded, cleared, CREW, looks, manned, seated, titleOf, together } from '../scripts/crew.ts'
import { boxOf, readModel, verticesOf, writeModel } from '../scripts/lods.ts'
import { valueAt } from '../scripts/moves.ts'
import { TITLES } from '../src/shared/engine.ts'
import { ACTS, ALWAYS, doing } from '../src/shared/notam/acts.ts'
import type { Crew, ObjectKind } from '../src/shared/types.ts'
import { POSES, somebody } from './fixtures/somebody.ts'

const acts = (Object.keys(CREW) as ObjectKind[]).flatMap((kind) => [...(ALWAYS.includes(kind) ? [] : [undefined]), ...Object.keys(ACTS[kind] ?? {})].map((act) => ({ kind, act })))

describe('who is in the machines', () => {
  it('is there while they work or drive, and not when they are parked or switched off', () => {
    for (const { kind, act } of acts) expect(manned(kind, act), `${kind} ${act}`).toBe(act ? !!doing(kind, act) || kind === 'tower-crane' : kind !== 'pickup' && kind !== 'utility-cart')
    expect(acts.filter(({ kind, act }) => !manned(kind, act)).map(({ kind, act }) => `${kind} ${act ?? ''}`).sort()).toEqual(['dump-truck off', 'hood-truck off', 'pickup ', 'pickup off', 'roller off', 'sweeper off', 'utility-cart ', 'utility-cart off', 'van off', 'wheel-loader off'])
    for (const kind of ['cone', 'generator', 'workers', 'light-tower', 'soil-heap'] as ObjectKind[]) expect(manned(kind)).toBe(false)
  })
  it('is in everything that has a cab and works', () => {
    const wheels = Object.keys(TITLES).filter((kind) => existsSync(`models/${kind}/model.py`) && /(?:driver_seat|[^_]seat)\(|lorry|hood import/.test(readFileSync(`models/${kind}/model.py`, 'utf8')))
    expect(Object.keys(CREW)).toEqual(expect.arrayContaining(wheels))
  })
  it('sits where the seats are, as models/seats.py has them', () => {
    const seats = readFileSync('models/seats.py', 'utf8'), names = Object.values(CREW).flat()
    for (const name of names) expect(seats, name).toMatch(new RegExp(`\\b${name}=(?:dict|SEATS)`))
    // Those that are on something that turns go along with it.
    const on = (name: string) => new RegExp(`\\b${name}=dict\\(.*\\bon="(\\w+)"`).exec(seats)?.[1]
    expect(Object.fromEntries((['excavator', 'mini-excavator', 'crane', 'tower-crane', 'roller', 'wheel-loader', 'skid-steer', 'pickup'] as ObjectKind[]).map((kind) => [kind, on(CREW[kind]![0])]))).toEqual({
      excavator: 'house', 'mini-excavator': 'house', crane: 'top', 'tower-crane': 'top', roller: 'machine', 'wheel-loader': 'machine', 'skid-steer': 'machine', pickup: undefined,
    })
    // A wheel and a seat that are moved in a cab have to be moved here as well.
    const sources: Record<string, string> = { lorry: 'lorry.py', hood: 'hood.py', pickup: 'pickup/model.py', van: 'van/model.py', cart: 'utility-cart/model.py', loader: 'wheel-loader/model.py', roller: 'roller/model.py' }
    for (const [name, file] of Object.entries(sources)) {
      const wheel = new RegExp(`\\b${name}=dict\\(.*wheel=\\(([^)]*)\\)`).exec(seats)![1].split(',').map(Number), [, there] = /steering\(([^()]*),\s*\(/.exec(readFileSync(join('models', file), 'utf8'))!
      expect(there.split(',').slice(0, 5).map(Number), name).toEqual(wheel)
    }
  })
  it('has a model for each of them', () => {
    const made = readdirSync('models').filter((name) => name.startsWith('crew-'))
    expect(made.sort()).toEqual(['crew-bun', 'crew-cap', 'crew-helmet', 'crew-stand'])
    expect(made.map((who) => titleOf(who as Crew))).toEqual(['OpenNOTAM_CrewBun', 'OpenNOTAM_CrewCap', 'OpenNOTAM_CrewHelmet', 'OpenNOTAM_CrewStand'])
  })
})

describe('somebody in a seat', () => {
  const model = somebody('OpenNOTAM_CrewCap'), both = beheaded(model, POSES.joints), part = (m: typeof model, name: string) => boxOf(m.pieces.filter((p) => m.gltf.nodes[p.node].name === name))
  it('has a head of its own, whole', () => {
    expect(both.pieces).toHaveLength(2)
    expect(verticesOf(both)).toBe(verticesOf(model))
    expect(part(both, 'head')).toEqual({ low: [expect.closeTo(-0.1), expect.closeTo(1.2), expect.closeTo(-0.1)], high: [expect.closeTo(0.1), expect.closeTo(1.5), expect.closeTo(0.1)] })
    expect(part(both, 'body').high[1]).toBeCloseTo(1)
  })
  it('takes the pose of it, looks where it looks, and is as large as fits', () => {
    // The first seat is as they were made: only taken to where it is.
    expect(part(seated(both, POSES, 'pickup'), 'body')).toEqual({ low: [expect.closeTo(2.8), expect.closeTo(1.6), expect.closeTo(3.8)], high: [expect.closeTo(3.2), expect.closeTo(2.6), expect.closeTo(4.4)] })
    // In the second one the head leans ahead, all is half as large, and it looks behind: what was ahead of the seat is now behind it.
    const other = seated(both, POSES, 'paver'), body = part(other, 'body'), head = part(other, 'head')
    expect([body.low[2], body.high[2], body.high[1] - body.low[1]].map((v) => Math.round(v * 1000) / 1000)).toEqual([-0.2, 0.1, 0.5])
    expect(head.low[2]).toBeLessThan(-0.1)
    for (const { attributes: { POSITION, NORMAL, ...rest } } of other.pieces) { expect(Object.keys(rest)).toEqual(['TEXCOORD_0']); for (let i = 0; i < NORMAL.length; i += 3) expect(Math.hypot(...NORMAL.subarray(i, i + 3))).toBeCloseTo(1, 5); expect(POSITION).toHaveLength(NORMAL.length) }
  })
  it('joins the machine with paint of their own', () => {
    const car = somebody('OpenNOTAM_Pickup'), { gltf, pieces } = together(car, seated(both, POSES, 'pickup'))
    expect(pieces.map((p) => [gltf.nodes[p.node].name, p.material])).toEqual([['body', 0], ['body', 1], ['head', 1]])
    const colours = (gltf.materials as { pbrMetallicRoughness: { baseColorTexture: { index: number } } }[]).map((m) => gltf.images![gltf.textures![m.pbrMetallicRoughness.baseColorTexture.index].source].uri)
    expect(colours).toEqual(['OpenNOTAM_Pickup_ALBEDO.png', 'OpenNOTAM_CrewCap_ALBEDO.png'])
    expect(JSON.parse(writeModel({ gltf, pieces }, 'X')['X.gltf'] as string).meshes.map((m: { primitives: { material: number }[] }) => m.primitives[0].material)).toEqual([0, 1, 1])
    expect(car.gltf.nodes).toHaveLength(1)
  })
})

describe('where they look', () => {
  const aside = (q: number[]) => (2 * Math.asin(q[1]) * 180) / Math.PI
  it.each([[12, true], [15, false], [30, true], [60, true], [84, false]])('goes round in %d seconds and comes back to where it was', (seconds, drives) => {
    for (const seed of [0, 1, 2, 7]) {
      const track = looks(seconds, drives, seed), { times, values } = track, angles = Array.from({ length: seconds * 20 + 1 }, (_, i) => aside(valueAt(track, i / 20)))
      expect([times[0], times.at(-1)]).toEqual([0, seconds])
      times.slice(1).forEach((t, i) => expect(t).toBeGreaterThan(times[i]))
      expect(values.slice(-4)).toEqual(values.slice(0, 4))
      // To the mirrors and back when somebody drives, only a little aside when there is something to watch, and never faster than a neck turns.
      expect(Math.max(...angles.map(Math.abs))).toBeLessThan(40)
      if (!drives) expect(Math.max(...angles.map(Math.abs))).toBeLessThan(15)
      angles.slice(1).forEach((a, i) => expect(Math.abs(a - angles[i]) * 20).toBeLessThan(220))
      expect(Math.max(...angles) - Math.min(...angles)).toBeGreaterThan(5)
    }
  })
})

describe('the real ones, if they are made', () => {
  const models = '.models/msfs', there = existsSync(join(models, 'OpenNOTAM_CrewCap_STAMP.txt'))
  it.runIf(there)('have a seat for each name that is used', () => {
    const names = (['crew-cap', 'crew-bun', 'crew-helmet', 'crew-stand'] as Crew[]).filter((who) => existsSync(join(models, `${titleOf(who)}_STAMP.txt`))).flatMap((who) => JSON.parse(readFileSync(join(models, `${titleOf(who)}_MOVES.json`), 'utf8')).seats.map((s: { name: string }) => s.name))
    expect(new Set(names).size).toBe(names.length)
    if (names.length > 16) expect(names.sort()).toEqual([...new Set(Object.values(CREW).flat())].sort())
  })
  it.runIf(there)('lose no point to a bone that is not there', () => {
    const { joints } = JSON.parse(readFileSync(join(models, 'OpenNOTAM_CrewCap_MOVES.json'), 'utf8')), model = beheaded(readModel(join(models, 'OpenNOTAM_CrewCap_LOD1.gltf')), joints)
    for (const p of model.pieces) expect(Math.max(...p.attributes._BONE_A)).toBeLessThan(joints.length)
    const { low, high } = boxOf(model.pieces.filter((p) => model.gltf.nodes[p.node].name === 'head'))
    expect(high[1] - low[1]).toBeGreaterThan(0.25)
    expect(high[1] - low[1]).toBeLessThan(0.5)
  })
})

describe('the glass of a cab', () => {
  it('is clearer for a windscreen, and as it was for the lens of a lamp, by its size or by its colour', () => {
    // Three panes side by side on the picture: a large one, a small one, and a large one with an amber half.
    const pane = (x: number, size: number, u: number) => ({ places: [x, 0, 0, x + size, 0, 0, x + size, size, 0, x, size, 0], uvs: [u, 0, u + 0.25, 0, u + 0.25, 1, u, 1] }), all = [pane(0, 1, 0), pane(2, 0.1, 0.25), pane(3, 1, 0.5)]
    const model = { ...somebody('X'), pieces: [{ node: 0, material: 1, indices: Uint32Array.from(all.flatMap((_, i) => [0, 1, 2, 0, 2, 3].map((v) => v + i * 4))), attributes: { POSITION: Float32Array.from(all.flatMap((p) => p.places)), TEXCOORD_0: Float32Array.from(all.flatMap((p) => p.uvs)) } }] }
    const data = Uint8Array.from(Array.from({ length: 64 }, (_, i) => (i % 8 === 5 ? [240, 150, 20, 200] : [90, 80, 70, 120])).flat()), made = cleared({ data, width: 8, channels: 4 }, model, 1)
    expect(Array.from({ length: 8 }, (_, x) => made.data[x * 4 + 3])).toEqual([60, 60, 120, 120, 60, 200, 120, 120])
    expect([...made.data.subarray(0, 3)]).toEqual([90, 80, 70])
    expect(data[3]).toBe(120)
  })
})
