// The lights of each object: what shines, where, in which colour and at which pace. The simulator turns them on and makes them flash by itself.
import type { Lamp } from './lamps.ts'
import { compact, type Model } from './lods.ts'

/** When the glass of a lamp is lit: from one second to another, over and over. `fade`: the seconds it takes to come on, and to go off. */
export interface Glow { every: number; on: [number, number][]; fade?: number }
/**
 * `pace`: times a minute, and seconds on each time. Without `cone`, in degrees, it shines all around, and `down` is how much it leans to the ground.
 * `glow`: when its glass does more than that. `sweeps`: it turns with its mirror (`spinner` in models/moves.py) and never goes off: it is seen to flash as it comes round.
 */
interface Kind { colour: number[]; power: number; cone?: number; down?: number; pace?: [number, number]; glow?: Glow; night?: boolean; sweeps?: boolean }
export interface Light extends Kind { joint?: string; at: number[]; top: number; back: boolean; wait: number; lamps: (Lamp & { glow?: Glow })[] }

const AMBER = [1, 0.45, 0.04], RED = [1, 0.04, 0.02], WHITE = [1, 0.93, 0.82], COLD = [0.93, 0.97, 1], WARM = [1, 0.9, 0.68]
const TOGETHER = 0.25 // lamps closer than this, in metres, make a single light
const TURNING = 75 // turns a minute, as in models/moves.py

/** What each lamp gives. Those that are not here (tail lamps, indicators, a screen) only glow. */
function kindOf(object: string, { part, finish, joint }: Lamp): Kind | undefined {
  // Warning lamps flash from 60 to 75 times a minute, each kind of object at its own pace. ICAO asks 60 to 90 of vehicles, and roads 55 to 75.
  const often = 60 + 3 * ([...object].reduce((sum, c) => (sum * 13 + c.charCodeAt(0)) % 1009, 0) % 6), pace: [number, number] = [often, 0.3]
  const shines = finish === 'lamp_beacon' ? AMBER : finish === 'lamp_red' ? RED : undefined // red is for whoever comes to help
  // On machines they work as the real ones do. A mirror that turns, or LEDs that light up one after the other, throw a beam all around.
  if (joint?.startsWith('spin') && shines) return { colour: shines, power: 200, cone: 85, down: 6, pace: [TURNING, 0.25], sweeps: true }
  // A flash tube goes off twice, too fast to count.
  if (part.startsWith('strobe') && shines) return { colour: shines, power: 110, pace: [often, 0.22], glow: { every: 60 / often, on: [[0, 0.07], [0.15, 0.22]] } }
  // One half does so, and then the other.
  const half = /^(led|bar)_([ab])/.exec(part)
  if (half) { const start = half[2] === 'a' ? 0 : 30 / TURNING; return { colour: AMBER, power: 80, pace: [TURNING, 0.22], glow: { every: 60 / TURNING, on: [[start, start + 0.07], [start + 0.15, start + 0.22]] } } }
  // The closed-runway X of the FAA (L-893): 2.5 s on and 2.5 s off, all of its lamps at once. They look at who is coming down to land.
  if (finish === 'lamp_warm') return { colour: WARM, power: 250, cone: 70, down: -3, pace: [12, 2.5], glow: { every: 5, on: [[0, 2.5]], fade: 0.25 } }
  if (object === 'arrow-board' && finish === 'lamp_beacon') return { colour: AMBER, power: 40, cone: 120, pace: [30, 1] }
  if (finish === 'lamp_beacon') return { colour: AMBER, power: ['cone', 'traffic-drum', 'fence'].includes(object) ? 20 : 80, pace }
  // On a barricade or a barrier. Over something tall they stay on all night.
  if (finish === 'lamp_red') return object.startsWith('barri') ? { colour: RED, power: 20, pace } : { colour: RED, power: 30, night: true }
  // A cone with its lamp inside is red from top to bottom.
  if (finish === 'lamp_cone') return { colour: RED, power: 12, night: true }
  if (part === 'bulbs' || part === 'heads') return { colour: WHITE, power: 300, cone: 70, down: 5, night: true }
  if (finish === 'lamp_led') return { colour: COLD, power: 1500, cone: 120, down: 24, night: true }
  if (part.endsWith('_lens')) return { colour: WHITE, power: 200, cone: 100, down: 25, night: true }
}

const middle = (boxes: { low: number[]; high: number[] }[]) => [0, 1, 2].map((k) => (Math.min(...boxes.map((b) => b.low[k])) + Math.max(...boxes.map((b) => b.high[k]))) / 2)

export function lightsOf(object: string, lamps: Lamp[]): Light[] {
  const lights: Light[] = []
  for (const lamp of lamps) {
    const kind = kindOf(object, lamp), at = middle([lamp])
    if (!kind) continue
    const near = lights.find((l) => l.colour === kind.colour && l.power === kind.power && l.joint === lamp.joint && Math.hypot(...l.at.map((v, k) => v - at[k])) < TOGETHER)
    if (near) { near.lamps.push({ ...lamp, glow: kind.glow }); near.at = middle(near.lamps); near.top = Math.max(near.top, lamp.high[1]) }
    // Each lamp is on the side it looks to. What goes round looks ahead first.
    else lights.push({ ...kind, joint: lamp.joint, at, top: lamp.high[1], back: !kind.sweeps && at[2] < 0, wait: 0, lamps: [{ ...lamp, glow: kind.glow }] })
  }
  // Two or more on a vehicle or a barrier take turns.
  lights.filter((l) => l.pace && l.pace[1] < 1 && !l.glow && !l.sweeps).forEach((l, i) => { l.wait = i % 2 ? 30 / l.pace![0] : 0 })
  for (const l of lights) {
    const starts = [...new Set(l.lamps.flatMap((o) => (o.glow ? [o.glow.on[0][0]] : [])))]
    // Where both halves are in one place, its light is on with each of them.
    if (starts.length > 1) l.pace = [l.pace![0] * starts.length, l.pace![1]]
    else if (starts.length) [l.wait] = starts
    if (l.pace) for (const o of l.lamps) o.glow ??= { every: 60 / l.pace[0], on: [[l.wait, l.wait + l.pace[1]]] }
  }
  return lights
}

/** The same model with its lights. MSFS asks for the same ones in every version. */
export function withLights(model: Model, lights: Light[]): Model {
  const { nodes, scenes, extensionsUsed = [] } = model.gltf, number = (v: number) => Math.round(v * 1e4) / 1e4
  const made = lights.map(({ colour, power, joint, cone = 360, down = 0, pace, night = false, sweeps, wait, at, top, back }, i) => {
    // Asobo's exporter has them shine towards their own +Z. All around is the same as down.
    const [times, on] = (!sweeps && pace) || [0, 0], round = cone === 360, turn = ((round ? 90 : back ? 180 - down : down) * Math.PI) / 180
    // In front of the glass, or over it, as the glass and the lamp are solid and would hide it.
    const place = round ? [at[0], top + 0.03, at[2]] : [at[0], at[1] - 0.08 * Math.sin(turn), at[2] + 0.08 * Math.cos(turn)]
    return {
      name: `light_${i}`, ...(joint && { joint }), translation: place.map(number), rotation: [Math.sin(turn / 2), 0, 0, Math.cos(turn / 2)].map(number),
      extensions: {
        ASOBO_unique_id: { id: `light_${i}` },
        ASOBO_macro_light: { color: colour, intensity: power, cone_angle: cone, has_symmetry: false, flash_frequency: times, flash_duration: on, flash_phase: number(wait), rotation_speed: 0, day_night_cycle: night },
      },
    }
  })
  return made.length ? { ...model, gltf: { ...model.gltf, nodes: [...nodes, ...made], scenes: scenes.map((s) => ({ ...s, nodes: [...s.nodes, ...made.map((_, i) => nodes.length + i)] })), extensionsUsed: [...new Set([...extensionsUsed, 'ASOBO_unique_id', 'ASOBO_macro_light'])] } } : model
}

/** Lamps that flash at the same moment and go with the same part of the object are one piece, `flash_0`, `flash_1`... */
export interface Turn { name: string; glow: Glow; joint?: string }
const alike = (a: Glow | undefined, b: Glow | undefined) => JSON.stringify(a) === JSON.stringify(b)
export const turnsOf = (lights: Light[]): Turn[] => {
  const turns: Turn[] = []
  for (const { pace, sweeps, joint, lamps } of lights) for (const { glow } of pace && !sweeps ? lamps : []) if (glow && !turns.some((t) => t.joint === joint && alike(t.glow, glow))) turns.push({ name: `flash_${turns.length}`, glow, joint })
  return turns
}
/** For the simplest versions: all the lamps of a part at once. */
export const atOnce = (turns: Turn[]) => turns.filter((t, i) => turns.findIndex((o) => o.joint === t.joint) === i)
/** The same lights for the simplest versions, where no mirror turns: there a lamp flashes as it does when seen from afar. `holds` says what carries a joint. */
export const fromAfar = (lights: Light[], holds: (joint?: string) => string | undefined): Light[] => lights.map((l) => (l.sweeps ? { ...l, sweeps: false, joint: holds(l.joint) } : l))

/** The same model with the glass of the lamps that flash in pieces of their own. `glows` says if the paint shines at a place of the picture of a material. */
export function apart(model: Model, lights: Light[], glows: (material: number, u: number, v: number) => boolean, slack: number, turns = turnsOf(lights)): Model {
  const gltf = { ...model.gltf, nodes: [...model.gltf.nodes], scenes: model.gltf.scenes.map((s) => ({ ...s, nodes: [...s.nodes] })) }, pieces: Model['pieces'] = [], made = new Map<Turn, number>()
  const nodeOf = (turn: Turn, from: number) => {
    if (!made.has(turn)) {
      made.set(turn, gltf.nodes.length)
      gltf.nodes.push({ ...gltf.nodes[from], name: turn.name, extensions: { ASOBO_unique_id: { id: turn.name } } })
      gltf.scenes[0].nodes.push(gltf.nodes.length - 1)
    }
    return made.get(turn)!
  }
  for (const piece of model.pieces) {
    const { POSITION: p, TEXCOORD_0: uv } = piece.attributes, parts = new Map<Turn | undefined, number[]>(), { joint } = model.gltf.nodes[piece.node]
    for (let t = 0; t < piece.indices.length; t += 3) {
      const corners = piece.indices.subarray(t, t + 3), mean = (values: ArrayLike<number>, width: number, k: number) => corners.reduce((sum, i) => sum + values[i * width + k], 0) / 3, at = [0, 1, 2].map((k) => mean(p, 3, k))
      let turn: Turn | undefined, near = Infinity
      for (const { pace, sweeps, lamps, joint: on } of lights) if (pace && !sweeps && on === joint) for (const { low, high, glow } of lamps) {
        if (!at.every((v, k) => v > low[k] - slack && v < high[k] + slack)) continue
        // Two halves of a lamp are close together, so it is the one whose middle is nearest.
        const far = Math.hypot(...at.map((v, k) => v - (low[k] + high[k]) / 2))
        if (far < near) { near = far; turn = turns.find((t) => t.joint === joint && alike(t.glow, glow)) ?? turns.find((t) => t.joint === joint) }
      }
      if (turn && !glows(piece.material, mean(uv, 2, 0), mean(uv, 2, 1))) turn = undefined
      if (!parts.has(turn)) parts.set(turn, [])
      parts.get(turn)!.push(...corners)
    }
    for (const [turn, indices] of parts) pieces.push(compact({ ...piece, node: turn ? nodeOf(turn, piece.node) : piece.node, indices: Uint32Array.from(indices) }))
  }
  return { gltf, pieces }
}

/**
 * Up close a mirror turns in the lamp and nothing in it flashes, but the simulator looks in the first version for every piece that glows at times.
 * So that one has a speck of each, too small to see, in the middle of the lamp. `afar` are the lights of the simplest versions.
 */
export function withSpecks(model: Model, afar: Light[], glows: (material: number, u: number, v: number) => boolean): Model {
  const missing = turnsOf(afar).filter((t) => !model.gltf.nodes.some((n) => n.name === t.name))
  if (!missing.length) return model
  const gltf = { ...model.gltf, nodes: [...model.gltf.nodes], scenes: model.gltf.scenes.map((s) => ({ ...s, nodes: [...s.nodes] })) }, pieces = [...model.pieces]
  for (const { name, joint, glow } of missing) {
    const lamp = afar.filter((l) => l.joint === joint).flatMap((l) => l.lamps).find((l) => alike(l.glow, glow))!, middle = lamp.low.map((v, k) => (v + lamp.high[k]) / 2)
    let corners: number[] | undefined, piece: Model['pieces'][number] | undefined, near = Infinity
    for (const from of model.pieces) {
      const { POSITION: p, TEXCOORD_0: uv } = from.attributes
      for (let t = 0; t < from.indices.length; t += 3) {
        const three = [...from.indices.subarray(t, t + 3)], mean = (values: ArrayLike<number>, width: number, k: number) => three.reduce((sum, i) => sum + values[i * width + k], 0) / 3
        const far = Math.hypot(...middle.map((v, k) => mean(p, 3, k) - v))
        if (far < near && glows(from.material, mean(uv, 2, 0), mean(uv, 2, 1))) { near = far; corners = three; piece = from }
      }
    }
    const holder = model.pieces.find((p) => model.gltf.nodes[p.node].joint === joint)
    if (!corners || !piece || !holder) throw new Error(`Nothing shines where ${name} should be`)
    const speck = compact({ ...piece, node: gltf.nodes.length, indices: Uint32Array.from(corners) }), at = speck.attributes.POSITION = Float32Array.from(speck.attributes.POSITION), count = at.length / 3
    const size = Math.max(...[0, 1, 2].map((k) => { const all = Array.from({ length: count }, (_, i) => at[i * 3 + k]); return Math.max(...all) - Math.min(...all) })), centre = [0, 1, 2].map((k) => Array.from({ length: count }, (_, i) => at[i * 3 + k]).reduce((a, b) => a + b) / count)
    for (let i = 0; i < at.length; i++) at[i] = middle[i % 3] + (at[i] - centre[i % 3]) * (0.001 / size)
    gltf.scenes[0].nodes.push(gltf.nodes.length)
    gltf.nodes.push({ ...gltf.nodes[holder.node], name, extensions: { ASOBO_unique_id: { id: name } } })
    pieces.push(speck)
  }
  return { gltf, pieces }
}

/**
 * Makes each of those pieces glow only when its light is on. The lights count from the moment the object appears,
 * so this does too: it keeps when it was first asked, and wants an answer at any distance (DistanceToNotAnimate in sim.cfg).
 * It goes inside of the Behaviors of the model.
 */
export function glowOf(turns: Turn[]): string[] {
  const number = (v: number) => String(Number(v.toFixed(4)))
  return turns.flatMap(({ name, glow: { every, on, fade } }, i) => {
    const now = '(E:SIMULATION TIME, second)'
    // Many digits, or glass and light would drift apart within an hour.
    const time = `(O:Since) 0 == if{ ${now} (>O:Since) } ${now} (O:Since) - ${Number(every.toFixed(8))} % sp0`
    const lit = on.map(([from, to]) => (fade ? `l0 ${number(from)} - ${fade} / 0 max 1 min ${number(to + fade)} l0 - ${fade} / 0 max 1 min *` : from ? `l0 ${number(from)} >= l0 ${number(to)} < and` : `l0 ${number(to)} <`))
    const code = `${time} ${lit.join(' ')}${' or'.repeat(lit.length - 1)}`
    return [`\t\t<Component ID="Flash_${i}" Node="${name}">`, '\t\t\t<EmissiveFactor>', '\t\t\t\t<Parameter>', `\t\t\t\t\t<Code>${code.replaceAll('<', '&lt;').replaceAll('>', '&gt;')}</Code>`, '\t\t\t\t</Parameter>', '\t\t\t</EmissiveFactor>', '\t\t</Component>']
  })
}
