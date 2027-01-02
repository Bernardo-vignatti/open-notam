// Puts the finished 3D models in the package project, each as an object the simulator knows by name.
// Usage: npm run objects [-- <folder> ...] [-- --changed], after npm run panel and npm run models. With --changed it skips the ones already there, made from the same files.
import { createHash } from 'node:crypto'
import { copyFileSync, existsSync, linkSync, mkdirSync, readdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { availableParallelism } from 'node:os'
import { join } from 'node:path'
import { isMainThread, parentPort, Worker, workerData } from 'node:worker_threads'
import sharp from 'sharp'
import { TITLES } from '../src/shared/engine.ts'
import { apart, atOnce, fromAfar, glowOf, lightsOf, turnsOf, withLights, withSpecks } from './lights.ts'
import { mostDraws, mostVertices, readModel, seenFromFar, simplify, smallestSize, trianglesOf, verticesOf, writeModel } from './lods.ts'
import { ballOf, difference, look, weather } from './looks.ts'
import { fewer, WORK } from './moves.ts'
import { open, save, shrink, used } from './pictures.ts'
import { stampOf } from './stamp.mjs'

const { MODELS = '.models/msfs', PACKAGE = '.package' } = process.env
const OBJECTS = join(PACKAGE, 'PackageSources/SimObjects/Misc'), PROJECT = join(PACKAGE, 'PackageDefinitions/open-notam.xml')
if (!existsSync(PROJECT)) throw new Error('There is no package yet: run npm run panel before')
const wanted = process.argv.slice(2).filter((a) => !a.startsWith('--')), kinds = Object.keys(TITLES).filter((kind) => !wanted.length || wanted.includes(kind))
const lines = (...all) => `${all.join('\r\n')}\r\n`

// The simulator changes version by size on the screen, and hides one with too much detail for its size.
// From the largest to the smallest: the real paint with fewer and fewer triangles, then a few plain colours, and in the end a box.
const SIZES = [0.18, 0.09, 0.04, 0.02], ROOM = 0.92
// How many times further away something can be seen than the simulator allows for its size. Whoever comes in to land has to see the X some five miles out.
const AFAR = { 'runway-x': 5 }
/** The material that uses each picture. */
const usesOf = ({ materials = [], textures = [], images = [] }) => new Map(materials.flatMap((m, i) => [m.pbrMetallicRoughness?.baseColorTexture, m.pbrMetallicRoughness?.metallicRoughnessTexture, m.normalTexture, m.occlusionTexture, m.emissiveTexture].filter(Boolean).map((t) => [images[textures[t.index].source].uri, i])))
const albedoOf = ({ textures, images }, material) => images?.[textures?.[material.pbrMetallicRoughness?.baseColorTexture?.index]?.source]?.uri
const isPlain = (uri) => uri.includes('_FAR_')

/** The four versions as they were made, with what flashes apart. */
async function readModels(title, lights, afar) {
  const shine = new Map()
  return Promise.all([0, 1, 2, 3].map(async (lod) => {
    const model = readModel(join(MODELS, `${title}_LOD${lod}.gltf`)), { materials = [], textures, images } = model.gltf
    if (!turnsOf(afar).length) return model
    const pictures = await Promise.all(materials.map((m) => {
      const uri = m.emissiveTexture && images[textures[m.emissiveTexture.index].source].uri
      if (uri && !shine.has(uri)) shine.set(uri, open(join(MODELS, uri)))
      return shine.get(uri)
    }))
    const glows = (material, u, v) => {
      const { data, width, channels } = pictures[material] ?? { data: [0], width: 1, channels: 1 }, at = (Math.floor((v - Math.floor(v)) * width) * width + Math.floor((u - Math.floor(u)) * width)) * channels
      return Math.max(data[at], data[at + 1] ?? 0, data[at + 2] ?? 0) > 24
    }
    // The simple ones are not that exact, and have room for one piece more, so there all of it flashes together.
    if (!lod) return withSpecks(apart(model, lights, glows, 0.015, turnsOf(afar)), afar, glows)
    return lod === 1 ? apart(model, lights, glows, 0.015, turnsOf(afar)) : apart(model, afar, glows, 0.08, atOnce(turnsOf(afar)))
  }))
}

async function versionsOf(title, lights, afar) {
  const [whole, near, far, last] = await readModels(title, lights, afar), ball = ballOf(near)
  // Smaller pictures for everything but the two largest versions. The plain colours are tiny already.
  const small = new Map(), masks = new Map()
  for (const [uri, material] of new Map([...usesOf(whole.gltf), ...usesOf(far.gltf), ...usesOf(last.gltf)])) {
    const picture = await open(join(MODELS, uri)), { width, channels } = picture
    if (isPlain(uri)) { small.set(uri, picture); continue }
    const mask = channels < 4 && usesOf(whole.gltf).has(uri) ? masks.get(`${material} ${width}`) ?? used(whole, material, width) : undefined
    if (mask) masks.set(`${material} ${width}`, mask)
    small.set(uri, shrink(picture, Math.max(256, width / 4), mask))
  }
  const paints = new Map([whole, near, far].map((model) => [model, (model.gltf.materials ?? []).map((m) => small.get(albedoOf(model.gltf, m)))])), real = look(near, paints.get(near), ball)
  // The simulator goes from one to the other while people look at it. Something hidden that comes through a simpler one shows here.
  const off = difference(look(whole, paints.get(whole), ball), real)
  if (off > 0.06) throw new Error(`${title}: LOD1 looks ${Math.round(off * 100)}% different from LOD0. Is there something just below its surface?`)
  const plain = far.gltf.materials?.findIndex((m) => isPlain(albedoOf(far.gltf, m) ?? '')) ?? -1, palette = paints.get(far)[plain]
  if (palette) palette.data = weather(look(far, paints.get(far), ball), real, plain, palette)
  /** Of several ways to take triangles out, the one that looks most like the original. */
  const best = async (sources, room) => {
    const tries = []
    for (const from of sources) {
      const models = verticesOf(from) <= room ? [from] : await Promise.all([2, 20].flatMap((paint) => [0.3, 0.1, 0.05].map((bent) => simplify(from, room, paint, bent))))
      for (const model of models) tries.push({ model, off: difference(look(model, paints.get(from), ball), real) })
    }
    return tries.reduce((a, b) => (b.off < a.off ? b : a)).model
  }

  const all = [{ model: whole, paint: 'full' }, { model: near, paint: 'full' }], count = () => verticesOf(all.at(-1).model), many = verticesOf(far)
  for (const size of SIZES) {
    const room = Math.floor(ROOM * mostVertices(size))
    // The real paint smears when there are too few triangles for it, and then a simple version drawn by hand may look better.
    const sources = size > 0.1 ? [near] : size > 0.05 ? [near, far] : many >= room / 2 ? [far] : size > 0.03 ? [near, far] : []
    if (sources.length && count() > room * (size > 0.05 ? 1.5 : 1.8)) all.push({ model: await best(sources, room), paint: 'small' })
  }
  for (const model of [far, last]) if (verticesOf(model) < count() * 0.7) all.push({ model, paint: 'small' })
  return { small, versions: all.map((v, i) => ({ ...v, size: i === all.length - 1 ? 0 : Math.max(0.01, smallestSize(verticesOf(v.model) / ROOM)) })) }
}

/** From its middle to its corners, in metres. */
const sizeOf = ({ pieces }) => Math.hypot(...[0, 1, 2].map((k) => { let low = Infinity, high = -Infinity; for (const { attributes: { POSITION: p } } of pieces) for (let i = k; i < p.length; i += 3) { low = Math.min(low, p[i]); high = Math.max(high, p[i]) } return (high - low) / 2 }))
const given = (title, what) => { const file = join(MODELS, `${title}_${what}.json`); return existsSync(file) ? JSON.parse(readFileSync(file, 'utf8')) : undefined }
const guidOf = (name) => { const h = createHash('md5').update(name).digest('hex'); return [h.slice(0, 8), h.slice(8, 12), h.slice(12, 16), h.slice(16, 20), h.slice(20)].join('-') }
const same = (from, to) => { try { linkSync(from, to) } catch { copyFileSync(from, to) } }

async function build(kind) {
  const title = TITLES[kind], lights = lightsOf(kind, given(title, 'LAMPS') ?? []), moves = given(title, 'MOVES')
  const afar = fromAfar(lights, (joint) => moves?.joints.find((j) => j.name === joint)?.parent ?? undefined)
  const dir = join(OBJECTS, title), { versions, small } = await versionsOf(title, lights, afar), pictures = new Map(), glow = glowOf(turnsOf(afar))
  if (moves) for (const v of versions) v.model = fewer(v.model, moves, mostDraws(v.size))
  const times = AFAR[kind]
  if (times) {
    const reach = times * sizeOf(versions[0].model)
    for (const v of versions) { v.model = seenFromFar(v.model, reach); v.size *= times }
  }
  rmSync(dir, { recursive: true, force: true })
  for (const part of ['model', 'texture']) mkdirSync(join(dir, part), { recursive: true })
  for (const [i, { model, paint }] of versions.entries()) {
    const files = writeModel(withLights(model, lights), `${title}_LOD${i}`, (uri) => {
      const name = paint === 'small' && !isPlain(uri) ? uri.replace(`${title}_`, `${title}_SMALL_`) : uri
      pictures.set(name, { uri, ready: (paint === 'small' || isPlain(uri)) && small.get(uri) })
      return `../texture/${name}`
    }, moves)
    for (const [name, content] of Object.entries(files)) writeFileSync(join(dir, 'model', name), content)
  }
  let texels = 0
  await Promise.all([...pictures].map(async ([name, { uri, ready }]) => {
    const from = join(MODELS, uri), to = join(dir, 'texture', name)
    if (ready) { texels += ready.width ** 2; return save(ready, to) }
    const { width, channels } = await sharp(from).metadata()
    // How shiny or dark something is changes slowly, so half the size is enough for the largest ones.
    const size = width > 2048 && uri.endsWith('_COMP.png') ? width / 2 : width
    texels += size ** 2
    if (channels === 4) await save(shrink(await open(from), size), to)
    else if (size < width) await sharp(from).resize(size).png().toFile(to)
    else same(from, to)
  }))
  writeFileSync(join(dir, 'sim.cfg'), lines('[VERSION]', 'Major=1', 'Minor=0', '', '[fltsim.0]', `title=${title}`, 'model=""', 'texture=""', '', '[General]', 'category=StaticObject', ...(glow.length || moves ? [`DistanceToNotAnimate=${glow.length ? 20_000 : moves.bends ? 1500 : 5000}`] : []), '', '[Surface]', '; On the ground, and not on the roof or the jetway above it.', 'IgnoreObjectsCollision=1'))
  writeFileSync(join(dir, 'model/model.cfg'), lines('[models]', `normal=${title}.xml`))
  writeFileSync(join(dir, `model/${title}.xml`), lines('<?xml version="1.0" encoding="utf-8"?>', `<ModelInfo version="1.0" guid="{${guidOf(title)}}">`, '\t<LODS>',
    ...versions.map(({ size }, i) => `\t\t<LOD minSize="${(size * 100).toFixed(1)}" ModelFile="${title}_LOD${i}.gltf"/>`), '\t</LODS>',
    // It runs by itself from the moment the object is seen, each one from a moment of its own.
    ...(moves ? [`\t<Animation name="${WORK}" guid="${guidOf(`${title} ${WORK}`)}" type="Standard" typeParam="AutoPlay,Random"/>`] : []), ...glow, '</ModelInfo>'))
  for (const [i, { model, size }] of versions.entries()) {
    const vertices = verticesOf(model), draws = model.pieces.length
    if (vertices > mostVertices(size) || draws > mostDraws(size)) throw new Error(`${title} LOD${i}: ${vertices} vertices in ${draws} draws are too many at ${(size * 100).toFixed(1)}% of the screen`)
  }
  return { name: title.replace('OpenNOTAM_', ''), versions: versions.map(({ model, size }) => `${(size * 100).toFixed(0)}%: ${verticesOf(model)}`).join('  '), triangles: trianglesOf(versions[0].model), lights: lights.length, moving: moves?.bends ? 'all' : moves ? versions.map(({ model }) => new Set(model.pieces.map((p) => model.gltf.nodes[p.node].joint).filter(Boolean)).size).join(' ') : '', 'MB of pictures': Math.round((texels * 4) / 3 / 1e5) / 10 }
}

// Each object in a thread of its own, as choosing its versions is a lot of work.
if (isMainThread) await main()
else parentPort.postMessage(await build(workerData))

async function main() {
  // Of the scripts here, and of the model itself, which has a stamp of its own. Next to the objects, where the package tool does not look.
  const NOTES = join(OBJECTS, '../made.json'), before = process.argv.includes('--changed') && existsSync(NOTES) ? JSON.parse(readFileSync(NOTES, 'utf8')) : {}, notes = {}
  const scripts = stampOf(['build-objects.mjs', 'lights.ts', 'lods.ts', 'looks.ts', 'moves.ts', 'pictures.ts'].map((file) => `scripts/${file}`))
  const stampFor = (kind) => { const file = join(MODELS, `${TITLES[kind]}_STAMP.txt`); return existsSync(file) ? `${scripts} ${readFileSync(file, 'utf8')}` : undefined }
  const done = new Set(kinds.filter((kind) => before[kind] && before[kind] === stampFor(kind) && existsSync(join(OBJECTS, TITLES[kind], 'sim.cfg'))))
  if (existsSync(OBJECTS)) for (const title of readdirSync(OBJECTS)) if (!kinds.some((kind) => done.has(kind) && TITLES[kind] === title)) rmSync(join(OBJECTS, title), { recursive: true, force: true })
  mkdirSync(OBJECTS, { recursive: true })
  rmSync(NOTES, { force: true })
  const queue = kinds.filter((kind) => !done.has(kind)), table = []
  await Promise.all(Array.from({ length: availableParallelism() }, async () => {
    for (let kind = queue.shift(); kind; kind = queue.shift()) table.push(await new Promise((done, fail) => new Worker(new URL(import.meta.url), { workerData: kind }).once('message', done).once('error', fail)))
  }))
  if (table.length) console.table(table.sort((a, b) => a.name.localeCompare(b.name)))
  for (const kind of kinds) if (stampFor(kind)) notes[kind] = stampFor(kind)
  writeFileSync(NOTES, JSON.stringify(notes))

  // One group for each object, as the package tool wants.
  const groups = kinds.map((kind) => TITLES[kind]).map((title) => `		<AssetGroup Name="${title}">
			<Type>SimObject</Type>
			<Flags>
				<FSXCompatibility>false</FSXCompatibility>
			</Flags>
			<AssetDir>PackageSources\\SimObjects\\Misc\\${title}\\</AssetDir>
			<OutputDir>SimObjects\\Misc\\${title}\\</OutputDir>
		</AssetGroup>
`).join('')
  const project = readFileSync(PROJECT, 'utf8').replace(/\t\t<AssetGroup Name="OpenNOTAM_[\s\S]*?<\/AssetGroup>\n/g, '')
  writeFileSync(PROJECT, project.replace('\t</AssetGroups>', () => `${groups}\t</AssetGroups>`))
  console.log(`${kinds.length} objects in the package${done.size ? `, ${done.size} of them as they were` : ''}`)
  if (table.length) console.log(`${done.size ? 'The new ones have' : 'They have'} ${Math.round(table.reduce((sum, t) => sum + t['MB of pictures'], 0))} MB of pictures once the package tool converts them`)
}
