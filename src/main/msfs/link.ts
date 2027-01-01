// The conversation with MSFS through SimConnect: reads airports, places and removes objects.
import { EventEmitter } from 'node:events'
import simconnect from 'node-simconnect'
import type { SimConnectConnection } from 'node-simconnect'
import type { Airport, Link, LinkState, Placement } from '../../shared/types.ts'
import { definition } from '../../shared/facility.ts'
import { AirportReply } from './facility.ts'

const { open, Protocol, InitPosition } = simconnect

const AIRPORT_DEFINITION = 1
const FEET = 3.280839895

interface Options {
  /** Only for tests and `npm run sim`. By default it finds MSFS on this PC. */
  remote?: { host: string; port: number }
  retryMs?: number
  replyMs?: number
}

interface Pending { packets: number[]; done: (value: unknown) => void; fail: (e: Error) => void; timer: NodeJS.Timeout; reply?: AirportReply; icao?: string }

/**
 * Events: `state` when the simulator comes or goes.
 * Every object placed here is remembered, so the airport can be left as it was found.
 */
export class MsfsLink extends EventEmitter implements Link {
  state: LinkState = 'searching'
  simulator = ''
  readonly objects = new Set<number>()
  private sim: SimConnectConnection | null = null
  private pending = new Map<number, Pending>()
  private nextRequest = 100
  private retry?: NodeJS.Timeout
  private stopped = true
  private readonly options: Options

  constructor(options: Options = {}) {
    super()
    this.options = options
  }

  start() {
    this.stopped = false
    void this.connect()
  }

  stop() {
    this.stopped = true
    clearTimeout(this.retry)
    this.removeAll()
    this.drop(this.sim)
  }

  private async connect() {
    try {
      const { handle, recvOpen } = await open('Open-NOTAM', Protocol.KittyHawk, this.options.remote ? { remote: this.options.remote } : undefined)
      if (this.stopped) return handle.close()
      this.sim = handle
      for (const end of ['quit', 'close', 'error'] as const) handle.on(end, () => this.drop(handle))
      handle.on('facilityData', (m) => this.pending.get(m.userRequestId)?.reply?.add(m))
      handle.on('facilityDataEnd', (m) => { const p = this.pending.get(m.userRequestId); if (p) this.finish(m.userRequestId, p.reply?.build(p.icao ?? '') ?? null) })
      handle.on('assignedObjectID', (m) => { this.objects.add(m.objectID); this.finish(m.requestID, m.objectID) })
      handle.on('exception', (m) => {
        // The exception names the packet that caused it, not the request.
        for (const [id, p] of this.pending) if (p.packets.includes(m.sendId)) return this.finish(id, new Error(m.exceptionName))
      })
      for (const field of definition()) handle.addToFacilityDefinition(AIRPORT_DEFINITION, field)
      this.simulator = recvOpen.applicationName
      this.state = 'connected'
      this.emit('state')
    } catch {
      this.again()
    }
  }

  private again() {
    clearTimeout(this.retry)
    if (!this.stopped) this.retry = setTimeout(() => void this.connect(), this.options.retryMs ?? 5_000)
  }

  private drop(from: SimConnectConnection | null) {
    if (!from || from !== this.sim) return // a late event from an old connection
    this.sim = null
    from.close()
    for (const id of [...this.pending.keys()]) this.finish(id, new Error('The simulator was closed'))
    // MSFS removes what a client created when that client leaves.
    this.objects.clear()
    this.simulator = ''
    this.state = 'searching'
    this.emit('state')
    this.again()
  }

  private finish(id: number, result: unknown) {
    const p = this.pending.get(id)
    if (!p) return
    this.pending.delete(id)
    clearTimeout(p.timer)
    if (result instanceof Error) p.fail(result)
    else p.done(result)
  }

  private ask<T>(send: (sim: SimConnectConnection, id: number) => number[], extra: Partial<Pending> = {}): Promise<T> {
    const sim = this.sim
    if (!sim) return Promise.reject(new Error('The simulator is not connected'))
    const id = this.nextRequest++
    return new Promise<T>((done, fail) => {
      const timer = setTimeout(() => this.finish(id, new Error('The simulator did not answer')), this.options.replyMs ?? 10_000)
      const p: Pending = { packets: [], done: done as (v: unknown) => void, fail, timer, ...extra }
      this.pending.set(id, p)
      p.packets = send(sim, id)
    })
  }

  /** The airport as loaded in the simulator, or null if it has no such airport. */
  airport(icao: string): Promise<Airport | null> {
    return this.ask((sim, id) => [sim.requestFacilityData(AIRPORT_DEFINITION, id, icao)], { reply: new AirportReply(), icao })
  }

  /** Places an object by its container title. Resolves to its id in the simulator. */
  place(title: string, at: Placement): Promise<number> {
    const position = new InitPosition()
    position.latitude = at.lat
    position.longitude = at.lon
    position.heading = at.heading
    position.altitude = (at.altitude ?? 0) * FEET
    position.onGround = at.altitude === undefined
    return this.ask((sim, id) => [sim.aICreateSimulatedObject(title, position, id)])
  }

  remove(object: number) {
    if (this.objects.delete(object)) this.sim?.aIRemoveObject(object, this.nextRequest++)
  }

  removeAll() {
    for (const object of [...this.objects]) this.remove(object)
  }
}
