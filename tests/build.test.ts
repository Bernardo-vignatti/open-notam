import { execFileSync, spawnSync } from 'node:child_process'
import { chmodSync, cpSync, existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { dirname, join, resolve } from 'node:path'
import { afterAll, beforeEach, describe, expect, it } from 'vitest'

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
  write(join(at, 'model/a.gltf'), JSON.stringify({ buffers: [{ uri: 'a.bin', byteLength: 36 }], bufferViews: [{ byteOffset: 0, byteLength: 36 }], accessors: [{ bufferView: 0, componentType: 5126, type: 'VEC3', count: 3 }], images: [{ uri: '../texture/a.png' }] }))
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
  ])('refuses %s', (_, breakIt, message) => {
    expect(run()).toContain('1 objects')
    breakIt(join(project, 'PackageSources/SimObjects/Misc/OpenNOTAM_A'))
    expect(run).toThrow(message)
  })
})
