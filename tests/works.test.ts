import { describe, expect, it } from 'vitest'
import { delta, distance, offset } from '../src/shared/geo.ts'
import { readClosures } from '../src/shared/notam/closures.ts'
import { onRunway, planNotices } from '../src/shared/notam/plan.ts'
import { hasWorks, NARROW, readPositions, readSites, SIZE, WIDE, type Prop } from '../src/shared/notam/works.ts'
import type { Airport, PlannedObject, Point, TaxiSegment } from '../src/shared/types.ts'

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
const plan = (text: string, a = airport) => planNotices(a, readClosures(text).map((c) => ({ ...c, works: hasWorks(text), source: '0' })), readSites(text).map((s) => ({ ...s, source: '0' })))
const machines = (o: PlannedObject[]) => o.filter((x) => x.kind !== 'barrier' && x.kind !== 'runway-x')
const metres = (p: Point) => { const { east, north } = delta(origin, p); return [Math.round(east), Math.round(north)] }
const written = (p: Point) => {
  const angle = (v: number, digits: number) => { const s = Math.round(Math.abs(v) * 3600); return [Math.floor(s / 3600), Math.floor(s / 60) % 60, s % 60].map((n, i) => String(n).padStart(i ? 2 : digits, '0')).join('') }
  return `${angle(p.lat, 2)}${p.lat < 0 ? 'S' : 'N'}${angle(p.lon, 3)}${p.lon < 0 ? 'W' : 'E'}`
}

/** Whether two models, seen from above, touch. */
function touch(a: Prop, b: Prop): boolean {
  const corners = (p: Prop) => {
    const { front, back, side } = SIZE[p.kind], h = (p.heading * Math.PI) / 180
    return [[front, side], [front, -side], [-back, -side], [-back, side]].map(([f, s]) => [p.ahead + f * Math.cos(h) - s * Math.sin(h), p.right + f * Math.sin(h) + s * Math.cos(h)])
  }
  const [one, two] = [corners(a), corners(b)]
  return [a.heading, a.heading + 90, b.heading, b.heading + 90].every((h) => {
    const along = (c: number[][]) => c.map(([x, y]) => x * Math.cos((h * Math.PI) / 180) + y * Math.sin((h * Math.PI) / 180))
    const [p, q] = [along(one), along(two)]
    return Math.max(...p) > Math.min(...q) && Math.max(...q) > Math.min(...p)
  })
}

describe('a work site', () => {
  it.each([['on a runway', WIDE], ['on a taxiway', NARROW]])('%s has nothing inside anything else, and fits its circle', (_, { props, radius, side }) => {
    const hits = props.flatMap((a, i) => props.slice(i + 1).filter((b) => touch(a, b)).map((b) => `${a.kind} and ${b.kind}`))
    expect(hits).toEqual([])
    for (const p of props) { expect(Math.hypot(p.ahead, p.right)).toBeLessThan(radius); expect(Math.abs(p.right)).toBeLessThanOrEqual(side) }
  })
  it('stands on the closed runway, away from the taxiways and the other runway in use', () => {
    const { objects, problems } = plan('RWY 09/27 CLSD DUE WIP', { ...airport, runways: [airport.runways[0], { ...airport.runways[1], ...offset(origin, 700, 900) }] })
    const site = machines(objects)
    expect(problems).toEqual([])
    expect(site.map((o) => o.kind)).toEqual(expect.arrayContaining(['excavator', 'dump-truck', 'roller', 'pickup', 'light-tower', 'workers', 'fence', 'cone']))
    for (const o of site) {
      expect(Math.abs(onRunway(airport.runways[0], o).right)).toBeLessThan(22.5)
      expect(Math.abs(metres(o)[0])).toBeGreaterThan(30) // A2 is in use
      for (const other of objects.filter((x) => !site.includes(x))) expect(distance(o, other)).toBeGreaterThan(5)
    }
  })
  it('keeps clear of a runway that crosses and stays open', () => {
    for (const o of machines(plan('PISTA 09/27 FECHADA DEVIDO OBRAS').objects)) expect(Math.abs(onRunway(airport.runways[1], o).right)).toBeGreaterThan(22.5 + 40)
  })
  it('fits a taxiway, and the closed part of a runway', () => {
    const taxiway = machines(plan('TWY A CLSD DUE WIP').objects)
    expect(taxiway.length).toBe(NARROW.props.length)
    for (const o of taxiway) expect(Math.abs(metres(o)[1] + 200)).toBeLessThan(11.5)
    const part = machines(plan('RWY 27 FST 400M CLSD DUE MAINT').objects)
    expect(part.length).toBe(WIDE.props.length)
    for (const o of part) expect(metres(o)[0]).toBeGreaterThan(1100)
  })
  it('is only there when people work on closed pavement', () => {
    for (const text of ['RWY 09/27 CLSD', 'PISTA 09/27 FECHADA DEVIDO INSPECAO', 'RWY 09/27 CLSD FOR LDG AND TKOF DUE WIP', 'RWY 09 FST 60M CLSD DUE WIP']) expect(machines(plan(text).objects), text).toEqual([])
  })
  it('comes once for each notice', () => expect(machines(plan('AD CLSD DUE WIP').objects).filter((o) => o.kind === 'excavator')).toHaveLength(1))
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
    expect([crane(-600, 0), crane(-600, -200), crane(40_000, 0), plan('CRANE ERECTED NEAR APRON'), plan('WIP ADJ TWY A')].map((p) => [p.objects.length, p.problems.map((x) => `${x.what} ${x.name}`)])).toEqual([
      [0, ['in-the-way crane']], [0, ['in-the-way crane']], [0, ['too-far crane']], [0, ['no-place crane']], [0, ['no-place works']],
    ])
  })
  it('may be several, or gone', () => {
    const at = [[-600, 400], [-500, 420]].map(([e, n]) => written(offset(origin, e, n))).join(' AND ')
    expect(plan(`CRANES AT ${at}`).objects).toHaveLength(2)
    expect(plan(`CRANE OPR WI AREA ${at}`).objects).toHaveLength(1)
    expect(plan(`CRANE AT ${at} REMOVED`)).toEqual({ objects: [], problems: [] })
  })
})

it('works with a position and nothing closed get a site beside the pavement', () => {
  expect(plan(`OBRAS PSN ${written(offset(origin, -600, 400))}`).objects).toHaveLength(NARROW.props.length)
  expect(readSites('ILS RWY 09 U/S DUE MAINT')).toEqual([])
})
