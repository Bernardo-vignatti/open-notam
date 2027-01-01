// Pictures for the objects: smaller copies, and no black under what is transparent or between the pieces of the paint.
import sharp from 'sharp'
import type { Model } from './lods.ts'

/**
 * The same picture, or a smaller one, where what counts for nothing (an alpha of 0) has the colour of the nearest thing that counts.
 * From afar the simulator mixes neighbours, and black there would show as a dark outline.
 */
export function fill(rgba: Uint8Array, width: number, to = width): Uint8Array {
  // Each level is half as wide: colour times how much of it counts, and how much does.
  const levels = [new Float32Array(to * to * 4)], step = width / to
  for (let y = 0; y < width; y++) for (let x = 0; x < width; x++) {
    const from = (y * width + x) * 4, at = (Math.floor(y / step) * to + Math.floor(x / step)) * 4, counts = rgba[from + 3] / 255 / step / step
    for (let c = 0; c < 3; c++) levels[0][at + c] += rgba[from + c] * counts
    levels[0][at + 3] += counts
  }
  for (let w = to / 2; w >= 1; w /= 2) {
    const fine = levels.at(-1)!, coarse = new Float32Array(w * w * 4)
    for (let y = 0; y < w * 2; y++) for (let x = 0; x < w * 2; x++) for (let c = 0; c < 4; c++) coarse[((y >> 1) * w + (x >> 1)) * 4 + c] += fine[(y * w * 2 + x) * 4 + c]
    levels.push(coarse)
  }
  // Back down: where nothing counts, the colour comes from the level above.
  const out = new Uint8Array(to * to * 4)
  for (let i = 3; i < out.length; i += 4) out[i] = Math.round(levels[0][i] * 255)
  for (let l = levels.length - 2, w = 2; l >= 0; l--, w *= 2) {
    const fine = levels[l], coarse = levels[l + 1]
    for (let y = 0; y < w; y++) for (let x = 0; x < w; x++) {
      const i = (y * w + x) * 4, from = ((y >> 1) * (w >> 1) + (x >> 1)) * 4
      if (!fine[i + 3] && coarse[from + 3]) for (let c = 0; c < 4; c++) fine[i + c] = coarse[from + c] / coarse[from + 3]
    }
  }
  for (let i = 0; i < out.length; i += 4) for (let c = 0; c < 3 && levels[0][i + 3]; c++) out[i + c] = Math.round(levels[0][i + c] / levels[0][i + 3])
  return out
}

/** Where a picture is used: 255 in each place some triangle of this material shows. */
export function used({ pieces }: Model, material: number, width: number): Uint8Array {
  const mask = new Uint8Array(width * width)
  for (const { attributes: { TEXCOORD_0: uv }, indices, material: m } of pieces) {
    if (m !== material) continue
    for (let t = 0; t < indices.length; t += 3) {
      const [ax, ay, bx, by, cx, cy] = [0, 1, 2].flatMap((k) => [uv[indices[t + k] * 2] * width, uv[indices[t + k] * 2 + 1] * width]), area = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
      if (!area) continue
      for (let y = Math.max(0, Math.floor(Math.min(ay, by, cy))); y <= Math.min(width - 1, Math.max(ay, by, cy)); y++) for (let x = Math.max(0, Math.floor(Math.min(ax, bx, cx))); x <= Math.min(width - 1, Math.max(ax, bx, cx)); x++) {
        const px = x + 0.5 - ax, py = y + 0.5 - ay, b = (px * (cy - ay) - (cx - ax) * py) / area, c = ((bx - ax) * py - px * (by - ay)) / area
        if (b >= 0 && c >= 0 && b + c <= 1) mask[y * width + x] = 255
      }
    }
  }
  return mask
}

export interface Raw { data: Uint8Array; width: number; channels: number }
export async function open(file: string): Promise<Raw> {
  const { data, info } = await sharp(file).raw().toBuffer({ resolveWithObject: true })
  return { data, width: info.width, channels: info.channels }
}
export const save = ({ data, width, channels }: Raw, file: string) => sharp(data, { raw: { width, height: width, channels: channels as 3 | 4 } }).png().toFile(file)

/** A copy with this width. Only what `mask` covers counts, or what is seen when the picture has transparency. */
export function shrink({ data, width, channels }: Raw, to: number, mask?: Uint8Array): Raw {
  let rgba = data
  if (channels < 4) {
    rgba = new Uint8Array(width * width * 4)
    for (let i = 0; i < width * width; i++) { for (let c = 0; c < 3; c++) rgba[i * 4 + c] = data[i * channels + c]; rgba[i * 4 + 3] = mask ? mask[i] : 255 }
  }
  const filled = fill(rgba, width, to)
  if (channels === 4) return { data: filled, width: to, channels }
  const out = new Uint8Array(to * to * 3)
  for (let i = 0; i < to * to; i++) for (let c = 0; c < 3; c++) out[i * 3 + c] = filled[i * 4 + c]
  return { data: out, width: to, channels: 3 }
}
