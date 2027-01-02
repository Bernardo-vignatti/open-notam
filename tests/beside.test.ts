import { describe, expect, it } from 'vitest'
import { distance, offset } from '../src/shared/geo.ts'
import { objectAt, secondsOf, doing } from '../src/shared/notam/acts.ts'
import { readClosures } from '../src/shared/notam/closures.ts'
import { onRunway, planNotices } from '../src/shared/notam/plan.ts'
import { readLights } from '../src/shared/notam/unlit.ts'
import { readSites, worksIn } from '../src/shared/notam/works.ts'
import type { Airport, Closure, PlannedObject, TaxiSegment } from '../src/shared/types.ts'

const origin = { lat: -23.43, lon: -46.47 }
const taxi = (name: string, points: [number, number][]): TaxiSegment[] => points.slice(1).map((p, i) => ({ kind: 'taxi', name, width: 23, from: offset(origin, ...points[i]), to: offset(origin, ...p) }))
/** Runway 09/27 along the east axis, with taxiway A 200 m south of it. B goes south from the middle of A, and C from near its east end. */
const airport: Airport = {
  icao: 'TEST', name: 'Test', ...origin, altitude: 0, stands: [],
  runways: [{ ...origin, altitude: 0, heading: 90, length: 3000, width: 45, ends: ['09', '27'] }],
  taxiways: [...taxi('A', [[-1400, -200], [0, -200], [1000, -200], [1400, -200]]), ...taxi('A1', [[-1400, 0], [-1400, -200]]), ...taxi('A2', [[1400, 0], [1400, -200]]), ...taxi('B', [[0, -200], [0, -900]]), ...taxi('C', [[1000, -200], [1000, -900]])],
}
const plan = (text: string, a = airport) => planNotices(a, readClosures(text).map((c): Closure => ({ ...c, works: worksIn(text), lasts: 'days', source: '0' })), [...readSites(text), ...readLights(text)].map((s) => ({ ...s, lasts: 'days' as const, source: '0' })))
const metres = (o: { lat: number; lon: number }) => { const { ahead, right } = onRunway({ ...airport.runways[0], heading: 0 }, o); return { east: right, north: ahead } }
const middle = (objects: PlannedObject[]) => { const all = objects.map(metres), of = (k: 'east' | 'north') => (Math.min(...all.map((p) => p[k])) + Math.max(...all.map((p) => p[k]))) / 2; return { east: of('east'), north: of('north') } }

describe('what a notice says of works that close nothing', () => {
  const read = (text: string) => readSites(text).map(({ job, beside }) => {
    const { of, side, near, between } = beside ?? {}, name = (r?: { kind: string; name: string }) => r && `${r.kind} ${r.name}`
    return [job, name(of), side, near && `near ${name(near)}`, between && `from ${between.map(name).join(' to ')}`].filter((x) => x !== undefined).join(', ')
  })[0]
  it.each([
    ['WIP ADJ TWY B', 'general, taxiway B'], ['TWY A WIP CONST ADJ', 'general, taxiway A'], ['MEN AND EQUIPMENT ALONG TWY A NORTH SIDE', 'general, taxiway A, 0'], ['MAINT WORKS ON TWY K SHOULDER', 'general, taxiway K'],
    ['CONST WORK IN PROGRESS LEFT SIDE TWY C BTN TWY A AND TWY D', 'general, taxiway C, left, from taxiway A to taxiway D'], ['CONSTRUCTION WORK IN PROGRESS SOUTH OF RWY 08R/26L ABM TWY E', 'general, runway 08R/26L, 180, near taxiway E'],
    ['CONSTRUCTION WORK IN PROGRESS SOUTH OF TWY B, 50M FROM CENTRELINE. CRANES OPERATING', 'general, taxiway B, 180'], ['TRENCH EXCAVATION ALONG TWY H NORTH EDGE', 'trench, taxiway H, 0'], ['OBRAS NA BORDA SUL DA TWY C', 'general, taxiway C, 180'],
    ['WIP BTN TWY A AND TWY B', 'general, taxiway A, near taxiway B'], ['WIP NEAR INT TWY A AND TWY B', 'general, taxiway B, near taxiway A'],
    ['OBRAS NA LATERAL DIREITA DA TWY A', 'general, taxiway A, right'], ['OBRAS AO LADO DA TWY B ENTRE TWY C E TWY D', 'general, taxiway B, from taxiway C to taxiway D'], ['OBRAS NAS PROXIMIDADES DA CABECEIRA 27', 'general, threshold 27'],
    ['HOMENS E MAQUINAS TRABALHANDO PROX TWY D', 'general, taxiway D'], ['TRABAJOS EN PROGRESO AL COSTADO DERECHO DE CALLE DE RODAJE B', 'general, taxiway B, right'], ['PERSONAL Y MAQUINARIA TRABAJANDO AL NORTE DE RODAJE C', 'general, taxiway C, 0'],
    ['MOWING IN PROGRESS RWY 09/27 STRIP', 'mowing, runway 09/27'], ['RWY 18/36 WIP MOWING ADJ', 'mowing, runway 18/36'], ['GRASS CUTTING IN PROGRESS', 'mowing'], ['AD AP WIP MOWING', 'mowing'], ['CORTE DE GRAMA AS MARGENS DA PISTA 15/33', 'mowing, runway 15/33'],
    ['SERVICO DE ROCADA NAS LATERAIS DA PISTA 10/28', 'mowing, runway 10/28'], ['TRABAJOS DE CORTE DE PASTO EN FRANJA DE PISTA 17/35', 'mowing, runway 17/35'], ['RWY 10/28 CLSD DUE GRASS CUTTING', 'mowing, runway 10/28'],
  ])('%s', (text, said) => expect(read(text)).toBe(said))
  it('is nothing when people are on a runway in use, somewhere else, or not there', () => {
    expect(readSites('WIP ON RWY 10/28')).toEqual([{ kind: 'works', at: null, job: 'general' }])
    for (const text of ['TALL GRASS NEAR RWY 10', 'ILS RWY 10 U/S DUE MAINT', 'WIP ADJ TWY B COMPLETED', 'BIRD CONCENTRATION NEAR RWY 10', 'GRASS RWY 10/28 SOFT', 'MAINT OF EQPT ON TWY A']) expect(readSites(text), text).toEqual([])
  })
})

describe('where they stand', () => {
  const clear = (objects: PlannedObject[]) => objects.every((o) => { const act = doing(o.kind, o.act); return Array.from({ length: act ? Math.ceil(secondsOf(act)) : 1 }, (_, t) => metres(objectAt(o, t))).every(({ east, north }) => Math.abs(north) > 22.5 + 40 && Math.abs(north + 200) > 26 && (north > -200 || Math.abs(east) > 26 && Math.abs(east - 1000) > 26)) })
  it('on the side that the notice says, and away from wings', () => {
    const north = plan('WIP NORTH SIDE OF TWY A').objects, south = plan('WIP SOUTH SIDE OF TWY A').objects
    expect([north.length > 8, south.length > 8]).toEqual([true, true])
    expect(middle(north).north).toBeGreaterThan(-165)
    expect(middle(north).north).toBeLessThan(-110)
    expect(middle(south).north).toBeLessThan(-235)
    expect(clear(north) && clear(south)).toBe(true)
  })
  it('left and right are those of whoever goes from the first place to the second', () => {
    const [left, right] = ['LEFT', 'RIGHT'].map((side) => middle(plan(`WIP ${side} SIDE TWY A BTN TWY B AND TWY C`).objects))
    expect([left.north > -200, right.north < -200]).toEqual([true, true])
    for (const { east } of [left, right]) expect(east > 0 && east < 1000).toBe(true)
    const back = middle(plan('WIP LEFT SIDE TWY A BTN TWY C AND TWY B').objects)
    expect(back.north).toBeLessThan(-200)
  })
  it('along a runway they stay behind the line where aircraft hold, abeam of what it names', () => {
    const { objects } = plan('WIP NORTH OF RWY 09/27 ABM TWY C'), { east, north } = middle(objects)
    expect(Math.abs(east - 1000)).toBeLessThan(200)
    expect(north).toBeGreaterThan(62)
    expect(clear(objects)).toBe(true)
    expect(middle(plan('WIP NEAR THR 27').objects).east).toBeGreaterThan(1150)
  })
  it('one tractor cuts the grass, and two along a runway, away from one another', () => {
    for (const text of ['GRASS CUTTING IN PROGRESS', 'MOWING RWY 09/27 STRIP', 'RWY 09/27 CLSD DUE MOWING']) {
      const mowers = plan(text).objects.filter((o) => o.kind === 'mower')
      expect(mowers.map((o) => o.act), text).toEqual(['mows', 'mows'])
      expect(distance(mowers[0], mowers[1])).toBeGreaterThan(300)
      expect(clear(mowers)).toBe(true)
    }
    expect(plan('MOWING ADJ TWY B').objects.map((o) => o.kind)).toEqual(['mower'])
    expect(plan('RWY 09/27 CLSD DUE MOWING').objects.filter((o) => o.kind === 'runway-x')).toHaveLength(2)
  })
  it('says why when it cannot', () => {
    expect(plan('WIP ADJ TWY Z').problems.map((p) => p.what)).toEqual(['no-taxiway'])
    expect(plan('MOWING RWY 01/19 STRIP').problems.map((p) => p.what)).toEqual(['no-runway'])
    const narrow = { ...airport, taxiways: [...airport.taxiways, ...Array.from({ length: 30 }, (_, i) => taxi(`P${i}`, [[-1400 + 100 * i, -200], [-1400 + 100 * i, -900]])).flat()] }
    expect(plan('WIP SOUTH SIDE OF TWY A', narrow).problems.map((p) => p.what)).toEqual(['in-the-way'])
  })
})

it('lights out of service are told, and nothing is placed for them', () => {
  const read = (text: string) => readLights(text).map(({ lamps, beside }) => `${lamps} ${beside!.of!.kind} ${beside!.of!.name}`)[0]
  expect(['PAPI RWY 10 U/S', 'PAPI RWY 10 FORA DE SERVICO', 'RWY 28 ALS U/S', 'RWY 10L/28R EDGE LGT NOT AVBL', 'BALIZAMENTO NOTURNO DA PISTA 10/28 INOPERANTE', 'LUCES DE BORDE DE PISTA 17/35 FUERA DE SERVICIO', 'TWY B CL LGT U/S', 'RWY 16 REIL OTS', 'PAPI CABECEIRA 15 INOP', 'PAPI RWY 36 WITHDRAWN FOR MAINTENANCE', 'RWY 08 HIALS LIMITED TO 420M', 'SALS RWY 21 U/S'].map(read))
    .toEqual(['papi runway 10', 'papi runway 10', 'approach runway 28', 'others runway 10L/28R', 'others runway 10/28', 'others runway 17/35', 'others taxiway B', 'others runway 16', 'papi threshold 15', 'papi runway 36', 'approach runway 08', 'approach runway 21'])
  for (const text of ['OBST LGT ON TOWER NEAR RWY 10 U/S', 'ILS RWY 10 U/S', 'RWY 10/28 CLSD LGT U/S', 'RWY 10 PAPI OPR', 'APRON FLOODLIGHT NEAR TWY A U/S']) expect(readLights(text), text).toEqual([])
  expect(plan('PAPI RWY 09 U/S')).toEqual({ objects: [], problems: [{ what: 'stays-lit', name: 'lights', source: '0' }] })
})
