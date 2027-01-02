import { describe, expect, it } from 'vitest'
import { lasts } from '../src/shared/notam/active.ts'
import { objectAt } from '../src/shared/notam/acts.ts'
import { distance, offset } from '../src/shared/geo.ts'
import { readClosures } from '../src/shared/notam/closures.ts'
import { findStand, planNotices, touching } from '../src/shared/notam/plan.ts'
import { readSites, worksIn } from '../src/shared/notam/works.ts'
import type { Airport, Closure, PlannedObject, Stand, TaxiSegment } from '../src/shared/types.ts'

const origin = { lat: -23.43, lon: -46.47 }
const taxi = (name: string, points: [number, number][], kind: TaxiSegment['kind'] = 'taxi'): TaxiSegment[] =>
  points.slice(1).map((p, i) => ({ kind, name, width: 23, from: offset(origin, ...points[i]), to: offset(origin, ...p) }))
const stand = (name: string, east: number, north: number, radius = 26): Stand => ({ name, heading: 180, radius, ...offset(origin, east, north) })

/**
 * Runway 09/27 along the east axis, with taxiway A 200 m south of it. 51 to 53 open straight onto A.
 * Farther south, 60 to 62 have a lane of their own, which B joins to A.
 */
const direct = [stand('51', 600, -260), stand('52', 700, -260), stand('C53', 800, -260)]
const inner = [stand('60', -100, -470), stand('61', 0, -470), stand('62A', 100, -470)]
const airport = (stands: Stand[]): Airport => ({
  icao: 'TEST', name: 'Test', ...origin, altitude: 0,
  runways: [{ ...origin, altitude: 0, heading: 90, length: 3000, width: 45, ends: ['09', '27'] }],
  stands,
  taxiways: [
    ...taxi('A', [[-1400, -200], [0, -200], [600, -200], [700, -200], [800, -200], [1400, -200]]), ...taxi('A1', [[-1400, 0], [-1400, -200]]), ...taxi('A2', [[0, 0], [0, -200]]),
    ...taxi('B', [[0, -200], [0, -400]]), ...taxi('', [[-100, -400], [0, -400], [100, -400]]),
    ...direct.flatMap((_, i) => taxi('', [[600 + 100 * i, -200], [600 + 100 * i, -260]], 'parking')), ...inner.flatMap((_, i) => taxi('', [[-100 + 100 * i, -400], [-100 + 100 * i, -470]], 'parking')),
  ],
})
const both = airport([...direct, ...inner])
const plan = (text: string, a = both, how?: Closure['lasts']) =>
  planNotices(a, readClosures(text).map((c) => ({ ...c, works: worksIn(text), lasts: how, source: '0' })), readSites(text).map((s) => ({ ...s, source: '0' })))
const metres = (o: PlannedObject) => ({ east: Math.round((o.lon - origin.lon) * (Math.PI / 180) * 6_378_137 * Math.cos((origin.lat * Math.PI) / 180)), north: Math.round((o.lat - origin.lat) * (Math.PI / 180) * 6_378_137) })
const kinds = (o: PlannedObject[]) => Object.fromEntries([...new Set(o.map((x) => x.kind))].sort().map((k) => [k, o.filter((x) => x.kind === k).length]))
const written = (east: number, north: number) => {
  const p = offset(origin, east, north), angle = (v: number, digits: number) => { const s = Math.round(Math.abs(v) * 3600); return [Math.floor(s / 3600), Math.floor(s / 60) % 60, s % 60].map((n, i) => String(n).padStart(i ? 2 : digits, '0')).join('') }
  return `${angle(p.lat, 2)}S${angle(p.lon, 3)}W`
}

describe('stands and aprons in the text', () => {
  const read = (text: string) => readClosures(text).map((c) => [c.kind, c.name, c.between && 'part', c.limited && 'limited'].filter(Boolean).join(' '))
  it.each([
    ['STAND 51 CLSD', ['stand 51']], ['STANDS 10, 12 AND A5 CLSD', ['stand 10', 'stand 12', 'stand A5']], ['STANDS 10 TO 12 CLSD', ['stand 10', 'stand 11', 'stand 12']], ['PRKG STANDS A5-A6 CLSD', ['stand A5', 'stand A6']],
    ['POSICOES DE ESTACIONAMENTO 1 A 3 FECHADAS', ['stand 1', 'stand 2', 'stand 3']], ['POSICAO NR 12A INTERDITADA', ['stand 12A']], ['GATE B7 CLSD', ['stand B7']], ['ACFT STAND 205 OUT OF SERVICE', ['stand 205']],
    ['PATIO FECHADO', ['apron']], ['PATIO DE ESTACIONAMENTO DE AERONAVES INTERDITADO', ['apron']], ['PATIO 2 FECHADO', ['apron 2']], ['MAIN APRON CLSD', ['apron MAIN']], ['PARTE DO PATIO FECHADA', ['apron part']],
    ['APN AND TWY B CLSD', ['apron', 'taxiway B']],
  ])('%s', (text, closed) => expect(read(text)).toEqual(closed))
  it('not available and blocked are closed too, when it is the pavement itself', () => {
    expect(['TWY A NOT AVBL', 'TWY B BLOQUEADA POR AERONAVE', 'DISABLED ACFT BLOCKING TWY B', 'RWY 10/28 NOT AVBL', 'TWY A NOT AVBL FOR ACFT CODE E'].map(read)).toEqual([['taxiway A'], ['taxiway B'], ['taxiway B'], ['runway 10/28'], ['taxiway A limited']])
    for (const text of ['TWY A LGT NOT AVBL', 'LGT ON TWY A NOT AVBL', 'JET BRIDGE AT GATE 4 NOT AVBL', 'RWY 10 NOT AVBL', 'VDGS STAND 12 U/S', 'VIEW OF TWY A BLOCKED FM TWR']) expect(read(text), text).toEqual([])
  })
})

describe('a closed taxiway without works', () => {
  const across = (how?: Closure['lasts']) => plan('TWY B CLSD', airport([]), how).objects.filter((o) => metres(o).north > -300)
  it('gets cones for some hours, barriers for days, and drums between them for months', () => {
    expect([across('hours'), across('days'), across('months')].map(kinds)).toEqual([{ barricade: 1, cone: 8 }, { barrier: 6 }, { barrier: 4, 'traffic-drum': 5 }])
    expect(across()).toEqual(across('days'))
    for (const how of ['hours', 'months'] as const) {
      const east = across(how).map((o) => metres(o).east)
      expect(Math.max(...east) - Math.min(...east)).toBeGreaterThanOrEqual(19)
    }
  })
  it('gets barricades for days where it is narrow, close enough for one line of lamps', () => {
    const wide = airport([]), narrow = { ...wide, taxiways: wide.taxiways.map((t) => ({ ...t, width: 15 })) }
    const objects = plan('TWY B CLSD', narrow, 'days').objects.filter((o) => metres(o).north > -300), east = objects.map((o) => metres(o).east).sort((a, b) => a - b)
    expect(kinds(objects)).toEqual({ barricade: 5 })
    for (const [i, e] of east.slice(1).entries()) expect(e - east[i]).toBeLessThanOrEqual(4)
  })
  it('never gets machines, people or material', () => {
    for (const text of ['TWY B CLSD', 'TWY B CLSD DUE DISABLED ACFT', 'STAND 51 CLSD', 'RWY 09/27 CLSD DUE POTHOLE']) expect(plan(text).objects.filter((o) => !['runway-x', 'barrier', 'barricade', 'cone', 'traffic-drum', 'pickup'].includes(o.kind)), text).toEqual([])
  })
  it('knows how long it lasts from the dates and the hours', () => {
    const n = (from: string | null, to: string | null, schedule = '', text = 'TWY B CLSD') => lasts({ id: '', icao: '', from: from && Date.parse(`${from}Z`), to: to && Date.parse(`${to}Z`), schedule, text } as never)
    const a = '2027-01-01T00:00'
    expect([n(a, '2027-01-01T12:00'), n(a, '2027-01-08T00:00'), n(a, '2027-04-01T00:00'), n(a, null), n(a, '2027-04-01T00:00', 'DLY 0300-0900'), n(a, '2027-01-08T00:00', 'H24'), n(a, '2027-04-01T00:00', '', 'TWY B CLSD DLY 0200-0800'), n(null, null)])
      .toEqual(['hours', 'days', 'months', 'months', 'hours', 'days', 'hours', 'days'])
  })
})

describe('a closed stand', () => {
  it('has a short row where aircraft come in, clear of the taxiway', () => {
    const { objects, problems } = plan('STAND 51 CLSD')
    expect([kinds(objects), problems]).toEqual([{ barricade: 1, cone: 4 }, []])
    for (const o of objects) {
      expect(metres(o).north).toBeLessThan(-200 - 11.5 - 4) // A stays in use
      expect(metres(o).north).toBeGreaterThan(-260)
      expect(Math.abs(metres(o).east - 600)).toBeLessThan(8)
      expect(Math.round(o.heading) % 360).toBe(0) // faces the taxiway
    }
  })
  it('has barricades when it stays closed for days, and drums for months', () => {
    expect((['days', 'months'] as const).map((how) => kinds(plan('STAND 51 CLSD', both, how).objects))).toEqual([{ barricade: 5 }, { barrier: 2, 'traffic-drum': 3 }])
  })
  it('is found by its number when only one has it, and never by half of its name', () => {
    expect(['51', 'C53', '53', '62A', '62', '5', 'A51', '51B'].map((n) => findStand(both, n)?.name)).toEqual(['51', 'C53', 'C53', '62A', '62A', undefined, undefined, undefined])
    expect(findStand(airport([stand('A5', 0, 0), stand('B5', 100, 0)]), '5')).toBeNull()
  })
  it('may be several, and says which one the scenery lacks', () => {
    const { objects, problems } = plan('STANDS 51 TO 54 CLSD')
    expect(kinds(objects)).toEqual({ barricade: 3, cone: 12 })
    expect(problems.map((p) => `${p.what} ${p.name}`)).toEqual(['no-stand 54'])
  })
})

describe('a closed apron', () => {
  it('closes each stand that opens onto a taxiway in use', () => {
    const { objects, problems } = plan('PATIO FECHADO', airport(direct))
    expect([kinds(objects), problems]).toEqual([{ barricade: 3, cone: 12 }, []])
  })
  it('closes the mouth of the taxiway that ends in it, once', () => {
    const { objects, problems } = plan('APN CLSD', airport(inner))
    expect([kinds(objects), problems]).toEqual([{ barrier: 6 }, []])
    for (const o of objects) { expect(metres(o).north).toBe(-400); expect(Math.abs(metres(o).east)).toBeLessThan(12); expect(Math.round(o.heading) % 360).toBe(0) }
  })
  it('leaves a taxiway that passes by in use', () => {
    const past = airport(inner), through = { ...past, taxiways: [...past.taxiways, ...taxi('B', [[0, -400], [0, -330], [300, -330]])] }
    const { objects } = plan('APN CLSD', through)
    expect(objects.length).toBeGreaterThan(6)
    for (const o of objects) expect(Math.abs(metres(o).east) > 11.5 + 1.5 || metres(o).north < -415).toBe(true)
  })
  it('is not guessed: with two of them, or with a name, it only stays in the list', () => {
    expect([plan('APN CLSD'), plan('PATIO 2 FECHADO', airport(direct))].map((p) => [p.objects.length, p.problems.map((x) => x.what)])).toEqual([[0, ['which-apron']], [0, ['which-apron']]])
  })
})

describe('something in the way', () => {
  const where = (text: string) => plan(text).objects.filter((o) => o.kind === 'cone' || o.kind === 'pickup')
  const middle = (o: PlannedObject[]) => { const c = o.filter((x) => x.kind === 'cone').map(metres); return [c.reduce((s, p) => s + p.east, 0) / c.length, c.reduce((s, p) => s + p.north, 0) / c.length].map((v) => Math.round(v / 5) * 5 + 0) }
  it('gets cones around it and the operations car, where the notice says', () => {
    const aircraft = where('DISABLED ACFT BLOCKING TWY A AT INT TWY B'), hole = where('TWY A CLSD DUE POTHOLE AT INT TWY A/B')
    expect([aircraft, hole].map((o) => [kinds(o), middle(o)])).toEqual([[{ cone: 14, pickup: 1 }, [0, -200]], [{ cone: 8, pickup: 1 }, [0, -200]]])
    const car = aircraft.find((o) => o.kind === 'pickup')!
    expect(distance(car, offset(origin, 0, -200))).toBeCloseTo(18, 0)
  })
  it('shows the hole itself in the middle of the cones, and nothing there when it is something else', () => {
    const inside = (text: string) => plan(text).objects.filter((o) => o.kind === 'pothole').map((o) => [Math.round(metres(o).east) + 0, Math.round(metres(o).north)])
    for (const what of ['POTHOLE', 'POT HOLES', 'HOLE IN PAVEMENT', 'BURACO']) expect(inside(`TWY A CLSD DUE ${what} AT INT TWY A/B`), what).toEqual([[0, -200]])
    for (const what of ['STANDING WATER', 'DEBRIS', 'DISABLED ACFT', 'MANHOLE COVER DEBRIS']) expect(inside(`TWY A CLSD DUE ${what} AT INT TWY A/B`), what).toEqual([])
  })
  it('takes a position to the second as on the taxiway beside it', () => {
    const o = where(`AERONAVE ACIDENTADA NA TWY A PSN ${written(-700, -190)}`)
    expect(kinds(o)).toEqual({ cone: 14, pickup: 1 })
    expect(middle(o)[1]).toBe(-200)
    expect(Math.abs(middle(o)[0] + 700)).toBeLessThan(20)
  })
  it('on a stand keeps the taxiway free', () => {
    const o = where('DISABLED ACFT ON STAND 51')
    expect(o.length).toBeGreaterThan(8)
    for (const x of o) expect(metres(x).north).toBeLessThan(-200 - 11.5)
    // On the apron they come with the cart, and everywhere else with the pickup.
    const cars = (text: string) => plan(text).objects.map((x) => x.kind).filter((k) => k === 'pickup' || k === 'utility-cart')
    expect([cars('DISABLED ACFT ON STAND 51'), cars('DISABLED ACFT BLOCKING TWY A AT INT TWY B')]).toEqual([['utility-cart'], ['pickup']])
  })
  it('stays in the list without a place, on pavement in use, or on an open runway', () => {
    expect(['DISABLED ACFT ON TWY A', 'STANDING WATER ON TWY A AT INT TWY B', 'DISABLED ACFT ON RWY 09/27 AT TWY A2', `CRANE LGT U/S`, 'OBST ERECTED 300M N OF THR 09 HGT 40M'].map((t) => { const p = plan(t); return [p.objects.length, p.problems.map((x) => `${x.what} ${x.name}`)] }))
      .toEqual([[0, ['no-place blocked']], [0, ['still-open blocked']], [0, ['open-runway 09/27']], [0, ['no-place crane']], [0, []]])
  })
  it('shows on a closed runway', () => {
    const { objects, problems } = plan('RWY 09/27 CLSD DUE DISABLED ACFT ON RWY 09/27 AT TWY A2')
    expect(problems).toEqual([])
    expect(kinds(objects)).toMatchObject({ 'runway-x': 2, cone: 14, pickup: 1 })
  })
  it('brings the tug to an aircraft, and the fire truck to what burnt or leaks, where there is pavement for them', () => {
    const helpers = (text: string) => plan(text).objects.filter((o) => o.kind === 'tug' || o.kind === 'fire-truck'), names = (text: string) => helpers(text).map((o) => o.kind)
    expect(['DISABLED ACFT BLOCKING TWY A AT INT TWY B', 'ACFT CRASHED BLOCKING TWY A AT INT TWY B', 'TWY A CLSD DUE FUEL SPILL AT INT TWY A/B', 'TWY A CLSD DUE DERRAMAMENTO DE COMBUSTIVEL AT INT TWY A/B', 'TWY A CLSD DUE STANDING WATER AT INT TWY A/B', 'TWY A CLSD DUE POTHOLE AT INT TWY A/B'].map(names))
      .toEqual([['tug'], ['tug', 'fire-truck'], ['fire-truck'], ['fire-truck'], [], []])
    for (const o of helpers('ACFT CRASHED BLOCKING TWY A AT INT TWY B')) expect(Math.abs(metres(o).north + 200)).toBeLessThan(5)
    // The tail of the towbar is where the nose of the aircraft is.
    const [tug] = helpers('DISABLED ACFT BLOCKING TWY A AT INT TWY B')
    expect(distance(offset(tug, -7.1 * Math.sin((tug.heading * Math.PI) / 180), -7.1 * Math.cos((tug.heading * Math.PI) / 180)), offset(origin, 0, -200))).toBeCloseTo(15.5, 0)
    // Beside a taxiway in use there is no room for them, as a wing has to pass.
    for (const o of helpers('ACFT CRASHED ON STAND 51')) expect(metres(o).north).toBeLessThan(-200 - 11.5 - 12)
  })
  it('is left to the work site when people repair it, and goes away with it', () => {
    expect(readSites('TWY A CLSD DUE POTHOLE REPAIR AT INT TWY B')).toEqual([])
    expect(readSites('DISABLED ACFT ON TWY A REMOVED')).toEqual([])
    expect(readSites('STAND 51 CLSD DUE DISABLED ACFT')).toEqual([])
  })
})

it('nothing stands inside anything else, whatever closes together', () => {
  for (const how of ['hours', 'days', 'months'] as const) {
    for (const text of ['TWY A CLSD', 'TWY A AND TWY B CLSD. STANDS 51 TO 53 CLSD', 'TWY B CLSD DUE DISABLED ACFT AT INT TWY A AND TWY B. STANDS 60 TO 62 CLSD', 'AD CLSD DUE WIP. TWY B CLSD', 'STANDS 51, 52, C53, 60, 61 AND 62A CLSD', 'TWY A2 CLSD DUE POTHOLE AT INT TWY A2 AND TWY A']) {
      const { objects } = plan(text, both, how)
      // Lorries that take turns go through the same places, at different times.
      const hits = [0, 137, 411, 822, 1096, 1781].flatMap((clock) => objects.map((o) => objectAt(o, clock)).flatMap((a, i, all) => all.slice(i + 1).filter((b) => touching(a, b)).map((b) => `${a.kind} and ${b.kind}`)))
      expect(hits, `${text} (${how})`).toEqual([])
    }
  }
})
