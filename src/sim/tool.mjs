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
    lods.forEach(({ size, file }, i) => {
      if (i && size >= lods[i - 1].size) fail(`${main}: LOD${i} is not for a smaller size than the one before`)
      const gltf = JSON.parse(readFileSync(file, 'utf8')), bin = join(dirname(file), gltf.buffers[0].uri)
      asked.add(file).add(bin)
      if (statSync(bin).size !== gltf.buffers[0].byteLength) fail(`${bin} does not have the size it should`)
      for (const { bufferView, count, componentType, type } of gltf.accessors) {
        const bytes = count * { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 }[type] * { 5121: 1, 5123: 2, 5125: 4, 5126: 4 }[componentType], view = gltf.bufferViews[bufferView]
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
  writeFileSync(join(out, 'manifest.json'), JSON.stringify({ title: inside(text, 'Title')[0], content_type: inside(text, 'ContentType')[0] }))
  console.log(`${name}: ${groups.length} groups, ${titles.size} objects, ${content.length} files`)
}
