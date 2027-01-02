import { existsSync, readdirSync, readFileSync } from 'node:fs'
import { describe, expect, it } from 'vitest'
import { delta, distance, offset } from '../src/shared/geo.ts'
import { readClosures } from '../src/shared/notam/closures.ts'
import { onRunway, planNotices } from '../src/shared/notam/plan.ts'
import { stageAt } from '../src/shared/notam/active.ts'
import { actOf, doing, secondsOf } from '../src/shared/notam/acts.ts'
import { propAt } from '../src/shared/notam/room.ts'
import { aroundTower, standWork, workSite } from '../src/shared/notam/site.ts'
import { FLAT, readPositions, readSites, roomOf, SIZE, SWEPT, UNDER, worksIn, type Prop } from '../src/shared/notam/works.ts'
import type { Airport, Closure, Job, Notam, PlannedObject, Point, Stage, TaxiSegment } from '../src/shared/types.ts'

const origin = { lat: -23.43, lon: -46.47 }
const taxi = (name: string, points: [number, number][]): TaxiSegment[] => points.slice(1).map((p, i) => ({ kind: 'taxi', name, width: 23, from: offset(origin, ...points[i]), to: offset(origin, ...p) }))
// Runway 09/27 with A 200 m to the south, joined at both ends and in the middle; 18/36 crosses it east of there.
const airport: Airport = {
  icao: 'TEST', name: 'Test', ...origin, altitude: 0,
  runways: [
    { ...origin, altitude: 0, heading: 90, length: 3000, width: 45, ends: ['09', '27'] },
    { ...offset(origin, 700, 0), altitude: 0, heading: 180, length: 1600, width: 45, ends: ['18', '36'] },
  ],
  stands: [],
  taxiways: [...taxi('A', [[-1400, -200], [0, -200], [500, -200]]), ...taxi('A1', [[-1400, 0], [-1400, -200]]), ...taxi('A2', [[0, 0], [0, -200]])],
}
const plan = (text: string, a = airport, lasts: Closure['lasts'] = 'days') => planNotices(a, readClosures(text).map((c) => ({ ...c, works: worksIn(text), lasts, source: '0' })), readSites(text).map((s) => ({ ...s, source: '0' })))
const machines = (o: PlannedObject[]) => o.filter((x) => x.kind !== 'barrier' && x.kind !== 'runway-x')
const kindsOf = (o: PlannedObject[]) => [...new Set(o.map((x) => x.kind))]
const onPavement = (o: PlannedObject[]) => machines(o).filter((x) => Math.abs(onRunway(airport.runways[0], x).right) < 22.5)
const metres = (p: Point) => { const { east, north } = delta(origin, p); return [Math.round(east), Math.round(north)] }
const written = (p: Point) => {
  const angle = (v: number, digits: number) => { const s = Math.round(Math.abs(v) * 3600); return [Math.floor(s / 3600), Math.floor(s / 60) % 60, s % 60].map((n, i) => String(n).padStart(i ? 2 : digits, '0')).join('') }
  return `${angle(p.lat, 2)}${p.lat < 0 ? 'S' : 'N'}${angle(p.lon, 3)}${p.lon < 0 ? 'W' : 'E'}`
}

/** A rectangle on the ground: where it is measured from, its heading, and how far it goes ahead, back and to each side. */
interface Box { ahead: number; right: number; heading: number; front: number; back: number; side: number }
function overlap(a: Box, b: Box): boolean {
  // Most of them are far apart.
  const reach = (o: Box) => Math.max(Math.abs(o.front), Math.abs(o.back)) + o.side
  if (Math.abs(a.ahead - b.ahead) + Math.abs(a.right - b.right) > 1.5 * (reach(a) + reach(b))) return false
  const corners = ({ front, back, side, ...p }: Box) => {
    const h = (p.heading * Math.PI) / 180
    return [[front, side], [front, -side], [-back, -side], [-back, side]].map(([f, s]) => [p.ahead + f * Math.cos(h) - s * Math.sin(h), p.right + f * Math.sin(h) + s * Math.cos(h)])
  }
  const [one, two] = [corners(a), corners(b)]
  return [a.heading, a.heading + 90, b.heading, b.heading + 90].every((h) => {
    const along = (c: number[][]) => c.map(([x, y]) => x * Math.cos((h * Math.PI) / 180) + y * Math.sin((h * Math.PI) / 180))
    const [p, q] = [along(one), along(two)]
    return Math.max(...p) > Math.min(...q) + 0.01 && Math.max(...q) > Math.min(...p) + 0.01
  })
}
/** Whether two models, seen from above, touch. Machines may stand on what is flat. */
const touch = (a: Prop, b: Prop) => FLAT.includes(a.kind) === FLAT.includes(b.kind) && overlap({ ...a, ...roomOf(a, b.kind) }, { ...b, ...roomOf(b, a.kind) })
/** What the arms of a machine go over while it works. */
const armsOf = (p: Prop): Box[] => (SWEPT[p.kind] ?? []).map(({ turn, from, to, side, about = 0 }) => { const h = (p.heading * Math.PI) / 180; return { ahead: p.ahead + about * Math.cos(h), right: p.right + about * Math.sin(h), heading: p.heading + turn, front: to, back: -from, side } })
const LOW = ['cone', 'barrier', 'concrete-barrier', 'fence', 'traffic-drum']
/** And what they go over at a moment of the clock. Something parked does nothing, and what keeps to the clock only works when it is where it does. */
const swept = (p: Prop, clock?: number): Box[] => {
  const act = doing(p.kind, p.act)
  if (!act) return actOf(p.kind, p.act) ? [] : armsOf(p)
  const total = secondsOf(act), now = clock === undefined ? -1 : (clock + (act.ahead ?? 0)) % total
  return act.work?.some(([from, to]) => now > from && now < to) ? armsOf(propAt(p, clock!)) : []
}
/** Moments of the clock that find every vehicle in many places of its way next to any other one. */
const MOMENTS = Array.from({ length: 30 }, (_, i) => i * 137.3)
const named = (a: Prop, b: Prop) => `${a.kind} ${a.ahead.toFixed(1)} and ${b.kind} ${b.ahead.toFixed(1)}`
/** What touches what: as they stand, and with those that go about wherever they are by then. */
const clashes = (props: Prop[]) => {
  const goes = props.filter((p) => doing(p.kind, p.act)), stays = props.filter((p) => !doing(p.kind, p.act))
  return [
    ...stays.flatMap((a, i) => stays.slice(i + 1).filter((b) => touch(a, b)).map((b) => named(a, b))),
    ...(goes.length ? MOMENTS : []).flatMap((clock) => { const now = goes.map((p) => propAt(p, clock)); return now.flatMap((a, i) => [...now.slice(i + 1), ...stays].filter((b) => Math.hypot(a.ahead - b.ahead, a.right - b.right) < 18 && touch(a, b)).map((b) => `${named(a, b)} at ${clock.toFixed(0)} s`)) }),
  ]
}
/** Who or what a machine would hit at some moment, whatever each of them is doing. What closes the site is low, and a bucket passes over it. */
const hit = (props: Prop[]) => (props.some((p) => doing(p.kind, p.act)) ? [undefined, ...MOMENTS] : [undefined]).flatMap((clock) => {
  const now = clock === undefined ? props.filter((p) => !doing(p.kind, p.act)) : props.map((p) => propAt(p, clock))
  return props.flatMap((m) => (clock !== undefined && !doing(m.kind, m.act) ? [] : swept(m, clock)).flatMap((box) => now.filter((o) => (o.kind !== m.kind || o.act !== m.act) && !FLAT.includes(o.kind) && !UNDER[m.kind]?.includes(o.kind) && (m.kind === 'roller' || m.kind === 'wheel-loader' || !LOW.includes(o.kind)) && Math.hypot(o.ahead - box.ahead, o.right - box.right) < 14
    && [{ ...o, ...roomOf(o, o.kind) }, ...(doing(o.kind, o.act) ? [] : swept(o))].some((b) => overlap(box, b))).map((o) => `${m.kind} ${m.ahead.toFixed(1)} at ${box.heading} and ${o.kind} ${o.ahead.toFixed(1)}, ${clock ?? 'always'}`)))
})
const JOBS: Job[] = ['general', 'repair', 'slab', 'trench', 'lights', 'resurfacing', 'painting', 'cleaning']

describe('a work site', () => {
  it.each(JOBS)('for %s has nothing inside anything else, and stays within its size and the pavement', (job) => {
    for (const size of ['small', 'medium', 'large'] as const) for (const width of [15, 23, 30, 45, 60, null]) for (const lasts of ['hours', 'days', 'months'] as const) for (const stage of [1, 2, 3, 4] as const) for (const words of ['', 'taxiway B', 'runway 09/27']) {
      const site = workSite(job, size, width, lasts, stage, words), props = [...site.isolation, ...site.front, ...site.stock], name = `${size} ${width} ${lasts} ${stage} ${words}`
      expect(clashes(props), name).toEqual([])
      expect(hit(props), name).toEqual([])
      expect(clashes(site.support)).toEqual([])
      expect(site.side, name).toBeLessThanOrEqual((width ?? 15) / 2)
      for (const p of props) { expect(Math.abs(p.ahead), name).toBeLessThan(site.half); expect(Math.abs(p.right), name).toBeLessThanOrEqual(site.side) }
    }
  }, 60_000)
  it.each(JOBS)('for %s leaves room around what drives, for who works there and for what is parked', (job) => {
    // What fills, empties or waits for another one has to be next to it.
    const PAIRS = [['tipping-truck', 'paver'], ['tipping-truck', 'milling-machine'], ['dump-truck', 'excavator'], ['hood-truck', 'excavator'], ['skid-steer', 'mini-excavator'], ['wheel-loader', 'pit'], ['concrete-mixer', 'new-slab']], LYING = /heap|pallets|pipes|drum/, ROOM = 0.7
    for (const size of ['small', 'large'] as const) for (const width of [15, 23, 45]) for (const stage of [1, 2, 3, 4] as const) for (const words of ['taxiway B', 'runway 09/27']) {
      const site = workSite(job, size, width, 'days', stage, words), props = [...site.front, ...site.stock].filter((p) => !FLAT.includes(p.kind) && !LOW.includes(p.kind) && !LYING.test(p.kind))
      const near = MOMENTS.flatMap((clock) => { const now = props.map((p) => propAt(p, clock)); return now.flatMap((a, i) => (doing(a.kind, a.act)?.way.some(([, ...legs]) => legs.length) ? now : []).filter((b, j) => i !== j && Math.hypot(a.ahead - b.ahead, a.right - b.right) < 18 && !PAIRS.some((two) => two.includes(a.kind) && two.includes(b.kind))
        && (([r]) => overlap({ ...a, front: r.front + ROOM, back: r.back + ROOM, side: r.side + ROOM }, { ...b, ...roomOf(b, a.kind) }))([roomOf(a, b.kind)])).map((b) => `${a.kind} ${a.act} by ${b.kind} ${b.act ?? ''} at ${clock.toFixed(0)} s`)) })
      expect(near, `${size} ${width} ${stage} ${words}`).toEqual([])
    }
  }, 60_000)
  it('has its lights turned to who is working', () => {
    const MACHINES = ['excavator', 'backhoe-loader', 'roller', 'paver', 'milling-machine', 'concrete-mixer', 'paint-truck', 'sweeper', 'pit', 'cracks'], PEOPLE = ['workers', 'workers-kneel', 'workers-rake', 'workers-survey', 'workers-guide']
    const scenes = JOBS.flatMap((job) => [23, 45].flatMap((width) => ([1, 2, 3, 4] as const).flatMap((stage) => ['B', 'C', 'D'].map((name) => workSite(job, 'large', width, 'days', stage, name).front))))
    for (const props of [...scenes, standWork(24), standWork(24, 'days', 'slab')]) for (const light of props.filter((p) => p.kind === 'light-tower')) {
      // The nearest machine at work, or with none the nearest people. The lamps look ahead.
      const near = (kinds: string[]) => props.filter((p) => kinds.includes(p.kind) && p.act !== 'off').map((p) => ({ far: Math.hypot(p.ahead - light.ahead, p.right - light.right), turn: Math.abs(((Math.atan2(p.right - light.right, p.ahead - light.ahead) * 180 / Math.PI - light.heading + 540) % 360) - 180) })).filter((x) => x.far < 14).sort((a, b) => a.far - b.far)[0]
      const lit = near(MACHINES) ?? near(PEOPLE)
      expect(lit).toBeDefined()
      expect(lit.turn).toBeLessThan(75)
    }
  })
  it('is never drawn with a ruler, and is the same each time for the same place', () => {
    const site = (name: string) => workSite('general', 'medium', 23, 'days', 2, name), all = (name: string) => [...site(name).isolation, ...site(name).front, ...site(name).stock]
    expect(all('B')).toEqual(all('B'))
    expect(all('B')).not.toEqual(all('C'))
    for (const name of ['B', 'C', 'D1']) {
      const big = site(name).front.filter((p) => ['excavator', 'dump-truck', 'pickup', 'roller', 'light-tower', 'soil-heap'].includes(p.kind))
      expect(big.length).toBeGreaterThan(6)
      expect(big.filter((p) => p.heading % 90 === 0)).toEqual([])
      const lines = site(name).isolation.filter((p) => p.kind === 'cone' && p.right > 0).map((p) => p.right)
      expect(new Set(lines).size).toBe(lines.length)
    }
  })
  it('is bigger for a bigger closure, and only a large one has people living beside it', () => {
    for (const job of JOBS) {
      const [small, medium, large] = (['small', 'medium', 'large'] as const).map((size) => workSite(job, size, 45))
      expect(small.half).toBeLessThan(medium.half)
      expect(medium.half).toBeLessThan(large.half)
      expect([small, medium, large].map((s) => s.support.length > 0)).toEqual([false, false, true])
      expect(small.stock).toEqual([])
    }
  })
  it('moves on with the dates of the notice, one day at a time', () => {
    const at = (from: string, to: string | null, now: string) => stageAt({ from: Date.parse(from), to: to && Date.parse(to) } as Notam, Date.parse(now))
    const days = ['01', '02', '05', '06', '10', '11', '16', '17', '20'].map((d) => at('2027-03-01T06:00Z', '2027-03-20T18:00Z', `2027-03-${d}T12:00Z`))
    expect(days).toEqual([1, 1, 2, 2, 2, 3, 3, 4, 4])
    expect(at('2027-03-01T06:00Z', '2027-03-20T18:00Z', '2027-03-05T00:01Z')).toBe(at('2027-03-01T06:00Z', '2027-03-20T18:00Z', '2027-03-05T23:59Z'))
    expect([at('2027-03-01T02:00Z', '2027-03-01T09:00Z', '2027-03-01T03:00Z'), at('2027-03-01T02:00Z', null, '2027-08-01T03:00Z')]).toEqual([2, 2])
    const kinds = (job: Job, stage: Stage) => new Set(workSite(job, 'medium', 45, 'days', stage).front.map((p) => p.kind))
    expect([1, 2, 3, 4].map((n) => kinds('trench', n as Stage).has('trench'))).toEqual([false, true, true, false])
    expect([1, 2, 3, 4].map((n) => workSite('resurfacing', 'medium', 45, 'days', n as Stage).front.filter((p) => p.kind === 'fresh-asphalt').length)).toEqual([0, 3, 7, 9])
    expect([1, 2, 3, 4].map((n) => kinds('general', n as Stage).has('excavator'))).toEqual([false, true, false, false])
  })
  it('has the small machines where the work is small, and where it ends', () => {
    const kinds = (job: Job, stage: Stage, size: 'small' | 'medium' | 'large') => { const s = workSite(job, size, 23, 'days', stage); return [...s.front, ...s.stock, ...s.support].filter((p) => p.act !== 'off').map((p) => p.kind) }
    expect(kinds('general', 2, 'small')).toEqual(expect.arrayContaining(['mini-excavator', 'pothole', 'skid-steer', 'soil-heap']))
    expect(kinds('general', 2, 'small')).not.toContain('excavator')
    expect(kinds('general', 2, 'medium')).not.toContain('mini-excavator')
    expect(kinds('general', 4, 'small')).toEqual(expect.arrayContaining(['skid-steer', 'utility-cart']))
    // Lamp after lamp: by hand, with the mini excavator, by hand, with the hoe of a loader.
    expect(kinds('lights', 2, 'large').filter((k) => ['mini-excavator', 'backhoe-loader'].includes(k))).toEqual(['mini-excavator', 'backhoe-loader'])
    expect(kinds('repair', 2, 'large').filter((k) => k === 'utility-cart')).toHaveLength(1)
    // The skid steer stops short of its heap on the other side, and its bucket, 5.7 m ahead of it at most, tips over it.
    const { front } = workSite('general', 'small', 45, 'days', 2), at = (kind: string) => front.find((p) => p.kind === kind && p.act !== 'small')!, [skid, heap] = [propAt(at('skid-steer'), 20), at('soil-heap')]
    const apart = Math.hypot(heap.ahead - skid.ahead, heap.right - skid.right)
    expect(apart).toBeGreaterThan(5.7)
    expect(apart).toBeLessThan(7)
  })
  it('resurfaces in the order of a real one: new asphalt, rollers, paver, lorry, milled surface, milling machine, lorry', () => {
    const line = (stage: Stage) => workSite('resurfacing', 'medium', 45, 'days', stage).front.filter((p) => Math.abs(p.right) < 1.1), where = (stage: Stage, kind: string, mill = false) => line(stage).filter((p) => p.kind === kind && (p.act === 'mill') === mill).map((p) => p.ahead)
    const [fresh, milled, [paver], [mill], rollers] = ['fresh-asphalt', 'milled-strip', 'paver', 'milling-machine', 'roller'].map((kind) => where(2, kind)), lorries = where(2, 'tipping-truck', true), [tipping] = where(2, 'tipping-truck'), joint = Math.max(...fresh) + 3
    expect(Math.min(...milled) - 3).toBeCloseTo(joint)
    expect(Math.abs(paver - joint)).toBeLessThan(3)
    expect(Math.max(...rollers)).toBeLessThan(paver)
    // The surface ends under the drum, and the conveyor, 10 m long, ends over the bed of its lorry.
    expect(mill).toBeCloseTo(Math.max(...milled) + 3)
    expect(lorries).toHaveLength(1)
    expect(mill + 10 > lorries[0] - 4 && mill + 10 < lorries[0] + 1).toBe(true)
    // And the other one stands right behind the hopper that it fills: its back, 4.4 m from its middle, where the paver begins.
    expect(tipping - 4.4 - (paver + 3.4)).toBeCloseTo(0.1)
    // By then everything is milled.
    expect([1, 3, 4].map((n) => [where(n as Stage, 'paver').length, where(n as Stage, 'milling-machine').length])).toEqual([[0, 0], [1, 0], [1, 0]])
  })
  it('paints a line behind the lorry that does it, yellow on a taxiway and white on a runway, and the brooms come before', () => {
    const front = (stage: Stage, width = 45, size: 'small' | 'medium' | 'large' = 'medium') => workSite('painting', size, width, 'hours', stage).front, where = (props: Prop[], kind: string) => props.filter((p) => p.kind === kind)
    for (const [width, line, other] of [[45, 'white-line', 'yellow-line'], [23, 'yellow-line', 'white-line']] as const) for (const size of ['small', 'medium', 'large'] as const) {
      const all = front(2, width, size), trucks = where(all, 'paint-truck'), [truck] = trucks, props = size === 'large' ? all.slice(0, all.findLastIndex((p) => p.kind === 'sweeper')) : all, lines = where(props, line).sort((a, b) => b.ahead - a.ahead)
      // A large one has a second lorry, that comes from the other end.
      expect(trucks.map((p) => p.heading)).toEqual(size === 'large' ? [0, 180] : [0])
      expect(lines.length).toBeGreaterThan(1)
      expect(where(props, other)).toEqual([])
      // Each piece begins where the one before it ends, and the last one where the guns are: 4.4 m behind the middle of the lorry, 1.4 m to its right.
      const ends = Math.max(...Array.from({ length: 84 }, (_, t) => propAt(truck, t).ahead))
      expect([ends - lines[0].ahead - 3, truck.ahead - lines.at(-1)!.ahead + 3]).toEqual([expect.closeTo(4.5), expect.closeTo(4.5)])
      for (const [i, l] of lines.entries()) { expect(lines[0].ahead - l.ahead).toBeCloseTo(6 * i); expect(l.right - truck.right).toBeCloseTo(1.4); expect(l.heading).toBe(0) }
      // Nobody stands on what is wet.
      for (const p of props.filter((p) => !FLAT.includes(p.kind) && p.kind !== 'paint-truck')) expect(Math.abs(p.right - lines[0].right) - SIZE[p.kind].side > 0.3 || p.ahead > lines[0].ahead + 3, p.kind).toBe(true)
    }
    expect([1, 2, 3, 4].map((n) => (['sweeper', 'paint-truck', 'white-line'] as const).map((k) => where(front(n as Stage), k).length > 0))).toEqual([[true, false, false], [true, true, true], [false, true, true], [false, false, true]])
  })
  it('is swept: when that is all there is to do, and when the machines are gone', () => {
    const sweepers = (job: Job, stage: Stage, size: 'small' | 'medium' | 'large' = 'medium') => workSite(job, size, 45, 'days', stage).front.filter((p) => p.kind === 'sweeper').length
    expect((['small', 'medium', 'large'] as const).map((size) => sweepers('cleaning', 2, size))).toEqual([1, 2, 3])
    for (const job of ['general', 'repair', 'slab', 'trench'] as const) expect([1, 2, 3, 4].map((n) => sweepers(job, n as Stage)), job).toEqual([0, 0, 0, 1])
    // What the milling machine left, before the new asphalt.
    expect(sweepers('resurfacing', 2, 'large')).toBe(1)
  })
  it('is alive, whatever is being built: machines at work, and people who do something', () => {
    const moves = readdirSync('models').filter((kind) => existsSync(`models/${kind}/model.py`) && /^ *(moving|alive|tips)\(/m.test(readFileSync(`models/${kind}/model.py`, 'utf8')))
    expect(moves).toEqual(expect.arrayContaining(Object.keys(SWEPT)))
    for (const job of JOBS) for (const size of ['small', 'medium', 'large'] as const) for (const stage of [1, 2, 3, 4] as const) {
      const { front, stock } = workSite(job, size, 45, 'days', stage), alive = [...front, ...stock].filter((p) => moves.includes(p.kind))
      expect(alive.filter((p) => p.kind.startsWith('workers')).length, `${job} ${size} ${stage}`).toBeGreaterThan(0)
      // A few lamps are changed by hand, and the lorry that paints only has its lamps going.
      if ((stage === 2 || stage === 3) && job !== 'painting' && !(job === 'lights' && size === 'small')) expect(alive.filter((p) => !p.kind.startsWith('workers')).length, `${job} ${size} ${stage}`).toBeGreaterThan(0)
    }
  })
  it('pours concrete in the order of a real one: the hoe opens it, the mixer backs up to the boards, and people level it', () => {
    const front = (stage: Stage, job: Job = 'slab', size: 'small' | 'medium' = 'medium') => workSite(job, size, 45, 'days', stage).front, kinds = (...a: Parameters<typeof front>) => front(...a).map((p) => p.kind)
    expect([1, 2, 3, 4].map((n) => (['backhoe-loader', 'concrete-mixer', 'new-slab'] as const).map((k) => kinds(n as Stage).includes(k)))).toEqual([[false, false, false], [true, true, true], [true, true, true], [false, false, true]])
    for (const props of [front(2), front(3), standWork(12, 'days', 'slab')]) {
      const slab = props.find((p) => p.kind === 'new-slab')!, mixer = props.find((p) => p.kind === 'concrete-mixer')!
      // The chute ends 5.7 m behind it, over the part that is not full yet.
      expect(mixer.ahead - 5.74 - slab.ahead).toBeGreaterThan(0.9)
      expect(mixer.ahead - 5.74 - slab.ahead).toBeLessThan(1.7)
    }
    // A short trench is opened with the hoe, and the pipes come on the lorry with the crane.
    expect([kinds(2, 'trench', 'small').includes('backhoe-loader'), kinds(2, 'trench').includes('excavator'), kinds(1, 'trench').includes('crane-lorry')]).toEqual([true, true, true])
  })
  it('shows what the notice says is being done', () => {
    const jobs: [string, Job][] = [
      ['RWY 09/27 CLSD DUE RESURFACING', 'resurfacing'], ['PISTA 09/27 FECHADA DEVIDO RECAPEAMENTO', 'resurfacing'], ['TWY A CLSD DUE PAVEMENT REPAIR', 'repair'], ['TWY A FECHADA DEVIDO OBRAS DE TAPA-BURACO', 'repair'],
      ['TWY A CLSD DUE WIP DRAINAGE', 'trench'], ['TWY A CLSD DUE SLAB REPLACEMENT', 'slab'], ['STAND 52 CLSD DUE CONCRETE REPAIRS', 'slab'], ['TWY A FECHADA DEVIDO SUBSTITUICAO DE PLACAS DE CONCRETO', 'slab'],
      ['TWY A CLSD DUE WIP. CONCRETE BARRIERS IN PLACE', 'general'], ['TWY A FECHADA DEVIDO OBRAS E TROCA DE PLACAS DE SINALIZACAO', 'general'], ['TWY A FECHADA DEVIDO OBRAS DE DRENAGEM', 'trench'], ['RWY 09/27 CLSD DUE RWY EDGE LGT MAINT', 'lights'], ['RWY 09/27 CLSD DUE REPLACEMENT OF THE RWY CENTRELINE LIGHTS WIP', 'lights'],
      ['PISTA 09/27 FECHADA DEVIDO MANUTENCAO DO BALIZAMENTO', 'lights'], ['TWY A CLSD DUE WIP. AREA MARKED AND LGTD', 'general'], ['TWY A CLSD DUE WIP', 'general'],
      ['RWY 09/27 CLSD DUE PAINTING', 'painting'], ['RWY 16/34 CLSD, PAINT WIP', 'painting'], ['TWY A CLSD DUE TO REMARKING WIP', 'painting'], ['RWY 02/20 CLSD DUE WIP (REPAIR OF PAVEMENT MARKINGS AND DE-RUBBERIZING)', 'painting'], ['PISTA 09/27 FECHADA DEVIDO SERVICO DE PINTURA', 'painting'], ['PISTA 09/27 FECHADA DEVIDO OBRAS DE SINALIZACAO HORIZONTAL', 'painting'],
      ['RWY 09/27 CLSD DUE SWEEPING IN PROGRESS', 'cleaning'], ['RWY 07L/25R CLSD DUE TO RUBBER DEPOSIT REMOVAL', 'cleaning'], ['TWY D CLSD DUE TO FOD', 'cleaning'], ['PISTA 09/27 FECHADA DEVIDO REMOCAO DE BORRACHA', 'cleaning'], ['PISTA 10/28 CERRADA DEBIDO LIMPIEZA', 'cleaning'],
      // What needs more than a brush says what it is.
      ['RWY 09/27 CLSD DUE RESURFACING AND PAINTING', 'resurfacing'], ['TWY A CLSD DUE JOINT FILLING AND CLEANING WIP', 'cleaning'], ['TWY A CLSD DUE WIP. DAY AND NIGHT MARKING', 'general'],
    ]
    for (const [text, job] of jobs) expect(worksIn(text), text).toBe(job)
    for (const text of ['RWY 09/27 CLSD', 'RWY 09/27 CLSD DUE POTHOLE', 'RWY 09/27 CLSD. RWY EDGE LGT U/S', 'WIP COMPLETED', 'RWY 09/27 CLSD. DAY MARKING PROVIDED', 'RWY 09/27 CLSD. WHITE CROSSES PAINTED AT THR', 'TWY A PAINTED YELLOW']) expect(worksIn(text), text).toBeNull()
  })
  it('stands on the closed runway, away from the taxiways and the other runway in use', () => {
    const { objects, problems } = plan('RWY 09/27 CLSD DUE WIP', { ...airport, runways: [airport.runways[0], { ...airport.runways[1], ...offset(origin, 700, 900) }] })
    const site = onPavement(objects)
    expect(problems).toEqual([])
    expect(objects.map((o) => o.kind)).toEqual(expect.arrayContaining(['excavator', 'dump-truck', 'roller', 'light-tower', 'workers', 'fence', 'cone', 'pit', 'patch', 'arrow-board', 'gravel-heap', 'soil-heap', 'container', 'van']))
    expect(site.length).toBeGreaterThan(30)
    for (const o of machines(objects)) {
      expect(Math.abs(onRunway(airport.runways[0], o).right)).toBeLessThan(22.5 + 10)
      expect(Math.abs(metres(o)[0])).toBeGreaterThan(11.5 + 12 - 1) // A2 is in use
    }
  })
  it('keeps clear of a runway that crosses and stays open', () => {
    for (const o of machines(plan('PISTA 09/27 FECHADA DEVIDO OBRAS').objects)) expect(Math.abs(onRunway(airport.runways[1], o).right)).toBeGreaterThan(22.5 + 40)
  })
  it('fits a taxiway, a stretch of one, and the closed part of a runway', () => {
    const taxiway = machines(plan('TWY A CLSD DUE WIP').objects)
    expect(kindsOf(taxiway)).toEqual(expect.arrayContaining(['excavator', 'roller', 'soil-heap']))
    for (const o of taxiway) expect(Math.abs(metres(o)[1] + 200)).toBeLessThan(11.5)
    const stretch = machines(plan('TWY A CLSD BTN TWY A1 AND TWY A2 DUE WIP').objects)
    expect(kindsOf(stretch)).toContain('excavator')
    for (const o of stretch) { expect(Math.abs(metres(o)[1] + 200)).toBeLessThan(11.5); expect(metres(o)[0]).toBeGreaterThan(-1380); expect(metres(o)[0]).toBeLessThan(-20) }
    const part = machines(plan('RWY 27 FST 400M CLSD DUE MAINT').objects)
    expect(kindsOf(part)).toContain('excavator')
    for (const o of part) expect(metres(o)[0]).toBeGreaterThan(1100)
  })
  it('is smaller when it goes away the same day, or where there is no room for more', () => {
    const has = (lasts: 'hours' | 'days') => kindsOf(plan('TWY A CLSD DUE WIP', airport, lasts).objects).includes('gravel-heap')
    expect([has('hours'), has('days')]).toEqual([false, true])
    expect(kindsOf(plan('RWY 27 FST 60M CLSD DUE WIP').objects)).not.toContain('gravel-heap')
  })
  it('is only there when people work on closed pavement', () => {
    for (const text of ['RWY 09/27 CLSD', 'PISTA 09/27 FECHADA DEVIDO INSPECAO', 'RWY 09/27 CLSD FOR LDG AND TKOF DUE WIP', 'RWY 09 FST 25M CLSD DUE WIP']) expect(kindsOf(plan(text).objects).filter((k) => !['runway-x', 'barrier'].includes(k)), text).toEqual([])
  })
  it('comes once for each notice', () => expect(machines(plan('AD CLSD DUE WIP', airport, 'hours').objects).filter((o) => o.kind === 'excavator')).toHaveLength(1))
  it('loses what serves it first when there are too many objects, and never the closure', () => {
    const all = (limit: number) => planNotices(airport, readClosures('RWY 09/27 CLSD DUE WIP').map((c) => ({ ...c, works: 'general' as const, source: '0' })), [], limit)
    const whole = all(500).objects, short = all(whole.length - 1)
    expect(kindsOf(whole)).toContain('container')
    expect(kindsOf(short.objects)).not.toContain('container')
    expect(kindsOf(short.objects)).toContain('gravel-heap')
    expect(short.problems.map((p) => p.what)).toEqual(['too-many'])
    expect(kindsOf(all(20).objects).filter((k) => k !== 'runway-x' && k !== 'barrier')).toEqual([])
  })
})

describe('works on a closed stand', () => {
  const stand = (radius: number): Airport => ({ ...airport, stands: [51, 52, 53, 54].map((n) => ({ name: String(n), heading: 180, radius, ...offset(origin, -900 + 60 * (n - 50), -270) })) })
  it('stay inside it', () => {
    const a = stand(24), { objects } = plan('STAND 52 CLSD DUE WIP', a), inside = objects.filter((o) => !['cone', 'barrier', 'barricade'].includes(o.kind))
    expect(kindsOf(inside)).toEqual(expect.arrayContaining(['workers-kneel', 'workers-rake', 'backhoe-loader', 'fence']))
    for (const o of inside) expect(distance(o, a.stands[1])).toBeLessThan(24)
    for (const radius of [10, 14, 24]) for (const job of ['general', 'slab', 'painting', 'cleaning'] as const) {
      for (const words of ['', '51', '52', 'A3']) {
        const props = standWork(radius, 'days', job, words)
        expect(clashes(props)).toEqual([])
        expect(hit(props)).toEqual([])
        for (const p of props) expect(Math.hypot(p.ahead, p.right)).toBeLessThan(radius)
      }
    }
  })
  it('need room, and are on three of them at most', () => {
    expect(standWork(8)).toEqual([])
    expect(plan('STANDS 51 TO 54 CLSD DUE WIP', stand(24)).objects.filter((o) => o.kind === 'backhoe-loader')).toHaveLength(3)
    expect(plan('STAND 52 CLSD', stand(24)).objects.some((o) => o.kind.startsWith('workers'))).toBe(false)
  })
})

describe('a taxiway in use across a closed runway', () => {
  // C goes from one side to the other, 600 m west of the middle.
  const across: Airport = { ...airport, runways: [airport.runways[0]], taxiways: [...airport.taxiways, ...taxi('C', [[-600, -200], [-600, 0], [-600, 200]])] }
  const near = (o: PlannedObject[]) => o.filter((x) => Math.abs(metres(x)[0] + 600) < 60)
  it('stays open, with barriers on the runway on both sides of it', () => {
    const o = near(plan('RWY 09/27 CLSD', across).objects)
    expect(new Set(o.map((x) => metres(x)[0]))).toEqual(new Set([-627, -574]))
    for (const x of o) expect(Math.abs(metres(x)[1])).toBeLessThan(22.5)
    expect(o.filter((x) => metres(x)[0] < -600).every((x) => Math.round(x.heading) === 90)).toBe(true)
  })
  it('is blocked when it is closed too', () => {
    const o = near(plan('RWY 09/27 CLSD. TWY C CLSD', across).objects)
    for (const x of o) expect(Math.abs(metres(x)[1])).toBeGreaterThan(40)
  })
  it('sends the X behind the barriers when it crosses at the threshold', () => {
    const end: Airport = { ...across, taxiways: [...airport.taxiways, ...taxi('C', [[-1440, -200], [-1440, 0], [-1440, 200]])] }
    const x = plan('RWY 09/27 CLSD', end).objects.filter((o) => o.kind === 'runway-x').map((o) => metres(o)[0]).sort((a, b) => a - b)
    expect(x[0]).toBeGreaterThan(-1440 + 26)
    expect(x[1]).toBe(1440)
  })
})

describe('positions', () => {
  it.each(['232614S0462830W', '23 26 14S 046 28 30W', '232614.0S 0462830.0W', 'S232614 W0462830', '23°26\'14"S 046°28\'30"W', '232614S/0462830W'])('are read from %s', (text) => {
    const [p, ...more] = readPositions(`CRANE PSN ${text}, HGT 45M`)
    expect(more).toEqual([])
    expect([p.lat, p.lon]).toEqual([expect.closeTo(-23.43722, 4), expect.closeTo(-46.475, 4)])
  })
  it('to the minute, or with a typo, are not a place', () => expect(['2326S04628W', '237614S0462830W', '232614S'].flatMap(readPositions)).toEqual([]))
})

describe('a crane', () => {
  const crane = (east: number, north: number, rest = 'HGT 45M AGL') => plan(`GUINDASTE PSN ${written(offset(origin, east, north))} ${rest}`)
  it('stands where the notice says, and points away from the runway', () => {
    const { objects, problems } = crane(-600, 400)
    expect([objects.length, objects[0].kind, objects[0].heading, problems]).toEqual([1, 'crane', 0, []])
    expect(distance(objects[0], offset(origin, -600, 400))).toBeLessThan(25)
    expect(crane(-600, -600).objects[0].heading).toBe(180)
  })
  it('is not placed on pavement, far away, or without a position', () => {
    expect([crane(-600, 0), crane(-600, -200), crane(40_000, 0), plan('CRANE ERECTED NEAR APRON'), plan('WIP ON RWY 09/27')].map((p) => [p.objects.length, p.problems.map((x) => `${x.what} ${x.name}`)])).toEqual([
      [0, ['in-the-way crane']], [0, ['in-the-way crane']], [0, ['too-far crane']], [0, ['no-place crane']], [0, ['no-place works']],
    ])
  })
  it('is a tower crane when the notice says so, when it is very tall, or when it stays for months', () => {
    const at = written(offset(origin, -600, 400)), tower = (text: string) => readSites(`${text} PSN ${at}`)[0]?.tower
    for (const text of ['TOWER CRANE ERECTED', 'GRUA INSTALADA', 'GUINDASTE DE TORRE', 'GUINDASTE TIPO GRUA', 'FIXED CRANE', 'CRANE HGT 60M AGL', 'GUINDASTE ALTURA 75M', 'CRANES 250FT AGL', 'CRANE MAX HEIGHT 200 FT']) expect(tower(text), text).toBe(true)
    for (const text of ['MOBILE CRANE HGT 60M AGL', 'GUINDASTE MOVEL', 'GUINDASTES TELESCOPICOS ALTURA 70M', 'GRUA MOVIL']) expect(tower(text), text).toBe(false)
    for (const text of ['CRANE', 'CRANE HGT 45M AGL', 'CRANE HGT 150FT', 'CRANE ELEV 850M', 'CRANE HGT 2600FT AMSL', 'GUINDASTE HGT 790M MSL']) expect(tower(text), text).toBeUndefined()
    const for_ = (lasts: Closure['lasts'], text: string) => planNotices(airport, [], readSites(`${text} PSN ${at}`).map((s) => ({ ...s, lasts }))).objects.map((o) => o.kind)
    expect([for_('months', 'CRANE')[0], for_('days', 'CRANE')[0], for_('months', 'MOBILE CRANE')[0]]).toEqual(['tower-crane', 'crane', 'crane'])
  })
  it('of the tower kind has a fence and what runs it around its foot, where there is room', () => {
    const at = (east: number, north: number) => plan(`TOWER CRANE PSN ${written(offset(origin, east, north))}`).objects
    expect(kindsOf(at(-600, 400))).toEqual(expect.arrayContaining(['tower-crane', 'fence', 'generator', 'container', 'workers-guide']))
    for (const words of ['', 'a', 'b', 'c']) {
      expect(clashes([{ kind: 'tower-crane', ahead: 0, right: 0, heading: 0 }, ...aroundTower(words)])).toEqual([])
      for (const p of aroundTower(words)) expect(Math.hypot(p.ahead, p.right)).toBeLessThan(14)
    }
    // Nearer the runway there is only room for the crane.
    expect(planNotices(airport, [], [{ kind: 'crane', at: offset(origin, -700, -72), tower: true }]).objects.map((o) => o.kind)).toEqual(['tower-crane'])
  })
  it('may be several, or gone', () => {
    const at = [[-600, 400], [-500, 420]].map(([e, n]) => written(offset(origin, e, n))).join(' AND ')
    expect(plan(`CRANES AT ${at}`).objects).toHaveLength(2)
    expect(plan(`CRANE OPR WI AREA ${at}`).objects).toHaveLength(1)
    expect(plan(`CRANE AT ${at} REMOVED`)).toEqual({ objects: [], problems: [] })
  })
})

it('works with a position and nothing closed get a site beside the pavement', () => {
  const kinds = kindsOf(plan(`OBRAS PSN ${written(offset(origin, -600, 400))}`).objects)
  expect(kinds).toEqual(expect.arrayContaining(['mini-excavator', 'dump-truck', 'workers', 'cone']))
  expect(kinds.filter((k) => FLAT.includes(k))).toEqual([]) // there is no pavement to break
  expect(readSites('ILS RWY 09 U/S DUE MAINT')).toEqual([])
})
