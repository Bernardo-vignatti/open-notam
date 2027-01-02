// The conversation with the module inside the game (src/module/), which is who reads the scenery, places and removes.
// Messages are JSON, on the Communication API of the MSFS 2020 SDK:
//   OpenNOTAM.Ask     panel to module   [{"id":7,"ask":"airport","icao":"SBGR"},...]
//   OpenNOTAM.Answer  module to panel   [{"id":7,"airport":{"RUNWAY":[[...],...],...}},...]
// The answer to hello has the number of the flight, where the aircraft is and how late it is there ("at": degrees, and seconds of the day in UTC) and the objects that the simulator took away by itself ("gone").
// The asks: hello, airport, near (the closest airports), place (title, lat, lon, heading), remove (object) and clear. An error comes as {"id":7,"error":"..."}, with id 0 when it is of nobody in particular.
// Always lists, with everything there is to say at the moment: of several messages in a row, some get lost in the game.
import { buildAirport, rowsFrom, type BlockName } from '../shared/facility.ts'
import type { Airport, Link, LinkState, Placement, Point } from '../shared/types.ts'

export const ASK = 'OpenNOTAM.Ask', ANSWER = 'OpenNOTAM.Answer'

/** What the page of the game gives. */
export interface Bus { on(event: string, hear: (text: string) => void): void; call(event: string, text: string): void }

interface Answer {
  id: number
  error?: string
  /** hello: changes when a flight loads, which takes every object away. */
  flight?: number
  at?: [lat: number, lon: number, zulu: number]
  gone?: number[]
  airport?: Partial<Record<BlockName, (number | string)[][]>> | null
  near?: string[]
  object?: number
}

export class ModuleLink implements Link {
  state: LinkState = 'searching'
  simulator = 'MSFS 2020'
  aircraft: Point | null = null
  zulu: number | null = null
  private readonly bus: Bus
  private readonly beat: number
  private readonly patience: number
  private readonly waiting = new Map<number, { done: (a: Answer) => void; fail: (e: Error) => void; timer: ReturnType<typeof setTimeout> }>()
  private readonly tell: (() => void)[] = []
  private next = 1
  private flight: number | undefined
  private missed = 0
  private clock?: ReturnType<typeof setInterval>
  private out: Record<string, unknown>[] = []
  private lost: number[] = []

  constructor(bus: Bus, { beatMs = 4_000, patienceMs = 15_000 } = {}) {
    this.bus = bus
    this.beat = beatMs
    this.patience = patienceMs
    bus.on(ANSWER, (text) => this.hear(text))
  }

  on(_: 'state', listener: () => void) { this.tell.push(listener) }

  start() {
    void this.hello()
    this.clock = setInterval(() => void this.hello(), this.beat)
  }

  stop() {
    clearInterval(this.clock)
    if (this.state !== 'connected') return
    this.send({ id: this.next++, ask: 'clear' })
    this.flush() // the page may be closing
  }

  /** About a frame later, together with what else comes up until then. */
  private send(message: Record<string, unknown>) {
    if (this.out.push(message) === 1) setTimeout(() => this.flush(), 20)
  }

  private flush() {
    const all = this.out
    this.out = []
    if (all.length) this.bus.call(ASK, JSON.stringify(all))
  }

  private hear(text: string) {
    let answers: Answer[]
    try { answers = JSON.parse(text.replace(/\0+$/, '')) as Answer[] } catch { return console.warn('Open-NOTAM: unreadable answer', text.slice(0, 200)) }
    for (const answer of answers) this.take(answer)
  }

  private take(answer: Answer) {
    if (answer.id === 0) return console.warn('Open-NOTAM: the module says', answer.error)
    const w = this.waiting.get(answer.id)
    if (!w) return
    this.waiting.delete(answer.id)
    clearTimeout(w.timer)
    if (answer.error) w.fail(new Error(answer.error))
    else w.done(answer)
  }

  private ask(what: string, given: Record<string, unknown> = {}, patience = this.patience): Promise<Answer> {
    const id = this.next++
    return new Promise((done, fail) => {
      const timer = setTimeout(() => { this.waiting.delete(id); fail(new Error(`The module did not answer: ${what}`)) }, patience)
      this.waiting.set(id, { done, fail, timer })
      this.send({ id, ask: what, ...given })
    })
  }

  private turn(state: LinkState) {
    if (state === this.state) return
    this.state = state
    for (const tell of this.tell) tell()
  }

  private async hello() {
    try {
      const { flight = 0, at, gone = [] } = await this.ask('hello', {}, this.beat * 0.9)
      this.missed = 0
      this.aircraft = at ? { lat: at[0], lon: at[1] } : null
      this.zulu = at ? at[2] : null
      if (this.state === 'connected' && flight === this.flight) { this.lost.push(...gone); return }
      this.lost = []
      this.turn('searching')
      this.flight = flight
      // What an earlier panel left there is not known here.
      this.send({ id: this.next++, ask: 'clear' })
      this.turn('connected')
    } catch {
      // It may be busy for a moment, while the scenery loads.
      if (++this.missed > 2) this.turn('searching')
    }
  }

  gone(): number[] {
    const all = this.lost
    this.lost = []
    return all
  }

  async airport(icao: string): Promise<Airport | null> {
    const { airport } = await this.ask('airport', { icao })
    return airport ? buildAirport(icao, rowsFrom(airport)) : null
  }

  async near(): Promise<string[]> { return (await this.ask('near')).near ?? [] }

  async place(title: string, { lat, lon, heading }: Placement): Promise<number> {
    const { object } = await this.ask('place', { title, lat, lon, heading })
    if (object === undefined) throw new Error('The module gave no object')
    return object
  }

  remove(object: number) { this.send({ id: this.next++, ask: 'remove', object }) }
}
