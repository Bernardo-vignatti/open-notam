// The make-believe world. Guarulhos runways come from OurAirports; the taxiways are simplified, enough to test with.
import { delta } from '../shared/geo.ts'

export type Row = Record<string, number | string>
export interface World { [icao: string]: Record<string, Row[]> }

const FT = 0.3048
const origin = { lat: -23.435556, lon: -46.473056 }
const DESIGNATOR: Record<string, number> = { L: 1, R: 2, C: 3 }
type End = [name: string, lat: number, lon: number]

function runway(a: End, b: End, lengthFt: number, widthFt: number): Row {
  const { east, north } = delta({ lat: a[1], lon: a[2] }, { lat: b[1], lon: b[2] })
  return {
    LATITUDE: (a[1] + b[1]) / 2, LONGITUDE: (a[2] + b[2]) / 2, ALTITUDE: 747, HEADING: ((Math.atan2(east, north) * 180) / Math.PI + 360) % 360,
    LENGTH: lengthFt * FT, WIDTH: widthFt * FT,
    PRIMARY_NUMBER: parseInt(a[0]), PRIMARY_DESIGNATOR: DESIGNATOR[a[0].slice(-1)] ?? 0,
    SECONDARY_NUMBER: parseInt(b[0]), SECONDARY_DESIGNATOR: DESIGNATOR[b[0].slice(-1)] ?? 0,
  }
}

const point = (x: number, z: number): Row => ({ BIAS_X: x, BIAS_Z: z })

export const world: World = {
  SBGR: {
    AIRPORT: [{ LATITUDE: origin.lat, LONGITUDE: origin.lon, ALTITUDE: 750, NAME: 'Guarulhos' }],
    RUNWAY: [
      runway(['10L', -23.434059, -46.482548], ['28R', -23.425043, -46.449203], 12139, 148),
      runway(['10R', -23.438801, -46.487], ['28L', -23.4312, -46.4589], 9843, 148),
    ],
    TAXI_POINT: [point(-700, -420), point(100, -190), point(900, 45), point(-650, -590), point(150, -360)],
    TAXI_PARKING: [point(180, -480)],
    TAXI_PATH: [
      { TYPE: 1, WIDTH: 23, START: 0, END: 1, NAME_INDEX: 0 },
      { TYPE: 1, WIDTH: 23, START: 1, END: 2, NAME_INDEX: 0 },
      { TYPE: 1, WIDTH: 23, START: 3, END: 4, NAME_INDEX: 1 },
      { TYPE: 1, WIDTH: 23, START: 1, END: 4, NAME_INDEX: 2 },
      { TYPE: 3, WIDTH: 20, START: 4, END: 0, NAME_INDEX: 1 },
    ],
    TAXI_NAME: [{ NAME: 'B' }, { NAME: 'C' }, { NAME: 'F' }],
  },
}
