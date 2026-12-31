// What the app asks MSFS about an airport, and how to read the reply.
// Fields and types: SimConnect_AddToFacilityDefinition in the MSFS 2020 SDK.
import type { RawBuffer, RecvFacilityData } from 'node-simconnect'
import { offset } from '../../shared/geo.ts'
import type { Airport, Runway, Stand, TaxiKind } from '../../shared/types.ts'

type Type = 'f64' | 'f32' | 'i32' | 'u32' | 's32'
type Block = Record<string, Type>

/** The order matters: MSFS packs the reply in the order it was asked. */
export const BLOCKS = {
  AIRPORT: { LATITUDE: 'f64', LONGITUDE: 'f64', ALTITUDE: 'f64', NAME: 's32' },
  RUNWAY: {
    LATITUDE: 'f64', LONGITUDE: 'f64', ALTITUDE: 'f64', HEADING: 'f32', LENGTH: 'f32', WIDTH: 'f32',
    PRIMARY_NUMBER: 'i32', PRIMARY_DESIGNATOR: 'i32', SECONDARY_NUMBER: 'i32', SECONDARY_DESIGNATOR: 'i32',
  },
  TAXI_POINT: { BIAS_X: 'f32', BIAS_Z: 'f32' },
  TAXI_PARKING: { TYPE: 'i32', NAME: 'i32', SUFFIX: 'i32', NUMBER: 'u32', HEADING: 'f32', RADIUS: 'f32', BIAS_X: 'f32', BIAS_Z: 'f32' },
  TAXI_PATH: { TYPE: 'i32', WIDTH: 'f32', START: 'i32', END: 'i32', NAME_INDEX: 'u32' },
  TAXI_NAME: { NAME: 's32' },
} satisfies Record<string, Block>

export type BlockName = keyof typeof BLOCKS
type Row = Record<string, number | string>

/** The children go inside the airport, after its own fields. */
export function definition(): string[] {
  const { AIRPORT, ...children } = BLOCKS
  return [
    'OPEN AIRPORT', ...Object.keys(AIRPORT),
    ...Object.entries(children).flatMap(([name, fields]) => [`OPEN ${name}`, ...Object.keys(fields), `CLOSE ${name}`]),
    'CLOSE AIRPORT',
  ]
}

/** FacilityDataType in the SDK. */
export const TYPE_ID: Record<BlockName, number> = { AIRPORT: 0, RUNWAY: 1, TAXI_POINT: 14, TAXI_PARKING: 15, TAXI_PATH: 16, TAXI_NAME: 17 }
const NAME_OF = new Map(Object.entries(TYPE_ID).map(([name, id]) => [id, name as BlockName]))

function readRow(name: BlockName, data: RawBuffer): Row {
  const row: Row = {}
  for (const [field, type] of Object.entries(BLOCKS[name] as Block)) {
    row[field] = type === 'f64' ? data.readFloat64() : type === 'f32' ? data.readFloat32() : type === 'i32' ? data.readInt32() : type === 'u32' ? data.readUint32() : data.readString32()
  }
  return row
}

const DESIGNATOR = ['', 'L', 'R', 'C', 'W', 'A', 'B']
const COMPASS = ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW']
export function runwayName(number: number, designator: number): string {
  const base = number > 36 ? (COMPASS[number - 37] ?? '') : String(number).padStart(2, '0')
  return base + (DESIGNATOR[designator] ?? '')
}

/** Stands may have a letter before the number, after it, or both. 'Parking' and the compass points are not letters. */
const letter = (code: number) => (code >= 12 && code <= 37 ? String.fromCharCode(65 + code - 12) : '')
/** Boats, fuel and service vehicles have places of their own. */
const NOT_FOR_AIRCRAFT = [11, 12, 13]

const TAXI_KIND: Record<number, TaxiKind> = { 1: 'taxi', 2: 'runway', 3: 'parking', 4: 'taxi', 5: 'closed' }

/** Collects the messages of one request and puts the airport together at the end. */
export class AirportReply {
  private rows: Record<BlockName, Row[]> = { AIRPORT: [], RUNWAY: [], TAXI_POINT: [], TAXI_PARKING: [], TAXI_PATH: [], TAXI_NAME: [] }

  add(message: RecvFacilityData) {
    const name = NAME_OF.get(message.type)
    if (!name) return
    const row = readRow(name, message.data)
    // Paths point at the others by index, so the position in the list is what counts.
    this.rows[name][message.isListItem ? message.itemIndex : this.rows[name].length] = row
  }

  build(icao: string): Airport | null {
    const a = this.rows.AIRPORT[0]
    if (!a) return null
    const n = (row: Row | undefined, field: string) => Number(row?.[field] ?? 0)
    const origin = { lat: n(a, 'LATITUDE'), lon: n(a, 'LONGITUDE') }
    const place = (row: Row | undefined) => (row ? offset(origin, n(row, 'BIAS_X'), n(row, 'BIAS_Z')) : null)
    const runways = this.rows.RUNWAY.map((r): Runway => ({
      lat: n(r, 'LATITUDE'), lon: n(r, 'LONGITUDE'), altitude: n(r, 'ALTITUDE'), heading: n(r, 'HEADING'), length: n(r, 'LENGTH'), width: n(r, 'WIDTH'),
      ends: [runwayName(n(r, 'PRIMARY_NUMBER'), n(r, 'PRIMARY_DESIGNATOR')), runwayName(n(r, 'SECONDARY_NUMBER'), n(r, 'SECONDARY_DESIGNATOR'))],
    }))
    const taxiways = this.rows.TAXI_PATH.flatMap((p) => {
      const kind = TAXI_KIND[n(p, 'TYPE')] ?? 'other'
      const from = place(this.rows.TAXI_POINT[n(p, 'START')])
      const to = place((kind === 'parking' ? this.rows.TAXI_PARKING : this.rows.TAXI_POINT)[n(p, 'END')])
      return from && to ? [{ kind, from, to, width: n(p, 'WIDTH'), name: String(this.rows.TAXI_NAME[n(p, 'NAME_INDEX')]?.NAME ?? '') }] : []
    })
    const stands = this.rows.TAXI_PARKING.filter((p) => !NOT_FOR_AIRCRAFT.includes(n(p, 'TYPE'))).map((p): Stand => ({
      ...place(p)!, name: `${letter(n(p, 'NAME'))}${n(p, 'NUMBER')}${letter(n(p, 'SUFFIX'))}`, heading: n(p, 'HEADING'), radius: n(p, 'RADIUS'),
    }))
    return { icao, name: String(a.NAME), ...origin, altitude: n(a, 'ALTITUDE'), runways, taxiways, stands }
  }
}
