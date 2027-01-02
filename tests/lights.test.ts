import { mkdtempSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { afterAll, describe, expect, it } from 'vitest'
import { lampsOf, type Lamp } from '../scripts/lamps.ts'
import { apart, atOnce, fromAfar, glowOf, lightsOf, turnsOf, withLights, withSpecks, type Glow } from '../scripts/lights.ts'
import type { Model } from '../scripts/lods.ts'

const dir = mkdtempSync(join(tmpdir(), 'open-notam-'))
afterAll(() => rmSync(dir, { recursive: true, force: true }))

/** A closed box of 2 cm around a place, each side with its own corners, as in the files of the models. */
function box([x, y, z]: number[], half = 0.01) {
  const points: number[] = [], indices: number[] = []
  for (const k of [0, 1, 2]) for (const s of [-1, 1]) {
    const first = points.length / 3
    for (const [u, v] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const p = [0, 0, 0]; p[k] = s; p[(k + 1) % 3] = u; p[(k + 2) % 3] = v; points.push(x + p[0] * half, y + p[1] * half, z + p[2] * half) }
    indices.push(first, first + 1, first + 2, first, first + 2, first + 3)
  }
  return { points, indices }
}
const join2 = (...all: ReturnType<typeof box>[]) => all.reduce((a, b) => ({ points: [...a.points, ...b.points], indices: [...a.indices, ...b.indices.map((i) => i + a.points.length / 3)] }))

function glb(name: string, parts: { name: string; material: string; points: number[]; indices: number[]; node?: object }[]) {
  const views: object[] = [], accessors: object[] = [], bytes: Buffer[] = []
  let size = 0
  const add = (data: Float32Array | Uint32Array, type: string, count: number) => {
    views.push({ buffer: 0, byteOffset: size, byteLength: data.byteLength }); accessors.push({ bufferView: views.length - 1, componentType: data instanceof Float32Array ? 5126 : 5125, count, type })
    bytes.push(Buffer.from(data.buffer)); size += data.byteLength
    return accessors.length - 1
  }
  const meshes = parts.map(({ points, indices }, material) => ({ primitives: [{ attributes: { POSITION: add(Float32Array.from(points), 'VEC3', points.length / 3) }, indices: add(Uint32Array.from(indices), 'SCALAR', indices.length), material }] }))
  const json = JSON.stringify({ scene: 0, scenes: [{ nodes: parts.map((_, i) => i) }], nodes: parts.map((p, mesh) => ({ name: p.name, mesh, ...p.node })), meshes, materials: parts.map((p) => ({ name: p.material })), accessors, bufferViews: views, buffers: [{ byteLength: size }] })
  const text = Buffer.from(json.padEnd(Math.ceil(json.length / 4) * 4)), head = Buffer.alloc(20), next = Buffer.alloc(8)
  head.write('glTF'); head.writeUInt32LE(2, 4); head.writeUInt32LE(28 + text.length + size, 8); head.writeUInt32LE(text.length, 12); head.write('JSON', 16)
  next.writeUInt32LE(size); next.write('BIN\0', 4)
  writeFileSync(join(dir, name), Buffer.concat([head, text, next, ...bytes]))
  return join(dir, name)
}

describe('where the lamps are', () => {
  it('finds each one, and takes the pieces of one lamp together', () => {
    const file = glb('a.glb', [
      { name: 'body', material: 'paint_white', ...box([0, 0, 0], 1) },
      { name: 'beacons', material: 'lamp_beacon', ...join2(box([-0.7, 3, 1]), box([-0.7, 3.03, 1]), box([0.7, 3, 1])) },
      // A quarter turn to the left around the vertical, and then moved.
      { name: 'bulbs', material: 'lamp_head', ...box([0, 0, 1]), node: { extras: { moves: 'house' }, rotation: [0, Math.SQRT1_2, 0, Math.SQRT1_2], translation: [0, 0.5, 0] } },
    ])
    expect(lampsOf(file)).toEqual([
      { part: 'beacons', finish: 'lamp_beacon', low: [-0.71, 2.99, 0.99], high: [-0.69, 3.04, 1.01] },
      { part: 'beacons', finish: 'lamp_beacon', low: [0.69, 2.99, 0.99], high: [0.71, 3.01, 1.01] },
      { part: 'bulbs', finish: 'lamp_head', low: [0.99, 0.49, -0.01], high: [1.01, 0.51, 0.01], joint: 'house' },
    ])
  })
})

const lamp = (part: string, finish: string, x: number, y: number, z: number, half = 0.05): Lamp => ({ part, finish, low: [x - half, y - half, z - half], high: [x + half, y + half, z + half] })
const VAN = [lamp('bulbs', 'lamp_head', -0.6, 0.9, 2.6), lamp('bulbs', 'lamp_head', -0.74, 0.9, 2.6), lamp('bulbs', 'lamp_head', 0.6, 0.9, 2.6), lamp('bar_lens', 'lamp_beacon', -0.34, 2.6, 0.5), lamp('bar_lens', 'lamp_beacon', 0.34, 2.6, 0.5), lamp('work_lens', 'lamp_white', 0, 2.6, -2.5), lamp('tails', 'lamp_tail', 0.8, 1, -2.6), lamp('turn_f', 'lamp_amber', 0.8, 0.9, 2.5)]
const CROSS = [-1, 0, 1].map((x) => lamp(`lamp_lens_${x + 1}`, 'lamp_warm', x, 3, 0.7))

describe('the lights of an object', () => {
  it('has headlights and work lights only at night, and the flashing ones always', () => {
    const lights = lightsOf('van', VAN)
    expect(lights.map((l) => [l.lamps.map((o) => o.part).join(), l.night ?? false, !!l.pace, l.back])).toEqual([['bulbs,bulbs', true, false, false], ['bulbs', true, false, false], ['bar_lens', false, true, false], ['bar_lens', false, true, false], ['work_lens', true, false, true]])
    expect(lights[0].at[0]).toBeCloseTo(-0.67)
  })

  it('has each vehicle flash at its own pace, as ICAO asks, with its lamps taking turns', () => {
    const paces = ['van', 'pickup', 'crane', 'roller'].map((object) => {
      const [left, right] = lightsOf(object, VAN).filter((l) => l.pace)
      expect(left.pace![0]).toBeGreaterThanOrEqual(60); expect(left.pace![0]).toBeLessThanOrEqual(75)
      expect([left.wait, right.wait]).toEqual([0, 30 / left.pace![0]])
      return left.pace![0]
    })
    expect(new Set(paces).size).toBeGreaterThan(2)
  })

  it('has the whole X on for 2.5 s and off for 2.5 s', () => { for (const { pace, wait, night } of lightsOf('runway-x', CROSS)) expect([pace, wait, night]).toEqual([[12, 2.5], 0, undefined]) })

  it('has red lights that flash on a barricade and stay on over a crane', () => {
    expect(lightsOf('barricade', [lamp('red', 'lamp_red', 0, 0.7, 0)])[0].pace).toBeDefined()
    expect(lightsOf('crane', [lamp('red', 'lamp_red', 0, 34, 0)])[0]).toMatchObject({ night: true, lamps: [expect.anything()] })
    expect(lightsOf('crane', [lamp('red', 'lamp_red', 0, 34, 0)])[0].pace).toBeUndefined()
  })
})

describe('lamps that work as the real ones do', () => {
  const spin = (x: number, joint: string): Lamp => ({ ...lamp('beacon_0', 'lamp_beacon', x, 3, 1), joint })

  it('have a mirror that turns with a beam that never goes off, and flash only when they are far away', () => {
    const all = lightsOf('dump-truck', [spin(-0.8, 'spin_0'), spin(0.8, 'spin_1'), lamp('bulbs', 'lamp_head', 0, 1, 3)]), made = withLights(roof(), all).gltf.nodes.slice(1) as { extensions: { ASOBO_macro_light: Record<string, unknown> } }[]
    expect(made[0].extensions.ASOBO_macro_light).toMatchObject({ flash_frequency: 0, flash_duration: 0, cone_angle: 85 })
    expect(all.slice(0, 2).map((l) => [l.joint, l.back])).toEqual([['spin_0', false], ['spin_1', false]])
    expect(turnsOf(all)).toEqual([])
    const afar = fromAfar(all, () => 'house')
    expect(turnsOf(afar)).toEqual([{ name: 'flash_0', joint: 'house', glow: { every: 0.8, on: [[0, 0.25]] } }])
  })

  it('flash twice in a row, with one light for both', () => {
    const [light] = lightsOf('roller', [lamp('strobe', 'lamp_beacon', 0, 3, 0)]), { every, on } = turnsOf([light])[0].glow
    expect(every).toBeCloseTo(60 / light.pace![0]); expect(on).toHaveLength(2)
    expect(on[1][1]).toBeCloseTo(light.pace![1])
  })

  it('flash one half after the other, and the light goes with each half', () => {
    // A low lamp has both in one place, and a light bar has one at each end.
    const low = lightsOf('pickup', [lamp('led_a', 'lamp_beacon', -0.05, 2, 0), lamp('led_b', 'lamp_beacon', 0.05, 2, 0)]), bar = lightsOf('van', [lamp('bar_a', 'lamp_beacon', -0.4, 2, 0), lamp('bar_b', 'lamp_beacon', 0.4, 2, 0)])
    expect(low.map((l) => [l.pace, l.wait])).toEqual([[[150, 0.22], 0]])
    expect(bar.map((l) => [l.pace, l.wait])).toEqual([[[75, 0.22], 0], [[75, 0.22], 0.4]])
    for (const all of [low, bar]) expect(turnsOf(all).map((t) => t.glow.on[0][0])).toEqual([0, 0.4])
  })
})

/** Two triangles on one picture, at the two first lamps of the van's bar, and a big one that is the roof under them. */
function roof(): Model {
  const flat = (x: number, y: number, z: number, r: number) => [x - r, y, z - r, x - r, y, z + r, x + r, y, z]
  return {
    gltf: { nodes: [{ mesh: 0, name: 'body' }], meshes: [{ primitives: [] }], accessors: [], bufferViews: [], buffers: [], scenes: [{ nodes: [0] }], materials: [{}] },
    pieces: [{ node: 0, material: 0, indices: Uint32Array.from([0, 1, 2, 3, 4, 5, 6, 7, 8]), attributes: { POSITION: Float32Array.from([...flat(0, 2.6, 0.5, 2), ...flat(-0.34, 2.62, 0.5, 0.02), ...flat(0.34, 2.62, 0.5, 0.02)]), TEXCOORD_0: Float32Array.from([...Array(6).fill(0.1), ...Array(12).fill(0.9)]) } }],
  }
}
const lights = lightsOf('van', VAN), shines = (_: number, u: number) => u > 0.5

describe('a model with its lights', () => {
  it('has what the exporter of Asobo writes, shining ahead, behind or all around', () => {
    const { nodes, scenes, extensionsUsed } = withLights(roof(), lights).gltf, made = nodes.slice(1) as { translation: number[]; rotation: number[]; extensions: { ASOBO_macro_light: Record<string, unknown> } }[]
    expect(scenes[0].nodes).toEqual([0, 1, 2, 3, 4, 5])
    expect(extensionsUsed).toContain('ASOBO_macro_light')
    // Where +Z goes after the turn around X.
    const ways = made.map(({ rotation: [x, , , w] }) => [-2 * x * w, w * w - x * x])
    expect(ways[0][1]).toBeGreaterThan(0.9); expect(ways[0][0]).toBeLessThan(0)
    expect(ways[4][1]).toBeLessThan(-0.8); expect(ways[4][0]).toBeLessThan(0)
    expect(ways[2][0]).toBeCloseTo(-1)
    expect(made[2].extensions.ASOBO_macro_light).toEqual({ color: [1, 0.45, 0.04], intensity: 80, cone_angle: 360, has_symmetry: false, flash_frequency: lights[2].pace![0], flash_duration: 0.3, flash_phase: 0, rotation_speed: 0, day_night_cycle: false })
    expect(made[2].translation[1]).toBeGreaterThan(2.65) // over its glass
    expect(made[0].extensions.ASOBO_macro_light).toMatchObject({ flash_frequency: 0, day_night_cycle: true })
  })

  it('keeps the glass of each turn in a piece of its own, and the rest as it was', () => {
    const model = roof(), { gltf, pieces } = apart(model, lights, shines, 0.02)
    expect(pieces.map((p) => [gltf.nodes[p.node].name, p.indices.length, p.attributes.POSITION[0]])).toEqual([['body', 3, -2], ['flash_0', 3, expect.closeTo(-0.36)], ['flash_1', 3, expect.closeTo(0.32)]])
    expect(gltf.scenes[0].nodes).toEqual([0, 1, 2])
    expect(model.gltf.nodes).toHaveLength(1)
    // In the simplest versions, all in one.
    expect(apart(model, lights, shines, 0.02, atOnce(turnsOf(lights))).pieces.map((p) => p.indices.length)).toEqual([3, 6])
    // What does not shine is not glass, even right next to it.
    expect(apart(model, lights, () => false, 0.02).pieces).toHaveLength(1)
  })

  it('has a speck of what flashes from afar in the first version, where a mirror turns instead', () => {
    const turning = lights.map((l) => (l.pace ? { ...l, sweeps: true } : l)), model = roof(), near = apart(model, turning, shines, 0.02)
    expect(near.pieces).toHaveLength(1)
    const { gltf, pieces } = withSpecks(near, lights, shines), names = turnsOf(lights).map((t) => t.name)
    expect(pieces.map((p) => gltf.nodes[p.node].name)).toEqual(['body', ...names])
    expect(gltf.scenes[0].nodes).toEqual([0, 1, 2])
    for (const { attributes: { POSITION: p } } of pieces.slice(1)) {
      expect(p).toHaveLength(9)
      for (const k of [0, 1, 2]) expect(Math.abs(p[k] - p[k + 3])).toBeLessThanOrEqual(0.00101)
    }
    expect(near.pieces).toHaveLength(1)
    // With the pieces already there, nothing changes.
    const apartAlready = apart(model, lights, shines, 0.02)
    expect(withSpecks(apartAlready, lights, shines)).toBe(apartAlready)
    expect(() => withSpecks(near, lights, () => false)).toThrow('Nothing shines')
  })

  it('stays as it was without lights', () => { const model = roof(); expect(withLights(model, [])).toBe(model); expect(glowOf([])).toEqual([]); expect(turnsOf(lights.filter((l) => l.night))).toEqual([]) })
})

/** As much of the simulator's reverse Polish as the glow uses. */
function run(code: string, now: number, kept: Record<string, number>) {
  const stack: number[] = [], words = code.match(/\([^)]*\)|\S+/g)!
  for (let i = 0; i < words.length; i++) {
    const word = words[i], two = (f: (a: number, b: number) => number) => { const b = stack.pop()!, a = stack.pop()!; stack.push(f(a, b)) }
    if (word === '(E:SIMULATION TIME, second)') stack.push(now)
    else if (word === '(O:Since)') stack.push(kept.Since ?? 0)
    else if (word === '(>O:Since)') kept.Since = stack.pop()!
    else if (word === 'if{') { if (!stack.pop()) i = words.indexOf('}', i) }
    else if (word === '==') two((a, b) => +(a === b))
    else if (word === '<') two((a, b) => +(a < b))
    else if (word === '>=') two((a, b) => +(a >= b))
    else if (word === 'and') two((a, b) => +(!!a && !!b))
    else if (word === 'or') two((a, b) => +(!!a || !!b))
    else if (word === 'min') two(Math.min)
    else if (word === 'max') two(Math.max)
    else if (word === '*') two((a, b) => a * b)
    else if (word === '/') two((a, b) => a / b)
    else if (word === 'sp0') kept.zero = stack.pop()!
    else if (word === 'l0') stack.push(kept.zero)
    else if (word === '+') two((a, b) => a + b)
    else if (word === '-') two((a, b) => a - b)
    else if (word === '%') two((a, b) => a % b)
    else if (/^[\d.]+$/.test(word)) stack.push(Number(word))
    else if (word !== '}') throw new Error(`What is ${word}?`)
  }
  return stack.pop()!
}

/** How bright the glass should be at a moment, from 0 to 1. */
const bright = ({ every, on, fade = 0 }: Glow, t: number) => Math.max(...on.map(([from, to]) => {
  const at = ((t % every) + every) % every
  return fade ? Math.min(1, Math.max(0, (at - from) / fade)) * Math.min(1, Math.max(0, (to + fade - at) / fade)) : +(at >= from && at < to)
}))

describe('the glow of the glass', () => {
  it.each([
    ['a van', lights], ['the X', lightsOf('runway-x', CROSS)], ['an arrow board', lightsOf('arrow-board', [lamp('beacon', 'lamp_beacon', 0, 2, 0)])],
    ['a roller', lightsOf('roller', [lamp('strobe', 'lamp_beacon', 0, 3, 0)])], ['a pickup', lightsOf('pickup', [lamp('led_a', 'lamp_beacon', -0.05, 2, 0), lamp('led_b', 'lamp_beacon', 0.05, 2, 0)])],
  ])('is what it should be on %s, from the moment it appears and two hours later', (_, all) => {
    const turns = turnsOf(all), xml = glowOf(turns).join('\n'), codes = [...xml.matchAll(/<Component ID="Flash_(\d)" Node="flash_\1">\s*<EmissiveFactor>\s*<Parameter>\s*<Code>(.*?)<\/Code>/g)].map((m) => m[2].replaceAll('&lt;', '<').replaceAll('&gt;', '>'))
    expect(codes).toHaveLength(turns.length)
    turns.forEach(({ glow }, i) => {
      const kept = {}
      let wrong = 0, lit = 0, out = 0
      for (let frame = 0; frame < 1000; frame++) {
        const t = frame / 50 + 0.003 + (frame < 500 ? 0 : 7200), want = bright(glow, t)
        if (!frame) run(codes[i], 1234.5, kept)
        if (Math.abs(run(codes[i], 1234.5 + t, kept) - want) > 1e-3) wrong++
        if (want === 1) lit++
        if (!want) out++
      }
      expect(lit).toBeGreaterThan(120); expect(out).toBeGreaterThan(120)
      expect(wrong).toBe(0)
      // Where the glass is lit, so is a light.
      for (let t = 0; t < glow.every; t += 0.01) if (bright({ ...glow, fade: 0 }, t)) expect(all.filter((l) => l.pace).some(({ pace, wait }) => ((t - wait + 60) % (60 / pace![0])) <= pace![1] + 0.011 || (60 / pace![0]) - ((t - wait + 60) % (60 / pace![0])) < 0.011)).toBe(true)
    })
  })
})
