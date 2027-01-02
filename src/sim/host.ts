// A make-believe MSFS for the module: gives it the functions of the SDK, runs it as the simulator would, and is strict about what it does.
import { BLOCKS, TYPE_ID, type BlockName } from '../shared/facility.ts'
import { world as defaultWorld, type Row, type World } from './world.ts'

export interface HostObject { title: string; lat: number; lon: number; heading: number; onGround: boolean }
interface Options { titles: string[]; world?: World; hear(event: string, text: string): void }

const RECV = { EXCEPTION: 1, EVENT: 4, OBJECT_ADDREMOVE: 5, FILENAME: 6, FRAME: 7, DATA: 8, ASSIGNED: 12, AIRPORTS: 18, FACILITY: 28, FACILITY_END: 29 }
const SIZE = { f64: 8, f32: 4, i32: 4, u32: 4, s32: 32 } as const
const HANDLE = 77
const EVENTS: Record<string, number> = { Frame: RECV.FRAME, PauseFrame: RECV.FRAME, '1sec': RECV.EVENT, FlightLoaded: RECV.FILENAME, SimStart: RECV.EVENT, ObjectRemoved: RECV.OBJECT_ADDREMOVE }

export class ModuleHost {
  readonly objects = new Map<number, HostObject>()
  /** What the module did wrong. Tests expect it to be empty. */
  readonly complaints: string[] = []
  /** Messages sent to the panel in each frame: more than one may get lost in MSFS. */
  most = 0
  /** Takes the requests and never answers, as when something is stuck. */
  deaf = false
  paused = false
  /** Where the aircraft of the person is. The module hears of it every second. */
  aircraft: { lat: number; lon: number } | null = null
  /** How late it is in the flight: seconds of the day, UTC. */
  zulu = 0
  private readonly o: Options
  private readonly world: World
  private memory!: WebAssembly.Memory
  private x!: { malloc(size: number): number; free(at: number): void; module_init(): void; module_deinit(): void; __wasm_call_ctors(): void; __indirect_function_table: WebAssembly.Table }
  private readonly events = new Map<string, number>()
  readonly fields: string[] = []
  private readonly variables: string[] = []
  private follow: [request: number, definition: number] | null = null
  private readonly ears = new Map<string, [run: number, context: number]>()
  private dispatch: [run: number, context: number] | null = null
  private open = false
  private sent = 0
  private nextObject = 4_000_000_000 // they can be large
  private messages = 0
  private queue: (() => void)[] = []

  constructor(options: Options) {
    this.o = options
    this.world = options.world ?? defaultWorld
  }

  async load(bytes: BufferSource): Promise<this> {
    const { instance } = await WebAssembly.instantiate(bytes, { env: this.given() })
    this.x = instance.exports as unknown as typeof this.x
    this.memory = instance.exports.memory as WebAssembly.Memory
    this.x.__wasm_call_ctors()
    this.x.module_init()
    return this
  }

  unload() { this.x.module_deinit() }

  // --- What the simulator and the page do

  /** The page calls the module. It arrives before the next frame, never during the call. */
  call(event: string, text: string) {
    const ear = this.ears.get(event)
    if (!ear) return
    const bytes = new TextEncoder().encode(text)
    this.queue.push(() => this.with(bytes, (at) => this.run(ear[0])(at, bytes.length, ear[1]))) // without a zero at the end
  }

  frame() {
    const now = this.queue
    this.queue = []
    this.messages = 0
    for (const job of now) job()
    this.happen(this.paused ? 'PauseFrame' : 'Frame')
    this.most = Math.max(this.most, this.messages)
  }

  happen(name: keyof typeof EVENTS & string, data = 0) {
    if (name === '1sec') this.tellPlace()
    const id = this.events.get(name)
    if (id === undefined) return
    const extra = { [RECV.FILENAME]: 264, [RECV.FRAME]: 8, [RECV.OBJECT_ADDREMOVE]: 4, [RECV.EVENT]: 0 }[EVENTS[name]]!
    this.tell(EVENTS[name], [0xffffffff, id, data], new Uint8Array(extra))
  }

  /** Another flight: MSFS takes away what was there. */
  newFlight() {
    for (const id of [...this.objects.keys()]) this.takeAway(id)
    this.happen('FlightLoaded')
    this.happen('SimStart')
  }

  takeAway(id: number) { if (this.objects.delete(id)) this.happen('ObjectRemoved', id) }

  private tellPlace() {
    if (!this.follow || !this.aircraft) return
    const values = new Float64Array([this.aircraft.lat, this.aircraft.lon, this.zulu]), [request, definition] = this.follow
    this.tell(RECV.DATA, [request, 0, definition, 0, 1, 1, values.length], new Uint8Array(values.buffer))
  }

  // --- What it gives the module

  private given() {
    const s = (at: number) => this.text(at), need = (handle: bigint, what: string) => { if (!this.open || Number(handle) !== HANDLE) this.complaints.push(`${what} without a connection`); this.sent++ }
    const later = (job: () => void) => { if (!this.deaf) this.queue.push(job) }
    return {
      SimConnect_Open: (handle: number, name: number, _w: number, _e: number, _h: bigint, config: number) => {
        if (!s(name) || config) this.complaints.push('Opened in a strange way')
        this.open = true
        this.view().setUint32(handle, HANDLE, true)
        this.view().setUint32(handle + 4, 0, true)
        return 0
      },
      SimConnect_Close: (handle: bigint) => { need(handle, 'Close'); this.open = false; for (const id of this.objects.keys()) this.complaints.push(`Left object ${id} behind`); return 0 },
      SimConnect_CallDispatch: (handle: bigint, run: number, context: number) => {
        need(handle, 'CallDispatch')
        if (this.dispatch) this.complaints.push('CallDispatch is only for once, in a module')
        this.dispatch = [run, context]
        return 0
      },
      SimConnect_GetLastSentPacketID: (_handle: bigint, into: number) => { this.view().setUint32(into, this.sent, true); return 0 },
      SimConnect_SubscribeToSystemEvent: (handle: bigint, id: number, name: number) => {
        need(handle, 'SubscribeToSystemEvent')
        if (!(s(name) in EVENTS)) this.complaints.push(`Unknown event ${s(name)}`)
        this.events.set(s(name), id)
        return 0
      },
      SimConnect_AddToDataDefinition: (handle: bigint, _id: number, name: number, unit: number, type: number) => {
        need(handle, 'AddToDataDefinition')
        if (type !== 4) this.complaints.push('Only doubles are expected')
        this.variables.push(`${s(name)} ${s(unit)}`)
        return 0
      },
      SimConnect_RequestDataOnSimObject: (handle: bigint, request: number, definition: number, object: number, period: number) => {
        need(handle, 'RequestDataOnSimObject')
        if (object || period !== 4 || this.variables.join() !== 'PLANE LATITUDE degrees,PLANE LONGITUDE degrees,ZULU TIME seconds') this.complaints.push('Only the place of the aircraft and the hour, once a second, are expected')
        this.follow = [request, definition]
        return 0
      },
      SimConnect_AddToFacilityDefinition: (handle: bigint, _id: number, field: number) => { need(handle, 'AddToFacilityDefinition'); this.fields.push(s(field)); return 0 },
      SimConnect_RequestFacilityData: (handle: bigint, _id: number, request: number, icao: number, region: number) => {
        need(handle, 'RequestFacilityData')
        if (s(region)) this.complaints.push('An airport has no region')
        const asked = s(icao), packet = this.sent
        later(() => (/^[A-Z0-9]{3,4}$/.test(asked) ? this.airport(request, asked) : this.tell(RECV.EXCEPTION, [1, packet, 4])))
        return 0
      },
      SimConnect_RequestFacilitiesList_EX1: (handle: bigint, type: number, request: number) => {
        need(handle, 'RequestFacilitiesList_EX1')
        if (type) this.complaints.push('Only airports are expected')
        later(() => this.airports(request))
        return 0
      },
      SimConnect_AICreateSimulatedObject: (handle: bigint, title: number, position: number, request: number) => {
        need(handle, 'AICreateSimulatedObject')
        const v = this.view(), f = (i: number) => v.getFloat64(position + i * 8, true), packet = this.sent
        const object = { title: s(title), lat: f(0), lon: f(1), heading: f(5), onGround: v.getUint32(position + 48, true) === 1 }
        later(() => {
          if (!this.o.titles.includes(object.title)) return this.tell(RECV.EXCEPTION, [22, packet, 0])
          const id = this.nextObject++
          this.objects.set(id, object)
          this.tell(RECV.ASSIGNED, [request, id])
        })
        return 0
      },
      SimConnect_AIRemoveObject: (handle: bigint, object: number) => {
        need(handle, 'AIRemoveObject')
        const id = object >>> 0
        if (!this.objects.delete(id)) this.complaints.push(`Removed object ${id}, which is not there`)
        else if (this.open) this.queue.push(() => this.happen('ObjectRemoved', id))
        return 0
      },
      fsCommBusRegister: (event: number, run: number, context: number) => { this.ears.set(s(event), [run, context]); return 1 },
      fsCommBusUnregisterAll: () => { this.ears.clear(); return 1 },
      fsCommBusCall: (event: number, text: number, size: number, to: number) => {
        if (to !== 1) this.complaints.push('The message is not only for pages')
        const bytes = new Uint8Array(this.memory.buffer, text, size), name = s(event)
        // Strict: a broken letter stops the message.
        const message = new TextDecoder('utf-8', { fatal: true }).decode(bytes)
        this.messages++
        this.o.hear(name, message)
        return 1
      },
    }
  }

  private view() { return new DataView(this.memory.buffer) }
  private text(at: number) { const b = new Uint8Array(this.memory.buffer); let end = at; while (b[end]) end++; return new TextDecoder().decode(b.slice(at, end)) }
  private run(i: number) { return this.x.__indirect_function_table.get(i) as (...given: number[]) => void }
  private with(bytes: Uint8Array, use: (at: number) => void) { const at = this.x.malloc(bytes.length); new Uint8Array(this.memory.buffer).set(bytes, at); use(at); this.x.free(at) }

  private tell(kind: number, words: number[], rest = new Uint8Array(0)) {
    if (!this.dispatch) return
    const size = 12 + words.length * 4 + rest.length, bytes = new Uint8Array(size), v = new DataView(bytes.buffer)
    ;[size, 5, kind, ...words].forEach((w, i) => v.setUint32(i * 4, w, true))
    bytes.set(rest, 12 + words.length * 4)
    this.with(bytes, (at) => this.run(this.dispatch![0])(at, size, this.dispatch![1]))
  }

  /** All of them, two in a packet, as the simulator does with its hundreds. */
  private airports(request: number) {
    const all = Object.entries(this.world).map(([icao, { AIRPORT }]) => {
      const one = new Uint8Array(33), v = new DataView(one.buffer) // packed: a name of 6, a region of 3, and three doubles
      one.set(new TextEncoder().encode(icao).slice(0, 5)); one.set([88, 88], 6)
      for (const [i, field] of ['LATITUDE', 'LONGITUDE', 'ALTITUDE'].entries()) v.setFloat64(9 + i * 8, Number(AIRPORT?.[0][field]), true)
      return one
    }), packets = Math.max(1, Math.ceil(all.length / 2))
    for (let n = 0; n < packets; n++) { const some = all.slice(n * 2, n * 2 + 2); this.tell(RECV.AIRPORTS, [request, some.length, n, packets], Uint8Array.from(some.flatMap((one) => [...one]))) }
  }

  private airport(request: number, icao: string) {
    const rows = this.world[icao], stack: BlockName[] = [], wanted = new Map<BlockName, string[]>()
    for (const f of this.fields) {
      const [verb, name] = f.split(' ') as [string, BlockName]
      if (verb === 'OPEN') { stack.push(name); wanted.set(name, []) } else if (verb === 'CLOSE') { if (stack.pop() !== name) this.complaints.push(`${f} out of order`) } else if (stack.length && f in BLOCKS[stack.at(-1)!]) wanted.get(stack.at(-1)!)!.push(f)
      else this.complaints.push(`Unexpected field ${f}`)
    }
    if (stack.length) this.complaints.push('The definition is still open')
    for (const [block, names] of rows ? wanted : []) (rows[block] ?? []).forEach((row, i, all) => {
      const child = block !== 'AIRPORT' ? 1 : 0
      this.tell(RECV.FACILITY, [request, i + 1, child, TYPE_ID[block], child, child && i, child && all.length], pack(block, names, row))
    })
    this.tell(RECV.FACILITY_END, [request])
  }
}

function pack(block: BlockName, names: string[], row: Row) {
  const types = names.map((name) => (BLOCKS[block] as Record<string, keyof typeof SIZE>)[name]), out = new Uint8Array(types.reduce((sum, t) => sum + SIZE[t], 0)), v = new DataView(out.buffer)
  let at = 0
  names.forEach((name, i) => {
    const type = types[i], value = row[name]
    // For a broken name: '\u{1}' and its bytes.
    if (type === 's32') out.set((String(value)[0] === '\u{1}' ? Uint8Array.from(String(value).slice(1), (c) => c.charCodeAt(0)) : new TextEncoder().encode(String(value))).slice(0, 32), at)
    else if (type === 'f64') v.setFloat64(at, Number(value), true)
    else if (type === 'f32') v.setFloat32(at, Number(value), true)
    else if (type === 'i32') v.setInt32(at, Number(value), true)
    else v.setUint32(at, Number(value), true)
    at += SIZE[type]
  })
  return out
}
