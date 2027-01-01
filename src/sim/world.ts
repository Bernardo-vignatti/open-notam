// The make-believe world. Guarulhos runways come from OurAirports; the taxiways are invented, enough to test with.
import { alongRunway, delta, offset } from '../shared/geo.ts'
import type { Runway } from '../shared/types.ts'

export type Row = Record<string, number | string>
export interface World { [icao: string]: Record<string, Row[]> }

const FT = 0.3048
const origin = { lat: -23.435556, lon: -46.473056 }
const DESIGNATOR: Record<string, number> = { L: 1, R: 2, C: 3 }
type End = [name: string, lat: number, lon: number]

function runway(a: End, b: End, lengthFt: number, widthFt: number): Runway {
  const { east, north } = delta({ lat: a[1], lon: a[2] }, { lat: b[1], lon: b[2] })
  return {
    lat: (a[1] + b[1]) / 2, lon: (a[2] + b[2]) / 2, altitude: 747, heading: ((Math.atan2(east, north) * 180) / Math.PI + 360) % 360,
    length: lengthFt * FT, width: widthFt * FT, ends: [a[0], b[0]],
  }
}
const row = (r: Runway): Row => ({
  LATITUDE: r.lat, LONGITUDE: r.lon, ALTITUDE: r.altitude, HEADING: r.heading, LENGTH: r.length, WIDTH: r.width,
  PRIMARY_NUMBER: parseInt(r.ends[0]), PRIMARY_DESIGNATOR: DESIGNATOR[r.ends[0].slice(-1)] ?? 0,
  SECONDARY_NUMBER: parseInt(r.ends[1]), SECONDARY_DESIGNATOR: DESIGNATOR[r.ends[1].slice(-1)] ?? 0,
})

const north = runway(['10L', -23.434059, -46.482548], ['28R', -23.425043, -46.449203], 12139, 148)
const south = runway(['10R', -23.438801, -46.487], ['28L', -23.4312, -46.4589], 9843, 148)

// Points as metres along the south runway and to its right, which is the terminal side.
const NAMES = ['', 'B', 'C', 'E1', 'E2', 'E3', 'E4', 'F', 'G', 'H']
const points: [string, number, number][] = [
  ['r1', -1440, 0], ['r2', -500, 0], ['r3', 600, 0], ['r4', 1440, 0],
  ['b1', -1440, 180], ['b2', -500, 180], ['b3', 600, 180], ['b4', 1440, 180],
  ['c2', -500, 300], ['c3', 600, 300],
  // To the north runway. The hold line of each side has its own point, as in real sceneries.
  ['c4', -200, 300], ['c5', -100, 300], ['c6', 0, 300],
  ['f1', -500, -80], ['f2', -500, -320], ['f3', -500, -409],
]
const index = (name: string) => points.findIndex((p) => p[0] === name)
const TYPE = { taxi: 1, runway: 2, parking: 3 }
const path = (type: keyof typeof TYPE, name: string, ...through: string[]) => through.slice(1).map((to, i): Row => ({
  TYPE: TYPE[type], WIDTH: type === 'runway' ? 45 : 23, START: index(through[i]), END: type === 'parking' ? Number(to) : index(to), NAME_INDEX: NAMES.indexOf(name),
}))
/** Numbers and letters as in the SDK: 10 is a gate, 12 is gate A. The nose points away from the taxiway. */
const stand = (number: number, ahead: number, right: number, radius: number, name = 10, suffix = 0): Row => ({ TYPE: 9, NAME: name, SUFFIX: suffix, NUMBER: number, HEADING: (south.heading + 90) % 360, RADIUS: radius, ...bias(ahead, right) })
const bias = (ahead: number, right: number): Row => { const { east, north: up } = delta(origin, alongRunway(south, ahead, right)); return { BIAS_X: east, BIAS_Z: up } }

/** Galeão: the two runways are about where the real ones are, and everything else is invented. */
function galeao(): Record<string, Row[]> {
  const at = { lat: -22.81, lon: -43.2506 }, here = (east: number, up: number) => offset(at, east, up)
  const strip = (x: number, y: number, heading: number, length: number, ends: [string, string]): Runway => ({ ...here(x, y), altitude: 9, heading, length, width: 47, ends })
  const a = strip(0, 900, 78, 4000, ['10', '28']), b = strip(700, -700, 127, 3180, ['15', '33']), names = ['', 'M', 'N', 'P', 'BB']
  const spots: [number, number][] = [alongOf(a, -1900, 0), alongOf(a, 0, 0), alongOf(a, 1900, 0), alongOf(a, -1900, 190), alongOf(a, 0, 190), alongOf(a, 1900, 190), alongOf(b, -1400, 0), alongOf(b, 1400, 0), alongOf(b, -1400, -190), alongOf(b, 1400, -190), alongOf(b, 0, -190), alongOf(b, 0, 0)]
  function alongOf(r: Runway, ahead: number, right: number): [number, number] { const { east, north: up } = delta(at, alongRunway(r, ahead, right)); return [east, up] }
  const lane = (name: number, ...through: number[]) => through.slice(1).map((to, i): Row => ({ TYPE: 1, WIDTH: 25, START: through[i], END: to, NAME_INDEX: name }))
  return {
    AIRPORT: [{ LATITUDE: at.lat, LONGITUDE: at.lon, ALTITUDE: 9, NAME: 'Galeão' }], RUNWAY: [row(a), row(b)],
    TAXI_POINT: spots.map(([BIAS_X, BIAS_Z]) => ({ BIAS_X, BIAS_Z })), TAXI_PARKING: [],
    TAXI_PATH: [...lane(1, 3, 4, 5), ...lane(2, 8, 10, 9), ...lane(3, 0, 3), ...lane(3, 1, 4), ...lane(3, 2, 5), ...lane(4, 6, 8), ...lane(4, 11, 10), ...lane(4, 7, 9), ...lane(4, 5, 8)],
    TAXI_NAME: names.map((NAME) => ({ NAME })),
  }
}

export const world: World = {
  SBGL: galeao(),
  SBGR: {
    AIRPORT: [{ LATITUDE: origin.lat, LONGITUDE: origin.lon, ALTITUDE: 750, NAME: 'Guarulhos' }],
    RUNWAY: [row(north), row(south)],
    TAXI_POINT: points.map(([, ahead, right]) => bias(ahead, right)),
    // The fuel truck parks beside 53.
    TAXI_PARKING: [stand(50, 600, 380, 26), stand(51, -200, 350, 26), stand(52, -100, 350, 26), stand(53, 0, 350, 26, 10, 12), { ...stand(99, 60, 350, 8), TYPE: 13 }],
    TAXI_PATH: [
      ...path('runway', '', 'r1', 'r2', 'r3', 'r4'),
      ...path('taxi', 'B', 'b1', 'b2', 'b3', 'b4'),
      ...path('taxi', 'C', 'c2', 'c4', 'c5', 'c6', 'c3'),
      ...path('taxi', 'E1', 'b1', 'r1'), ...path('taxi', 'E2', 'b2', 'r2'), ...path('taxi', 'E3', 'b3', 'r3'), ...path('taxi', 'E4', 'b4', 'r4'),
      ...path('taxi', 'F', 'r2', 'f1', 'f2', 'f3'),
      ...path('taxi', 'G', 'b2', 'c2'), ...path('taxi', 'H', 'b3', 'c3'),
      ...path('parking', '', 'c3', '0'), ...path('parking', '', 'c4', '1'), ...path('parking', '', 'c5', '2'), ...path('parking', '', 'c6', '3'),
    ],
    TAXI_NAME: NAMES.map((NAME) => ({ NAME })),
  },
}
