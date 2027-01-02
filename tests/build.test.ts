import { execFileSync, spawnSync } from 'node:child_process'
import { chmodSync, cpSync, existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, renameSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { dirname, join, relative, resolve } from 'node:path'
import { afterAll, beforeEach, describe, expect, it } from 'vitest'
import { writeModel, type Model } from '../scripts/lods.ts'
import type { Moves } from '../scripts/moves.ts'

// The script for the computer with the SDK, run as it will be there, with a make-believe package tool in place of the real one.
const shell = (process.platform === 'win32' ? ['powershell', 'pwsh'] : ['pwsh']).find((name) => !spawnSync(name, ['-NoProfile', '-Command', 'exit']).error)
const dir = mkdtempSync(join(tmpdir(), 'open-notam-build-')), project = join(dir, 'project'), community = join(dir, 'Sim Packages/Community'), settings = join(dir, 'roaming')
afterAll(() => rmSync(dir, { recursive: true, force: true }))

const write = (file: string, text: string | Buffer) => { mkdirSync(dirname(file), { recursive: true }); writeFileSync(file, text) }
const png = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAgAAAAICAIAAABLbSncAAAAEklEQVR42mNQ0XDBihgGlwQAsfg4Af9xUzIAAAAASUVORK5CYII=', 'base64')
function object(title: string) {
  const at = join(project, 'PackageSources/SimObjects/Misc', title), bin = Buffer.alloc(36)
  write(join(at, 'sim.cfg'), `[VERSION]\r\nMajor=1\r\n[fltsim.0]\r\ntitle=${title}\r\nmodel=""\r\ntexture=""\r\n[General]\r\ncategory=StaticObject\r\n`)
  write(join(at, 'model/model.cfg'), `[models]\r\nnormal=${title}.xml\r\n`)
  write(join(at, `model/${title}.xml`), `<ModelInfo version="1.0" guid="{00000000-0000-0000-0000-${Buffer.from(title).toString('hex').slice(-12)}}"><LODS><LOD minSize="0.0" ModelFile="a.gltf"/></LODS></ModelInfo>`)
  write(join(at, 'model/a.gltf'), JSON.stringify({ scenes: [{ nodes: [0] }], nodes: [{ name: 'body', mesh: 0 }], buffers: [{ uri: 'a.bin', byteLength: 36 }], bufferViews: [{ byteOffset: 0, byteLength: 36 }], accessors: [{ bufferView: 0, componentType: 5126, type: 'VEC3', count: 3 }], images: [{ uri: '../texture/a.png' }] }))
  write(join(at, 'model/a.bin'), bin); write(join(at, 'texture/a.png'), png)
}
const group = (title: string) => `<AssetGroup Name="${title}"><Type>SimObject</Type><AssetDir>PackageSources\\SimObjects\\Misc\\${title}\\</AssetDir><OutputDir>SimObjects\\Misc\\${title}\\</OutputDir></AssetGroup>`

/** Runs the script. The make-believe tool is a program of this system that calls Node. */
function build(...args: string[]) {
  const tool = join(dir, process.platform === 'win32' ? 'tool.cmd' : 'tool'), node = `"${process.execPath}" "${resolve('src/sim/tool.mjs')}"`
  write(tool, process.platform === 'win32' ? `@${node} %*\r\n` : `#!/bin/sh\n${node} "$@"\n`); chmodSync(tool, 0o755)
  const { status, stdout, stderr } = spawnSync(shell!, ['-NoProfile', ...(process.platform === 'win32' ? ['-ExecutionPolicy', 'Bypass'] : []), '-File', join(project, 'build.ps1'), ...(args.length ? args : ['-Tool', tool])], { encoding: 'utf8', env: { ...process.env, APPDATA: settings, LOCALAPPDATA: join(dir, 'local'), MSFS_SDK: '' } })
  return { status, said: stdout + stderr }
}

describe.skipIf(!shell)('building on the computer with the SDK', () => {
  beforeEach(() => {
    rmSync(dir, { recursive: true, force: true }); mkdirSync(community, { recursive: true })
    cpSync('package', project, { recursive: true })
    write(join(project, 'PackageSources/modules/OpenNOTAM.wasm'), 'x')
    for (const title of ['OpenNOTAM_A', 'OpenNOTAM_B']) object(title)
    const file = join(project, 'PackageDefinitions/open-notam.xml')
    writeFileSync(file, readFileSync(file, 'utf8').replace('</AssetGroups>', `${group('OpenNOTAM_A')}${group('OpenNOTAM_B')}</AssetGroups>`))
    write(join(settings, 'Microsoft Flight Simulator/UserCfg.opt'), `{Graphics\n}\nInstalledPackagesPath "${join(dir, 'Sim Packages')}"\n`)
  })

  it('puts the add-on in the Community folder, in place of the one from before', () => {
    write(join(community, 'open-notam/old.txt'), 'x'); write(join(community, 'another/keep.txt'), 'x')
    const { status, said } = build()
    expect(said).toMatch(/2 (objects|objetos)/)
    expect(status).toBe(0)
    expect(readdirSync(join(community, 'open-notam')).sort()).toEqual(['InGamePanels', 'SimObjects', 'html_ui', 'layout.json', 'manifest.json', 'modules'].sort())
    expect(readdirSync(join(community, 'open-notam/SimObjects/Misc'))).toEqual(['OpenNOTAM_A', 'OpenNOTAM_B'])
    expect(existsSync(join(community, 'another/keep.txt'))).toBe(true)
  }, 30_000)

  it('makes the file to download, with the whole add-on in it', () => {
    write(join(project, 'VERSION'), '1.2.3-beta.4')
    const { status, said } = build('-Tool', join(dir, process.platform === 'win32' ? 'tool.cmd' : 'tool'), '-Zip')
    expect(said).toContain('open-notam-1.2.3-beta.4.zip')
    expect(status).toBe(0)
    // The names are at the end of a zip: each one after a header of 46 bytes, which starts with PK 1 2.
    const zip = readFileSync(join(project, 'open-notam-1.2.3-beta.4.zip')), names: string[] = []
    for (let at = zip.indexOf('PK\x01\x02', 0, 'latin1'); at >= 0; at = zip.indexOf('PK\x01\x02', at + 46, 'latin1')) names.push(zip.toString('utf8', at + 46, at + 46 + zip.readUInt16LE(at + 28)))
    const files = (readdirSync(join(community, 'open-notam'), { recursive: true, withFileTypes: true })).filter((e) => e.isFile()).map((e) => relative(community, join(e.parentPath, e.name)).replaceAll('\\', '/'))
    expect(names.sort()).toEqual(['INSTALL.txt', ...files].sort())
  }, 30_000)

  it('takes an object that is only there parked or on its way', () => {
    const at = join(project, 'PackageSources/SimObjects/Misc/OpenNOTAM_B')
    renameSync(join(at, 'model'), join(at, 'model.off')); edit(join(at, 'sim.cfg'), (text) => text.replace('model=""', 'model="off"'))
    const { status, said } = build()
    expect(said).toMatch(/2 (objects|objetos)/)
    expect(status).toBe(0)
    expect(readdirSync(join(community, 'open-notam/SimObjects/Misc/OpenNOTAM_B'))).toContain('model.off')
  }, 30_000)

  it('installs nothing when something is missing, and says what', () => {
    write(join(community, 'open-notam/old.txt'), 'x')
    rmSync(join(project, 'PackageSources/SimObjects/Misc/OpenNOTAM_B/texture/a.png'))
    const { status, said } = build()
    expect(said).toContain('a.png')
    expect(said).toContain('SimObjects/Misc/OpenNOTAM_B')
    expect(status).toBe(1)
    expect(readdirSync(join(community, 'open-notam'))).toEqual(['old.txt'])
  }, 30_000)

  it('says so when it cannot find the SDK or the Community folder', () => {
    const none = build('-Sdk', join(dir, 'nowhere'))
    expect(none.said).toContain('SDK'); expect(none.status).toBe(1)
    rmSync(settings, { recursive: true })
    const lost = build()
    expect(lost.said).toContain('Community'); expect(lost.status).toBe(1)
    expect(existsSync(join(project, 'Packages/open-notam/manifest.json'))).toBe(true)
  }, 30_000)
})

/** Changes a file of an object. */
const edit = (file: string, change: (text: string) => string) => writeFileSync(file, change(readFileSync(file, 'utf8')))
/** A second version of the model, with a light the first one does not have, or has too. */
function light(at: string, both: boolean, extra = {}) {
  const bare = JSON.parse(readFileSync(join(at, 'model/a.gltf'), 'utf8')), values = { color: [1, 0, 0], intensity: 1, cone_angle: 360, has_symmetry: false, flash_frequency: 0, flash_duration: 0, flash_phase: 0, rotation_speed: 0, day_night_cycle: true, ...extra }
  const lit = { ...bare, extensionsUsed: ['ASOBO_macro_light'], scenes: [{ nodes: [0, 1] }], nodes: [...bare.nodes, { name: 'light_0', translation: [0, 1, 0], rotation: [0, 0, 0, 1], extensions: { ASOBO_macro_light: values } }] }
  write(join(at, 'model/b.gltf'), JSON.stringify(lit))
  if (both) write(join(at, 'model/a.gltf'), JSON.stringify(lit))
  edit(join(at, 'model/OpenNOTAM_A.xml'), (xml) => xml.replace('minSize="0.0" ModelFile="a.gltf"/>', 'minSize="5.0" ModelFile="a.gltf"/><LOD minSize="0.0" ModelFile="b.gltf"/>'))
}

/** Makes a part of the model turn in 2 s, as the line in its XML says. */
function turn(at: string, { values = [0, 0, 0, 1, 1, 0, 0, 0], path = 'rotation', guid = '00000000-0000-0000-0000-00000000000a', line = 'type="Standard" typeParam="AutoPlay,Random"', name = 'work' } = {}) {
  const bare = JSON.parse(readFileSync(join(at, 'model/a.gltf'), 'utf8')), numbers = Buffer.from(Float32Array.from([0, 2, ...values]).buffer)
  const view = (byteOffset: number, byteLength: number) => ({ byteOffset, byteLength })
  write(join(at, 'model/a.gltf'), JSON.stringify({
    ...bare, buffers: [{ uri: 'a.bin', byteLength: 36 + numbers.length }], bufferViews: [...bare.bufferViews, view(36, 8), view(44, values.length * 4)], animations: [{ name, channels: [{ sampler: 0, target: { node: 0, path } }], samplers: [{ input: 1, output: 2 }] }],
    accessors: [...bare.accessors, { bufferView: 1, componentType: 5126, type: 'SCALAR', count: 2, max: [2] }, { bufferView: 2, componentType: 5126, type: path === 'rotation' ? 'VEC4' : 'VEC3', count: 2 }],
  }))
  write(join(at, 'model/a.bin'), Buffer.concat([Buffer.alloc(36), numbers]))
  edit(join(at, 'model/OpenNOTAM_A.xml'), (xml) => xml.replace('</LODS>', `</LODS><Animation name="work" guid="${guid}" ${line}/>`))
}

/** Puts a small person in its place: a triangle of skin on two bones. `change`: what is wrong with it. */
function person(at: string, change: (gltf: any) => void = () => {}) {
  const moves: Moves = { seconds: 2, bends: true, joints: [{ name: 'trunk', parent: null, at: [0, 1, 0], turn: { times: [0, 2], values: [0, 0, 0, 1, 0, 0, 0, 1] } }, { name: 'arm', parent: 'trunk', at: [0, 1.4, 0] }] }
  const model: Model = { gltf: { nodes: [{ name: 'body', mesh: 0 }], meshes: [{ primitives: [] }], accessors: [], bufferViews: [], buffers: [], scenes: [{ nodes: [0] }], materials: [{}] }, pieces: [{ node: 0, material: 0, indices: Uint32Array.from([0, 1, 2]), attributes: {
    POSITION: Float32Array.from([0, 1, 0, 0, 1.4, 0, 0, 1.8, 0]), _BONE_A: Float32Array.from([0, 0, 0, 0, 1, 0, 1, 0, 0]), _BONE_B: Float32Array.from([0, 1, 0, 0, 1, 1, 0, 1, 0]), _BONE_C: new Float32Array(9),
  } }] }
  const files = writeModel(model, 'p', undefined, moves), gltf = JSON.parse(files['p.gltf'] as string)
  change(gltf)
  // The picture that the object has is still asked for.
  write(join(at, 'model/a.gltf'), JSON.stringify({ ...gltf, images: [{ uri: '../texture/a.png' }] })); write(join(at, 'model/p.bin'), files['p.bin'])
  rmSync(join(at, 'model/a.bin'))
  edit(join(at, 'model/OpenNOTAM_A.xml'), (xml) => xml.replace('</LODS>', '</LODS><Animation name="work" guid="00000000-0000-0000-0000-00000000000a" type="Standard" typeParam="AutoPlay,Random"/>'))
}
const bone = (gltf: any, name: string) => gltf.nodes.find((n: { name: string }) => n.name === name)

describe('the make-believe package tool', () => {
  const run = () => execFileSync(process.execPath, [resolve('src/sim/tool.mjs'), 'open-notam.xml'], { cwd: project, encoding: 'utf8', stdio: 'pipe' })
  beforeEach(() => {
    rmSync(dir, { recursive: true, force: true }); cpSync('package', project, { recursive: true })
    write(join(project, 'PackageSources/modules/OpenNOTAM.wasm'), 'x'); object('OpenNOTAM_A')
    const file = join(project, 'PackageDefinitions/open-notam.xml')
    writeFileSync(file, readFileSync(file, 'utf8').replace('</AssetGroups>', `${group('OpenNOTAM_A')}</AssetGroups>`))
  })

  it.each([
    ['a file it does not know', (at: string) => write(join(at, 'readme.txt'), ''), 'not part of a SimObject'],
    ['a picture nothing asks for', (at: string) => write(join(at, 'texture/b.png'), png), 'Nothing asks for'],
    ['a model that is not there', (at: string) => write(join(at, 'model/model.cfg'), '[models]\nnormal=b.xml\n'), 'b.xml'],
    ['a category that does not exist', (at: string) => write(join(at, 'sim.cfg'), '[fltsim.0]\ntitle=a\n[General]\ncategory=Thing\n'), 'no category Thing'],
    ['numbers that are cut short', (at: string) => write(join(at, 'model/a.bin'), 'x'), 'does not have the size'],
    ['a light that only appears from afar', (at: string) => light(at, false), 'out of nothing'],
    ['a light that is on for longer than it takes to flash', (at: string) => light(at, true, { flash_frequency: 60, flash_duration: 2 }), 'light_0 does not flash'],
    ['a light without a colour', (at: string) => light(at, true, { color: undefined }), 'light_0 has no color'],
    ['a glow for a piece that is not there', (at: string) => edit(join(at, 'model/OpenNOTAM_A.xml'), (xml) => xml.replace('</ModelInfo>', '<Behaviors><Component ID="Flash_0" Node="flash_0"></Component></Behaviors></ModelInfo>')), 'no such piece'],
    ['a part that is squeezed', (at: string) => turn(at, { path: 'scale', values: [1, 1, 1, 1, 2, 1] }), 'squeezes body'],
    ['a turn that is none', (at: string) => turn(at, { values: [0, 0, 0, 1, 2, 0, 0, 0] }), 'nothing that is a turn'],
    ['an animation that nothing starts', (at: string) => turn(at, { line: 'type="Standard"' }), 'nothing starts'],
    ['an animation by another name', (at: string) => turn(at, { name: 'walk' }), 'no animation work'],
    ['an identifier in capitals', (at: string) => turn(at, { guid: '00000000-0000-0000-0000-00000000000A' }), 'GUID of its animation'],
    ['a version that stands still', (at: string) => { light(at, true); write(join(at, 'model/b.bin'), Buffer.alloc(36)); edit(join(at, 'model/b.gltf'), (text) => text.replace('a.bin', 'b.bin')); turn(at) }, 'does not move'],
    ['a person whose bones are not where the skin was made', (at: string) => person(at, (g) => { bone(g, 'arm').translation = [0, 0.5, 0] }), 'not made around arm'],
    ['a person with a bone turned at rest', (at: string) => person(at, (g) => { bone(g, 'trunk').rotation = [0, 0, 1, 0] }), 'turned at rest'],
    ['a person with a bone too few', (at: string) => person(at, (g) => { g.skins[0].joints.pop() }), 'bones of body are not right'],
    ['a person apart from the bones', (at: string) => person(at, (g) => { const root = g.scenes[0].nodes[0]; g.scenes[0].nodes = [0, root]; g.nodes[root].children = g.nodes[root].children.filter((n: number) => n) }), 'not with its bones'],
    ['a person without a skin', (at: string) => person(at, (g) => { delete bone(g, 'body').skin }), 'follows bones, and has none'],
  ])('refuses %s', (_, breakIt, message) => {
    expect(run()).toContain('1 objects')
    breakIt(join(project, 'PackageSources/SimObjects/Misc/OpenNOTAM_A'))
    expect(run).toThrow(message)
  })

  it('takes a part that turns', () => { turn(join(project, 'PackageSources/SimObjects/Misc/OpenNOTAM_A')); expect(run()).toContain('1 objects') })

  it('takes somebody who moves', () => { person(join(project, 'PackageSources/SimObjects/Misc/OpenNOTAM_A')); expect(run()).toContain('1 objects') })

  it('takes the same lights in every version', () => { light(join(project, 'PackageSources/SimObjects/Misc/OpenNOTAM_A'), true); expect(run()).toContain('1 objects') })
})
