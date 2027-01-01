// Builds the 3D models: Sculta source, checked, painted and exported to glTF for MSFS 2020, in .models/msfs.
// Usage: npm run models [-- <folder> ...] [-- --changed]. With --changed it skips the ones that are already made from the same files.
// JOBS: how many at once (2). GPU=0: paint on the processor even when there is a graphics card.
// Needs what `npm run tools` installs, or PYTHON (a Python 3.11 with bpy 4.5) and MSFS_EXPORTER (the addons folder of AsoboStudio/glTF-Blender-IO-MSFS).
import { execFile, execFileSync } from 'node:child_process'
import { copyFileSync, existsSync, mkdirSync, readdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { availableParallelism } from 'node:os'
import { join } from 'node:path'
import { promisify } from 'node:util'
import { SIZE } from '../src/shared/notam/works.ts'
import { lampsOf } from './lamps.ts'
import { pythonOf, stampOf } from './stamp.mjs'
import { MSFS_EXPORTER, PYTHON, VERSIONS } from './where.mjs'

mkdirSync('.models/glb', { recursive: true })
const run = promisify(execFile), started = Date.now()
const { bin, version } = JSON.parse(readFileSync('node_modules/sculta-3d/package.json', 'utf8')), sculta = join('node_modules/sculta-3d', bin.sculta)
const pascal = (s) => s.split('-').map((w) => w[0].toUpperCase() + w.slice(1)).join('')
const library = readFileSync('models/lib.sculta', 'utf8')
const all = readdirSync('models').filter((name) => name in SIZE)
const args = process.argv.slice(2), named = args.filter((a) => !a.startsWith('--')), changed = args.includes('--changed')
const unknown = named.filter((name) => !all.includes(name))
if (unknown.length) throw new Error(`There is no model called ${unknown.join(', ')}`)

const stampFile = (folder) => join('.models/msfs', `OpenNOTAM_${pascal(folder)}_STAMP.txt`)
/** From what a model is made. Where it is painted makes no difference. */
function stampFor(folder) {
  const script = join('models', folder, 'model.py'), python = [...pythonOf('models/bake.py'), ...pythonOf('models/check.py'), ...(existsSync(script) ? pythonOf(script) : [])].filter((f) => f !== 'models/device.py')
  return stampOf([...new Set([`models/${folder}`, 'scripts/build-models.mjs', 'scripts/lamps.ts', ...(existsSync(script) ? [] : ['models/lib.sculta']), ...(python.includes('models/people.py') ? ['models/human'] : []), ...python])].sort(), VERSIONS.bpy, VERSIONS.exporter, version, SIZE[folder])
}
const made = (folder) => existsSync(stampFile(folder)) && readFileSync(stampFile(folder), 'utf8') === stampFor(folder)
const wanted = (named.length ? named : all).filter((folder) => !changed || !made(folder))
if (!wanted.length) { console.log('All the models are up to date'); process.exit() }
if (changed) console.log(`${wanted.length} of ${named.length || all.length} models to make: ${wanted.join(', ')}`)
if (!PYTHON || !MSFS_EXPORTER) throw new Error('The tools that make the models are missing. Run `npm run tools` once, or set PYTHON and MSFS_EXPORTER')

// LOD1 is made from LOD0. MSFS asks for at most 150 vertices in the last one, which it draws as a dot.
const LIMITS = [90_000, 50_000, 3_000, 150]
const table = [], failures = []

async function build(folder) {
  // The vehicles with curved bodies are written in Python, every version in one file. The others are in Sculta.
  const name = pascal(folder), script = join('models', folder, 'model.py'), source = existsSync(script) ? script : join('models', folder, 'lod0.sculta')
  const stamp = stampFor(folder)
  rmSync(stampFile(folder), { force: true })
  const python = async (args, more = {}) => {
    try { return (await run(PYTHON, args, { maxBuffer: 1e8, env: { ...process.env, PYTHONPATH: 'models', ...more } })).stdout } catch (e) { throw new Error(`${folder}\n${`${e.stdout}\n${e.stderr}`.split('\n').filter((l) => l.trim() && !/INFO|WARNING|Fra:/.test(l)).slice(-25).join('\n')}`, { cause: /^GRAPHICS CARD/m.test(e.stdout) ? 'card' : undefined }) }
  }
  const glbs = ['lod0', 'lod2', 'lod3'].map((lod) => join('.models/glb', `${folder}-${lod}.glb`)), moves = glbs[0].replace('.glb', '.moves.json')
  rmSync(moves, { force: true })
  if (source === script) await Promise.all(glbs.map((output, i) => python([script, output, String([0, 2, 3][i])])))
  else ['lod0', 'lod2', 'lod3'].forEach((lod, i) => {
    const input = join('.models/glb', `${folder}-${lod}.sculta`), output = glbs[i]
    writeFileSync(input, library + readFileSync(join('models', folder, `${lod}.sculta`), 'utf8'))
    const report = execFileSync(process.execPath, [sculta, 'eval', '--scene', '--out', output, input], { encoding: 'utf8' })
    if (!report.startsWith('OK') || /WT=(?!ok)/.test(report)) throw new Error(`${folder} ${lod}: ${report}`)
  })
  await python(['models/check.py', source, glbs[0]])
  const size = /^# texture: (\d+)/m.exec(readFileSync(source, 'utf8'))?.[1] ?? '1024'
  const paint = (more) => python(['models/bake.py', MSFS_EXPORTER, '.models/msfs', name, size, ...glbs], more)
  const model = JSON.parse(/^MODEL (.*)$/m.exec(await paint().catch((e) => {
    // A graphics card may be too old or have too little memory. The processor always works.
    if (e.cause !== 'card') throw e
    console.log(`${name}: the graphics card did not manage, so it goes to the processor`)
    return paint({ GPU: '0' })
  }))[1])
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
  writeFileSync(stampFile(folder), stamp)
  console.log(`${name} (${Math.round((Date.now() - started) / 1000)} s)`)
}

// Painting uses every core, or the graphics card, so only a second one in parallel, to fill the gaps.
const queue = [...wanted]
await Promise.all(Array.from({ length: Number(process.env.JOBS) || Math.min(2, availableParallelism()) }, async () => {
  for (let next = queue.shift(); next; next = queue.shift()) await build(next).catch((e) => { failures.push(e); console.error(e.message) })
}))
console.table(table.sort((a, b) => a.name.localeCompare(b.name)))
if (failures.length) process.exit(1)
