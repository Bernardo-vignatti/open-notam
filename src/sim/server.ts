// A make-believe MSFS that speaks the real SimConnect protocol, to test the app without the simulator.
// It is strict on purpose: what it does not know, or what comes out of order, gets an exception back.
import net from 'node:net'
import { BLOCKS, TYPE_ID, type BlockName } from '../main/msfs/facility.ts'
import { world as defaultWorld, type Row, type World } from './world.ts'

const RECV = { EXCEPTION: 1, OPEN: 2, QUIT: 3, ASSIGNED_OBJECT_ID: 12, FACILITY_DATA: 28, FACILITY_DATA_END: 29 }
const EXCEPTION = { UNRECOGNIZED_ID: 3, DATA_ERROR: 20, CREATE_OBJECT_FAILED: 22, DEFINITION_ERROR: 28 }
const SIZE = { f64: 8, f32: 4, i32: 4, u32: 4, s32: 32 } as const

export interface SimObject { id: number; title: string; lat: number; lon: number; altitude: number; heading: number; onGround: boolean }
interface Client { socket: net.Socket; definitions: Map<number, string[]>; objects: Set<number> }

const text = (b: Buffer, at: number, length: number) => { const s = b.subarray(at, at + length); const end = s.indexOf(0); return s.subarray(0, end < 0 ? length : end).toString('latin1') }
const words = (...values: number[]) => { const b = Buffer.alloc(values.length * 4); values.forEach((v, i) => b.writeUInt32LE(v, i * 4)); return b }

export class FakeMsfs {
  readonly objects = new Map<number, SimObject>()
  /** Titles this simulator knows. Anything else fails to be created, as in MSFS. */
  readonly titles: Set<string>
  /** Everything the app did wrong. Tests expect it to be empty. */
  readonly complaints: string[] = []
  private readonly world: World
  private readonly clients = new Set<Client>()
  private readonly server: net.Server
  private nextId = 5000

  constructor({ titles = [], world = defaultWorld }: { titles?: string[]; world?: World } = {}) {
    this.titles = new Set(titles)
    this.world = world
    this.server = net.createServer((s) => this.welcome(s))
  }

  listen(port = 0): Promise<number> {
    return new Promise((done, fail) => {
      this.server.once('error', fail)
      this.server.listen(port, '127.0.0.1', () => done((this.server.address() as net.AddressInfo).port))
    })
  }

  close(): Promise<void> {
    for (const c of this.clients) { this.send(c, RECV.QUIT, Buffer.alloc(0)); c.socket.destroy() }
    return new Promise((done) => this.server.close(() => done()))
  }

  private welcome(socket: net.Socket) {
    const client: Client = { socket, definitions: new Map(), objects: new Set() }
    this.clients.add(client)
    socket.on('error', () => {})
    socket.on('close', () => { this.clients.delete(client); for (const id of client.objects) this.objects.delete(id) })
    let rest = Buffer.alloc(0)
    socket.on('data', (chunk: Buffer) => {
      rest = Buffer.concat([rest, chunk])
      while (rest.length >= 16 && rest.length >= rest.readUInt32LE(0)) {
        const size = rest.readUInt32LE(0)
        this.packet(client, rest.readUInt32LE(8) & 0xffff, rest.readUInt32LE(12), rest.subarray(16, size))
        rest = rest.subarray(size)
      }
    })
  }

  private send(c: Client, type: number, body: Buffer) {
    c.socket.write(Buffer.concat([words(12 + body.length, 5, type), body]))
  }

  private refuse(c: Client, packet: number, exception: number, why: string) {
    this.complaints.push(why)
    this.send(c, RECV.EXCEPTION, words(exception, packet, 0))
  }

  private packet(c: Client, type: number, sendId: number, b: Buffer) {
    if (type === 0x01) {
      const name = Buffer.alloc(256)
      name.write('KittyHawk')
      return this.send(c, RECV.OPEN, Buffer.concat([name, words(11, 0, 282174, 999, 11, 0, 62651, 3, 0, 0)]))
    }
    if (type === 0x45) {
      const id = b.readUInt32LE(0), field = text(b, 4, 256)
      const fields = c.definitions.get(id) ?? []
      c.definitions.set(id, fields)
      const inside = nesting(fields).at(-1) as BlockName | undefined
      const [verb, name] = field.split(' ')
      const known = verb === 'OPEN' ? name in BLOCKS && (name === 'AIRPORT') === !inside : verb === 'CLOSE' ? name === inside : !!inside && field in BLOCKS[inside]
      if (!known) return this.refuse(c, sendId, EXCEPTION.DEFINITION_ERROR, `Unexpected facility field ${field}`)
      return void fields.push(field)
    }
    if (type === 0x46) return this.airport(c, sendId, b)
    if (type === 0x2a) {
      const title = text(b, 0, 256), request = b.readUInt32LE(312)
      if (!this.titles.has(title)) return this.refuse(c, sendId, EXCEPTION.CREATE_OBJECT_FAILED, `Unknown object ${title}`)
      const id = this.nextId++
      this.objects.set(id, { id, title, lat: b.readDoubleLE(256), lon: b.readDoubleLE(264), altitude: b.readDoubleLE(272), heading: b.readDoubleLE(296), onGround: b.readInt32LE(304) === 1 })
      c.objects.add(id)
      return this.send(c, RECV.ASSIGNED_OBJECT_ID, words(request, id))
    }
    if (type === 0x2c) {
      const id = b.readUInt32LE(0)
      if (!c.objects.delete(id)) return this.refuse(c, sendId, EXCEPTION.UNRECOGNIZED_ID, `Removed object ${id}, which it did not create`)
      return void this.objects.delete(id)
    }
    this.refuse(c, sendId, EXCEPTION.UNRECOGNIZED_ID, `Unknown packet 0x${type.toString(16)}`)
  }

  private airport(c: Client, sendId: number, b: Buffer) {
    const fields = c.definitions.get(b.readUInt32LE(0)), request = b.readUInt32LE(4), icao = text(b, 8, 16)
    if (!fields || nesting(fields).length) return this.refuse(c, sendId, EXCEPTION.DEFINITION_ERROR, 'The facility definition is missing or still open')
    const airport = this.world[icao]
    // One message for the airport, then one for each child, each list in its own order.
    let unique = 1
    for (const [block, names] of airport ? blocks(fields) : []) {
      const rows = airport[block] ?? []
      rows.forEach((row, i) => {
        const child = block !== 'AIRPORT'
        const head = words(request, unique++, child ? 1 : 0, TYPE_ID[block], child ? 1 : 0, child ? i : 0, child ? rows.length : 0)
        this.send(c, RECV.FACILITY_DATA, Buffer.concat([head, pack(block, names, row)]))
      })
    }
    this.send(c, RECV.FACILITY_DATA_END, words(request))
  }
}

function nesting(fields: string[]): string[] {
  const stack: string[] = []
  for (const f of fields) { if (f.startsWith('OPEN ')) stack.push(f.slice(5)); else if (f.startsWith('CLOSE ')) stack.pop() }
  return stack
}

/** The fields asked for, block by block, in the order they were asked. */
function blocks(fields: string[]): Map<BlockName, string[]> {
  const out = new Map<BlockName, string[]>(), stack: BlockName[] = []
  for (const f of fields) {
    if (f.startsWith('OPEN ')) { stack.push(f.slice(5) as BlockName); out.set(stack.at(-1)!, []) }
    else if (f.startsWith('CLOSE ')) stack.pop()
    else out.get(stack.at(-1)!)!.push(f)
  }
  return out
}

function pack(block: BlockName, names: string[], row: Row): Buffer {
  return Buffer.concat(names.map((name) => {
    const type = (BLOCKS[block] as Record<string, keyof typeof SIZE>)[name], value = row[name], b = Buffer.alloc(SIZE[type])
    if (type === 's32') b.write(String(value), 0, 31, 'latin1')
    else if (type === 'f64') b.writeDoubleLE(Number(value))
    else if (type === 'f32') b.writeFloatLE(Number(value))
    else if (type === 'i32') b.writeInt32LE(Number(value))
    else b.writeUInt32LE(Number(value))
    return b
  }))
}
