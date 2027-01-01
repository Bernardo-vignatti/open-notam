// Reads what MSFS sends about an airport, message by message.
import type { RawBuffer, RecvFacilityData } from 'node-simconnect'
import { BLOCKS, buildAirport, noRows, TYPE_ID, type Block, type BlockName, type Row } from '../../shared/facility.ts'
import type { Airport } from '../../shared/types.ts'

const NAME_OF = new Map(Object.entries(TYPE_ID).map(([name, id]) => [id, name as BlockName]))

function readRow(name: BlockName, data: RawBuffer): Row {
  const row: Row = {}
  for (const [field, type] of Object.entries(BLOCKS[name] as Block)) {
    row[field] = type === 'f64' ? data.readFloat64() : type === 'f32' ? data.readFloat32() : type === 'i32' ? data.readInt32() : type === 'u32' ? data.readUint32() : data.readString32()
  }
  return row
}

/** Collects the messages of one request and puts the airport together at the end. */
export class AirportReply {
  private readonly rows = noRows()

  add(message: RecvFacilityData) {
    const name = NAME_OF.get(message.type)
    if (!name) return
    const row = readRow(name, message.data)
    // Paths point at the others by index, so the position in the list is what counts.
    this.rows[name][message.isListItem ? message.itemIndex : this.rows[name].length] = row
  }

  build(icao: string): Airport | null {
    return buildAirport(icao, this.rows)
  }
}
