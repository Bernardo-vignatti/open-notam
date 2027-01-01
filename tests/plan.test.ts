import { describe, expect, it } from 'vitest'
import { alongRunway, distance, offset } from '../src/shared/geo.ts'
import { readClosures } from '../src/shared/notam/closures.ts'
import { findRunway, onRunway, planNotices } from '../src/shared/notam/plan.ts'
import type { Airport, PlannedObject, Runway, TaxiSegment } from '../src/shared/types.ts'

const origin = { lat: -23.43, lon: -46.47 }
const runway = (ends: [string, string], heading: number, east = 0, north = 0, length = 3000): Runway => ({ ...offset(origin, east, north), altitude: 0, heading, length, width: 45, ends })
const taxi = (name: string, points: [number, number][], kind: TaxiSegment['kind'] = 'taxi'): TaxiSegment[] =>
  points.slice(1).map((p, i) => ({ kind, name, width: 23, from: offset(origin, ...points[i]), to: offset(origin, ...p) }))

// Runway 09/27 along the east axis; taxiway A 200 m south of it, joined by A1, A2 and A3; B beyond it.
const airport: Airport = {
  icao: 'TEST', name: 'Test', ...origin, altitude: 0,
  runways: [runway(['09', '27'], 90)],
  stands: [],
  taxiways: [
    ...taxi('A', [[-1400, -200], [0, -200], [1400, -200]]), ...taxi('A1', [[-1400, 0], [-1400, -200]]), ...taxi('A2', [[0, 0], [0, -100], [0, -200]]), ...taxi('A3', [[1400, 0], [1400, -200]]),
    ...taxi('B', [[0, -200], [0, -400]]), ...taxi('', [[-1400, 0], [0, 0], [1400, 0]], 'runway'), ...taxi('B', [[0, -400], [40, -420]], 'parking'),
  ],
}
const plan = (text: string, a = airport) => planNotices(a, readClosures(text))
const xs = (o: PlannedObject[]) => o.filter((p) => p.kind === 'runway-x'), bars = (o: PlannedObject[]) => o.filter((p) => p.kind === 'barrier')
const metres = (o: PlannedObject) => { const p = onRunway(airport.runways[0], o); return { east: Math.round(p.ahead) + 0, north: Math.round(-p.right) + 0 } }
const rows = (o: PlannedObject[]) => [...new Set(bars(o).map((b) => Math.round(metres(b).east / 100) * 100 + 0))].sort((a, b) => a - b)

describe('a closed runway', () => {
  const { objects, problems } = plan('RWY 09/27 CLSD')
  it('has an X on the numbers of each end, facing who is on final', () => {
    expect(xs(objects).map((x) => [metres(x), x.heading])).toEqual([[{ east: -1440, north: 0 }, 270], [{ east: 1440, north: 0 }, 90]])
    expect(problems).toEqual([])
  })
  it('has barriers across every taxiway that leads to it, facing who taxies in', () => {
    expect(rows(objects)).toEqual([-1400, 0, 1400])
    for (const b of bars(objects)) { expect(metres(b).north).toBe(-63); expect(b.heading).toBeCloseTo(180, 0) }
    // Wide enough for the 23 m of the taxiway.
    const across = bars(objects).map((b) => metres(b).east).filter((e) => Math.abs(e) < 50)
    expect(Math.max(...across) - Math.min(...across)).toBeGreaterThanOrEqual(19)
  })
  it('keeps the taxiways free when it is only closed for landing and takeoff', () => {
    const open = plan('RWY 09/27 CLSD FOR LDG AND TKOF').objects
    expect([xs(open).length, bars(open).length]).toEqual([2, 0])
  })
})

describe('part of a runway', () => {
  it('gets barriers where the part in use ends, and no X', () => {
    const { objects } = plan('RWY 09 FST 400M CLSD')
    expect(xs(objects)).toEqual([])
    const across = bars(objects).filter((b) => metres(b).east === -1100)
    expect(across.length).toBeGreaterThan(10)
    expect(across[0].heading).toBe(90) // faces the part in use
    expect(rows(objects.filter((o) => metres(o).north < -50))).toEqual([-1400])
  })
  it('is the same place from the other direction, as in the notice from Taubaté', () => {
    const a = plan('RWY 09 FST 100M CLSD').objects, b = plan('RWY 27 LAST 100M CLSD').objects
    expect(b).toEqual(a)
  })
  it('may go from a threshold to a taxiway', () => {
    const { objects } = plan('RWY 09/27 CLSD BTN THR 09 AND TWY A2')
    expect(bars(objects).some((b) => metres(b).east === 0 && metres(b).north === 0 || Math.abs(metres(b).east) < 1)).toBe(true)
    expect(rows(objects.filter((o) => metres(o).north < -50))).toEqual([-1400, 0])
  })
})

describe('a closed taxiway', () => {
  it('has barriers where something in use joins it, and none towards the stands', () => {
    const { objects } = plan('TWY B CLSD')
    expect(xs(objects)).toEqual([])
    expect(new Set(bars(objects).map((b) => metres(b).north))).toEqual(new Set([-240])) // only at A, and a wing goes by
    expect(bars(objects)[0].heading).toBeCloseTo(0, 0) // faces A
  })
  it('is closed past the curves of a real crossing, once, and out of it', () => {
    // A goes over B, with the four curves of a real airport, each of them a piece without a name.
    const curve = (x: number, y: number) => taxi('', [[x, 0], [x / 4, y / 4], [0, y]])
    const real: Airport = { ...airport, runways: [], stands: [], taxiways: [...taxi('A', [[-400, 0], [-40, 0], [0, 0], [40, 0], [400, 0]]), ...taxi('B', [[0, -300], [0, -40], [0, 0], [0, 40], [0, 300]]), ...taxi('E', [[400, 0], [400, -300]]), ...curve(40, 40), ...curve(40, -40), ...curve(-40, 40), ...curve(-40, -40)] }
    const { objects } = planNotices(real, readClosures('TWY A CLSD BTN TWY B AND TWY E')), rows = new Set(bars(objects).map((b) => metres(b).east))
    expect([...rows].sort((a, b) => a - b)).toEqual([48, 360].map((v) => expect.closeTo(v, -0.5)))
    expect(bars(objects).filter((b) => metres(b).east < 100).every((b) => Math.round(b.heading) === 270)).toBe(true)
  })
  it('is marked in the middle when there is no room for more', () => {
    const real: Airport = { ...airport, runways: [], stands: [], taxiways: [...taxi('A', [[0, 0], [50, 0]]), ...taxi('B', [[0, -300], [0, 0], [0, 300]]), ...taxi('E', [[50, -300], [50, 0], [50, 300]])] }
    const { objects } = planNotices(real, readClosures('TWY A CLSD'))
    expect(new Set(bars(objects).map((b) => Math.round(metres(b).east))).size).toBe(1)
    expect(metres(bars(objects)[0]).east).toBeCloseTo(25, -1)
  })
  it('may be only a stretch', () => {
    const { objects } = plan('TWY A CLSD BTN TWY A1 AND TWY A2')
    const east = bars(objects).map((b) => metres(b).east)
    expect(Math.min(...east)).toBeGreaterThan(-1400)
    expect(Math.max(...east)).toBeLessThan(0)
  })
  it('starts clear of the runway it leaves, even past a point on the way', () => {
    const near = bars(plan('TWY A2 CLSD').objects).map((b) => -metres(b).north).filter((n) => n < 100)
    expect(near.length).toBeGreaterThan(0)
    for (const n of near) expect(n).toBeGreaterThan(60)
  })
  it('joins its neighbours that are closed too', () => {
    const corner = (text: string) => bars(plan(text).objects).filter((b) => distance(b, offset(origin, -1400, -200)) < 60).length
    expect(corner('TWY A CLSD')).toBeGreaterThan(0)
    expect(corner('TWY A AND TWY A1 CLSD')).toBe(0)
  })
})

describe('what cannot be shown', () => {
  it.each([
    ['RWY 15/33 CLSD', 'no-runway'], ['TWY Z CLSD', 'no-taxiway'], ['TWY A CLSD BTN HANGAR 3 AND TWY A2', 'unknown-stretch'], ['TWY A PARTIALLY CLSD', 'unknown-stretch'],
    ['STAND 5 CLSD', 'no-stand'], ['STANDS 90 TO 10 CLSD', 'unknown-stretch'], ['APN CLSD', 'which-apron'], ['RWY 09/27 CLSD FOR LDG', 'only-for-some'],
  ])('%s: %s', (text, what) => expect(plan(text)).toMatchObject({ objects: [], problems: [{ what }] }))
  it('says when a notice repeats another, as in Portuguese and English', () => {
    // Inside one notice it is said twice and means once. In two notices, the second one is told.
    expect(plan('PISTA 09/27 FECHADA. RWY 09/27 CLSD').problems).toEqual([])
    const { objects, problems } = planNotices(airport, [...readClosures('PISTA 09/27 FECHADA'), ...readClosures('RWY 09/27 CLSD')], [])
    expect(xs(objects)).toHaveLength(2)
    expect(problems.map((p) => p.what)).toEqual(['repeated'])
  })
  it('stops at the limit, X first and rows whole', () => {
    const { objects, problems } = planNotices(airport, readClosures('RWY 09/27 CLSD'), [], 10)
    expect([xs(objects).length, bars(objects).length]).toEqual([2, 6])
    expect(objects.length).toBeLessThanOrEqual(10)
    expect(problems.every((p) => p.what === 'too-many')).toBe(true)
    expect(problems.length).toBeGreaterThan(0)
  })
  it('gives up the cones around the works before the works, and says so', () => {
    const closures = readClosures('RWY 09/27 CLSD').map((c) => ({ ...c, source: '0', works: 'resurfacing' as const, lasts: 'days' as const, stage: 2 as const }))
    const at = (limit: number) => { const { objects, problems } = planNotices(airport, closures, [], limit), n = (...kinds: string[]) => objects.filter((o) => kinds.includes(o.kind)).length; return { ring: n('cone', 'traffic-drum'), works: n('paver', 'milling-machine'), all: objects.length, problems: problems.map((p) => p.what) } }
    const whole = at(300), some = Array.from({ length: 60 }, (_, i) => at(5 + i * 5))
    expect(whole.ring && whole.works).toBeTruthy()
    for (const s of some) if (s.ring) expect(s.works).toBeGreaterThan(0)
    const only = some.filter((s) => s.works && !s.ring)
    expect(only.length).toBeGreaterThan(0)
    for (const s of only) expect(s.problems).toEqual(['too-many'])
  })
})

describe('runways in use', () => {
  const crossing: Airport = { ...airport, runways: [...airport.runways, runway(['18', '36'], 180, -1440, 0, 2000)] }
  it('never get anything on them', () => {
    const { objects, problems } = plan('RWY 09/27 CLSD', crossing)
    for (const o of objects) { const p = onRunway(crossing.runways[1], o); expect(Math.abs(p.right) > 40 || Math.abs(p.ahead) > 1060).toBe(true) }
    expect(xs(objects)).toHaveLength(1)
    expect(problems.some((p) => p.what === 'open-runway' && p.name === '18/36')).toBe(true)
  })
  it('stop mattering when they are closed too', () => expect(xs(plan('RWY 09/27 AND RWY 18/36 CLSD', crossing).objects)).toHaveLength(4))
  it('all close with the aerodrome', () => expect(xs(plan('AD CLSD', crossing).objects)).toHaveLength(4))
})

describe('runway names', () => {
  const two: Airport = { ...airport, runways: [runway(['09L', '27R'], 90, 0, 500), runway(['09R', '27L'], 90)] }
  it('match by one end or both', () => {
    expect(findRunway(two, '27L')?.ends[0]).toBe('09R')
    expect(findRunway(two, '09L/27R')?.ends[0]).toBe('09L')
  })
  it('match a scenery from before the runway was renumbered', () => {
    expect(findRunway(two, '10R/28L')?.ends[0]).toBe('09R')
    expect(findRunway(two, '11R/29L')).toBeNull()
    expect(findRunway({ ...airport, runways: [runway(['36', '18'], 0)] }, '01/19')?.ends[0]).toBe('36')
  })
  it('are not guessed between two', () => expect(findRunway(two, '')).toBeNull())
})

describe('distances', () => it('agree with the runway maths', () => {
  const r = runway(['04', '22'], 43), p = alongRunway(r, 700, -30)
  expect(onRunway(r, p).ahead).toBeCloseTo(700, 1)
  expect(onRunway(r, p).right).toBeCloseTo(-30, 1)
  expect(distance(r, p)).toBeCloseTo(Math.hypot(700, 30), 1)
}))
