// Decides which objects show a closure, and where each one stands on the airport the simulator has loaded.
import { alongRunway, delta, distance, offset } from '../geo.ts'
import type { Airport, Closure, PlannedObject, Point, Problem, Reference, Runway, Site, TaxiSegment } from '../types.ts'
import { NARROW, WIDE, type Scene } from './works.ts'

/** One barrier unit, and the room between units. Metres. */
export const BARRIER = { length: 3, gap: 1 }
/** From the edge of a runway to where aircraft hold. Nothing goes closer to a runway in use. */
const HOLD = 40
const same = (a: Point, b: Point) => distance(a, b) < 1

export interface Plan { objects: PlannedObject[]; problems: Problem[] }

const bearing = (from: Point, to: Point) => { const { east, north } = delta(from, to); return ((Math.atan2(east, north) * 180) / Math.PI + 360) % 360 }
const mix = (a: Point, b: Point, t: number): Point => ({ lat: a.lat + (b.lat - a.lat) * t, lon: a.lon + (b.lon - a.lon) * t })

/** Where a point is, seen from a runway: metres ahead of its centre, and metres to its right. */
export function onRunway(r: Runway, p: Point): { ahead: number; right: number } {
  const { east, north } = delta(r, p), a = (r.heading * Math.PI) / 180
  return { ahead: east * Math.sin(a) + north * Math.cos(a), right: east * Math.cos(a) - north * Math.sin(a) }
}

/** A row of barriers across a pavement, facing whoever would come in. */
function row(centre: Point, facing: number, width: number): PlannedObject[] {
  const step = BARRIER.length + BARRIER.gap, count = Math.max(2, Math.ceil(width / step)), a = ((facing + 90) * Math.PI) / 180
  return Array.from({ length: count }, (_, i) => {
    const side = (i - (count - 1) / 2) * step
    return { kind: 'barrier', heading: facing, ...offset(centre, side * Math.sin(a), side * Math.cos(a)) }
  })
}

/** 9 for '09L', and the letter. */
const parts = (end: string) => ({ number: Number.parseInt(end), letter: end.replace(/\d+/, '') })
const turned = (n: number, by: number) => ((n - 1 + by + 36) % 36) + 1

/**
 * The runway a notice names. Magnetic north drifts and runways are renumbered: the simulator may still
 * have 09L where the notice says 10L. One number off is accepted when nothing matches exactly.
 */
export function findRunway(airport: Airport, name: string): Runway | null {
  const ends = name.split('/')
  if (!name) return airport.runways.length === 1 ? airport.runways[0] : null
  for (const by of [0, 1, -1]) {
    const hits = airport.runways.filter((r) => ends.every((e) => { const p = parts(e); return r.ends.some((x) => { const q = parts(x); return q.letter === p.letter && q.number === turned(p.number, by) }) }))
    if (hits.length === 1) return hits[0]
    if (hits.length) return null
  }
  return null
}

/** The end of the runway you land on in that direction: -1 for the first of `ends`, 1 for the other. */
function endOf(r: Runway, direction: string): -1 | 1 {
  const { number, letter } = parts(direction)
  const off = (end: string) => { const q = parts(end), d = Math.abs(q.number - number); return Math.min(d, 36 - d) + (q.letter === letter ? 0 : 0.5) }
  return off(r.ends[0]) <= off(r.ends[1]) ? -1 : 1
}

const named = (airport: Airport, name: string) => airport.taxiways.filter((t) => t.name.toUpperCase() === name && t.kind !== 'runway' && t.kind !== 'parking')

/** Where the taxiways cross a line at some distance to one side of the runway. Curves and shared points give one crossing each. */
function crossings(airport: Airport, r: Runway, from: number, to: number): { at: Point; facing: number; width: number }[] {
  const found: { at: Point; facing: number; width: number }[] = []
  for (const side of [-1, 1]) {
    const line = side * (r.width / 2 + HOLD)
    for (const t of airport.taxiways) {
      if (t.kind === 'runway' || t.kind === 'parking') continue
      const a = onRunway(r, t.from), b = onRunway(r, t.to)
      if ((a.right - line) * (b.right - line) > 0 || a.right === b.right) continue
      const k = (line - a.right) / (b.right - a.right), ahead = a.ahead + (b.ahead - a.ahead) * k
      if (ahead < from || ahead > to) continue
      const at = mix(t.from, t.to, k), outer = Math.abs(a.right) > Math.abs(b.right) ? t.from : t.to
      if (!found.some((f) => distance(f.at, at) < 5)) found.push({ at, facing: bearing(at, outer), width: t.width })
    }
  }
  return found
}

/** Which metres of the runway are closed, from its centre. Null is all of it. */
function sectionOf(airport: Airport, c: Closure, r: Runway): [number, number] | null | 'unknown' {
  const half = r.length / 2
  if (c.part) {
    const start = endOf(r, c.part.direction) * (c.part.which === 'first' ? 1 : -1) // which end of the pavement it touches
    const metres = Math.min(c.part.metres, r.length)
    return start < 0 ? [-half, -half + metres] : [half - metres, half]
  }
  if (!c.between) return null
  const [a, b] = c.between.map((ref) => positionOn(airport, r, ref))
  return a === null || b === null ? 'unknown' : [Math.min(a, b), Math.max(a, b)]
}

function closeRunway(airport: Airport, c: Closure, r: Runway, problems: Problem[]): PlannedObject[][] {
  const half = r.length / 2
  const section = sectionOf(airport, c, r)
  if (section === 'unknown') { problems.push({ what: 'unknown-stretch', name: c.name }); return [] }
  const barriers = (from: number, to: number) => (c.taxiable ? [] : crossings(airport, r, from, to).map((x) => row(x.at, x.facing, x.width)))
  if (!section) {
    // The X stands on the numbers and faces whoever is on final.
    const back = Math.min(60, half / 4)
    return [
      [{ kind: 'runway-x', heading: (r.heading + 180) % 360, ...alongRunway(r, -half + back) }],
      [{ kind: 'runway-x', heading: r.heading, ...alongRunway(r, half - back) }],
      ...barriers(-half, half),
    ]
  }
  // Part of a runway: a line of barriers where it starts and where it ends, facing the part in use.
  const [from, to] = section, lines: PlannedObject[][] = []
  if (from > -half + 5) lines.push(row(alongRunway(r, from), (r.heading + 180) % 360, r.width))
  if (to < half - 5) lines.push(row(alongRunway(r, to), r.heading, r.width))
  return [...lines, ...barriers(from, to)]
}

function positionOn(airport: Airport, r: Runway, ref: Reference): number | null {
  if (ref.kind === 'threshold') return ref.name ? endOf(r, ref.name) * (r.length / 2) : null
  if (ref.kind === 'runway') {
    const other = findRunway(airport, ref.name)
    if (!other || other === r) return null
    const angle = ((other.heading - r.heading) * Math.PI) / 180, p = onRunway(r, other)
    return Math.abs(Math.sin(angle)) < 0.1 ? null : p.ahead - (p.right * Math.cos(angle)) / Math.sin(angle)
  }
  if (ref.kind !== 'taxiway') return null
  const near = named(airport, ref.name).flatMap((t) => [t.from, t.to]).map((p) => onRunway(r, p)).filter((p) => Math.abs(p.right) < r.width / 2 + HOLD && Math.abs(p.ahead) <= r.length / 2 + 30)
  near.sort((a, b) => Math.abs(a.right) - Math.abs(b.right))
  return near[0]?.ahead ?? null
}

interface Node { at: Point; links: { segment: TaxiSegment; to: Node }[] }

/** The points of some segments, joined where they touch. */
function graph(segments: TaxiSegment[]): Node[] {
  const nodes: Node[] = []
  const node = (at: Point): Node => {
    const known = nodes.find((n) => same(n.at, at))
    if (known) return known
    const fresh: Node = { at, links: [] }
    nodes.push(fresh)
    return fresh
  }
  for (const segment of segments) {
    const a = node(segment.from), b = node(segment.to)
    if (a === b) continue
    a.links.push({ segment, to: b })
    b.links.push({ segment, to: a })
  }
  return nodes
}

/** The stretch of a taxiway between two groups of points: the shortest way from one to the other. */
function stretch(from: Node[], to: Node[]): TaxiSegment[] | null {
  const cost = new Map(from.map((n) => [n, 0])), via = new Map<Node, { segment: TaxiSegment; from: Node }>(), open = new Set(from), done = new Set<Node>()
  while (open.size) {
    const n = [...open].reduce((a, b) => (cost.get(a)! <= cost.get(b)! ? a : b))
    open.delete(n)
    done.add(n)
    if (to.includes(n)) {
      const path: TaxiSegment[] = []
      for (let step = via.get(n); step; step = via.get(step.from)) path.push(step.segment)
      return path.length ? path : null
    }
    for (const l of n.links) {
      const c = cost.get(n)! + distance(n.at, l.to.at)
      if (!done.has(l.to) && c < (cost.get(l.to) ?? Infinity)) { cost.set(l.to, c); via.set(l.to, { segment: l.segment, from: n }); open.add(l.to) }
    }
  }
  return null
}

function closeTaxiway(airport: Airport, c: Closure, closedNames: Set<string>, problems: Problem[]): PlannedObject[][] {
  let segments = named(airport, c.name)
  if (!segments.length) { problems.push({ what: 'no-taxiway', name: c.name }); return [] }
  const others = airport.taxiways.filter((t) => !segments.includes(t))
  if (c.between) {
    const nodes = graph(segments)
    const touching = (ref: Reference): Node[] => {
      if (ref.name === '?') return []
      if (ref.kind === 'taxiway') { const pts = named(airport, ref.name).flatMap((t) => [t.from, t.to]); return nodes.filter((n) => pts.some((p) => same(p, n.at))) }
      if (ref.kind === 'apron') return nodes.filter((n) => others.some((t) => (t.kind === 'parking' || !t.name) && (same(t.from, n.at) || same(t.to, n.at))))
      const r = findRunway(airport, ref.name)
      return r ? nodes.filter((n) => { const p = onRunway(r, n.at); return Math.abs(p.right) <= r.width / 2 + 5 && Math.abs(p.ahead) <= r.length / 2 + 30 }) : []
    }
    const path = stretch(touching(c.between[0]), touching(c.between[1]))
    if (!path) { problems.push({ what: 'unknown-stretch', name: c.name }); return [] }
    segments = path
  }

  const rows: PlannedObject[][] = []
  for (const n of graph(segments)) {
    // Barriers go where something in use joins the closed stretch. Stands do not lead anywhere.
    const joining = airport.taxiways.filter((t) => !segments.includes(t) && t.kind !== 'parking' && !closedNames.has(t.name.toUpperCase()) && (same(t.from, n.at) || same(t.to, n.at)))
    const runway = airport.runways.find((r) => { const p = onRunway(r, n.at); return Math.abs(p.right) <= r.width / 2 + 5 && Math.abs(p.ahead) <= r.length / 2 + 30 })
    if (!joining.length && !runway) continue
    const clear = runway ? runway.width / 2 + HOLD : Math.max(...joining.map((t) => t.width)) / 2 + 8
    for (const link of n.links) {
      // Walks into the closed stretch until it is clear of what stays open.
      let here = n, next = link, walked = 0
      for (;;) {
        const length = distance(here.at, next.to.at)
        const on = next.to.links.filter((l) => l.segment !== next.segment)
        if (walked + length >= clear || on.length !== 1) {
          const at = mix(here.at, next.to.at, Math.min(0.9, (clear - walked) / length))
          rows.push(row(at, bearing(at, here.at), next.segment.width))
          break
        }
        walked += length
        here = next.to
        next = on[0]
      }
    }
  }
  return rows
}

/** Metres from a point to the centre line of a taxiway. */
function toSegment(p: Point, t: TaxiSegment): number {
  const a = delta(p, t.from), b = delta(p, t.to), east = b.east - a.east, north = b.north - a.north
  const k = Math.min(1, Math.max(0, -(a.east * east + a.north * north) / (east * east + north * north || 1)))
  return Math.hypot(a.east + k * east, a.north + k * north)
}

/** Metres from a point to the edge of a runway. */
function toRunway(p: Point, r: Runway): number {
  const { ahead, right } = onRunway(r, p)
  return Math.hypot(Math.max(0, Math.abs(ahead) - r.length / 2), Math.max(0, Math.abs(right) - r.width / 2))
}

function build(scene: Scene, centre: Point, heading: number): PlannedObject[] {
  const a = (heading * Math.PI) / 180
  return scene.props.map((p) => ({ kind: p.kind, heading: (heading + p.heading + 360) % 360, ...offset(centre, p.ahead * Math.sin(a) + p.right * Math.cos(a), p.ahead * Math.cos(a) - p.right * Math.sin(a)) }))
}

/** Beyond this, a crane has nothing to do with the airport, or its position has a typo. Metres. */
const FAR = 15_000

export function planNotices(airport: Airport, closures: Closure[], sites: Site[] = [], limit = 150): Plan {
  const problems: Problem[] = [], groups: PlannedObject[][] = []
  /** Everything a closure says or places is marked with the notice it came from. */
  const collect = (c: Closure, work: (problems: Problem[]) => PlannedObject[][]) => {
    const own: Problem[] = []
    groups.push(...work(own).map((g) => g.map((o) => ({ ...o, source: c.source }))))
    problems.push(...own.map((p) => ({ ...p, source: c.source })))
  }
  const say = (c: Closure, what: Problem['what']) => problems.push({ what, name: c.name, source: c.source })

  // First who is closed, so that each closure knows about the others.
  const whole = new Set<Runway>(), runways: [Closure, Runway][] = [], taxiways: Closure[] = [], names = new Set<string>()
  for (const c of closures) {
    if (c.limited) say(c, 'only-for-some')
    else if (c.kind === 'aerodrome' || c.kind === 'runway') {
      const hit = c.kind === 'aerodrome' ? airport.runways : [findRunway(airport, c.name)].filter((r) => r !== null)
      if (!hit.length) say(c, 'no-runway')
      const fresh = hit.filter((r) => !whole.has(r))
      if (hit.length && !fresh.length) say(c, 'repeated')
      for (const r of fresh) { runways.push([c, r]); if (!c.part && !c.between) whole.add(r) }
    } else if (c.kind === 'taxiway') {
      if (!c.between && names.has(c.name)) { say(c, 'repeated'); continue }
      if (!c.between) names.add(c.name)
      taxiways.push(c)
    } else say(c, 'not-shown')
  }
  for (const [c, r] of runways) if (!whole.has(r) || (!c.part && !c.between)) collect(c, (own) => closeRunway(airport, c, r, own))
  for (const c of taxiways) collect(c, (own) => closeTaxiway(airport, c, names, own))

  // Then who works there. Machines keep away from all the pavement in use, and from everything placed before them.
  const stretches = closures.filter((c) => c.kind === 'taxiway' && c.between)
  const openTaxiways = airport.taxiways.filter((t) => t.kind !== 'runway' && t.kind !== 'parking' && !names.has(t.name.toUpperCase()))
  const openRunways = airport.runways.filter((r) => !runways.some(([, x]) => x === r))
  const free = (p: Point, radius: number, wing: number) =>
    openRunways.every((r) => toRunway(p, r) > HOLD + radius) && openTaxiways.every((t) => toSegment(p, t) > t.width / 2 + wing + radius) && groups.every((g) => g.every((o) => distance(o, p) > radius + 3))
  for (const s of sites) {
    const tell = (what: Problem['what']) => problems.push({ what, name: s.kind, source: s.source })
    if (!s.at) { tell('no-place'); continue }
    if (distance(s.at, airport) > FAR) { tell('too-far'); continue }
    const longest = airport.runways.toSorted((a, b) => b.length - a.length)[0]
    const heading = longest?.heading ?? 0
    // The hook of the crane is ahead of it: it points away from the runway.
    const away = longest && onRunway(longest, s.at).right < 0 ? 270 : 90
    // Even on closed pavement: the notice that closes it brings its own machines.
    const clear = airport.runways.every((r) => toRunway(s.at!, r) > HOLD) && free(s.at, s.kind === 'crane' ? 6 : NARROW.radius, 10)
    if (!clear) tell('in-the-way')
    else groups.push((s.kind === 'crane' ? [{ kind: 'crane' as const, heading: (heading + away) % 360, lat: s.at.lat, lon: s.at.lon }] : build(NARROW, s.at, heading)).map((o) => ({ ...o, source: s.source })))
  }
  const working = new Set<string | undefined>()
  const work = (c: Closure, scene: Scene, places: Iterable<{ at: Point; heading: number }>) => {
    // One site for each notice, even when it closes more than one thing.
    if (!c.works || c.taxiable || (c.source !== undefined && working.has(c.source))) return
    for (const { at, heading } of places) if (free(at, scene.radius, 12)) {
      groups.push(build(scene, at, heading).map((o) => ({ ...o, source: c.source })))
      working.add(c.source)
      return
    }
  }
  for (const [c, r] of runways.toSorted((a, b) => b[1].length - a[1].length)) {
    if (whole.has(r) && (c.part || c.between)) continue
    const section = sectionOf(airport, c, r), scene = r.width >= 2 * WIDE.side ? WIDE : NARROW
    if (section === 'unknown') continue
    const [from, to] = section ?? [-r.length / 2, r.length / 2], middle = (from + to) / 2, room = (to - from) / 2 - scene.radius - 5
    if (room < 0) continue
    // As near the middle of the stretch as there is a free place.
    work(c, scene, (function* () { for (let d = 0; d <= room; d += 15) for (const s of d ? [1, -1] : [1]) yield { at: alongRunway(r, middle + s * d), heading: r.heading } })())
  }
  for (const c of taxiways) {
    // Where only a stretch is closed, the barriers are at its ends, and the machines would have to know which side is which.
    if (stretches.includes(c)) continue
    const longest = named(airport, c.name).map((t) => ({ t, length: distance(t.from, t.to) })).sort((a, b) => b.length - a.length)
    work(c, NARROW, (function* () { for (const { t } of longest) for (const k of [0.5, 0.4, 0.6, 0.3, 0.7, 0.2, 0.8]) yield { at: mix(t.from, t.to, k), heading: bearing(t.from, t.to) } })())
  }

  // Whatever the notice, nothing stands on a runway that is in use. A runway closed in part keeps its own barriers.
  const touched = new Set(runways.map(([, r]) => r))
  const inUse = airport.runways.filter((r) => !touched.has(r))
  const safe = groups.filter((g) => {
    const hit = inUse.find((r) => g.some((o) => { const p = onRunway(r, o); return Math.abs(p.right) < r.width / 2 + HOLD / 2 && Math.abs(p.ahead) < r.length / 2 + 60 }))
    if (hit) problems.push({ what: 'open-runway', name: hit.ends.join('/'), source: g[0].source })
    return !hit
  })

  // The X of each runway comes first; rows go in whole or not at all.
  safe.sort((a, b) => Number(b[0]?.kind === 'runway-x') - Number(a[0]?.kind === 'runway-x'))
  const objects: PlannedObject[] = [], seen = new Set<string>()
  for (const g of safe) {
    const fresh = g.filter((o) => !seen.has(objectKey(o)))
    if (objects.length + fresh.length > limit) { problems.push({ what: 'too-many', name: String(limit), source: g[0].source }); continue }
    for (const o of fresh) { seen.add(objectKey(o)); objects.push(o) }
  }
  return { objects, problems }
}

/** The same object, planned twice, has the same key: to the decimetre or so. */
export const objectKey = (o: PlannedObject) => `${o.kind} ${o.lat.toFixed(6)} ${o.lon.toFixed(6)} ${Math.round(o.heading)}`
