// Builds the 3D models: Sculta source, checked, painted and exported to glTF for MSFS 2020, in .models/msfs.
// Usage: npm run models [-- <folder> ...]
// Needs PYTHON (a Python 3.11 with bpy 4.5) and MSFS_EXPORTER (the addons folder of AsoboStudio/glTF-Blender-IO-MSFS).
import { execFile, execFileSync } from 'node:child_process'
import { copyFileSync, existsSync, mkdirSync, readdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { availableParallelism } from 'node:os'
import { join } from 'node:path'
import { promisify } from 'node:util'
import { SIZE } from '../src/shared/notam/works.ts'
import { lampsOf } from './lamps.ts'

const { PYTHON = 'python3.11', MSFS_EXPORTER } = process.env
if (!MSFS_EXPORTER) throw new Error('Set MSFS_EXPORTER to the addons folder of glTF-Blender-IO-MSFS')
mkdirSync('.models/glb', { recursive: true })
const run = promisify(execFile), started = Date.now()
const sculta = join('node_modules/sculta-3d', JSON.parse(readFileSync('node_modules/sculta-3d/package.json', 'utf8')).bin.sculta)
const pascal = (s) => s.split('-').map((w) => w[0].toUpperCase() + w.slice(1)).join('')
const library = readFileSync('models/lib.sculta', 'utf8')
const all = readdirSync('models').filter((name) => name in SIZE)
const wanted = process.argv.length > 2 ? process.argv.slice(2) : all

// LOD1 is made from LOD0. MSFS asks for at most 150 vertices in the last one, which it draws as a dot.
const LIMITS = [90_000, 50_000, 3_000, 150]
const table = [], failures = []

async function build(folder) {
  // The vehicles with curved bodies are written in Python, every version in one file. The others are in Sculta.
  const name = pascal(folder), script = join('models', folder, 'model.py'), source = existsSync(script) ? script : join('models', folder, 'lod0.sculta')
  const python = async (...args) => {
    try { return (await run(PYTHON, args, { maxBuffer: 1e8, env: { ...process.env, PYTHONPATH: 'models' } })).stdout } catch (e) { throw new Error(`${folder}\n${`${e.stdout}\n${e.stderr}`.split('\n').filter((l) => l.trim() && !/INFO|WARNING|Fra:/.test(l)).slice(-25).join('\n')}`) }
  }
  const glbs = ['lod0', 'lod2', 'lod3'].map((lod) => join('.models/glb', `${folder}-${lod}.glb`)), moves = glbs[0].replace('.glb', '.moves.json')
  rmSync(moves, { force: true })
  if (source === script) await Promise.all(glbs.map((output, i) => python(script, output, String([0, 2, 3][i]))))
  else ['lod0', 'lod2', 'lod3'].forEach((lod, i) => {
    const input = join('.models/glb', `${folder}-${lod}.sculta`), output = glbs[i]
    writeFileSync(input, library + readFileSync(join('models', folder, `${lod}.sculta`), 'utf8'))
    const report = execFileSync(process.execPath, [sculta, 'eval', '--scene', '--out', output, input], { encoding: 'utf8' })
    if (!report.startsWith('OK') || /WT=(?!ok)/.test(report)) throw new Error(`${folder} ${lod}: ${report}`)
  })
  await python('models/check.py', source, glbs[0])
  const size = /^# texture: (\d+)/m.exec(readFileSync(source, 'utf8'))?.[1] ?? '1024'
  const model = JSON.parse(/^MODEL (.*)$/m.exec(await python('models/bake.py', MSFS_EXPORTER, '.models/msfs', name, size, ...glbs))[1])
  // How a machine moves, if it does. Its model is at rest, in pieces that have the name of what carries them.
  const kept = join('.models/msfs', `OpenNOTAM_${name}_MOVES.json`)
  if (existsSync(moves)) copyFileSync(moves, kept)
  else rmSync(kept, { force: true })
  // Painted, each of those is a single piece. So this is where the lights will be.
  writeFileSync(join('.models/msfs', `OpenNOTAM_${name}_LAMPS.json`), JSON.stringify(lampsOf(glbs[0])))
  model.lods.forEach(({ lod, vertices }) => { if (vertices > LIMITS[lod]) throw new Error(`${name} LOD${lod} has ${vertices} vertices, and the limit is ${LIMITS[lod]}`) })
  // The panel keeps models apart by these sizes. Clothes never fall twice the same: people.py lets them go up to 8.5 cm from the body.
  const slack = folder.startsWith('workers') ? 0.09 : 0.03
  for (const [way, metres] of Object.entries(model.size)) if (metres > SIZE[folder][way] + slack) throw new Error(`${name} takes ${metres} m (${way}), and works.ts says ${SIZE[folder][way]}`)
  table.push({ name, texture: Number(size), 'px/m': model.uv.pixels_per_metre, filled: model.uv.filled, ...Object.fromEntries(model.lods.map((l) => [`lod${l.lod}`, l.vertices])) })
  console.log(`${name} (${Math.round((Date.now() - started) / 1000)} s)`)
}

// Painting uses every core, so only a second one in parallel, to fill the gaps.
const queue = [...wanted]
await Promise.all(Array.from({ length: Math.min(2, availableParallelism()) }, async () => {
  for (let next = queue.shift(); next; next = queue.shift()) await build(next).catch((e) => { failures.push(e); console.error(e.message) })
}))
console.table(table.sort((a, b) => a.name.localeCompare(b.name)))
if (failures.length) process.exit(1)
