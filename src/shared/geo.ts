import type { Point, Runway } from './types.ts'

const EARTH = 6_378_137
const rad = Math.PI / 180

/** Moves a point by metres. Flat-earth maths, good to centimetres at airport scale. */
export function offset(from: Point, east: number, north: number): Point {
  return {
    lat: from.lat + north / EARTH / rad,
    lon: from.lon + east / (EARTH * Math.cos(from.lat * rad)) / rad,
  }
}

/** Metres east and north from one point to another. */
export function delta(from: Point, to: Point): { east: number; north: number } {
  return {
    east: (to.lon - from.lon) * rad * EARTH * Math.cos(from.lat * rad),
    north: (to.lat - from.lat) * rad * EARTH,
  }
}

export function distance(a: Point, b: Point): number {
  const { east, north } = delta(a, b)
  return Math.hypot(east, north)
}

/** Whether two points are closer than this. Most are far apart, and then a look at their latitudes is enough. */
export const within = (a: Point, b: Point, metres: number) => Math.abs(a.lat - b.lat) * rad * EARTH < metres && distance(a, b) < metres

/** Whether a point is further than this from a box around two others, which is quick to tell. False when it may be closer. */
export function outside(p: Point, a: Point, b: Point, metres: number): boolean {
  const room = metres / EARTH / rad
  if (p.lat > Math.max(a.lat, b.lat) + room || p.lat < Math.min(a.lat, b.lat) - room) return true
  const wide = room / Math.cos(p.lat * rad)
  return p.lon > Math.max(a.lon, b.lon) + wide || p.lon < Math.min(a.lon, b.lon) - wide
}

/** A point on the runway: metres ahead of the centre along the heading, and metres to its right. */
export function alongRunway(r: Runway, ahead: number, right = 0): Point {
  const s = Math.sin(r.heading * rad), c = Math.cos(r.heading * rad)
  return offset(r, ahead * s + right * c, ahead * c - right * s)
}

/** Both ends of the pavement, in the order of `ends`. */
export const runwayEnds = (r: Runway): [Point, Point] => [alongRunway(r, -r.length / 2), alongRunway(r, r.length / 2)]
