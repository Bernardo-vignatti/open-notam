// Puts the finished 3D models in the package project, each as an object the simulator knows by name.
// Usage: npm run objects [-- <folder> ...] [-- --changed], after npm run panel and npm run models. With --changed it skips the ones already there, made from the same files.
import { createHash } from 'node:crypto'
import { copyFileSync, existsSync, linkSync, mkdirSync, readdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { availableParallelism } from 'node:os'
import { join } from 'node:path'
import { isMainThread, parentPort, Worker, workerData } from 'node:worker_threads'
import sharp from 'sharp'
import { modelOf, TITLES } from '../src/shared/engine.ts'
import { ACTS, ALWAYS, secondsOf } from '../src/shared/notam/acts.ts'
import { acted, carriedBy, crooked, darker, reachOf, scaled, still, unlit } from './acts.ts'
import { foldsOf, unrolled } from './cover.ts'
import { cleared, CREW, crewOf, manned, titleOf, whoIn } from './crew.ts'
import { apart, atOnce, fromAfar, glowOf, lightsOf, turnsOf, withLights, withSpecks } from './lights.ts'
import { boxOf, mostDraws, mostVertices, readModel, seenFromFar, simplify, smallestSize, trianglesOf, verticesOf, withDust, writeModel } from './lods.ts'
import { ballOf, difference, look, weather } from './looks.ts'
import { stacked } from './mast.ts'
import { busy, fewer, gathered, WORK } from './moves.ts'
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

async function versionsOf(title, lights, afar, cab) {
  const [whole, near, far, last] = await readModels(title, lights, afar), ball = ballOf(near)
  // Smaller pictures for everything but the two largest versions. The plain colours are tiny already.
  const small = new Map(), masks = new Map(), glass = new Map()
  for (const [uri, material] of new Map([...usesOf(whole.gltf), ...usesOf(far.gltf), ...usesOf(last.gltf)])) {
    let picture = await open(join(MODELS, uri))
    const { width, channels } = picture
    if (cab && channels === 4) glass.set(uri, picture = cleared(picture, whole, material))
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
  return { small, glass, versions: all.map((v, i) => ({ ...v, size: i === all.length - 1 ? 0 : Math.max(0.01, smallestSize(verticesOf(v.model) / ROOM)) })) }
}

/** From its middle to its corners, in metres. */
const half = ({ low, high }) => Math.hypot(...low.map((v, k) => (high[k] - v) / 2)), sizeOf = ({ pieces }) => half(boxOf(pieces))
const given = (title, what) => { const file = join(MODELS, `${title}_${what}.json`); return existsSync(file) ? JSON.parse(readFileSync(file, 'utf8')) : undefined }
const guidOf = (name) => { const h = createHash('md5').update(name).digest('hex'); return [h.slice(0, 8), h.slice(8, 12), h.slice(12, 16), h.slice(16, 20), h.slice(20)].join('-') }
const same = (from, to) => { try { linkSync(from, to) } catch { copyFileSync(from, to) } }

/** With its joints, if it still has any, and no more pieces than the simulator allows for its size. */
function moving(versions, moves) {
  let left = moves
  const made = versions.map((v) => { const b = busy(v.model, moves); left = b.moves; return { ...v, model: left.joints.length ? fewer(gathered(b.model), left, mostDraws(v.size)) : gathered(b.model) } })
  return { versions: made, moves: left.joints.length ? left : undefined }
}

/** The versions with somebody inside, and the moves with what their hands do, and with the tarp of a lorry. */
async function peopled(crew, act, versions, moves) {
  const folds = foldsOf(versions[0].model, moves), hands = crew?.hands(act, moves) ?? [], all = { ...moves, joints: [...moves.joints, ...hands, ...(folds?.joints ?? [])] }
  return [await Promise.all(versions.map(async (v) => { const model = folds ? unrolled(v.model, folds, v.size) : v.model; return { ...v, model: crew ? await crew.add(model, v.size, hands) : model } })), all]
}

/** The model as an object does something of its own: on its way with the clock of the simulator, switched off, or of another size. */
async function doing(kind, act, versions, moves, glow, crew) {
  if (act.size) return { versions: versions.map((v) => ({ ...v, model: darker(scaled(v.model, act.size), act.dark ?? 1) })), glow: [] }
  if ('parked' in act) return { versions: versions.map((v) => ({ ...v, model: unlit(moves ? still(v.model, moves, act.parked) : v.model) })), glow: [] }
  const wrong = act.way && moves?.joints.some((j) => !j.name.startsWith('look_')) ? crooked(kind, versions[0].model, moves) : []
  if (wrong.length) throw new Error(`${kind}: ${wrong.join(', ')}`)
  if ('taller' in act) {
    const [inside, all] = await peopled(crew, undefined, versions, moves), high = inside.map((v) => ({ ...v, ...stacked(v.model, all, act.taller) }))
    // With more of it there may be too much for its size, and then it comes a little nearer before the simulator takes the next one.
    for (const v of high) if (v.size && verticesOf(v.model) > ROOM * mostVertices(v.size)) v.size = smallestSize(verticesOf(v.model) / ROOM)
    return { ...moving(high, high[0].moves), glow }
  }
  const own = acted(kind, act, moves ?? { seconds: 1, joints: [] }), [inside, all] = await peopled(crew, act, versions, own), made = moving(inside.map((v) => ({ ...v, model: carriedBy(v.model, all) })), all)
  // The simulator looks at the room an object takes at rest, to hide it and to choose its version. Here that is all of its way.
  if (all.joints[0].stays) {
    const room = reachOf(versions[0].model, kind, act), times = half(room) / sizeOf(versions[0].model)
    for (const v of made.versions) {
      // Two specks at the corners of it, and something less of the rest where there is no room for them.
      if (verticesOf(v.model) + 6 > mostVertices(v.size)) v.model = await simplify(v.model, mostVertices(v.size) - 6)
      v.model = withDust(v.model, 0, [room.low, room.high]); v.seen = v.size; v.size *= times
    }
  }
  return { ...made, glow, clock: secondsOf(act) }
}

async function build(kind) {
  const title = TITLES[kind], lights = lightsOf(kind, given(title, 'LAMPS') ?? []), moves = given(title, 'MOVES')
  const afar = fromAfar(lights, (joint) => moves?.joints.find((j) => j.name === joint)?.parent ?? undefined)
  const dir = join(OBJECTS, title), { versions, small, glass } = await versionsOf(title, lights, afar, CREW[kind]), pictures = new Map(), glow = glowOf(turnsOf(afar)), times = AFAR[kind]
  const lit = versions.map((v) => ({ ...v, model: withLights(v.model, lights) })), variants = []
  // The same with somebody in it, and what their heads do.
  const crew = await crewOf(kind, MODELS), heads = { ...(moves ?? { seconds: 12 }), joints: [...(moves?.joints ?? []), ...crew.joints(moves?.seconds ?? 12)] }
  const inside = (name) => (manned(kind, name) ? crew : undefined), movesOf = (name) => (manned(kind, name) ? heads : moves)
  // What it does by itself.
  if (!ALWAYS.includes(kind)) {
    const [all, joints] = movesOf() ? await peopled(inside(), undefined, lit, movesOf()) : [lit], own = joints ? moving(all, joints) : { versions: all }
    if (times) {
      const reach = times * sizeOf(versions[0].model)
      for (const v of own.versions) { v.model = seenFromFar(v.model, reach); v.seen = v.size; v.size *= times }
    }
    variants.push({ name: title, folder: 'model', ...own, glow })
  }
  for (const [name, act] of Object.entries(ACTS[kind] ?? {})) variants.push({ name: modelOf({ kind, act: name }), folder: `model.${name}`, ...await doing(kind, act, ...('parked' in act ? [versions, moves] : [lit, movesOf(name)]), glow, inside(name)) })

  rmSync(dir, { recursive: true, force: true })
  mkdirSync(join(dir, 'texture'), { recursive: true })
  for (const v of variants) {
    mkdirSync(join(dir, v.folder))
    for (const [i, { model, paint, size, seen = size }] of v.versions.entries()) {
      const vertices = verticesOf(model), draws = model.pieces.length
      if (vertices > mostVertices(seen) || draws > mostDraws(seen)) throw new Error(`${v.name} LOD${i}: ${vertices} vertices in ${draws} draws are too many at ${(seen * 100).toFixed(1)}% of the screen`)
      const files = writeModel(model, `${v.name}_LOD${i}`, (uri) => {
        const tiny = paint === 'small' && !isPlain(uri), name = tiny ? uri.replace(/^OpenNOTAM_[^_]+_/, '$&SMALL_') : uri, theirs = crew.pictures.get(uri)
        pictures.set(name, { uri, ready: theirs ? (tiny ? theirs.small : theirs.full) : paint === 'small' || isPlain(uri) ? small.get(uri) : glass.get(uri) })
        return `../texture/${name}`
      }, v.moves)
      for (const [name, content] of Object.entries(files)) writeFileSync(join(dir, v.folder, name), content)
    }
    writeFileSync(join(dir, v.folder, 'model.cfg'), lines('[models]', `normal=${v.name}.xml`))
    writeFileSync(join(dir, v.folder, `${v.name}.xml`), lines('<?xml version="1.0" encoding="utf-8"?>', `<ModelInfo version="1.0" guid="{${guidOf(v.name)}}">`, '\t<LODS>',
      ...v.versions.map(({ size }, i) => `\t\t<LOD minSize="${(size * 100).toFixed(1)}" ModelFile="${v.name}_LOD${i}.gltf"/>`), '\t</LODS>', ...playing(v), '</ModelInfo>'))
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
  const moved = variants.some((v) => v.moves)
  writeFileSync(join(dir, 'sim.cfg'), lines('[VERSION]', 'Major=1', 'Minor=0', '', ...variants.flatMap(({ name, folder }, n) => [`[fltsim.${n}]`, `title=${name}`, `model="${folder.slice(6)}"`, 'texture=""', '']), '[General]', 'category=StaticObject', ...(glow.length || moved ? [`DistanceToNotAnimate=${glow.length ? 20_000 : moves.bends ? 1500 : 5000}`] : []), '', '[Surface]', '; On the ground, and not on the roof or the jetway above it.', 'IgnoreObjectsCollision=1'))
  return { name: title.replace('OpenNOTAM_', ''), versions: versions.map(({ model, size }) => `${(size * 100).toFixed(0)}%: ${verticesOf(model)}`).join('  '), triangles: trianglesOf(versions[0].model), lights: lights.length, acts: variants.map((v) => v.folder.slice(6)).filter(Boolean).join(' '), 'MB of pictures': Math.round((texels * 4) / 3 / 1e5) / 10 }
}

/** What moves it. By itself, from the moment the object is seen, each one from a moment of its own, or all of them with one clock, as they wait for one another. */
function playing({ name, moves, glow = [], clock }) {
  const guid = guidOf(`${name} ${WORK}`)
  const work = clock && moves ? [
    '\t\t<Component ID="Work">', `\t\t\t<Animation Name="${WORK}" Guid="{${guid}}" Length="100" Type="Sim" TypeParam="AutoPlay">`, '\t\t\t\t<Parameter>', `\t\t\t\t\t<Code>(E:SIMULATION TIME, second) ${clock} % ${clock} / 100 *</Code>`,
    '\t\t\t\t\t<Lag>0</Lag>', '\t\t\t\t\t<Wrap>TRUE</Wrap>', '\t\t\t\t</Parameter>', '\t\t\t</Animation>', '\t\t</Component>'] : []
  return [...(moves && !clock ? [`\t<Animation name="${WORK}" guid="${guid}" type="Standard" typeParam="AutoPlay,Random"/>`] : []), ...(work.length || glow.length ? ['\t<Behaviors>', ...work, ...glow, '\t</Behaviors>'] : [])]
}

// Each object in a thread of its own, as choosing its versions is a lot of work.
if (isMainThread) await main()
else parentPort.postMessage(await build(workerData))

async function main() {
  // Of the scripts here, and of the model itself, which has a stamp of its own. Next to the objects, where the package tool does not look.
  const NOTES = join(OBJECTS, '../made.json'), before = process.argv.includes('--changed') && existsSync(NOTES) ? JSON.parse(readFileSync(NOTES, 'utf8')) : {}, notes = {}
  const scripts = stampOf(['build-objects.mjs', 'acts.ts', 'cover.ts', 'crew.ts', 'hands.ts', 'lights.ts', 'lods.ts', 'looks.ts', 'mast.ts', 'moves.ts', 'pictures.ts', '../src/shared/notam/acts.ts'].map((file) => join('scripts', file)))
  const stampFor = (kind) => { const files = [TITLES[kind], ...whoIn(MODELS, kind).map(titleOf)].map((title) => join(MODELS, `${title}_STAMP.txt`)); return files.every(existsSync) ? [scripts, ...files.map((file) => readFileSync(file, 'utf8'))].join(' ') : undefined }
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
