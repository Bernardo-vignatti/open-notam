// Builds the 3D models: Sculta source, then GLB, then glTF for MSFS 2020, in .models/.
// Needs PYTHON (a Python 3.11 with bpy 4.5) and MSFS_EXPORTER (the addons folder of AsoboStudio/glTF-Blender-IO-MSFS).
import { execFileSync } from 'node:child_process'
import { mkdirSync, readdirSync } from 'node:fs'
import { join } from 'node:path'

const { PYTHON = 'python3.11', MSFS_EXPORTER } = process.env
if (!MSFS_EXPORTER) throw new Error('Set MSFS_EXPORTER to the addons folder of glTF-Blender-IO-MSFS')
mkdirSync('.models/glb', { recursive: true })
const pascal = (s) => s.split('-').map((w) => w[0].toUpperCase() + w.slice(1)).join('')

const glbs = []
for (const model of readdirSync('models', { withFileTypes: true }).filter((d) => d.isDirectory())) {
  for (const file of readdirSync(join('models', model.name)).filter((f) => f.endsWith('.sculta'))) {
    const glb = join('.models/glb', `OpenNOTAM_${pascal(model.name)}_${file.replace('.sculta', '').toUpperCase()}.glb`)
    const report = execFileSync(process.execPath, ['node_modules/sculta-3d/' + bin(), 'eval', '--scene', '--out', glb, join('models', model.name, file)], { encoding: 'utf8' })
    if (!report.startsWith('OK') || /WT=(?!ok)/.test(report)) throw new Error(`${file}: ${report}`)
    glbs.push(glb)
  }
}
const log = execFileSync(PYTHON, ['models/to_msfs.py', MSFS_EXPORTER, '.models/msfs', ...glbs], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'inherit'] })
const models = log.split('\n').filter((l) => l.startsWith('MODEL ')).map((l) => JSON.parse(l.slice(6)))
if (models.length !== glbs.length) throw new Error(`${models.length} of ${glbs.length} models came out:\n${log}`)
console.table(models.map((m) => ({ ...m, materials: m.materials.length })))

function bin() { return JSON.parse(execFileSync(process.execPath, ['-p', 'JSON.stringify(require("./node_modules/sculta-3d/package.json").bin)'], { encoding: 'utf8' })).sculta }
