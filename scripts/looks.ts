// Tiny pictures of a model from every side, only with the colours of its paint, to tell which simpler version looks most like it.
import type { Model } from './lods.ts'

export interface Picture { data: Uint8Array; width: number; channels: number }
/** The picture of colours of each material, in order. Without one it is grey. */
export type Paint = (Picture | undefined)[]
/** What is seen: for each pixel, the colour, the material (-1 where nothing is), and the place in its picture. */
export interface Look { colours: Uint8Array; material: Int8Array; from: Int32Array }

const WAYS: [number, number][] = [[20, 12], [65, 12], [110, 12], [155, 12], [200, 12], [245, 12], [290, 12], [335, 12], [30, 70]]
const VIEWS = WAYS.map(([turn, up]) => [turn, up].map((degrees) => (degrees * Math.PI) / 180)).map(([turn, up]) => {
  const to = [Math.sin(turn) * Math.cos(up), Math.sin(up), Math.cos(turn) * Math.cos(up)], right = [Math.cos(turn), 0, -Math.sin(turn)]
  return { to, right, top: [to[1] * right[2] - to[2] * right[1], to[2] * right[0] - to[0] * right[2], to[0] * right[1] - to[1] * right[0]] }
})

/** The ball around a model. Versions are looked at from the same places, so give them the one of the original. */
export function ballOf(model: Model) {
  const min = [Infinity, Infinity, Infinity], max = [-Infinity, -Infinity, -Infinity]
  for (const { attributes } of model.pieces) attributes.POSITION.forEach((v: number, i: number) => { min[i % 3] = Math.min(min[i % 3], v); max[i % 3] = Math.max(max[i % 3], v) })
  return { centre: min.map((v, i) => (v + max[i]) / 2), radius: Math.hypot(...min.map((v, i) => max[i] - v)) / 2 }
}

export function look(model: Model, paint: Paint, { centre, radius }: ReturnType<typeof ballOf>, size = 96): Look {
  const all = VIEWS.length * size * size, colours = new Uint8Array(all * 3).fill(128), material = new Int8Array(all).fill(-1), from = new Int32Array(all), near = new Float32Array(all).fill(-Infinity)
  VIEWS.forEach(({ to, right, top }, v) => {
    for (const { attributes: { POSITION: p, TEXCOORD_0: uv }, indices, material: m } of model.pieces) {
      const picture = paint[m], count = p.length / 3, x = new Float32Array(count), y = new Float32Array(count), z = new Float32Array(count)
      for (let i = 0; i < count; i++) {
        const a = p[i * 3] - centre[0], b = p[i * 3 + 1] - centre[1], c = p[i * 3 + 2] - centre[2]
        x[i] = ((a * right[0] + b * right[1] + c * right[2]) / radius + 1) * size / 2
        y[i] = (1 - (a * top[0] + b * top[1] + c * top[2]) / radius) * size / 2
        z[i] = a * to[0] + b * to[1] + c * to[2]
      }
      for (let t = 0; t < indices.length; t += 3) {
        const a = indices[t], b = indices[t + 1], c = indices[t + 2], area = (x[b] - x[a]) * (y[c] - y[a]) - (x[c] - x[a]) * (y[b] - y[a])
        // The simulator does not draw the back of a triangle either. Down is positive here, so the front has a negative area.
        if (area >= 0) continue
        const left = Math.max(0, Math.ceil(Math.min(x[a], x[b], x[c]) - 0.5)), end = Math.min(size - 1, Math.floor(Math.max(x[a], x[b], x[c]) - 0.5))
        const first = Math.max(0, Math.ceil(Math.min(y[a], y[b], y[c]) - 0.5)), last = Math.min(size - 1, Math.floor(Math.max(y[a], y[b], y[c]) - 0.5))
        for (let j = first; j <= last; j++) for (let i = left; i <= end; i++) {
          const px = i + 0.5, py = j + 0.5, wb = ((px - x[a]) * (y[c] - y[a]) - (x[c] - x[a]) * (py - y[a])) / area, wc = ((x[b] - x[a]) * (py - y[a]) - (px - x[a]) * (y[b] - y[a])) / area, wa = 1 - wb - wc
          if (wa < 0 || wb < 0 || wc < 0) continue
          const spot = (v * size + j) * size + i, depth = wa * z[a] + wb * z[b] + wc * z[c]
          if (depth <= near[spot]) continue
          near[spot] = depth; material[spot] = m
          if (!picture) { colours.fill(90, spot * 3, spot * 3 + 3); continue }
          const w = picture.width, wrap = (n: number) => Math.min(w - 1, Math.floor((n - Math.floor(n)) * w))
          const texel = wrap(wa * uv[a * 2 + 1] + wb * uv[b * 2 + 1] + wc * uv[c * 2 + 1]) * w + wrap(wa * uv[a * 2] + wb * uv[b * 2] + wc * uv[c * 2])
          from[spot] = texel
          for (let k = 0; k < 3; k++) colours[spot * 3 + k] = picture.data[texel * picture.channels + k]
        }
      }
    }
  })
  return { colours, material, from }
}

/** How different two are, from 0 to 1, where either of them is. */
export function difference(a: Look, b: Look) {
  let sum = 0, seen = 0
  for (let i = 0; i < a.material.length; i++) {
    if (a.material[i] < 0 && b.material[i] < 0) continue
    seen++
    // Something against nothing is as wrong as it gets.
    if (a.material[i] < 0 || b.material[i] < 0) sum += 1
    else for (let k = 0; k < 3; k++) sum += Math.abs(a.colours[i * 3 + k] - b.colours[i * 3 + k]) / 765
  }
  return seen ? sum / seen : 0
}

/** The plain colours of a simple version, made as worn and dusty as the real paint is in the same places. */
export function weather(simple: Look, real: Look, material: number, { data, width, channels }: Picture, cells = 8): Uint8Array {
  const found = Array.from({ length: cells * cells }, () => ({ seen: 0, alike: 0, sum: [0, 0, 0] })), cellOf = (texel: number) => Math.floor((Math.floor(texel / width) * cells) / width) * cells + Math.floor(((texel % width) * cells) / width)
  simple.from.forEach((texel, i) => {
    if (simple.material[i] !== material || real.material[i] < 0) return
    const cell = found[cellOf(texel)], mine = [0, 1, 2].map((k) => simple.colours[i * 3 + k]), theirs = [0, 1, 2].map((k) => real.colours[i * 3 + k])
    cell.seen++
    // The edges do not match to the pixel: what has another colour altogether is another part.
    if (Math.max(...mine.map((v, k) => Math.abs(v - theirs[k]))) > 90) return
    cell.alike++
    theirs.forEach((v, k) => { cell.sum[k] += v })
  })
  const out = Uint8Array.from(data)
  for (let texel = 0; texel < width * width; texel++) {
    const { seen, alike, sum } = found[cellOf(texel)]
    if (alike > 40 && alike > seen * 0.3) for (let k = 0; k < 3; k++) out[texel * channels + k] = Math.round(sum[k] / alike)
  }
  return out
}
