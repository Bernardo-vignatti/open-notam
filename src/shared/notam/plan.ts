// Decides which objects show a closure, and where each one stands on the airport the simulator has loaded.
import { alongRunway, delta, distance, offset, outside, within } from '../geo.ts'
import type { Airport, Beside, Closure, ObjectKind, PlannedObject, Point, Problem, Reference, Runway, Site, Stand, TaxiSegment } from '../types.ts'
import { placesOf, towerOf } from './acts.ts'
import { inStyle } from './styles.ts'
import { loosen } from './room.ts'
import { aroundTower, mowing, standWork, workSite, type Size, type WorkSite } from './site.ts'
import { AROUND_AIRCRAFT, AROUND_HOLE, AROUND_SPOT, FIGHTS, FLAT, roomOf, SIZE, TOWS, type Prop } from './works.ts'

/** One barrier unit, and the room between units. Metres. */
export const BARRIER = { length: 3, gap: 1 }
/** The low striped barricades, close enough for their lamps to make one line. */
const BARRICADE = { length: 2.4, gap: 0.9 }
/** A taxiway for small aircraft. Metres. */
const NARROW = 18
/** From the edge of a runway to where aircraft hold. Nothing goes closer to a runway in use. */
const HOLD = 40
const same = (a: Point, b: Point) => within(a, b, 1)

export interface Plan { objects: PlannedObject[]; problems: Problem[] }

const bearing = (from: Point, to: Point) => { const { east, north } = delta(from, to); return ((Math.atan2(east, north) * 180) / Math.PI + 360) % 360 }
const mix = (a: Point, b: Point, t: number): Point => ({ lat: a.lat + (b.lat - a.lat) * t, lon: a.lon + (b.lon - a.lon) * t })

/** Where a point is for whoever looks from another: metres ahead, and metres to the right. */
function seenFrom(at: Point, heading: number, p: Point): { ahead: number; right: number } {
  const { east, north } = delta(at, p), a = (heading * Math.PI) / 180
  return { ahead: east * Math.sin(a) + north * Math.cos(a), right: east * Math.cos(a) - north * Math.sin(a) }
}
/** The same, from the centre of a runway. */
export const onRunway = (r: Runway, p: Point) => seenFrom(r, r.heading, p)

type Lasts = NonNullable<Closure['lasts']>
/**
 * What stands across a closed pavement, facing whoever would come in. Cones and one barricade for some hours, because
 * somebody takes them away every morning. Barriers for days, or barricades where it is narrow: people carry them, and a
 * propeller goes over. For months, drums between barriers: they are heavy and stay put. `loose` leaves more room between them.
 */
function row(centre: Point, facing: number, width: number, lasts: Lasts = 'days', loose = 1): PlannedObject[] {
  const unit = width <= NARROW ? BARRICADE : BARRIER, step = loose * { hours: 2.6, days: unit.length + unit.gap, months: 2.5 }[lasts], a = ((facing + 90) * Math.PI) / 180
  // An odd number has a middle, and drums at both ends.
  const count = lasts === 'days' ? Math.max(2, Math.ceil(width / step)) : Math.max(3, 2 * Math.round((width / step - 1) / 2) + 1)
  const kind = (i: number): ObjectKind => (lasts === 'days' ? (unit === BARRICADE ? 'barricade' : 'barrier') : lasts === 'hours' ? (i === (count - 1) / 2 ? 'barricade' : 'cone') : i % 2 ? 'barrier' : 'traffic-drum')
  return Array.from({ length: count }, (_, i) => {
    const side = (i - (count - 1) / 2) * step
    return { kind: kind(i), heading: facing, ...offset(centre, side * Math.sin(a), side * Math.cos(a)) }
  })
}

/** No two objects that are further apart than this can touch. */
const APART = 2 * Math.max(...Object.values(SIZE).map(({ front, back, side }) => Math.hypot(Math.max(front, back), side)))

/** Whether two objects, seen from above, take the same place. Machines may stand on what is flat on the ground. */
export function touching(a: PlannedObject, b: PlannedObject): boolean {
  if (!within(a, b, APART) || FLAT.includes(a.kind) !== FLAT.includes(b.kind)) return false
  const corners = (o: PlannedObject, other: PlannedObject) => {
    const { front, back, side } = roomOf(o, other.kind), { east, north } = delta(a, o), h = (o.heading * Math.PI) / 180
    return [[front, side], [front, -side], [-back, -side], [-back, side]].map(([f, s]) => [east + f * Math.sin(h) + s * Math.cos(h), north + f * Math.cos(h) - s * Math.sin(h)])
  }
  const one = corners(a, b), two = corners(b, a)
  return [a.heading, a.heading + 90, b.heading, b.heading + 90].every((h) => {
    const x = Math.sin((h * Math.PI) / 180), y = Math.cos((h * Math.PI) / 180), along = (c: number[][]) => c.map((p) => p[0] * x + p[1] * y)
    const p = along(one), q = along(two)
    // Pieces that go on where another ends may share an edge.
    return Math.max(...p) > Math.min(...q) + 0.01 && Math.max(...q) > Math.min(...p) + 0.01
  })
}
/** The same for all the places that they go through. */
const inTheWay = (a: PlannedObject, b: PlannedObject) => (a.act || b.act ? placesOf(a).some((p) => placesOf(b).some((q) => touching(p, q))) : touching(a, b))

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
interface Crossing { at: Point; facing: number; width: number; ahead: number; side: number; name: string }
function crossings(airport: Airport, r: Runway, from: number, to: number): Crossing[] {
  const found: Crossing[] = []
  for (const side of [-1, 1]) {
    const line = side * (r.width / 2 + HOLD)
    for (const t of airport.taxiways) {
      if (t.kind === 'runway' || t.kind === 'parking') continue
      const a = onRunway(r, t.from), b = onRunway(r, t.to)
      if ((a.right - line) * (b.right - line) > 0 || a.right === b.right) continue
      const k = (line - a.right) / (b.right - a.right), ahead = a.ahead + (b.ahead - a.ahead) * k
      if (ahead < from || ahead > to) continue
      const at = mix(t.from, t.to, k), outer = Math.abs(a.right) > Math.abs(b.right) ? t.from : t.to
      if (!found.some((f) => distance(f.at, at) < 5)) found.push({ at, facing: bearing(at, outer), width: t.width, ahead, side, name: t.name.toUpperCase() })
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

/** A taxiway in use that goes straight over a closed runway stays open: aircraft still have to get across. Which metres of the runway that takes. */
function crossed(all: Crossing[], r: Runway, closedNames: Set<string>): { over: Crossing[]; zones: [number, number][] } {
  const over: Crossing[] = [], zones: [number, number][] = []
  for (const a of all) {
    if (a.side > 0 || !a.name || closedNames.has(a.name)) continue
    const b = all.filter((x) => x.side > 0 && x.name === a.name && !over.includes(x)).sort((x, y) => Math.abs(x.ahead - a.ahead) - Math.abs(y.ahead - a.ahead))[0]
    if (!b || Math.abs(a.ahead - b.ahead) > 160) continue
    over.push(a, b)
    // A slanted one takes more of the runway. Then its own width, and room for a wing.
    const middle = (a.ahead + b.ahead) / 2, half = (Math.abs(a.ahead - b.ahead) / 2) * (r.width / (r.width + 2 * HOLD)) + Math.max(a.width, b.width) / 2 + 15
    zones.push([middle - half, middle + half])
  }
  zones.sort((a, b) => a[0] - b[0])
  // With hardly any runway between two of them, they are one.
  for (let i = 1; i < zones.length;) if (zones[i][0] - zones[i - 1][1] < 40) { zones[i - 1][1] = Math.max(zones[i - 1][1], zones[i][1]); zones.splice(i, 1) } else i++
  return { over, zones }
}

function closeRunway(airport: Airport, c: Closure, r: Runway, closedNames: Set<string>, problems: Problem[]): PlannedObject[][] {
  const half = r.length / 2
  const section = sectionOf(airport, c, r)
  if (section === 'unknown') { problems.push({ what: 'unknown-stretch', name: c.name }); return [] }
  const [start, end] = section ?? [-half, half], all = c.taxiable ? [] : crossings(airport, r, start, end), { over, zones } = crossed(all, r, closedNames)
  const barriers = [
    ...all.filter((x) => !over.includes(x)).map((x) => row(x.at, x.facing, x.width)),
    // On the runway itself, on both sides of whoever crosses it.
    ...zones.flatMap(([a, b]) => [...(a > start + 10 ? [row(alongRunway(r, a), r.heading, r.width, 'days', 1.5)] : []), ...(b < end - 10 ? [row(alongRunway(r, b), (r.heading + 180) % 360, r.width, 'days', 1.5)] : [])]),
  ]
  if (!section) {
    // The X stands on the numbers and faces whoever is on final.
    // Where a taxiway crosses right there, it goes behind the barriers.
    const back = Math.min(60, half / 4), clear = (ahead: number, way: number) => { const z = zones.find(([a, b]) => ahead > a - 6 && ahead < b + 6); return z ? (way > 0 ? z[1] + 6 : z[0] - 6) : ahead }
    return [
      [{ kind: 'runway-x', heading: (r.heading + 180) % 360, ...alongRunway(r, clear(-half + back, 1)) }],
      [{ kind: 'runway-x', heading: r.heading, ...alongRunway(r, clear(half - back, -1)) }],
      ...barriers,
    ]
  }
  // Part of a runway: a line of barriers where it starts and where it ends, facing the part in use.
  const [from, to] = section, lines: PlannedObject[][] = []
  if (from > -half + 5) lines.push(row(alongRunway(r, from), (r.heading + 180) % 360, r.width))
  if (to < half - 5) lines.push(row(alongRunway(r, to), r.heading, r.width))
  return [...lines, ...barriers]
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

/** What is closed of a taxiway. Null when there is no telling which stretch. */
function segmentsOf(airport: Airport, c: Closure): TaxiSegment[] | null {
  const segments = named(airport, c.name)
  if (!c.between || !segments.length) return segments
  const others = airport.taxiways.filter((t) => !segments.includes(t))
  const nodes = graph(segments)
  const touching = (ref: Reference): Node[] => {
    if (ref.name === '?') return []
    if (ref.kind === 'taxiway') { const pts = named(airport, ref.name).flatMap((t) => [t.from, t.to]); return nodes.filter((n) => pts.some((p) => same(p, n.at))) }
    if (ref.kind === 'apron') return nodes.filter((n) => others.some((t) => (t.kind === 'parking' || !t.name) && (same(t.from, n.at) || same(t.to, n.at))))
    const r = findRunway(airport, ref.name)
    return r ? nodes.filter((n) => { const p = onRunway(r, n.at); return Math.abs(p.right) <= r.width / 2 + 5 && Math.abs(p.ahead) <= r.length / 2 + 30 }) : []
  }
  return stretch(touching(c.between[0]), touching(c.between[1]))
}

function closeTaxiway(airport: Airport, c: Closure, closedNames: Set<string>, problems: Problem[]): PlannedObject[][] {
  const segments = segmentsOf(airport, c)
  if (!segments) { problems.push({ what: 'unknown-stretch', name: c.name }); return [] }
  if (!segments.length) { problems.push({ what: 'no-taxiway', name: c.name }); return [] }
  return entrances(airport, segments, closedNames, c.lasts)
}

/** Metres from the middle of a taxiway in use to a row beside it, for a wing to pass: what the norm asks for the aircraft that fit in that width. */
const wing = (width: number) => (width >= 22 ? 40 : width >= 15 ? 26 : 16)
/** Longer than this, something without a name is a taxiway, and not a curve of a crossing. Metres. */
const CURVE = 130

/** A row wherever something in use leads into these segments, past the crossing and its curves. */
function entrances(airport: Airport, segments: TaxiSegment[], closedNames: Set<string>, lasts?: Lasts, done: Node[] = []): PlannedObject[][] {
  const closed = graph(segments), ours = new Set(segments), onIt = (p: Point) => closed.some((n) => same(n.at, p))
  const near = (t: TaxiSegment) => closed.some((n) => within(n.at, t.from, 400) || within(n.at, t.to, 400))
  const inUse = airport.taxiways.filter((t) => !ours.has(t) && t.kind !== 'parking' && t.kind !== 'runway' && !closedNames.has(t.name.toUpperCase()) && near(t))
  const runwayAt = (p: Point) => airport.runways.find((r) => { const { ahead, right } = onRunway(r, p); return Math.abs(right) <= r.width / 2 + 5 && Math.abs(ahead) <= r.length / 2 + 30 })
  // The curves from what stays in use to the closed one: who takes them has to find the row too.
  const curves = new Set<TaxiSegment>(), ends: { at: Point; from: Point }[] = [], nameless = graph(inUse.filter((t) => !t.name)), leadsOn = (p: Point) => !!runwayAt(p) || inUse.some((t) => t.name && (same(t.from, p) || same(t.to, p)))
  for (const start of nameless) {
    if (!onIt(start.at)) continue
    const follow = (n: Node, walked: number, path: TaxiSegment[]): void => {
      if (path.length && leadsOn(n.at)) { for (const t of path) curves.add(t); ends.push({ at: start.at, from: n.at }); return }
      for (const l of n.links) { const length = walked + distance(n.at, l.to.at); if (!path.includes(l.segment) && length < CURVE) follow(l.to, length, [...path, l.segment]) }
    }
    follow(start, 0, [])
  }
  const through = inUse.filter((t) => !curves.has(t))
  /** From 0, in the way, to 1, where there is room for everybody. */
  const room = (p: Point) => Math.min(1, ...ends.map((e) => (distance(e.at, p) + 0.5) / 9), ...through.map((t) => (outside(p, t.from, t.to, wing(t.width)) ? 1 : toSegment(p, t) / wing(t.width))), ...airport.runways.map((r) => (toRunway(p, r) + 0.5) / HOLD))

  const meets = (n: Node) => !!runwayAt(n.at) || through.some((t) => same(t.from, n.at) || same(t.to, n.at))
  /** Whether the closed one goes, that way, to the crossing that a curve comes from. */
  const back = (here: Node, l: Node['links'][number], walked = 0): boolean => { const on = walked + distance(here.at, l.to.at); return on < CURVE && (meets(l.to) || l.to.links.some((x) => x.to !== here && back(l.to, x, on))) }

  const main = closed.filter(meets), crossingOf = (p: Point) => [...main].sort((a, b) => distance(a.at, p) - distance(b.at, p))[0]

  const rows: PlannedObject[][] = [], places: Point[] = []
  // The crossings themselves first. Stands do not lead anywhere.
  for (const n of [...main, ...closed.filter((n) => !main.includes(n) && ends.some((e) => same(e.at, n.at)))]) {
    if (done.some((d) => same(d.at, n.at))) continue
    // Walks into the closed stretch, every way it goes, until it is clear of what stays open. In a short one, as clear as it gets.
    const walk = (here: Node, next: Node['links'][number], seen: Node[], best: { at: Point; room: number; facing: number; width: number } | null): void => {
      const length = distance(here.at, next.to.at), steps = Math.max(1, Math.ceil(length / 1.5))
      for (let i = 1; i <= steps; i++) {
        const at = mix(here.at, next.to.at, Math.min(i / steps, 0.98)), now = room(at)
        if (!best || now > best.room + 0.001) best = { at, room: now, facing: bearing(at, here.at), width: next.segment.width }
        if (now >= 1) break
      }
      const on = next.to.links.filter((l) => l.segment !== next.segment && !seen.includes(l.to))
      // Another crossing has its own rows. Where a curve of this one comes in, the row goes further on.
      if (best!.room < 1 && on.length && !main.includes(next.to)) {
        const ours = ends.some((e) => same(e.at, next.to.at) && crossingOf(e.from) === n)
        for (const l of on) walk(next.to, l, [...seen, next.to], ours ? null : best)
        return
      }
      if (best!.room < 0.45 || places.some((p) => distance(p, best!.at) < 22)) return
      places.push(best!.at); rows.push(row(best!.at, best!.facing, best!.width, lasts))
    }
    for (const link of n.links) if (meets(n) || !back(n, link)) walk(n, link, [n], null)
  }
  return rows
}

/** Metres from a point to the centre line of a taxiway. */
function toSegment(p: Point, t: TaxiSegment): number {
  return distance(p, nearestOn(p, t))
}

/** Whether a point is further than this from the centre line of a taxiway. An airport has thousands of pieces, and most of them are far away. */
const clearOf = (p: Point, t: TaxiSegment, metres: number) => outside(p, t.from, t.to, metres) || toSegment(p, t) > metres

/** The point of a centre line closest to another. */
function nearestOn(p: Point, t: TaxiSegment): Point {
  const a = delta(p, t.from), b = delta(p, t.to), east = b.east - a.east, north = b.north - a.north
  return mix(t.from, t.to, Math.min(1, Math.max(0, -(a.east * east + a.north * north) / (east * east + north * north || 1))))
}

/** Metres from a point to the edge of a runway. */
function toRunway(p: Point, r: Runway): number {
  const { ahead, right } = onRunway(r, p)
  return Math.hypot(Math.max(0, Math.abs(ahead) - r.length / 2), Math.max(0, Math.abs(right) - r.width / 2))
}

/** The stand a notice names. '51' may be 'A51' in the scenery when no other has that number, but '51A' is never '51'. */
export function findStand(airport: Airport, name: string): Stand | null {
  // Notices write 02 for what is stand 2 in the simulator, and the other way round.
  const bare = (n: string) => n.replace(/(^|\D)0+(?=\d)/g, '$1'), exact = airport.stands.filter((s) => s.name === name), close = exact.length ? exact : airport.stands.filter((s) => bare(s.name) === bare(name))
  const hits = close.length || !/^\d+$/.test(name) ? close : airport.stands.filter((s) => bare(s.name.replace(/\D/g, '')) === bare(name))
  return hits.length === 1 ? hits[0] : null
}

/** The line an aircraft follows into a stand, and the taxiway it comes from. */
const leadIn = (airport: Airport, s: Stand) => airport.taxiways.find((t) => t.kind === 'parking' && same(t.to, s))

/** A short row where aircraft come in, as far out as it goes without reaching the taxiways in use. */
function closeStand(airport: Airport, s: Stand, inUse: TaxiSegment[], lasts?: Lasts): PlannedObject[] | null {
  const line = leadIn(airport, s), out = line && !same(line.from, s) ? bearing(s, line.from) : (s.heading + 180) % 360, a = (out * Math.PI) / 180
  for (let far = Math.min(s.radius, line ? distance(line.from, s) : Infinity); far >= 1; far -= 1) {
    const cones = row(offset(s, far * Math.sin(a), far * Math.cos(a)), out, Math.min(1.6 * s.radius, 14), lasts ?? 'hours')
    if (cones.every((o) => inUse.every((t) => clearOf(o, t, t.width / 2 + 5)))) return cones
  }
  return null
}

/** Stands with less than a taxiway between them belong to the same apron. */
function aprons(airport: Airport): Stand[][] {
  const left = new Set(airport.stands), found: Stand[][] = []
  for (const first of airport.stands) {
    if (!left.delete(first)) continue
    const apron = [first]
    for (const s of apron) for (const o of left) if (distance(s, o) < s.radius + o.radius + 50) { left.delete(o); apron.push(o) }
    found.push(apron)
  }
  return found
}

/** The lanes among the stands, which have no name, are part of the apron. The taxiways that pass by are not. */
function closeApron(airport: Airport, stands: Stand[], inUse: TaxiSegment[], closedNames: Set<string>, problems: Problem[], lasts?: Lasts): PlannedObject[][] {
  const inside = (p: Point) => stands.some((s) => distance(s, p) < s.radius + 45)
  const lanes = inUse.filter((t) => !t.name && inside(t.from) && inside(t.to)), rest = inUse.filter((t) => !lanes.includes(t))
  const arriving = (p: Point) => rest.filter((t) => same(t.from, p) || same(t.to, p))
  // A taxiway that ends here gets one row across its mouth. One that passes by gets a row at each lane and stand along it.
  const mouths = graph([...lanes, ...stands.map((s) => leadIn(airport, s)).filter((t) => t !== undefined)]).filter((n) => arriving(n.at).length === 1)
  const across = mouths.map((n) => { const [t] = arriving(n.at); return row(n.at, bearing(n.at, same(t.from, n.at) ? t.to : t.from), t.width, lasts) })
  const direct = stands.filter((s) => { const line = leadIn(airport, s); return !line || (arriving(line.from).length > 1) })
  const rows = direct.map((s) => closeStand(airport, s, rest, lasts))
  if (rows.includes(null)) problems.push({ what: 'in-the-way', name: '' })
  return [...across, ...entrances(airport, lanes, closedNames, lasts, mouths), ...rows.filter((r) => r !== null)]
}

/** Where the notice says something is. Two taxiways that meet more than once are not one place. */
function placeOf(airport: Airport, s: Site): Point | null {
  if (s.at) return s.at
  if (s.stand) return findStand(airport, s.stand)
  if (!s.meets) return null
  const [a, b] = s.meets[0].kind === 'runway' ? s.meets : [s.meets[1], s.meets[0]]
  if (a.kind === 'runway') {
    const r = findRunway(airport, a.name), ahead = r && positionOn(airport, r, b)
    return r && ahead !== null ? alongRunway(r, ahead) : null
  }
  const others = named(airport, b.name).flatMap((t) => [t.from, t.to])
  const shared = named(airport, a.name).flatMap((t) => [t.from, t.to]).filter((p) => others.some((o) => same(o, p)))
  return shared.length && shared.every((p) => distance(p, shared[0]) < 60) ? shared[0] : null
}

function build(props: Prop[], centre: Point, heading: number): PlannedObject[] {
  const a = (heading * Math.PI) / 180
  return props.map((p) => ({ kind: p.kind, ...(p.act && { act: p.act }), heading: (heading + p.heading + 360) % 360, ...offset(centre, p.ahead * Math.sin(a) + p.right * Math.cos(a), p.ahead * Math.cos(a) - p.right * Math.sin(a)) }))
}

/** Metres from a tower crane to the farthest thing that serves it. */
const TOWER_ROOM = 14
/** Beyond this, a crane has nothing to do with the airport, or its position has a typo. Metres. */
const FAR = 15_000

export function planNotices(airport: Airport, closures: Closure[], sites: Site[] = [], limit = 150, upTo = 9): Plan {
  const problems: Problem[] = [], groups: { objects: PlannedObject[]; rank: number }[] = []
  /** When there are too many, the last ones go first: the closure stays, then the works and what closes them off, the material and the rest. */
  const add = (objects: PlannedObject[], source: string | undefined, rank = objects[0]?.kind === 'runway-x' ? 0 : 1) => { if (objects.length) groups.push({ objects: objects.map((o) => ({ ...o, source })), rank }) }
  /** Everything a closure says or places is marked with the notice it came from. */
  const collect = (c: Closure, work: (problems: Problem[]) => PlannedObject[][]) => {
    const own: Problem[] = []
    for (const g of work(own)) add(g, c.source)
    problems.push(...own.map((p) => ({ ...p, source: c.source })))
  }
  const say = (c: Closure, what: Problem['what']) => problems.push({ what, name: c.name, source: c.source })

  // First who is closed, so that each closure knows about the others.
  const whole = new Set<Runway>(), runways: [Closure, Runway][] = [], taxiways: Closure[] = [], names = new Set<string>()
  const stands: [Closure, Stand][] = [], shutAprons: [Closure, Stand[]][] = [], allAprons = aprons(airport)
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
    } else if (c.between) say(c, 'unknown-stretch')
    else if (c.kind === 'stand') {
      const s = findStand(airport, c.name)
      if (!s) say(c, 'no-stand')
      else if (stands.some(([, x]) => x === s)) say(c, 'repeated')
      else stands.push([c, s])
    // The simulator does not name its aprons: only when there is a single one is it clear.
    } else if (c.name || allAprons.length !== 1) say(c, 'which-apron')
    else if (shutAprons.length) say(c, 'repeated')
    else shutAprons.push([c, allAprons[0]])
  }
  for (const [c, r] of runways) if (!whole.has(r) || (!c.part && !c.between)) collect(c, (own) => closeRunway(airport, c, r, names, own))
  for (const c of taxiways) collect(c, (own) => closeTaxiway(airport, c, names, own))
  const openTaxiways = airport.taxiways.filter((t) => t.kind !== 'runway' && t.kind !== 'parking' && !names.has(t.name.toUpperCase()))
  for (const [c, all] of shutAprons) collect(c, (own) => closeApron(airport, all, openTaxiways, names, own, c.lasts))
  /** On how many stands of each notice people are working. */
  const repaired = new Map<string | undefined, number>()
  for (const [c, s] of stands) {
    if (shutAprons.some(([, all]) => all.includes(s))) { say(c, 'repeated'); continue }
    const cones = closeStand(airport, s, openTaxiways, c.lasts)
    if (cones) collect(c, () => [cones])
    else say(c, 'in-the-way')
    if (c.works && cones && (repaired.get(c.source) ?? 0) < 3) {
      // Aircraft pass closer to a stand than to anything else, so only this much room.
      const inside = build(standWork(s.radius, c.lasts, c.works, s.name), s, s.heading).filter((o) => openTaxiways.every((t) => clearOf(o, t, t.width / 2 + 8)) && !cones.some((x) => touching(x, o)))
      add(inside, c.source, 3)
      repaired.set(c.source, (repaired.get(c.source) ?? 0) + 1)
    }
  }

  // Then who works there. Machines keep away from all the pavement in use, and from everything placed before them.
  const openRunways = airport.runways.filter((r) => !runways.some(([, x]) => x === r))
  const free = (p: Point, radius: number, wing: number) =>
    openRunways.every((r) => toRunway(p, r) > HOLD + radius) && openTaxiways.every((t) => clearOf(p, t, t.width / 2 + wing + radius)) && groups.every((g) => g.objects.every((o) => distance(o, p) > radius + 3))
  /** What tells one place from another, for scenes that are not all alike. */
  const wordsOf = (p: Point) => `${p.lat.toFixed(4)} ${p.lon.toFixed(4)}`
  /** Cones around something in the way, and the operations car beside it. */
  const surround = (s: Site, given: Point, tell: (what: Problem['what'], name?: string) => void) => {
    const runway = airport.runways.find((r) => toRunway(given, r) <= HOLD), stand = airport.stands.find((x) => distance(x, given) < x.radius)
    const lanes = airport.taxiways.filter((t) => t.kind !== 'runway' && t.kind !== 'parking')
    const lane = lanes.map((t) => ({ t, off: toSegment(given, t) - t.width / 2 })).sort((a, b) => a.off - b.off)[0]
    let at = given, heading = airport.runways[0]?.heading ?? 0, closed = !!s.shut || !!s.wide, car: ObjectKind = 'pickup'
    if (runway) {
      const { ahead } = onRunway(runway, given)
      closed = runways.some(([c, r]) => {
        const section = r === runway && !c.taxiable ? sectionOf(airport, c, r) : 'unknown'
        return section === null || (section !== 'unknown' && ahead >= section[0] && ahead <= section[1])
      })
      if (!closed) return tell('open-runway', runway.ends.join('/'))
      heading = runway.heading
    } else if (lane && lane.off < (stand ? 0 : 15)) {
      // A position to the second is only good to some fifteen metres: it is on the taxiway, not beside it.
      at = nearestOn(given, lane.t)
      heading = bearing(lane.t.from, lane.t.to)
      closed ||= taxiways.some((c) => c.name === lane.t.name.toUpperCase())
    } else if (stand) {
      heading = stand.heading
      // On the apron they come with the cart.
      car = 'utility-cart'
      closed ||= stands.some(([, x]) => x === stand) || shutAprons.some(([, all]) => all.includes(stand))
    }
    if (!closed) return tell('still-open')
    // What lies across a taxiway blocks it. The others stay in use.
    const across = new Set(lanes.filter((t) => !clearOf(at, t, t.width / 2)).map((t) => t.name)), others = openTaxiways.filter((t) => !across.has(t.name))
    const clear = (o: Point, room: number) => others.every((t) => clearOf(o, t, t.width / 2 + room)) && openRunways.every((r) => toRunway(o, r) > HOLD)
    const paved = (p: Point) => airport.taxiways.some((t) => !clearOf(p, t, t.width / 2)) || airport.runways.some((r) => toRunway(p, r) === 0) || airport.stands.some((x) => distance(x, p) < x.radius)
    const placed = groups.flatMap((g) => g.objects), around = loosen((s.wide ? AROUND_AIRCRAFT : s.hole && paved(at) ? AROUND_HOLE : AROUND_SPOT).props.map((p) => [p.kind === 'pickup' ? { ...p, kind: car } : p]), wordsOf(at)).flat()
    const turns = [0, 180, 90, 270], ways = turns.map((turn) => build(around, at, heading + turn))
    const fits = ways.findIndex((g) => g.every((o) => o.kind !== car || (paved(o) && clear(o, 4) && !placed.some((x) => touching(x, o)))))
    // With no room for the car, the cones stay.
    const kept = (ways[fits] ?? ways[0].filter((o) => o.kind !== car)).filter((o) => clear(o, 1))
    if (kept.length < 3) return tell('in-the-way')
    add(kept, s.source)
    const long = (o: PlannedObject) => build([{ kind: o.kind, ahead: SIZE[o.kind].front, right: 0, heading: 0 }, { kind: o.kind, ahead: -SIZE[o.kind].back, right: 0, heading: 0 }], o, o.heading)
    const help = build([...(s.wide ? [TOWS] : []), ...(s.fire ? [s.wide ? FIGHTS.aircraft : FIGHTS.spill] : [])], at, heading + turns[Math.max(0, fits)])
    // They are tall: a wing has to pass beside them.
    for (const o of help) if ([o, ...long(o)].every((p) => paved(p) && clear(p, 12)) && ![...placed, ...kept].some((x) => touching(x, o))) add([o], s.source, 3)
  }
  /** Works on the ground beside something, where the notice says and as near as they may be to what is in use. */
  const settle = (s: Site, { of, between, side: said, near }: Beside, tell: (what: Problem['what'], name?: string) => void) => {
    let side = said
    const mows = s.job === 'mowing', longest = airport.runways.toSorted((a, b) => b.length - a.length)[0]
    /** Where along a runway a taxiway is that does not reach it. */
    const abeam = (r: Runway, { name }: Reference) => named(airport, name).flatMap((t) => [t.from, t.to]).map((p) => onRunway(r, p)).filter((p) => Math.abs(p.ahead) < r.length / 2).sort((a, b) => Math.abs(a.right) - Math.abs(b.right))[0]?.ahead
    /** Where they may be next to: a line, and how far from it, to where the grass is free. */
    const lines: { from: Point; to: Point; away: number }[] = []
    if (of?.kind === 'taxiway') {
      const segments = segmentsOf(airport, { kind: 'taxiway', name: of.name, ...(between && { between }) })
      if (!segments?.length) return tell(named(airport, of.name).length ? 'unknown-stretch' : 'no-taxiway', of.name)
      const meets = near && placeOf(airport, { kind: 'works', at: null, meets: [of, near] }), far = (t: TaxiSegment) => (meets ? toSegment(meets, t) : -distance(t.from, t.to))
      // A taxiway has a left and a right only for whoever goes somewhere.
      const end = between && placeOf(airport, { kind: 'works', at: null, meets: [of, between[1]] })
      if (!end && typeof side === 'string') side = undefined
      for (const t of segments.toSorted((a, b) => far(a) - far(b))) { const back = !!end && distance(t.from, end) < distance(t.to, end); lines.push({ from: back ? t.to : t.from, to: back ? t.from : t.to, away: wing(t.width) }) }
    } else {
      const r = of ? findRunway(airport, of.name) : longest
      if (!r) return tell('no-runway', of?.name)
      const half = r.length / 2, [a, b] = between?.map((x) => positionOn(airport, r, x)) ?? []
      if (between && (a == null || b == null)) return tell('unknown-stretch', r.ends.join('/'))
      const at = of?.kind === 'threshold' ? endOf(r, of.name) * (half - 150) : near ? positionOn(airport, r, near) ?? abeam(r, near) : null, [from, to] = a != null && b != null ? [a, b] : at != null ? [at - 150, at + 150] : [-half, half]
      // Left and right are those of whoever lands in the direction that the notice gives first.
      const back = of?.name && endOf(r, of.name.split('/')[0]) > 0 && from < to
      lines.push({ from: alongRunway(r, back ? to : from), to: alongRunway(r, back ? from : to), away: r.width / 2 + HOLD + 3 })
    }
    const job = s.job ?? 'general', words = wordsOf(lines[0].from), site = mows ? null : workSite(job, 'small', null, s.lasts, 2, words), [half, deep] = site ? [site.half, site.side] : [26, 9]
    const roomy = (p: Point, heading: number) => {
      const reach = Math.hypot(half, deep), round = airport.taxiways.filter((t) => t.kind !== 'runway' && !clearOf(p, t, 40 + reach)), things = groups.flatMap((g) => g.objects.filter((o) => within(p, o, reach + 8)))
      if (airport.stands.some((x) => distance(x, p) < x.radius + 25 + reach)) return false
      return [-1, -0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75, 1].every((k) => [-1, 0, 1].every((j) => {
        const q = offset(p, half * k * Math.sin((heading * Math.PI) / 180) + deep * j * Math.cos((heading * Math.PI) / 180), half * k * Math.cos((heading * Math.PI) / 180) - deep * j * Math.sin((heading * Math.PI) / 180))
        return airport.runways.every((r) => toRunway(q, r) > HOLD) && round.every((t) => clearOf(q, t, wing(t.width) - 0.5)) && things.every((o) => distance(o, q) > 8)
      }))
    }
    const found: Point[] = [], wanted = mows && !between && !near && of?.kind !== 'taxiway' && distance(lines[0].from, lines[0].to) > 1800 ? 2 : 1
    for (const k of wanted > 1 ? [0.3, 0.7, 0.4, 0.6, 0.2, 0.8, 0.5, 0.1, 0.9] : [0.5, 0.4, 0.6, 0.3, 0.7, 0.2, 0.8, 0.1, 0.9]) for (const { from, to, away } of lines) {
      const heading = bearing(from, to), middle = mix(from, to, k), right = typeof side === 'number' ? Math.sin(((side - heading) * Math.PI) / 180) : side === 'left' ? -1 : side ? 1 : 0
      // The north side of what goes north is no side of it.
      for (const way of Math.abs(right) < 0.35 ? [1, -1] : [right < 0 ? -1 : 1]) {
        const a = ((heading + 90 * way) * Math.PI) / 180, p = offset(middle, (away + deep) * Math.sin(a), (away + deep) * Math.cos(a))
        if (found.length >= wanted || found.some((x) => within(x, p, 300)) || !roomy(p, heading)) continue
        found.push(p)
        if (site) { add(build(site.isolation, p, heading), s.source, 2); add(build(site.front, p, heading), s.source, 3) } else add(build(mowing(), p, found.length > 1 ? heading + 180 : heading), s.source, 3)
      }
    }
    if (!found.length) tell('in-the-way')
  }
  for (const s of sites) {
    const tell = (what: Problem['what'], name: string = s.kind) => problems.push({ what, name, source: s.source })
    if (s.kind === 'blocked') {
      const at = placeOf(airport, s)
      if (!at) tell('no-place')
      else if (distance(at, airport) > FAR) tell('too-far')
      else surround(s, at, tell)
      continue
    }
    if (s.kind === 'lights') { tell('stays-lit'); continue }
    if (!s.at && s.beside) { settle(s, s.beside, tell); continue }
    if (!s.at) { tell('no-place'); continue }
    if (distance(s.at, airport) > FAR) { tell('too-far'); continue }
    const longest = airport.runways.toSorted((a, b) => b.length - a.length)[0]
    const heading = longest?.heading ?? 0
    // The hook of the crane is ahead of it: it points away from the runway.
    const away = longest && onRunway(longest, s.at).right < 0 ? 270 : 90
    // Even on closed pavement: the notice that closes it brings its own machines.
    const site = s.kind === 'crane' ? null : workSite(s.job ?? 'general', 'small', null, 'days', 2, wordsOf(s.at))
    const clear = airport.runways.every((r) => toRunway(s.at!, r) > HOLD) && free(s.at, site ? site.half : 6, 10)
    if (!clear) tell('in-the-way')
    else if (site) { add(build(site.isolation, s.at, heading), s.source, 2); add(build(site.front, s.at, heading), s.source, 3) } else {
      // One that stays for months is a tower crane, unless the notice says another kind.
      const tower = s.tower ?? s.lasts === 'months', roomy = tower && free(s.at, TOWER_ROOM, 10)
      const act = tower ? towerOf(s.height) : undefined
      add([{ kind: tower ? 'tower-crane' : 'crane', ...(act && { act }), heading: (heading + away) % 360, lat: s.at.lat, lon: s.at.lon }], s.source)
      if (roomy) add(build(aroundTower(wordsOf(s.at)), s.at, (heading + away) % 360), s.source, 5)
    }
  }
  /** Whether all of a site, there, keeps away from what is in use and from everything placed before it, and is on the pavement. */
  const fits = (site: WorkSite, objects: PlannedObject[], at: Point, heading: number, own: TaxiSegment[], on: (p: Point) => boolean) => {
    if (![-1, -0.5, 0, 0.5, 1].every((k) => on(build([{ kind: 'cone', ahead: k * site.half, right: 0, heading: 0 }], at, heading)[0]))) return false
    const reach = Math.hypot(site.half, site.side), near = openTaxiways.filter((t) => !clearOf(at, t, t.width / 2 + 12 + reach) && !own.includes(t)), around = Math.hypot(site.half + 4.5, site.side + 4.5)
    return objects.every((o) => openRunways.every((r) => toRunway(o, r) > HOLD) && near.every((t) => clearOf(o, t, t.width / 2 + 12)))
      && groups.every((g) => g.objects.every((o) => { if (!within(at, o, around)) return true; const p = seenFrom(at, heading, o); return Math.abs(p.ahead) > site.half + 4.5 || Math.abs(p.right) > site.side + 4.5 }))
  }
  const working = new Set<string | undefined>()
  /** The biggest site that fits, as near the first place as it goes. One for each notice, even when it closes more than one thing. */
  const work = (c: Closure, biggest: Size, width: number, places: { at: Point; heading: number }[], on: (p: Point) => boolean, own: TaxiSegment[] = []) => {
    if (!c.works || c.taxiable || (c.source !== undefined && working.has(c.source))) return
    const sizes: Size[] = ['large', 'medium', 'small']
    for (const size of sizes.slice(sizes.indexOf(biggest))) {
      const site = workSite(c.works, size, width, c.lasts, c.stage, c.name)
      for (const { at, heading } of places) {
        const layers = [site.isolation, site.front, site.stock].map((props) => build(props, at, heading))
        if (!fits(site, layers.flat(), at, heading, own, on)) continue
        layers.forEach((objects, i) => add(objects, c.source, i + 2))
        working.add(c.source)
        // What serves the people stands on the grass, on whichever side has room.
        const beside = [1, -1].map((way) => build(site.support.map((p) => ({ ...p, right: way * (width / 2 + p.right), heading: way * p.heading })), at, heading)).find((g) => g.every((o) =>
          openRunways.every((r) => toRunway(o, r) > HOLD) && airport.taxiways.every((t) => clearOf(o, t, t.width / 2 + 12) || (!openTaxiways.includes(t) && clearOf(o, t, t.width / 2 + 3))) && airport.stands.every((s) => distance(o, s) > s.radius)
          && !groups.some((x) => x.objects.some((y) => distance(o, y) < 6))))
        add(beside ?? [], c.source, 5)
        return
      }
    }
  }
  for (const [c, r] of runways.toSorted((a, b) => b[1].length - a[1].length)) {
    if (whole.has(r) && (c.part || c.between)) continue
    const section = sectionOf(airport, c, r)
    if (section === 'unknown') continue
    const [from, to] = section ?? [-r.length / 2, r.length / 2], middle = (from + to) / 2
    // As near the middle of the stretch as there is a free place.
    const places = Array.from({ length: 2 * Math.floor((to - from) / 30) + 1 }, (_, i) => ({ at: alongRunway(r, middle + Math.ceil(i / 2) * (i % 2 ? 15 : -15)), heading: r.heading }))
    work(c, c.lasts === 'hours' ? (section ? 'small' : 'medium') : section ? 'medium' : 'large', r.width, places, (p) => { const { ahead } = onRunway(r, p); return ahead > from + 4 && ahead < to - 4 })
  }
  for (const c of taxiways) {
    const segments = segmentsOf(airport, c) ?? [], longest = segments.map((t) => ({ t, length: distance(t.from, t.to) })).sort((a, b) => b.length - a.length)
    const places = longest.flatMap(({ t }) => [0.5, 0.4, 0.6, 0.3, 0.7, 0.2, 0.8].map((k) => ({ at: mix(t.from, t.to, k), heading: bearing(t.from, t.to) })))
    if (longest.length) work(c, c.lasts === 'hours' ? 'small' : 'medium', longest[0].t.width, places, (p) => segments.some((t) => !clearOf(p, t, t.width / 4)), segments)
  }

  // Whatever the notice, nothing stands on a runway that is in use. A runway closed in part keeps its own barriers.
  const touched = new Set(runways.map(([, r]) => r))
  const inUse = airport.runways.filter((r) => !touched.has(r))
  const safe = groups.filter(({ objects: g }) => {
    const hit = inUse.find((r) => g.some((o) => { const p = onRunway(r, o); return Math.abs(p.right) < r.width / 2 + HOLD / 2 && Math.abs(p.ahead) < r.length / 2 + 60 }))
    if (hit) problems.push({ what: 'open-runway', name: hit.ends.join('/'), source: g[0].source })
    return !hit
  })

  // Each group goes in whole or not at all. The works go next to what closes them off.
  const turn = (rank: number) => (rank === 3 ? 2 : rank)
  safe.sort((a, b) => turn(a.rank) - turn(b.rank))
  const objects: PlannedObject[] = [], seen = new Set<string>(), full = new Set<string | undefined>()
  for (const { objects: g, rank } of safe) {
    if (rank > upTo) continue
    // Without the works, no material for them either.
    if (rank > 1 && full.has(g[0].source)) continue
    // Where two rows meet at a corner, or a row meets the cones around something, the first one there stays.
    const fresh = g.filter((o) => !seen.has(objectKey(o)) && !objects.some((x) => inTheWay(x, o)))
    // A ring of cones with nothing inside says little: it gives its place to the works, which stand where nobody passes anyway.
    const inside = rank === 2 ? safe.find((x) => x.rank === 3 && x.objects[0].source === g[0].source)?.objects.length ?? 0 : 0
    if (objects.length + fresh.length + inside > limit) {
      if (!problems.some((p) => p.what === 'too-many' && p.source === g[0].source)) problems.push({ what: 'too-many', name: String(limit), source: g[0].source })
      if (!inside) full.add(g[0].source)
      continue
    }
    for (const o of fresh) { seen.add(objectKey(o)); objects.push(o) }
  }
  return { objects: inStyle(airport, objects), problems }
}

/** The same object, planned twice, has the same key: to the decimetre or so. */
export const objectKey = (o: PlannedObject) => `${o.kind}${o.act ? `:${o.act}` : ''} ${o.lat.toFixed(6)} ${o.lon.toFixed(6)} ${Math.round(o.heading)}`
