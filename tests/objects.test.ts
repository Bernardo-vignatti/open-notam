import { execFileSync } from 'node:child_process'
import { cpSync, existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
import sharp from 'sharp'
import { afterAll, beforeAll, describe, expect, it } from 'vitest'
import type { Lamp } from '../scripts/lamps.ts'
import { mostDraws, mostVertices, readModel, seenFromFar, simplify, smallestSize, verticesOf, writeModel, type Model } from '../scripts/lods.ts'
import { ballOf, difference, look, weather } from '../scripts/looks.ts'
import type { Moves } from '../scripts/moves.ts'
import { fill, shrink, used } from '../scripts/pictures.ts'
import { titleOf } from '../scripts/crew.ts'
import { TITLES } from '../src/shared/engine.ts'
import type { Crew } from '../src/shared/types.ts'
import { POSES, somebody } from './fixtures/somebody.ts'

/** A hill of `side` by `side` squares, 4 m wide, next to a small pane of glass. In plain colours, all in one picture, or painted. */
function hill(side: number, title: string, plain = false, pane_ = 'pane'): Model {
  const n = side + 1, positions: number[] = [], normals: number[] = [], uvs: number[] = [], indices: number[] = []
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    positions.push((x / side) * 4 - 2, Math.sin((x / side) * 3) * Math.sin((y / side) * 3), (y / side) * 4 - 2); normals.push(0, 1, 0); uvs.push(x / side, y / side)
    if (x < side && y < side) indices.push(y * n + x, y * n + n + x, y * n + x + 1, y * n + x + 1, y * n + n + x, y * n + n + x + 1)
  }
  const pane = { POSITION: Float32Array.from([0, 0, 3, 1, 0, 3, 0, 1, 3]), NORMAL: Float32Array.from([0, 0, 1, 0, 0, 1, 0, 0, 1]), TEXCOORD_0: Float32Array.from([0, 0, 1, 0, 0, 1]) }
  const images = (plain ? ['FAR_ALBEDO'] : ['ALBEDO', 'COMP', 'GLASS_ALBEDO']).map((kind) => ({ uri: `${title}_${kind}.png` })), colours = (index: number) => ({ baseColorTexture: { index } })
  const materials = plain ? [{ pbrMetallicRoughness: colours(0) }, { pbrMetallicRoughness: colours(0) }] : [{ pbrMetallicRoughness: { ...colours(0), metallicRoughnessTexture: { index: 1 } } }, { pbrMetallicRoughness: colours(2) }]
  return {
    gltf: { nodes: [{ name: 'hill', mesh: 0 }, { name: pane_, mesh: 1 }], meshes: [{ primitives: [] }, { primitives: [] }], accessors: [], bufferViews: [], buffers: [], scenes: [{ nodes: [0, 1] }], images, textures: images.map((_, source) => ({ source })), materials },
    pieces: [
      { node: 0, material: 0, indices: Uint32Array.from(indices), attributes: { POSITION: Float32Array.from(positions), NORMAL: Float32Array.from(normals), TEXCOORD_0: Float32Array.from(uvs) } },
      { node: 1, material: 1, indices: Uint32Array.from([0, 1, 2]), attributes: pane },
    ],
  }
}

const dir = mkdtempSync(join(tmpdir(), 'open-notam-'))
afterAll(() => rmSync(dir, { recursive: true, force: true }))
const save = (model: Model, name: string, to = dir) => { for (const [file, content] of Object.entries(writeModel(model, name))) writeFileSync(join(to, file), content) }

describe('how much detail MSFS accepts', () => {
  it('gives the numbers of the documentation', () => {
    for (const [size, vertices] of [[0.01, 300], [0.02, 460], [0.03, 785], [0.045, 1488], [0.05, 1771], [1, 250_000]]) expect(Math.floor(mostVertices(size))).toBe(vertices)
    expect([0.005, 0.01, 0.02, 0.03, 0.045, 0.05, 1].map(mostDraws)).toEqual([2, 2, 2, 3, 4, 5, 500])
  })

  it('finds the size for a number of vertices', () => {
    for (const vertices of [301, 1000, 20_000, 90_000]) expect(mostVertices(smallestSize(vertices))).toBeCloseTo(vertices, 3)
    expect(smallestSize(150)).toBe(0)
    expect(smallestSize(151)).toBe(0.01)
  })
})

describe('simpler versions', () => {
  it('survive being written and read', () => {
    const model = hill(20, 'X')
    save(model, 'X')
    const again = readModel(join(dir, 'X.gltf'))
    expect(again.pieces).toEqual(model.pieces)
    expect(again.gltf.accessors[0]).toMatchObject({ count: 441, type: 'VEC3', min: [-2, expect.any(Number), -2], max: [2, expect.any(Number), 2] })
  })

  it('can be seen from further away, with nothing else to see', () => {
    const model = hill(20, 'X'), far = seenFromFar(model, 50), { indices, attributes } = far.pieces[0]
    save(far, 'FAR')
    expect(readModel(join(dir, 'FAR.gltf')).gltf.accessors[0]).toMatchObject({ count: 447, min: [-50, expect.any(Number), expect.any(Number)], max: [expect.closeTo(50, 2), expect.any(Number), expect.any(Number)] })
    expect([...indices.subarray(0, -6)]).toEqual([...model.pieces[0].indices])
    expect([...attributes.POSITION.subarray(0, 441 * 3)]).toEqual([...model.pieces[0].attributes.POSITION])
    expect(far.pieces[1]).toBe(model.pieces[1])
  })

  it('have no more vertices than asked, and keep the shape', async () => {
    const model = hill(100, 'X'), less = await simplify(model, 500)
    expect(verticesOf(less)).toBeLessThanOrEqual(500)
    expect(verticesOf(less)).toBeGreaterThan(100)
    const { POSITION, NORMAL, TEXCOORD_0 } = less.pieces[0].attributes, heights = [...POSITION].filter((_, i) => i % 3 === 1)
    expect(Math.max(...heights)).toBeGreaterThan(0.95)
    expect([POSITION.length / 3, NORMAL.length / 3]).toEqual([TEXCOORD_0.length / 2, TEXCOORD_0.length / 2])
    expect(Math.max(...less.pieces[0].indices)).toBe(POSITION.length / 3 - 1)
  })

  it('leave no reference to a piece that is gone', () => {
    const model = hill(4, 'X'), files = writeModel({ ...model, pieces: model.pieces.slice(0, 1) }, 'Y'), gltf = JSON.parse(files['Y.gltf'] as string)
    expect(gltf.meshes).toHaveLength(1)
    expect(gltf.scenes[0].nodes).toEqual([0])
    expect(gltf.nodes[1].mesh).toBeUndefined()
    expect(gltf.buffers[0].byteLength).toBe((files['Y.bin'] as Buffer).length)
  })

  it('refuse to become nothing', async () => { await expect(simplify(hill(10, 'X'), 2)).rejects.toThrow('Nothing is left') })
})

describe('how alike two models look', () => {
  const model = hill(20, 'X'), ball = ballOf(model), plain = (...colour: number[]) => ({ data: Uint8Array.from(colour), width: 1, channels: 3 })
  const seen = look(model, [plain(200, 180, 20), plain(0, 0, 0)], ball)

  it('sees the front of things, in their colour', () => {
    const first = seen.material.indexOf(0)
    expect([...seen.colours.subarray(first * 3, first * 3 + 3)]).toEqual([200, 180, 20])
    // Turned inside out, the hill is only seen from below, and nobody looks from there. The pane was facing away and now shows.
    const inside = { ...model, pieces: model.pieces.map((p) => ({ ...p, indices: p.indices.toReversed() })) }
    expect(look(inside, [], ball).material.filter((m) => m === 0).length).toBeLessThan(seen.material.filter((m) => m === 0).length / 4)
  })

  it('finds no difference with itself, some with another colour, and the most with nothing', () => {
    expect(difference(seen, seen)).toBe(0)
    const other = difference(seen, look(model, [plain(190, 150, 20), plain(0, 0, 0)], ball))
    expect(other).toBeGreaterThan(0.01); expect(other).toBeLessThan(0.1)
    expect(difference(seen, look({ ...model, pieces: [] }, [], ball))).toBe(1)
  })

  it('makes plain colours as dusty as the real paint, but does not mix up two parts', () => {
    // Two colours in the palette of 2 by 1 cells: the one of the hill, and one that is not on it.
    const palette = { data: Uint8Array.from([255, 200, 0, 0, 0, 255, 0, 0, 255, 0, 0, 255]), width: 2, channels: 3 }, first = { ...model, pieces: [{ ...model.pieces[0], attributes: { ...model.pieces[0].attributes, TEXCOORD_0: new Float32Array(882).fill(0.1) } }] }
    const simple = look(first, [palette], ball)
    expect([...weather(simple, seen, 0, palette, 2)]).toEqual([200, 180, 20, 0, 0, 255, 0, 0, 255, 0, 0, 255])
    const blue = look(model, [plain(0, 0, 255), plain(0, 0, 255)], ball)
    expect([...weather(simple, blue, 0, palette, 2)]).toEqual([...palette.data])
  })
})

describe('pictures', () => {
  it('have the colour of the nearest thing seen under what is transparent', () => {
    // 4 by 4: red on the left, half seen blue in one corner, and nothing else.
    const rgba = new Uint8Array(64)
    for (let y = 0; y < 4; y++) rgba.set([200, 0, 0, 255], y * 16)
    rgba.set([0, 0, 90, 128], 12)
    const filled = fill(rgba, 4), at = (x: number, y: number) => [...filled.subarray((y * 4 + x) * 4, (y * 4 + x) * 4 + 4)]
    expect([at(0, 0), at(3, 0)]).toEqual([[200, 0, 0, 255], [0, 0, 90, 128]])
    expect([at(1, 0), at(1, 3), at(2, 0), at(3, 1)]).toEqual([[200, 0, 0, 0], [200, 0, 0, 0], [0, 0, 90, 0], [0, 0, 90, 0]])
    expect(at(3, 3)[0]).toBeGreaterThan(150)
    expect(fill(new Uint8Array(16), 2)).toEqual(new Uint8Array(16))
  })

  it('have no black from between the pieces of the paint when they are made smaller', () => {
    // The pane covers the corner of its picture, which is black elsewhere.
    const mask = used(hill(4, 'X'), 1, 64), data = new Uint8Array(64 * 64 * 3)
    expect([mask[0], mask[62 * 64], mask[63 * 64 + 63]]).toEqual([255, 255, 0])
    mask.forEach((m, i) => { if (m) data.set([10, 200, 30], i * 3) })
    const small = shrink({ data, width: 64, channels: 3 }, 16, mask)
    expect(small).toEqual({ data: Uint8Array.from(Array(256).fill([10, 200, 30]).flat()), width: 16, channels: 3 })
  })
})

describe('the package', () => {
  const models = join(dir, 'models'), out = join(dir, 'package'), project = join(out, 'PackageDefinitions/open-notam.xml'), objects = join(out, 'PackageSources/SimObjects/Misc')
  const run = (...kinds: string[]) => execFileSync(process.execPath, ['--experimental-strip-types', '--no-warnings', 'scripts/build-objects.mjs', ...kinds], { encoding: 'utf8', env: { ...process.env, MODELS: models, PACKAGE: out } })

  beforeAll(async () => {
    mkdirSync(models); mkdirSync(join(out, 'PackageDefinitions'), { recursive: true })
    writeFileSync(project, readFileSync('package/PackageDefinitions/open-notam.xml'))
    for (const title of ['OpenNOTAM_Cone', 'OpenNOTAM_Pickup', 'OpenNOTAM_Paver']) {
      for (const [lod, side] of [200, 120, 20, 8].entries()) save(hill(side, title, lod > 1, title.endsWith('Paver') ? 'pane@drum' : 'pane'), `${title}_LOD${lod}`, models)
      const picture = (size: number) => sharp({ create: { width: size, height: size, channels: 3, background: 'orange' } }).png()
      // Seen on the left half, and black under the rest.
      const glass = sharp(Buffer.from(Array.from({ length: 1024 * 1024 }, (_, i) => (i % 1024 < 512 ? [200, 100, 50, 255] : [0, 0, 0, 0])).flat()), { raw: { width: 1024, height: 1024, channels: 4 } }).png()
      await Promise.all([picture(2048).toFile(join(models, `${title}_ALBEDO.png`)), picture(4096).toFile(join(models, `${title}_COMP.png`)), glass.toFile(join(models, `${title}_GLASS_ALBEDO.png`)), picture(32).toFile(join(models, `${title}_FAR_ALBEDO.png`))])
    }
    // The pane is the glass of a lamp that flashes, and the pickup has headlights as well.
    const lamps: Lamp[] = [{ part: 'lens', finish: 'lamp_beacon', low: [0, 0, 2.99], high: [1, 1, 3.01] }, { part: 'bulbs', finish: 'lamp_head', low: [-1, 0, 2], high: [-0.9, 0.1, 2.1] }]
    writeFileSync(join(models, 'OpenNOTAM_Pickup_LAMPS.json'), JSON.stringify(lamps))
    for (const lod of [0, 1, 2, 3]) {
      const file = join(models, `OpenNOTAM_Pickup_LOD${lod}.gltf`), gltf = JSON.parse(readFileSync(file, 'utf8'))
      gltf.materials[1].emissiveTexture = { index: 0 }
      writeFileSync(file, JSON.stringify(gltf))
    }
    const moves: Moves = { seconds: 2, joints: [{ name: 'drum', parent: null, at: [0, 0, 3], turn: { times: [0, 1, 2], values: [0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, -1] } }] }
    writeFileSync(join(models, 'OpenNOTAM_Paver_MOVES.json'), JSON.stringify(moves))
    // One drives the pickup, and another works the paver.
    for (const [who, seat] of [['crew-cap', 'pickup'], ['crew-helmet', 'paver'], ['crew-bun', ''], ['crew-stand', '']] as [Crew, string][]) {
      const title = titleOf(who)
      writeFileSync(join(models, `${title}_MOVES.json`), JSON.stringify({ ...POSES, seats: POSES.seats.filter((s) => s.name === seat).map((s) => ({ ...s, at: [0, 0.2, 0] })) }))
      for (const lod of [0, 1]) save(somebody(title), `${title}_LOD${lod}`, models)
      await sharp({ create: { width: 1024, height: 1024, channels: 3, background: 'navy' } }).png().toFile(join(models, `${title}_ALBEDO.png`))
    }
    run('cone', 'pickup', 'paver')
  }, 60_000)

  it('has the lights in every version, and the glass of those that flash in a piece that glows with them', () => {
    const dir = join(objects, 'OpenNOTAM_Pickup'), xml = readFileSync(join(dir, 'model/OpenNOTAM_Pickup.xml'), 'utf8'), files = [...xml.matchAll(/ModelFile="(.+?)"/g)].map(([, file]) => JSON.parse(readFileSync(join(dir, 'model', file), 'utf8')))
    for (const { nodes } of files) expect(nodes.filter((n: { extensions?: object }) => n.extensions && 'ASOBO_macro_light' in n.extensions).map((n: { name: string }) => n.name)).toEqual(['light_0', 'light_1'])
    expect(files[0].scenes[0].nodes.map((n: number) => files[0].nodes[n].name)).toEqual(['hill', 'flash_0', 'light_0', 'light_1'])
    expect(xml).toMatch(/<Component ID="Flash_0" Node="flash_0">/)
    expect(readFileSync(join(dir, 'sim.cfg'), 'utf8')).toMatch(/category=StaticObject\r\nDistanceToNotAnimate=20000\r\n/)
    expect(readFileSync(join(objects, 'OpenNOTAM_Cone/model/OpenNOTAM_Cone.xml'), 'utf8')).not.toContain('Behaviors')
  })

  it('has the same animation in every version of a machine, and has it start by itself', () => {
    const dir = join(objects, 'OpenNOTAM_Paver'), xml = readFileSync(join(dir, 'model/OpenNOTAM_Paver.xml'), 'utf8'), files = [...xml.matchAll(/ModelFile="(.+?)"/g)].map(([, file]) => JSON.parse(readFileSync(join(dir, 'model', file), 'utf8')))
    expect(xml).toMatch(/<\/LODS>\r\n\t<Animation name="work" guid="[0-9a-f-]{36}" type="Standard" typeParam="AutoPlay,Random"\/>/)
    for (const [i, { nodes, scenes, animations }] of files.entries()) {
      // Whoever works it is in the versions that are near enough to tell, with a head that turns.
      expect(scenes[0].nodes.map((n: number) => nodes[n].name)).toEqual(['hill', ...(i < 3 ? ['body_look_0'] : []), 'drum', 'look_0'])
      expect(nodes.find((n: { name: string }) => n.name === 'look_0').children?.map((n: number) => nodes[n].name)).toEqual(i < 2 ? ['head_look_0'] : undefined)
      expect(nodes.find((n: { name: string }) => n.name === 'drum').children.map((n: number) => nodes[n].name)).toEqual(['pane_drum'])
      expect(animations).toHaveLength(1)
    }
    expect(readFileSync(join(dir, 'sim.cfg'), 'utf8')).toContain('\r\nDistanceToNotAnimate=5000\r\n')
    for (const still of ['Cone', 'Pickup']) expect(readFileSync(join(objects, `OpenNOTAM_${still}/model/OpenNOTAM_${still}.xml`), 'utf8')).not.toContain('<Animation')
  })

  it('has a model of its own for each thing that it does, with the same pictures', () => {
    const car = join(objects, 'OpenNOTAM_Pickup'), read = (folder: string, title: string) => { const xml = readFileSync(join(car, folder, `${title}.xml`), 'utf8'); return { xml, files: [...xml.matchAll(/ModelFile="(.+?)"/g)].map(([, file]) => JSON.parse(readFileSync(join(car, folder, file), 'utf8'))), sizes: [...xml.matchAll(/minSize="([\d.]+)"/g)].map(([, size]) => Number(size)) } }
    expect([...readFileSync(join(car, 'sim.cfg'), 'utf8').matchAll(/\[fltsim\.(\d)\]\r\ntitle=(\w+)\r\nmodel="(\w*)"\r\ntexture=""/g)].map((m) => m.slice(1))).toEqual([['0', 'OpenNOTAM_Pickup', ''], ['1', 'OpenNOTAM_Pickup_Rounds', 'rounds'], ['2', 'OpenNOTAM_Pickup_Off', 'off']])
    const always = read('model', 'OpenNOTAM_Pickup'), goes = read('model.rounds', 'OpenNOTAM_Pickup_Rounds'), off = read('model.off', 'OpenNOTAM_Pickup_Off')
    // On the clock of the simulator, with the lamps going.
    expect(goes.xml).toMatch(/<Behaviors>\r\n\t\t<Component ID="Work">\r\n\t\t\t<Animation Name="work" Guid="\{[0-9a-f-]{36}\}" Length="100" Type="Sim" TypeParam="AutoPlay">\r\n\t\t\t\t<Parameter>\r\n\t\t\t\t\t<Code>\(E:SIMULATION TIME, second\) 108 % 108 \/ 100 \*<\/Code>/)
    expect(goes.xml.match(/<Behaviors>/g)).toHaveLength(1)
    expect(goes.xml).toContain('Node="flash_0"')
    for (const { nodes, scenes, animations } of goes.files) { expect(scenes[0].nodes.map((n: number) => nodes[n].name)).toEqual(['way']); expect(animations[0].channels.map((c: { target: { path: string } }) => c.target.path)).toEqual(['translation', 'rotation']) }
    // It takes more room, and would change version and go out of sight too soon.
    expect(goes.sizes[0]).toBeGreaterThan(always.sizes[0] * 1.02)
    expect(off.sizes).toEqual(always.sizes)
    // Parked, with its lamps out.
    expect(off.xml).not.toMatch(/Behaviors|Animation/)
    for (const { nodes, materials } of off.files) { expect(nodes.every((n: { name: string; extensions?: object }) => !n.name.startsWith('flash_') && !('ASOBO_macro_light' in (n.extensions ?? {})))).toBe(true); expect(materials.every((m: { emissiveTexture?: object }) => !m.emissiveTexture)).toBe(true) }
    // Somebody drives it, and there is nobody in it when it only stands there or is switched off.
    const asked = (all: { images: { uri: string }[] }[]) => new Set(all.flatMap((g) => g.images.map((i) => i.uri))), theirs = [...asked(goes.files)].filter((uri) => uri.includes('Crew'))
    expect(theirs).toEqual(['../texture/OpenNOTAM_CrewCap_ALBEDO.png', '../texture/OpenNOTAM_CrewCap_SMALL_ALBEDO.png'])
    expect(asked(goes.files)).toEqual(new Set([...asked(always.files), ...theirs]))
    expect(asked(off.files)).toEqual(asked(always.files))
    expect(goes.files[0].nodes.find((n: { name: string }) => n.name === 'look_0').children.map((n: number) => goes.files[0].nodes[n].name)).toEqual(['head_look_0'])
  })

  it('passes the strict make-believe package tool', () => {
    mkdirSync(join(out, 'PackageSources/modules'), { recursive: true }); writeFileSync(join(out, 'PackageSources/modules/OpenNOTAM.wasm'), 'x')
    for (const from of ['PackageSources', 'open-notam.xml']) cpSync(join('package', from), join(out, from), { recursive: true })
    expect(execFileSync(process.execPath, [resolve('src/sim/tool.mjs'), 'open-notam.xml'], { cwd: out, encoding: 'utf8' })).toContain('5 objects')
  })

  it('has a folder for each object, with what MSFS expects and nothing else', () => {
    expect(readdirSync(objects).sort()).toEqual(['OpenNOTAM_Cone', 'OpenNOTAM_Paver', 'OpenNOTAM_Pickup'])
    const cone = join(objects, 'OpenNOTAM_Cone')
    expect(readdirSync(cone).sort()).toEqual(['model', 'sim.cfg', 'texture'])
    expect(readFileSync(join(cone, 'sim.cfg'), 'utf8')).toMatch(/\[fltsim\.0\]\r\ntitle=OpenNOTAM_Cone\r\n[\s\S]*\[General\]\r\ncategory=StaticObject\r\n/)
    expect(readFileSync(join(cone, 'model/model.cfg'), 'utf8')).toBe('[models]\r\nnormal=OpenNOTAM_Cone.xml\r\n')
  })

  it('lists the versions from the most detailed to the simplest, each within the limit', () => {
    const model = join(objects, 'OpenNOTAM_Pickup/model'), xml = readFileSync(join(model, 'OpenNOTAM_Pickup.xml'), 'utf8')
    const versions = [...xml.matchAll(/<LOD minSize="([\d.]+)" ModelFile="(.+?)"\/>/g)].map(([, size, file]) => ({ size: Number(size) / 100, vertices: verticesOf(readModel(join(model, file))) }))
    expect(versions.length).toBeGreaterThan(4)
    versions.forEach(({ size, vertices }, i) => {
      expect(vertices).toBeLessThanOrEqual(mostVertices(size))
      if (i) { expect(size).toBeLessThan(versions[i - 1].size); expect(vertices).toBeLessThan(versions[i - 1].vertices) }
    })
    expect(versions.at(-1)!.size).toBe(0)
    expect(readdirSync(model)).toHaveLength(versions.length * 2 + 2)
  })

  it('has every picture the models ask for, and no other', async () => {
    const car = join(objects, 'OpenNOTAM_Pickup'), asked = new Set(['model', 'model.rounds'].flatMap((folder) => readdirSync(join(car, folder)).filter((f) => f.endsWith('.gltf')).flatMap((f) => readModel(join(car, folder, f)).gltf.images!.map((i) => i.uri))))
    for (const uri of asked) expect(existsSync(join(car, 'model', uri)), uri).toBe(true)
    expect(readdirSync(join(car, 'texture')).sort()).toEqual([...asked].map((uri) => uri.replace('../texture/', '')).sort())
    const width = async (name: string) => (await sharp(join(car, 'texture', name)).metadata()).width
    expect(await Promise.all(['OpenNOTAM_Pickup_ALBEDO.png', 'OpenNOTAM_Pickup_COMP.png', 'OpenNOTAM_Pickup_SMALL_ALBEDO.png', 'OpenNOTAM_Pickup_SMALL_GLASS_ALBEDO.png', 'OpenNOTAM_Pickup_FAR_ALBEDO.png'].map(width))).toEqual([2048, 2048, 512, 256, 32])
    // Behind glass nobody sees all the detail of who drives.
    expect(await Promise.all(['OpenNOTAM_CrewCap_ALBEDO.png', 'OpenNOTAM_CrewCap_SMALL_ALBEDO.png'].map(width))).toEqual([512, 256])
    // What is transparent keeps its colour, or a dark line would show around it.
    const glass = await sharp(join(car, 'texture/OpenNOTAM_Pickup_SMALL_GLASS_ALBEDO.png')).raw().toBuffer()
    expect([...glass.subarray(0, 4), ...glass.subarray(255 * 4, 256 * 4)]).toEqual([200, 100, 50, 255, 200, 100, 50, 0])
  })

  it('tells the package tool about each object once, however often it runs', () => {
    run('cone')
    const groups = [...readFileSync(project, 'utf8').matchAll(/<AssetGroup Name="(.+?)">/g)].map((m) => m[1])
    expect(groups).toEqual(['Panel', 'Module', 'Pages', 'OpenNOTAM_Cone'])
    expect(readdirSync(objects)).toEqual(['OpenNOTAM_Cone'])
  }, 60_000)

  it('has a model for every kind of object', () => {
    const folders = readdirSync('models', { withFileTypes: true }).filter((d) => d.isDirectory() && (existsSync(join('models', d.name, 'model.py')) || existsSync(join('models', d.name, 'lod0.sculta')))).map((d) => d.name)
    // Those who work the machines are in them, and never by themselves.
    expect(Object.keys(TITLES).sort()).toEqual(folders.filter((name) => !name.startsWith('crew-')).sort())
  })
})
