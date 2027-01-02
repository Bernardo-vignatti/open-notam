// Pictures of what the app places for a notice, on a small make-believe airport and with the finished models.
// Usage: npm run scene -- <out.png> <place> "<notice>" [hours|days|months] [eye x,y,z] [aim x,y,z] [lens]
// ICAO=EGLL shows how that country does it. STAGE=1 to 4 is how far the works are. TIMES, as in models/preview.py, has the machines move.
// MODELS is the folder they come from: all of the `model`, `model.*` and `texture` folders of the package (npm run objects) in one `model` and one `texture`. Those have the lights, the movement and what goes about.
// Needs the models in .models/msfs, and PYTHON with bpy (see models/README.md).
import { execFileSync } from 'node:child_process'
import { mkdtempSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { modelOf } from '../src/shared/engine.ts'
import { delta, offset } from '../src/shared/geo.ts'
import { readClosures } from '../src/shared/notam/closures.ts'
import { baseOf, doing } from '../src/shared/notam/acts.ts'
import { planNotices } from '../src/shared/notam/plan.ts'
import { readSites, worksIn } from '../src/shared/notam/works.ts'

const { PYTHON = 'python3', WIDTH = '1200', HEIGHT = '760', SAMPLES = '24', LIGHT = 'day', STAGE = '2', ICAO = 'SBFL', MODELS = '.models/msfs' } = process.env
const origin = { lat: 0, lon: 0 }, WIDE = 23
// Metres east and north. Taxiway A runs east, B leaves it to the north and crosses C, and D ends in the apron at the south.
// E goes straight over runway 09/27, which is 900 m to the north.
const LANES = { A: [[-400, 0], [0, 0], [100, 0], [160, 0], [220, 0], [400, 0]], B: [[0, 0], [0, 150], [0, 400]], C: [[-300, 150], [0, 150], [300, 150]], E: [[0, 400], [0, 820], [0, 980], [0, 1100]], D: [[-200, 0], [-200, -90]], '': [[-245, -90], [-200, -90], [-155, -90]] }
const STANDS = { 51: [100, -62], 52: [160, -62], 53: [220, -62], 60: [-245, -140], 61: [-200, -140], 62: [-155, -140] }
const LEAD = { 51: [100, 0], 52: [160, 0], 53: [220, 0], 60: [-245, -90], 61: [-200, -90], 62: [-155, -90] }
const at = ([east, north]) => offset(origin, east, north)
const airportWith = (names) => ({
  icao: ICAO, name: 'Demo', ...origin, altitude: 0,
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
  const [near, far] = [900 - 22.5, 900 + 22.5], white = [[-1500, near + 1, 1500, near + 1, 0.9], [-1500, far - 1, 1500, far - 1, 0.9], ...Array.from({ length: 50 }, (_, i) => [-1500 + 60 * i + 15, 900, -1500 + 60 * i + 45, 900, 0.9])]
  asphalt.push([[-1500, near], [1500, near], [1500, far], [-1500, far]])
  const corner = (x, y, sx, sy, r = 22) => asphalt.push([[x + sx * half, y + sy * half], ...Array.from({ length: 13 }, (_, i) => { const t = (i / 12) * (Math.PI / 2); return [x + sx * (half + r - r * Math.sin(t)), y + sy * (half + r - r * Math.cos(t))] })])
  for (const s of [-1, 1]) { corner(0, 0, s, 1); corner(0, 150, s, 1); corner(0, 150, s, -1); corner(-200, 0, s, -1) }
  for (const name of Object.keys(STANDS)) {
    const [x, y] = STANDS[name], [fx, fy] = LEAD[name]
    lines.push([fx, fy, x, y - 14, 0.2], [x - 4, y - 14, x + 4, y - 14, 0.2])
    for (const s of [-1, 1]) if (Math.abs(y) < 100) lines.push([x + s * 28, -14, x + s * 28, -94, 0.15])
  }
  return { asphalt, lines, white, concrete: [[64, -95.5, 32, 14], [-278, -176, 26, 16]] }
}

const [out, place, text, lasts = 'days', eye, aim = '0,0,1', lens = '35'] = process.argv.slice(2)
if (!text) { console.error('Usage: npm run scene -- <out.png> <stands of the airport, or -> "<notice>" [hours|days|months] [eye] [aim] [lens]'); process.exit(1) }
// The sky and the trees are around the middle of the picture, so the runway, which is far, comes to it.
const south = eye && Number(eye.split(',')[1]) > 500 ? 900 : 0, nearer = (spot) => { const [x, y, z] = spot.split(',').map(Number); return [x, y - south, z].join(',') }
const plan = planNotices(airportWith(place === '-' ? [] : place.split(',')), readClosures(text).map((c) => ({ ...c, works: worksIn(text), lasts, stage: Number(STAGE) })), readSites(text).map((s) => ({ ...s, lasts })))
for (const p of plan.problems) console.log(p.what, p.name)
// In the pictures, a model with no turn faces south. What keeps to the clock is where that says, and everything else starts at a moment of its own.
const items = plan.objects.map((o, i) => { const { east, north } = delta(origin, baseOf(o)); return `${modelOf(o).replace('OpenNOTAM_', '')}@${east.toFixed(2)},${(north - south).toFixed(2)},${Math.round(o.heading + 180) % 360},${doing(o.kind, o.act) ? 0 : ((i * 3.7) % 19).toFixed(1)}` })
console.log(items.join(' '))
const file = join(mkdtempSync(join(tmpdir(), 'open-notam-')), 'ground.json')
const { asphalt, lines, white, concrete } = ground(), moved = (all) => all.map(([a, b, c, d, thick]) => [a, b - south, c, d - south, thick])
writeFileSync(file, JSON.stringify({ asphalt: asphalt.map((shape) => shape.map(([x, y]) => [x, y - south])), lines: moved(lines), white: moved(white), concrete: concrete.map(([x, y, columns, rows]) => [x, y - south, columns, rows]) }))
if (eye) execFileSync(PYTHON, ['models/preview.py', MODELS, out, WIDTH, HEIGHT, SAMPLES, nearer(eye), nearer(aim), lens, LIGHT, ...items], { env: { ...process.env, GROUND: file }, stdio: ['ignore', 'ignore', 'inherit'] })
