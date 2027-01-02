// What the add-on will weigh on the simulator: how much of each scene it would draw and keep in memory, and how many frames that may cost.
// Usage: npm run weigh [-- airport.json], after npm run objects. The airport is an Airport of src/shared/types.ts; without one it is the make-believe one of the tests.
// It follows the rules in the documentation of the MSFS 2020 SDK (https://docs.flightsimulator.com/html/Asset_Creation/3D_Models/LODs.htm). Only the simulator tells for sure.
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs'
import { join } from 'node:path'
import sharp from 'sharp'
import { limitOf, modelOf, TITLES } from '../src/shared/engine.ts'
import { buildAirport, noRows } from '../src/shared/facility.ts'
import { delta } from '../src/shared/geo.ts'
import { readClosures } from '../src/shared/notam/closures.ts'
import { baseOf } from '../src/shared/notam/acts.ts'
import { planNotices } from '../src/shared/notam/plan.ts'
import { worksIn } from '../src/shared/notam/works.ts'
import { world } from '../src/sim/world.ts'

const OBJECTS = join(process.env.PACKAGE ?? '.package', 'PackageSources/SimObjects/Misc'), MB = 1e6
// A view from the cockpit: 50 degrees high, on a wide screen. Below 0.5% of its height an object is hidden.
const TALL = Math.tan((50 / 2) * (Math.PI / 180)), WIDE = (TALL * 16) / 9, HIDDEN = 0.005
// Measured by a developer in MSFS 2020, with simple objects that stand still: 46.5 frames a second with none, 43.8 with 50 and 41.0 with 100.
// https://devsupport.flightsimulator.com/t/high-performance-impact-from-simconnect-spawned-simobjects/12293
const EACH = (46.5 / 41 - 1) / 100

/** Where each vertex ends up, going by the corners of each piece and the nodes that carry it. */
function sizeOf({ nodes, meshes, accessors }) {
  const parent = new Map(nodes.flatMap((n, i) => (n.children ?? []).map((c) => [c, i]))), low = [1e9, 1e9, 1e9], high = [-1e9, -1e9, -1e9]
  const turn = ([x, y, z, w], v) => { const t = [2 * (y * v[2] - z * v[1]), 2 * (z * v[0] - x * v[2]), 2 * (x * v[1] - y * v[0])]; return [v[0] + w * t[0] + y * t[2] - z * t[1], v[1] + w * t[1] + z * t[0] - x * t[2], v[2] + w * t[2] + x * t[1] - y * t[0]] }
  nodes.forEach((n, i) => { for (const { attributes } of n.mesh === undefined ? [] : meshes[n.mesh].primitives) for (let c = 0; c < 8; c++) {
    let v = [0, 1, 2].map((k) => accessors[attributes.POSITION][(c >> k) & 1 ? 'max' : 'min'][k])
    for (let at = n.skin === undefined ? i : undefined; at !== undefined; at = parent.get(at)) { const { rotation, translation } = nodes[at]; if (rotation) v = turn(rotation, v); if (translation) v = v.map((x, k) => x + translation[k]) }
    v.forEach((x, k) => { low[k] = Math.min(low[k], x); high[k] = Math.max(high[k], x) })
  } })
  return { radius: Math.hypot(...low.map((v, k) => (high[k] - v) / 2)), up: (low[1] + high[1]) / 2 }
}

/** Each model that an object has, by its title: what it does by itself, and its acts, which share their pictures. */
async function weigh(title) {
  const dir = join(OBJECTS, title), pictures = {}, cfg = readFileSync(join(dir, 'sim.cfg'), 'utf8')
  // Most of them take a byte for each point once converted, and a third more for the smaller copies. Some may take half.
  for (const file of readdirSync(join(dir, 'texture'))) { const { width, height } = await sharp(join(dir, 'texture', file)).metadata(); pictures[file] = (width * height * 4) / 3 }
  return [...cfg.matchAll(/title=(\w+)\s+model="(\w*)"/g)].map(([, name, model]) => {
    const folder = join(dir, model ? `model.${model}` : 'model'), xml = readFileSync(join(folder, `${name}.xml`), 'utf8')
    const versions = [...xml.matchAll(/minSize="([\d.]+)" ModelFile="(.+?)"/g)].map(([, size, file]) => {
      const gltf = JSON.parse(readFileSync(join(folder, file), 'utf8')), pieces = gltf.nodes.flatMap((n) => (n.mesh === undefined ? [] : gltf.meshes[n.mesh].primitives))
      const lights = gltf.nodes.map((n) => n.extensions?.ASOBO_macro_light).filter(Boolean)
      return {
        ...sizeOf(gltf), size: size / 100, draws: pieces.length, triangles: pieces.reduce((sum, p) => sum + gltf.accessors[p.indices].count / 3, 0), lights: lights.length, day: lights.filter((l) => !l.day_night_cycle).length,
        pictures: [...new Set((gltf.images ?? []).map((i) => i.uri.split('/').pop()))], bytes: statSync(join(folder, file.replace('.gltf', '.bin'))).size,
      }
    })
    return [name, { title, versions, pictures }]
  })
}

/** On "High", the picture of the colours is whole and the others are half as wide. On "Ultra" all of them are whole. */
const memory = (files, quality) => files.reduce((sum, [name, bytes]) => sum + bytes * (quality === 'high' && !name.includes('ALBEDO') ? 0.25 : 1), 0) / MB

function look(objects, kinds, { x, y, up, heading }) {
  const seen = { objects: 0, triangles: 0, draws: 0, lights: 0 }, used = new Map(), shapes = new Map()
  for (const o of objects) {
    const { title, versions, pictures } = kinds[o.title], { radius, up: middle } = versions[0], east = o.x - x, north = o.y - y, far = Math.max(radius, Math.hypot(east, north, middle - up)), size = radius / (far * TALL)
    if (size < HIDDEN) continue
    const v = versions.find((l) => size >= Math.min(l.size, 1)) ?? versions.at(-1)
    for (const file of v.pictures) used.set(`${title} ${file}`, pictures[file]) // also of what is behind, which is a turn of the head away
    shapes.set(`${o.title} ${v.size}`, v.bytes)
    const ahead = east * Math.sin(heading) + north * Math.cos(heading), side = Math.abs(east * Math.cos(heading) - north * Math.sin(heading))
    if (ahead < -radius || side > Math.max(0, ahead) * WIDE + radius * 1.2) continue
    seen.objects++; seen.triangles += v.triangles; seen.draws += v.draws; seen.lights += v.lights
  }
  const shape = [...shapes.values()].reduce((sum, bytes) => sum + bytes, 0) / MB
  return { ...seen, high: memory([...used], 'high') + shape, ultra: memory([...used], 'ultra') + shape }
}

const SCENES = [
  ['runway closed', ['RWY * CLSD']], ['taxiway closed', ['TWY * CLSD']], ['stand under repair', ['STAND * CLSD DUE WIP']], ['works on a taxiway', ['TWY * CLSD DUE WIP']], ['runway resurfaced', ['RWY * CLSD DUE WIP RESURFACING']],
  ['a busy day', ['RWY * CLSD DUE WIP RESURFACING', 'TWY * CLSD DUE WIP', 'STAND * CLSD DUE WIP']], ['a busy day, many', ['RWY * CLSD DUE WIP RESURFACING', 'TWY * CLSD DUE WIP', 'STAND * CLSD DUE WIP'], 'many'],
]

if (!existsSync(OBJECTS) || readdirSync(OBJECTS).length < Object.keys(TITLES).length) throw new Error('Not all the objects are there: run npm run objects before')
const given = process.argv[2], airport = given ? JSON.parse(readFileSync(given, 'utf8')) : buildAirport('SBGR', { ...noRows(), ...world.SBGR })
const kinds = Object.fromEntries((await Promise.all(Object.values(TITLES).map(weigh))).flat())
const local = (p) => { const { east, north } = delta(airport, p); return [east, north] }, length = (t) => Math.hypot(...local(t.to).map((v, k) => v - local(t.from)[k]))
const longest = [...airport.taxiways].filter((t) => t.kind === 'taxi' && t.name).sort((a, b) => length(b) - length(a))[0], name = { RWY: airport.runways[0].ends.join('/'), TWY: longest.name, STAND: airport.stands[Math.floor(airport.stands.length / 2)]?.name }
/** From the cockpit, every 40 m of every taxiway, both ways. */
const taxi = airport.taxiways.flatMap((t) => { const [a, b] = [local(t.from), local(t.to)], n = Math.max(1, Math.round(length(t) / 40)); return Array.from({ length: n }, (_, i) => [0, Math.PI].map((back) => ({ x: a[0] + ((b[0] - a[0]) * (i + 0.5)) / n, y: a[1] + ((b[1] - a[1]) * (i + 0.5)) / n, up: 5.5, heading: Math.atan2(b[0] - a[0], b[1] - a[1]) + back }))).flat() })

const table = SCENES.map(([scene, texts, amount = 'normal']) => {
  const closures = texts.flatMap((text, i) => { const full = text.replace(/(\w+) \*/, (_, what) => `${what} ${name[what]}`); return readClosures(full).map((c) => ({ ...c, works: worksIn(full), lasts: 'days', stage: 3, source: String(i) })) })
  const objects = planNotices(airport, closures, [], limitOf(amount)).objects.map((o) => { const [x, y] = local(baseOf(o)); return { title: modelOf(o), x, y } })
  const near = taxi.filter((c) => objects.some((o) => Math.hypot(o.x - c.x, o.y - c.y) < 400)).map((c) => look(objects, kinds, c)), most = (key, list = near) => Math.max(0, ...list.map((v) => v[key]))
  // Somebody with the free camera, 25 m from where there is the most to see.
  const crowd = (o) => objects.filter((p) => Math.hypot(p.x - o.x, p.y - o.y) < 30).length, hub = [...objects].sort((a, b) => crowd(b) - crowd(a))[0]
  const close = Array.from({ length: 24 }, (_, i) => { const heading = (i * Math.PI) / 12; return look(objects, kinds, { x: hub.x - 25 * Math.sin(heading), y: hub.y - 25 * Math.cos(heading), up: 3, heading }) })
  const k = (n) => `${Math.round(n / 1000)}k`, slower = (times) => `${Math.round(100 - 100 / (1 + times * EACH * objects.length))}%`
  return { scene, objects: objects.length, 'seen from the cockpit': most('objects'), triangles: `${k(most('triangles'))}, close ${k(most('triangles', close))}`, draws: `${most('draws')}, close ${most('draws', close)}`, lights: most('lights'),
    'video memory on High, MB': `${Math.round(most('high'))}, close ${Math.round(most('high', close))}`, 'on Ultra': `${Math.round(most('ultra'))}, close ${Math.round(most('ultra', close))}`, 'fewer frames': slower(1), 'from, to': `${slower(0.5)}, ${slower(2)}` }
})
console.log(`${airport.name}: ${taxi.length} views from its taxiways`)
console.table(table)
const all = Object.values(kinds), sum = (list) => Math.round(list.reduce((a, b) => a + b, 0) / MB)
console.log(`On the disk: ${sum([...new Map(all.map((o) => [o.title, Object.values(o.pictures)])).values()].flat())} MB of pictures and ${sum(all.flatMap((o) => o.versions.map((v) => v.bytes)))} MB of shapes`)
console.log('"Fewer frames" is when the processor is what holds the simulator back, as at most big airports. It goes by what one developer measured with simple objects, and may be half of that or twice as much.')
