// Installs in .tools/ what makes the 3D models: Python with Blender inside, and the exporter of Asobo. Usage: npm run tools [-- module]
// With `module` also the compiler of the part that runs inside MSFS, which takes 540 MB to download on Windows. Nothing outside this folder changes.
import { execFileSync } from 'node:child_process'
import { existsSync, mkdirSync, readFileSync, renameSync, rmSync, writeFileSync } from 'node:fs'
import { join, resolve } from 'node:path'
import { TOOLS, VERSIONS } from './where.mjs'

const windows = process.platform === 'win32', show = (command, args, options) => execFileSync(command, args, { stdio: 'inherit', ...options })
mkdirSync(TOOLS, { recursive: true })
/** Runs once for each version. What was there before goes away first. */
function once(name, version, install) {
  const folder = resolve(TOOLS, name), note = resolve(TOOLS, `${name}.txt`)
  if (existsSync(note) && existsSync(folder) && readFileSync(note, 'utf8') === version) return console.log(`${name} ${version}: already here`)
  for (const old of [note, folder]) rmSync(old, { recursive: true, force: true })
  install(folder)
  writeFileSync(note, version)
  console.log(`${name} ${version}: ready`)
}

once('python', VERSIONS.bpy, (folder) => {
  const is311 = ([command, ...args]) => { try { return execFileSync(command, [...args, '-c', 'import sys; print(*sys.version_info[:2])'], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim() === '3 11' } catch { return false } }
  const python = [...(windows ? [['py', '-3.11']] : []), ['python3.11'], ['python'], ['python3']].find(is311)
  if (!python) throw new Error(`Blender needs Python 3.11, next to any other one you have. ${windows ? 'Install it with: winget install Python.Python.3.11' : 'Install it, and run this again'}`)
  show(python[0], [...python.slice(1), '-m', 'venv', folder])
  show(join(folder, windows ? 'Scripts/python.exe' : 'bin/python'), ['-m', 'pip', 'install', '--disable-pip-version-check', '--only-binary', ':all:', `bpy==${VERSIONS.bpy}`])
})

once('exporter', VERSIONS.exporter, (folder) => {
  mkdirSync(folder)
  for (const args of [['init', '-q'], ['fetch', '-q', '--depth', '1', 'https://github.com/AsoboStudio/glTF-Blender-IO-MSFS', VERSIONS.exporter], ['-c', 'advice.detachedHead=false', 'checkout', '-q', 'FETCH_HEAD']]) show('git', args, { cwd: folder })
})

if (process.argv.includes('module')) once('wasi-sdk', VERSIONS.wasi, (folder) => {
  const system = { win32: 'windows', darwin: 'macos', linux: 'linux' }[process.platform], name = `wasi-sdk-${VERSIONS.wasi}.0-${process.arch === 'arm64' ? 'arm64' : 'x86_64'}-${system}`, file = `${name}.tar.gz`
  // Windows has both of these since 2018.
  show('curl', ['-fL', '--retry', '3', '-o', file, `https://github.com/WebAssembly/wasi-sdk/releases/download/wasi-sdk-${VERSIONS.wasi}/${file}`], { cwd: TOOLS })
  // The tar of Git does not know what C: is, so no full paths.
  show('tar', ['-xzf', file], { cwd: TOOLS })
  rmSync(join(TOOLS, file))
  renameSync(join(TOOLS, name), folder)
})
