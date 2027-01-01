// The lights of each object: what shines, where, in which colour and at which pace. The simulator turns them on and makes them flash by itself.
import type { Lamp } from './lamps.ts'
import { compact, type Model } from './lods.ts'

/** `pace`: times a minute, and seconds on each time. Without `cone`, in degrees, it shines all around, and `down` is how much it leans to the ground. */
interface Kind { colour: number[]; power: number; cone?: number; down?: number; pace?: [number, number]; night?: boolean }
export interface Light extends Kind { joint?: string; at: number[]; top: number; back: boolean; wait: number; lamps: Lamp[] }

const AMBER = [1, 0.45, 0.04], RED = [1, 0.04, 0.02], WHITE = [1, 0.93, 0.82], COLD = [0.93, 0.97, 1], WARM = [1, 0.9, 0.68]
const TOGETHER = 0.25 // lamps closer than this, in metres, make a single light

/** What each lamp gives. Those that are not here (tail lamps, indicators, a screen) only glow. */
function kindOf(object: string, { part, finish }: Lamp): Kind | undefined {
  // Warning lamps flash from 60 to 75 times a minute, each kind of object at its own pace. ICAO asks 60 to 90 of vehicles, and roads 55 to 75.
  const pace: [number, number] = [60 + 3 * ([...object].reduce((sum, c) => (sum * 13 + c.charCodeAt(0)) % 1009, 0) % 6), 0.3]
  // The closed-runway X of the FAA (L-893): 2.5 s on and 2.5 s off, all of its lamps at once. They look at who is coming down to land.
  if (finish === 'lamp_warm') return { colour: WARM, power: 250, cone: 70, down: -3, pace: [12, 2.5] }
  if (object === 'arrow-board' && finish === 'lamp_beacon') return { colour: AMBER, power: 40, cone: 120, pace: [30, 1] }
  if (finish === 'lamp_beacon') return { colour: AMBER, power: ['cone', 'traffic-drum', 'fence'].includes(object) ? 20 : 80, pace }
  // On a barricade or a barrier. Over something tall they stay on all night.
  if (finish === 'lamp_red') return object.startsWith('barri') ? { colour: RED, power: 20, pace } : { colour: RED, power: 30, night: true }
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
    if (near) { near.lamps.push(lamp); near.at = middle(near.lamps); near.top = Math.max(near.top, lamp.high[1]) }
    // Each lamp is on the side it looks to.
    else lights.push({ ...kind, joint: lamp.joint, at, top: lamp.high[1], back: at[2] < 0, wait: 0, lamps: [lamp] })
  }
  // Two or more on a vehicle or a barrier take turns.
  lights.filter((l) => l.pace && l.pace[1] < 1).forEach((l, i) => { l.wait = i % 2 ? 30 / l.pace![0] : 0 })
  return lights
}

/** The same model with its lights. MSFS asks for the same ones in every version. */
export function withLights(model: Model, lights: Light[]): Model {
  const { nodes, scenes, extensionsUsed = [] } = model.gltf, number = (v: number) => Math.round(v * 1e4) / 1e4
  const made = lights.map(({ colour, power, joint, cone = 360, down = 0, pace = [0, 0], night = false, wait, at, top, back }, i) => {
    // Asobo's exporter has them shine towards their own +Z. All around is the same as down.
    const round = cone === 360, turn = ((round ? 90 : back ? 180 - down : down) * Math.PI) / 180
    // In front of the glass, or over it, as the glass and the lamp are solid and would hide it.
    const place = round ? [at[0], top + 0.03, at[2]] : [at[0], at[1] - 0.08 * Math.sin(turn), at[2] + 0.08 * Math.cos(turn)]
    return {
      name: `light_${i}`, ...(joint && { joint }), translation: place.map(number), rotation: [Math.sin(turn / 2), 0, 0, Math.cos(turn / 2)].map(number),
      extensions: {
        ASOBO_unique_id: { id: `light_${i}` },
        ASOBO_macro_light: { color: colour, intensity: power, cone_angle: cone, has_symmetry: false, flash_frequency: pace[0], flash_duration: pace[1], flash_phase: number(wait), rotation_speed: 0, day_night_cycle: night },
      },
    }
  })
  return made.length ? { ...model, gltf: { ...model.gltf, nodes: [...nodes, ...made], scenes: scenes.map((s) => ({ ...s, nodes: [...s.nodes, ...made.map((_, i) => nodes.length + i)] })), extensionsUsed: [...new Set([...extensionsUsed, 'ASOBO_unique_id', 'ASOBO_macro_light'])] } } : model
}

/** Lamps that flash at the same moment and go with the same part of the object are one piece, `flash_0`, `flash_1`... */
export interface Turn { name: string; wait: number; joint?: string }
export const turnsOf = (lights: Light[]): Turn[] => lights.filter((l, i) => l.pace && lights.findIndex((o) => o.pace && o.wait === l.wait && o.joint === l.joint) === i).map(({ wait, joint }, i) => ({ name: `flash_${i}`, wait, joint }))
/** For the simplest versions: all the lamps of a part at once. */
export const atOnce = (turns: Turn[]) => turns.filter((t, i) => turns.findIndex((o) => o.joint === t.joint) === i)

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
      const light = lights.find((l) => l.pace && l.joint === joint && l.lamps.some(({ low, high }) => at.every((v, k) => v > low[k] - slack && v < high[k] + slack)))
      const turn = light && glows(piece.material, mean(uv, 2, 0), mean(uv, 2, 1)) ? turns.find((t) => t.joint === joint && t.wait === light.wait) ?? turns.find((t) => t.joint === joint) : undefined
      if (!parts.has(turn)) parts.set(turn, [])
      parts.get(turn)!.push(...corners)
    }
    for (const [turn, indices] of parts) pieces.push(compact({ ...piece, node: turn ? nodeOf(turn, piece.node) : piece.node, indices: Uint32Array.from(indices) }))
  }
  return { gltf, pieces }
}

/**
 * Makes each of those pieces glow only when its light is on. The lights count from the moment the object appears,
 * so this does too: it keeps when it was first asked, and wants an answer at any distance (DistanceToNotAnimate in sim.cfg).
 */
export function glowOf(lights: Light[]): string[] {
  const turns = turnsOf(lights)
  return turns.length ? ['\t<Behaviors>', ...turns.flatMap(({ name, wait }, i) => {
    const [times, on] = lights.find((l) => l.pace && l.wait === wait)!.pace!, every = 60 / times, now = '(E:SIMULATION TIME, second)'
    // Many digits, or glass and light would drift apart within an hour.
    const code = `(O:Since) 0 == if{ ${now} (>O:Since) } ${now} (O:Since) - ${Number((every - wait).toFixed(4))} + ${Number(every.toFixed(8))} % ${on} <`
    return [`\t\t<Component ID="Flash_${i}" Node="${name}">`, '\t\t\t<EmissiveFactor>', '\t\t\t\t<Parameter>', `\t\t\t\t\t<Code>${code.replaceAll('<', '&lt;').replaceAll('>', '&gt;')}</Code>`, '\t\t\t\t</Parameter>', '\t\t\t</EmissiveFactor>', '\t\t</Component>']
  }), '\t</Behaviors>'] : []
}
