// A make-believe fspackagetool, for computers without the MSFS SDK. It follows the documentation of the real one and is strict about it:
// any file it does not expect, or that is asked for and is not there, stops it. What it makes has the right names, but the simulator cannot use it.
// Usage: node src/sim/tool.mjs <project.xml>
import { cpSync, existsSync, mkdirSync, readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs'
import { basename, dirname, join, relative } from 'node:path'

const ROOT_FILES = ['ai.cfg', 'aircraft.cfg', 'cameras.cfg', 'cockpit.cfg', 'container.cfg', 'engines.cfg', 'flight_model.cfg', 'gameplay.cfg', 'sim.cfg', 'systems.cfg', 'target_performance.cfg', 'animations.xml', 'notice.txt']
const FOLDERS = ['animation', 'checklist', 'effects', 'localization', 'model', 'panel', 'rtc', 'sound', 'soundai', 'texture']
const CATEGORIES = ['Airplane', 'Boat', 'Helicopter', 'GroundVehicle', 'Animal', 'FlyingAnimal', 'Human', 'StaticObject', 'AircraftPilot', 'GroundVehiclePilot', 'Winch', 'Parachute']
const fail = (message) => { throw new Error(message) }
const real = (path) => path.replaceAll('\\', '/').replace(/\/$/, '')
const inside = (xml, tag) => [...xml.matchAll(new RegExp(`<${tag}(?:\\s[^>]*)?>([\\s\\S]*?)</${tag}>`, 'g'))].map((m) => m[1].trim())
/** Sections of a .cfg, each with its names and values. */
function readCfg(file) {
  const sections = {}
  let section
  for (const line of readFileSync(file, 'utf8').split(/\r?\n/).map((l) => l.replace(/;.*/, '').trim()).filter(Boolean)) {
    const head = /^\[(.+)\]$/.exec(line), pair = /^(\w+)\s*=\s*"?(.*?)"?$/.exec(line)
    if (head) section = sections[head[1].toLowerCase()] = {}
    else if (pair && section) section[pair[1].toLowerCase()] = pair[2]
    else fail(`${file}: what is "${line}"?`)
  }
  return sections
}

const LIGHT = { color: 'object', intensity: 'number', cone_angle: 'number', has_symmetry: 'boolean', flash_frequency: 'number', flash_duration: 'number', flash_phase: 'number', rotation_speed: 'number', day_night_cycle: 'boolean' }
/** The lights of a version, as text to compare them. Each must have all that the exporter of Asobo writes. */
function lightsIn(gltf, file) {
  const lights = gltf.nodes.filter((n) => n.extensions?.ASOBO_macro_light)
  if (lights.length && !gltf.extensionsUsed?.includes('ASOBO_macro_light')) fail(`${file} does not say that it has lights`)
  for (const { name, translation, rotation, extensions: { ASOBO_macro_light: light } } of lights) {
    for (const [key, type] of Object.entries(LIGHT)) if (typeof light[key] !== type) fail(`${file}: ${name} has no ${key}`)
    if (translation?.length !== 3 || Math.abs(Math.hypot(...rotation) - 1) > 1e-3 || light.color.length !== 3 || !(light.intensity > 0) || !(light.cone_angle > 0 && light.cone_angle <= 360)) fail(`${file}: ${name} shines nowhere`)
    if (light.flash_frequency && !(light.flash_duration > 0 && light.flash_duration < 60 / light.flash_frequency)) fail(`${file}: ${name} does not flash`)
  }
  return JSON.stringify(lights)
}

/** What moves in a version and for how long, as text to compare it. Every node must be in the scene once, or it would not be seen. */
function movesIn(gltf, file, name, numbers) {
  const seen = []
  for (const next = [...gltf.scenes[0].nodes]; next.length;) { const n = next.pop(); seen.push(n); next.push(...(gltf.nodes[n]?.children ?? [])) }
  if (new Set(seen).size !== seen.length || seen.some((n) => !gltf.nodes[n])) fail(`${file} has a part in two places, or one that is not there`)
  const { channels = [], samplers = [] } = gltf.animations?.find((a) => a.name === name) ?? fail(`${file} has no animation ${name}, and that stops it in the other versions`), ways = { rotation: 4, translation: 3, scale: 3 }
  const ends = new Set(channels.map(({ sampler, target: { node, path } }) => {
    const [input, output] = [samplers[sampler].input, samplers[sampler].output].map((i) => gltf.accessors[i]), times = numbers(samplers[sampler].input), values = numbers(samplers[sampler].output), wide = ways[path]
    if (!seen.includes(node) || !wide || output.count !== input.count || times[0] !== 0 || times.some((t, i) => i && t <= times[i - 1]) || input.max?.[0] !== times.at(-1)) fail(`${file}: ${name} moves something in a way that makes no sense`)
    for (let i = 0; i < input.count; i++) {
      const value = values.slice(i * wide, (i + 1) * wide)
      if (path === 'rotation' && Math.abs(Math.hypot(...value) - 1) > 1e-3) fail(`${file}: ${name} turns ${gltf.nodes[node].name} by nothing that is a turn`)
      if (path === 'scale' && Math.max(...value) - Math.min(...value) > 1e-3) fail(`${file}: ${name} squeezes ${gltf.nodes[node].name}, and the simulator does that wrong`)
    }
    return times.at(-1)
  }))
  if (ends.size !== 1) fail(`${file}: not all of ${name} ends at the same moment`)
  return JSON.stringify([...ends, ...channels.map(({ target: { node, path } }) => `${gltf.nodes[node].name} ${path}`)])
}

/** People are a skin over bones. How those are in the nodes is how the skin was made, as the simulator does not look at anything else. */
function skinsIn(gltf, file, numbers) {
  const parent = new Map(gltf.nodes.flatMap((n, i) => (n.children ?? []).map((c) => [c, i]))), up = (n) => (n === undefined ? [] : [n, ...up(parent.get(n))])
  const placeOf = (n) => up(n).reduce((sum, i) => sum.map((v, k) => v + (gltf.nodes[i].translation?.[k] ?? 0)), [0, 0, 0])
  for (const { name, skin, mesh } of gltf.nodes) {
    const worn = gltf.meshes?.[mesh]?.primitives.map((p) => p.attributes) ?? []
    if (skin === undefined) { if (worn.some((a) => 'JOINTS_0' in a || 'WEIGHTS_0' in a)) fail(`${file}: ${name} follows bones, and has none`); continue }
    const { joints, skeleton, inverseBindMatrices } = gltf.skins?.[skin] ?? fail(`${file}: ${name} has no skin ${skin}`), made = numbers(inverseBindMatrices), root = gltf.nodes.findIndex((n) => n.name === name)
    if (made.length !== joints.length * 16 || new Set(joints).size !== joints.length || joints.length > 256) fail(`${file}: the bones of ${name} are not right`)
    joints.forEach((n, i) => {
      if (up(n).some((o) => gltf.nodes[o].rotation || gltf.nodes[o].scale)) fail(`${file}: ${gltf.nodes[n].name} is turned at rest, and its skin would be too`)
      const own = made.slice(i * 16, i * 16 + 16), at = placeOf(n), right = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, ...at.map((v) => -v), 1]
      if (own.some((v, k) => Math.abs(v - right[k]) > 1e-3)) fail(`${file}: the skin was not made around ${gltf.nodes[n].name} where that is`)
      if (!up(n).includes(skeleton)) fail(`${file}: ${gltf.nodes[n].name} is not under ${gltf.nodes[skeleton]?.name}`)
    })
    if (!up(root).includes(skeleton)) fail(`${file}: ${name} is not with its bones, and would vanish at the edge of the screen`)
    for (const a of worn) {
      const which = numbers(a.JOINTS_0), share = numbers(a.WEIGHTS_0), count = gltf.accessors[a.POSITION].count
      if (which.length !== count * 4 || share.length !== count * 4 || gltf.accessors[a.JOINTS_0].componentType !== 5121 || which.some((j) => j >= joints.length)) fail(`${file}: ${name} follows bones that are not there`)
      for (let i = 0; i < count; i++) if (Math.abs(share.slice(i * 4, i * 4 + 4).reduce((x, y) => x + y) - 1) > 1e-3) fail(`${file}: a point of ${name} does not follow its bones as a whole`)
    }
  }
}

const titles = new Set(), guids = new Set()
function simObject(dir, to) {
  for (const { name, ...entry } of readdirSync(dir, { withFileTypes: true }).map((e) => ({ name: e.name.toLowerCase(), folder: e.isDirectory() }))) {
    if (entry.folder ? !FOLDERS.includes(name.split('.')[0]) : !ROOT_FILES.includes(name)) fail(`${dir} has ${name}, which is not part of a SimObject`)
  }
  const sim = readCfg(join(dir, 'sim.cfg')), asked = new Set()
  if (!CATEGORIES.includes(sim.general?.category)) fail(`${dir}: there is no category ${sim.general?.category}`)
  if (!sim['fltsim.0']) fail(`${dir} has no [fltsim.0]`)
  for (let n = 0; sim[`fltsim.${n}`]; n++) {
    const { title, model = '', texture = '' } = sim[`fltsim.${n}`], models = join(dir, model ? `model.${model}` : 'model'), textures = join(dir, texture ? `texture.${texture}` : 'texture')
    if (!title || titles.has(title)) fail(`${dir}: the title "${title}" is missing or used twice`)
    titles.add(title)
    const main = readCfg(join(models, 'model.cfg')).models?.normal ?? fail(`${models} has no model`), xml = readFileSync(join(models, main), 'utf8')
    asked.add(join(models, 'model.cfg')).add(join(models, main))
    const guid = /<ModelInfo version="1\.0" guid="(\{[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\})">/.exec(xml)?.[1]
    if (!guid || guids.has(guid)) fail(`${main}: its GUID is wrong or used twice`)
    guids.add(guid)
    const lods = [...xml.matchAll(/<LOD minSize="([\d.]+)" ModelFile="([^"]+)"\/>/g)].map((m) => ({ size: Number(m[1]), file: join(models, m[2]) }))
    if (!lods.length) fail(`${main} has no LOD`)
    // Either it runs by itself, or what it shows is worked out all the time from a value of the simulator.
    const animation = /<Animation\b([^>]*?)\/?>/.exec(xml)?.[1], given = Object.fromEntries([...(animation ?? '').matchAll(/(\w+)="([^"]*)"/g)].map((m) => [m[1][0].toLowerCase() + m[1].slice(1), m[2]])), clock = given.type === 'Sim' && /<Component ID="Work">\s*<Animation [^>]*[^/]>\s*<Parameter>\s*<Code>\(E:SIMULATION TIME, second\) ([\d.]+) % \1 \/ 100 \*<\/Code>\s*<Lag>0<\/Lag>\s*<Wrap>TRUE<\/Wrap>\s*<\/Parameter>\s*<\/Animation>\s*<\/Component>/.exec(xml)?.[1]
    if (animation) {
      if (given.type === 'Sim') given.guid = /^\{(.*)\}$/.exec(given.guid)?.[1]
      if (!/^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$/.test(given.guid) || guids.has(given.guid)) fail(`${main}: the GUID of its animation is wrong or used twice`)
      if (given.type === 'Sim' ? !clock || given.length !== '100' || !/<Behaviors>[\s\S]*<Animation /.test(xml) : given.type !== 'Standard') fail(`${main}: nothing says how far its animation is`)
      if (given.typeParam?.split(',').some((w) => !['AutoPlay', 'Random'].includes(w)) || !given.typeParam.includes('AutoPlay')) fail(`${main}: nothing starts its animation`)
      guids.add(given.guid)
    }
    let shining, moving
    lods.forEach(({ size, file }, i) => {
      if (i && size >= lods[i - 1].size) fail(`${main}: LOD${i} is not for a smaller size than the one before`)
      const gltf = JSON.parse(readFileSync(file, 'utf8')), bin = join(dirname(file), gltf.buffers[0].uri)
      asked.add(file).add(bin)
      if (statSync(bin).size !== gltf.buffers[0].byteLength) fail(`${bin} does not have the size it should`)
      const lights = lightsIn(gltf, file)
      if (lights !== (shining ??= lights)) fail(`${file} does not have the same lights as the first version, and they would appear out of nothing`)
      const bytes = gltf.animations && readFileSync(bin), numbers = (n) => { const { bufferView, count, type, componentType } = gltf.accessors[n], from = gltf.bufferViews[bufferView].byteOffset; return Array.from({ length: count * { SCALAR: 1, VEC3: 3, VEC4: 4, MAT4: 16 }[type] }, (_, k) => (componentType === 5121 ? bytes[from + k] : bytes.readFloatLE(from + k * 4))) }
      if (!animation !== !gltf.animations) fail(`${file} ${animation ? 'does not move' : 'moves'}, and ${main} says something else`)
      const moves = animation && movesIn(gltf, file, given.name, numbers)
      if (animation) skinsIn(gltf, file, numbers)
      if (clock && Math.abs(JSON.parse(moves)[0] - clock) > 1e-3) fail(`${file} moves for ${JSON.parse(moves)[0]} s, and its clock has ${clock}`)
      if (moves !== (moving ??= moves)) fail(`${file} does not move like the first version`)
      if (!i) for (const [, node] of xml.matchAll(/<Component ID="\w+" Node="(\w+)">/g)) if (!gltf.nodes.some((n) => n.name === node && n.mesh !== undefined)) fail(`${main} wants to change ${node}, and ${file} has no such piece`)
      for (const { bufferView, count, componentType, type } of gltf.accessors) {
        const bytes = count * { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 }[type] * { 5121: 1, 5123: 2, 5125: 4, 5126: 4 }[componentType], view = gltf.bufferViews[bufferView]
        if (!(bytes <= view.byteLength) || view.byteOffset + view.byteLength > gltf.buffers[0].byteLength) fail(`${file} points outside of its numbers`)
      }
      for (const { uri } of gltf.images ?? []) {
        const picture = join(textures, basename(uri)), head = existsSync(picture) ? readFileSync(picture).subarray(0, 24) : fail(`${file} asks for ${uri}, and it is not there`), [width, height] = [head.readUInt32BE(16), head.readUInt32BE(20)]
        if (Math.min(width, height) < 8 || width % 4 || height % 4) fail(`${picture} is ${width} by ${height}, and the sides must be multiples of 4, from 8 on`)
        asked.add(picture)
      }
    })
  }
  const extra = readdirSync(dir, { recursive: true, withFileTypes: true }).filter((e) => e.isFile()).map((e) => join(e.parentPath, e.name)).filter((f) => f !== join(dir, 'sim.cfg') && !asked.has(f))
  if (extra.length) fail(`Nothing asks for ${extra.join(', ')}`)
  cpSync(dir, to, { recursive: true, filter: (from) => !from.endsWith('.png') })
  for (const file of asked) if (file.endsWith('.png')) { const made = join(to, relative(dir, file)).replace(/\.png$/, '.PNG.DDS'); mkdirSync(dirname(made), { recursive: true }); writeFileSync(made, '') }
}

const project = process.argv[2], home = dirname(project), xml = readFileSync(project, 'utf8')
for (const definition of inside(xml, 'Package')) {
  const name = basename(real(definition), '.xml'), text = readFileSync(join(home, real(definition)), 'utf8'), out = join(home, inside(xml, 'OutputDirectory')[0], /FolderName="(.+?)"/.exec(xml)[1], name)
  const groups = inside(text, 'AssetGroup').map((group) => Object.fromEntries(['Type', 'AssetDir', 'OutputDir'].map((tag) => [tag, real(inside(group, tag)[0])])))
  for (const { Type, AssetDir, OutputDir } of groups) {
    const from = join(home, AssetDir), to = join(out, OutputDir)
    if (!existsSync(from)) fail(`There is no ${AssetDir}`)
    if (Type === 'Copy') cpSync(from, to, { recursive: true })
    else if (Type === 'SimObject') simObject(from, to)
    else if (Type === 'SPB') { mkdirSync(to, { recursive: true }); for (const file of readdirSync(from)) writeFileSync(join(to, file.replace(/\.xml$/, '.spb')), '') }
    else fail(`What is a ${Type}?`)
  }
  const content = readdirSync(out, { recursive: true, withFileTypes: true }).filter((e) => e.isFile()).map((e) => relative(out, join(e.parentPath, e.name)).replaceAll('\\', '/'))
  writeFileSync(join(out, 'layout.json'), JSON.stringify({ content: content.map((path) => ({ path, size: statSync(join(out, path)).size })) }))
  writeFileSync(join(out, 'manifest.json'), JSON.stringify({ title: inside(text, 'Title')[0], content_type: inside(text, 'ContentType')[0], package_version: /<AssetPackage Version="(\d+\.\d+\.\d+)">/.exec(text)?.[1] ?? fail('The package has no version, or not one of three numbers') }))
  console.log(`${name}: ${groups.length} groups, ${titles.size} objects, ${content.length} files`)
}
