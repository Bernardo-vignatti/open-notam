// The make-believe world. Guarulhos runways come from OurAirports; the taxiways are invented, enough to test with.
import { alongRunway, delta } from '../shared/geo.ts'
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
  ['f1', -500, -80], ['f2', -500, -320], ['f3', -500, -409],
]
const index = (name: string) => points.findIndex((p) => p[0] === name)
const TYPE = { taxi: 1, runway: 2, parking: 3 }
const path = (type: keyof typeof TYPE, name: string, ...through: string[]) => through.slice(1).map((to, i): Row => ({
  TYPE: TYPE[type], WIDTH: type === 'runway' ? 45 : 23, START: index(through[i]), END: type === 'parking' ? Number(to) : index(to), NAME_INDEX: NAMES.indexOf(name),
}))
const bias = (ahead: number, right: number): Row => { const { east, north: up } = delta(origin, alongRunway(south, ahead, right)); return { BIAS_X: east, BIAS_Z: up } }

export const world: World = {
  SBGR: {
    AIRPORT: [{ LATITUDE: origin.lat, LONGITUDE: origin.lon, ALTITUDE: 750, NAME: 'Guarulhos' }],
    RUNWAY: [row(north), row(south)],
    TAXI_POINT: points.map(([, ahead, right]) => bias(ahead, right)),
    TAXI_PARKING: [bias(50, 380)],
    TAXI_PATH: [
      ...path('runway', '', 'r1', 'r2', 'r3', 'r4'),
      ...path('taxi', 'B', 'b1', 'b2', 'b3', 'b4'),
      ...path('taxi', 'C', 'c2', 'c3'),
      ...path('taxi', 'E1', 'b1', 'r1'), ...path('taxi', 'E2', 'b2', 'r2'), ...path('taxi', 'E3', 'b3', 'r3'), ...path('taxi', 'E4', 'b4', 'r4'),
      ...path('taxi', 'F', 'r2', 'f1', 'f2', 'f3'),
      ...path('taxi', 'G', 'b2', 'c2'), ...path('taxi', 'H', 'b3', 'c3'),
      ...path('parking', 'C', 'c3', '0'),
    ],
    TAXI_NAME: NAMES.map((NAME) => ({ NAME })),
  },
}
