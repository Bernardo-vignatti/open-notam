// Keeps the simulator showing what the notices say right now, for one airport at a time.
import { EventEmitter } from 'node:events'
import { statusAt } from '../shared/notam/active.ts'
import { readClosures } from '../shared/notam/closures.ts'
import { parsePasted } from '../shared/notam/parse.ts'
import { objectKey, planClosures } from '../shared/notam/plan.ts'
import type { AppState, Notam, ObjectKind, PlannedObject } from '../shared/types.ts'
import type { MsfsLink } from './msfs/link.ts'

/** Container titles of the models, from their sim.cfg. */
export const TITLES: Record<ObjectKind, string> = { 'runway-x': 'OpenNOTAM_RunwayX', barrier: 'OpenNOTAM_Barrier' }
const REFRESH = 15 * 60_000

interface Options {
  link: MsfsLink
  version: string
  /** Null without a key. */
  aisweb: () => ((icao: string) => Promise<Notam[]>) | null
  now?: () => number
  note?: (problem: unknown) => void
}

export class Engine extends EventEmitter {
  readonly state: AppState
  private readonly o: Options
  private pasted: Notam[] = []
  private fetched: Notam[] = []
  private fetchedAt = 0
  private readonly placed = new Map<string, number>()
  private clock?: NodeJS.Timeout
  private syncing: Promise<void> = Promise.resolve()
  private reading = 0

  constructor(o: Options) {
    super()
    this.o = o
    this.state = { version: o.version, link: o.link.state, simulator: '', airport: null, loading: false, error: '', notams: [], objects: [], placed: 0, missingModels: false, aisweb: o.aisweb() ? 'ready' : 'no-key' }
    o.link.on('state', () => {
      const { state, simulator } = o.link
      if (state === 'searching') {
        // The simulator took its objects with it.
        this.placed.clear()
        this.reading++
        this.update({ airport: null, loading: false, error: '', objects: [], notams: [], placed: 0, missingModels: false })
      }
      this.update({ link: state, simulator })
    })
  }

  start(everyMs = 30_000) {
    this.o.link.start()
    this.clock = setInterval(() => {
      if (this.state.airport && Date.now() - this.fetchedAt > REFRESH) void this.fetch()
      void this.sync()
    }, everyMs)
  }

  stop() {
    clearInterval(this.clock)
    this.o.link.stop()
  }

  private update(s: Partial<AppState>) {
    Object.assign(this.state, s)
    this.emit('state', this.state)
  }

  async readAirport(typed: string): Promise<void> {
    const icao = typed.trim().toUpperCase()
    if (!/^[A-Z0-9]{3,4}$/.test(icao) || this.state.loading || this.state.link !== 'connected') return
    const turn = ++this.reading
    this.update({ loading: true, error: '' })
    try {
      const airport = await this.o.link.airport(icao)
      if (turn !== this.reading) return
      this.fetched = []
      this.update({ loading: false, airport, error: airport ? '' : `no-airport ${icao}` })
      await this.sync()
      if (airport) await this.fetch()
    } catch (problem) {
      this.o.note?.(problem)
      if (turn === this.reading) this.update({ loading: false, error: `unread ${icao}` })
    }
  }

  /** The notices of the airport from DECEA. Only airports in Brazil. */
  async fetch(): Promise<void> {
    const load = this.o.aisweb(), icao = this.state.airport?.icao
    if (!load) return this.update({ aisweb: 'no-key' })
    if (!icao || !/^S[BDIJNSW]/.test(icao)) return this.update({ aisweb: 'ready' })
    this.fetchedAt = Date.now()
    this.update({ aisweb: 'loading' })
    try {
      const notams = await load(icao)
      if (this.state.airport?.icao !== icao) return
      this.fetched = notams
      this.update({ aisweb: 'ok' })
      await this.sync()
    } catch (problem) {
      this.o.note?.(problem) // what was there stays
      this.update({ aisweb: 'failed' })
    }
  }

  /** Replaces the pasted notices. Reads the airport they are about when none is open. */
  async paste(text: string): Promise<void> {
    this.pasted = parsePasted(text)
    const icao = this.pasted.find((n) => n.icao)?.icao
    if (icao && !this.state.airport) await this.readAirport(icao)
    else await this.sync()
  }

  /** One at a time: a second call waits for the first and then looks at the newest state. */
  sync(): Promise<void> {
    this.syncing = this.syncing.then(() => this.apply()).catch((problem) => this.o.note?.(problem))
    return this.syncing
  }

  private async apply() {
    const { airport } = this.state, now = (this.o.now ?? Date.now)()
    if (!airport) {
      this.clear([])
      return this.update({ objects: [], notams: [], placed: this.placed.size })
    }
    const mine = [...this.pasted, ...this.fetched].filter((n, i, all) => (!n.icao || n.icao === airport.icao) && all.findIndex((x) => x.id === n.id && x.text === n.text) === i)
    // Two pasted sentences may have the same made-up number, so the position tells them apart.
    const views = mine.map((notam, i) => ({ notam, status: statusAt(notam, now), closures: readClosures(notam.text).map((c) => ({ ...c, source: String(i) })) }))
    const plan = planClosures(airport, views.filter((v) => v.status === 'active').flatMap((v) => v.closures))
    this.update({
      objects: plan.objects,
      notams: views.map((v, i) => ({ ...v, objects: plan.objects.filter((o) => o.source === String(i)).length, problems: plan.problems.filter((p) => p.source === String(i)) })),
    })
    this.clear(plan.objects)
    await this.place(plan.objects)
    this.update({ placed: this.placed.size })
  }

  /** Removes what should no longer be there. */
  private clear(keep: PlannedObject[]) {
    const keys = new Set(keep.map(objectKey))
    for (const [key, id] of this.placed) if (!keys.has(key)) { this.o.link.remove(id); this.placed.delete(key) }
  }

  private async place(objects: PlannedObject[]) {
    if (this.o.link.state !== 'connected' || this.state.missingModels) return
    const missing = objects.filter((o) => !this.placed.has(objectKey(o)))
    // In small groups, so the simulator does not stutter.
    for (let i = 0; i < missing.length; i += 10) {
      const results = await Promise.allSettled(missing.slice(i, i + 10).map(async (o) => { this.placed.set(objectKey(o), await this.o.link.place(TITLES[o.kind], o)) }))
      this.update({ placed: this.placed.size })
      const refused = results.find((r) => r.status === 'rejected')
      if (!refused) continue
      this.o.note?.(refused.reason)
      if (/CREATE_OBJECT_FAILED/.test(String(refused.reason))) this.update({ missingModels: true })
      return
    }
  }
}
