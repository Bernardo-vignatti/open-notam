// Pictures of what the app places for a notice, on a small make-believe airport and with the finished models.
// Usage: npm run scene -- <out.png> <place> "<notice>" [hours|days|months] [eye x,y,z] [aim x,y,z] [lens]
// Needs the models in .models/msfs, and PYTHON with bpy (see models/README.md).
import { execFileSync } from 'node:child_process'
import { mkdtempSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { TITLES } from '../src/main/engine.ts'
import { delta, offset } from '../src/shared/geo.ts'
import { readClosures } from '../src/shared/notam/closures.ts'
import { planNotices } from '../src/shared/notam/plan.ts'
import { hasWorks, readSites } from '../src/shared/notam/works.ts'

const { PYTHON = 'python3', WIDTH = '1200', HEIGHT = '760', SAMPLES = '24', LIGHT = 'day' } = process.env
const origin = { lat: 0, lon: 0 }, WIDE = 23
// Metres east and north. Taxiway A runs east, B leaves it to the north and crosses C, and D ends in the apron at the south.
const LANES = { A: [[-400, 0], [0, 0], [100, 0], [160, 0], [220, 0], [400, 0]], B: [[0, 0], [0, 150], [0, 400]], C: [[-300, 150], [0, 150], [300, 150]], D: [[-200, 0], [-200, -90]], '': [[-245, -90], [-200, -90], [-155, -90]] }
const STANDS = { 51: [100, -62], 52: [160, -62], 53: [220, -62], 60: [-245, -140], 61: [-200, -140], 62: [-155, -140] }
const LEAD = { 51: [100, 0], 52: [160, 0], 53: [220, 0], 60: [-245, -90], 61: [-200, -90], 62: [-155, -90] }
const at = ([east, north]) => offset(origin, east, north)
const airportWith = (names) => ({
  icao: 'DEMO', name: 'Demo', ...origin, altitude: 0,
  runways: [{ ...offset(origin, 0, 900), altitude: 0, heading: 90, length: 3000, width: 45, ends: ['09', '27'] }],
  stands: names.map((name) => ({ name, heading: 180, radius: 24, ...at(STANDS[name]) })),
  taxiways: [
    ...Object.entries(LANES).flatMap(([name, points]) => points.slice(1).map((p, i) => ({ kind: 'taxi', name, width: WIDE, from: at(points[i]), to: at(p) }))),
    ...names.map((name) => ({ kind: 'parking', name: '', width: WIDE, from: at(LEAD[name]), to: at(STANDS[name]) })),
  ],
})

/** The pavement under all that, with the rounded corners of the real thing. */
function ground() {
  const asphalt = [], lines = [], half = WIDE / 2
  for (const [name, points] of Object.entries(LANES)) for (const [i, [x, y]] of points.slice(1).entries()) {
    const [a, b] = points[i], flat = y === b
    if (name) asphalt.push(flat ? [[a, b - half], [x, b - half], [x, b + half], [a, b + half]] : [[a - half, b], [a + half, b], [a + half, y], [a - half, y]])
    lines.push([a, b, x, y, 0.3])
  }
  const corner = (x, y, sx, sy, r = 22) => asphalt.push([[x + sx * half, y + sy * half], ...Array.from({ length: 13 }, (_, i) => { const t = (i / 12) * (Math.PI / 2); return [x + sx * (half + r - r * Math.sin(t)), y + sy * (half + r - r * Math.cos(t))] })])
  for (const s of [-1, 1]) { corner(0, 0, s, 1); corner(0, 150, s, 1); corner(0, 150, s, -1); corner(-200, 0, s, -1) }
  for (const name of Object.keys(STANDS)) {
    const [x, y] = STANDS[name], [fx, fy] = LEAD[name]
    lines.push([fx, fy, x, y - 14, 0.2], [x - 4, y - 14, x + 4, y - 14, 0.2])
    for (const s of [-1, 1]) if (Math.abs(y) < 100) lines.push([x + s * 28, -14, x + s * 28, -94, 0.15])
  }
  return { asphalt, lines, concrete: [[64, -95.5, 32, 14], [-278, -176, 26, 16]] }
}

const [out, place, text, lasts = 'days', eye, aim = '0,0,1', lens = '35'] = process.argv.slice(2)
if (!text) { console.error('Usage: npm run scene -- <out.png> <stands of the airport, or -> "<notice>" [hours|days|months] [eye] [aim] [lens]'); process.exit(1) }
const plan = planNotices(airportWith(place === '-' ? [] : place.split(',')), readClosures(text).map((c) => ({ ...c, works: hasWorks(text), lasts })), readSites(text))
for (const p of plan.problems) console.log(p.what, p.name)
// In the pictures, a model with no turn faces south.
const items = plan.objects.map((o) => { const { east, north } = delta(origin, o); return `${TITLES[o.kind].replace('OpenNOTAM_', '')}@${east.toFixed(2)},${north.toFixed(2)},${Math.round(o.heading + 180) % 360}` })
console.log(items.join(' '))
const file = join(mkdtempSync(join(tmpdir(), 'open-notam-')), 'ground.json')
writeFileSync(file, JSON.stringify(ground()))
if (eye) execFileSync(PYTHON, ['models/preview.py', '.models/msfs', out, WIDTH, HEIGHT, SAMPLES, eye, aim, lens, LIGHT, ...items], { env: { ...process.env, GROUND: file }, stdio: ['ignore', 'ignore', 'inherit'] })
