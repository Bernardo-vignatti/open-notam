// Keeps the simulator showing what the notices say right now, for one airport at a time.
import { EventEmitter } from 'node:events'
import { lasts, stageAt, statusAt } from '../shared/notam/active.ts'
import { readClosures } from '../shared/notam/closures.ts'
import { parsePasted } from '../shared/notam/parse.ts'
import { objectKey, planNotices } from '../shared/notam/plan.ts'
import { readSites, worksIn } from '../shared/notam/works.ts'
import type { AppState, Notam, ObjectKind, Plan, PlannedObject } from '../shared/types.ts'
import type { MsfsLink } from './msfs/link.ts'
import { UnknownUser } from './simbrief.ts'

/** Container titles of the models, from their sim.cfg. */
export const TITLES: Record<ObjectKind, string> = {
  'runway-x': 'OpenNOTAM_RunwayX', barrier: 'OpenNOTAM_Barrier', cone: 'OpenNOTAM_Cone', fence: 'OpenNOTAM_Fence', excavator: 'OpenNOTAM_Excavator', roller: 'OpenNOTAM_Roller',
  'dump-truck': 'OpenNOTAM_DumpTruck', crane: 'OpenNOTAM_Crane', 'tower-crane': 'OpenNOTAM_TowerCrane', 'light-tower': 'OpenNOTAM_LightTower', pickup: 'OpenNOTAM_Pickup', workers: 'OpenNOTAM_Workers',
  'workers-survey': 'OpenNOTAM_WorkersSurvey', 'workers-kneel': 'OpenNOTAM_WorkersKneel', 'workers-rake': 'OpenNOTAM_WorkersRake', 'workers-guide': 'OpenNOTAM_WorkersGuide', 'workers-talk': 'OpenNOTAM_WorkersTalk', 'workers-walk': 'OpenNOTAM_WorkersWalk',
  van: 'OpenNOTAM_Van', 'wheel-loader': 'OpenNOTAM_WheelLoader', paver: 'OpenNOTAM_Paver', 'milling-machine': 'OpenNOTAM_MillingMachine', 'backhoe-loader': 'OpenNOTAM_BackhoeLoader', 'concrete-mixer': 'OpenNOTAM_ConcreteMixer', 'crane-lorry': 'OpenNOTAM_CraneLorry',
   'soil-heap': 'OpenNOTAM_SoilHeap', 'gravel-heap': 'OpenNOTAM_GravelHeap', 'traffic-drum': 'OpenNOTAM_TrafficDrum',
  'concrete-barrier': 'OpenNOTAM_ConcreteBarrier', pipes: 'OpenNOTAM_Pipes', pallets: 'OpenNOTAM_Pallets', container: 'OpenNOTAM_Container', 'portable-toilet': 'OpenNOTAM_PortableToilet',
  'cable-drum': 'OpenNOTAM_CableDrum', 'arrow-board': 'OpenNOTAM_ArrowBoard', generator: 'OpenNOTAM_Generator', barricade: 'OpenNOTAM_Barricade',
  cracks: 'OpenNOTAM_Cracks', pothole: 'OpenNOTAM_Pothole', patch: 'OpenNOTAM_Patch', 'milled-strip': 'OpenNOTAM_MilledStrip', 'fresh-asphalt': 'OpenNOTAM_FreshAsphalt', 'new-slab': 'OpenNOTAM_NewSlab', trench: 'OpenNOTAM_Trench', 'cable-cut': 'OpenNOTAM_CableCut',
}

interface Options {
  link: MsfsLink
  version: string
  simbrief: (user: string) => Promise<Plan>
  now?: () => number
  note?: (problem: unknown) => void
}

export class Engine extends EventEmitter {
  readonly state: AppState
  private readonly o: Options
  private pasted: Notam[] = []
  private planned: Notam[] = []
  private readonly placed = new Map<string, number>()
  private clock?: NodeJS.Timeout
  private syncing: Promise<void> = Promise.resolve()
  private reading = 0

  constructor(o: Options) {
    super()
    this.o = o
    this.state = { version: o.version, link: o.link.state, simulator: '', airport: null, loading: false, error: '', notams: [], objects: [], placed: 0, missingModels: false, simbrief: { user: '', status: 'off', airports: [] } }
    o.link.on('state', () => {
      const { state, simulator } = o.link
      if (state === 'searching') {
        // The simulator took its objects with it.
        this.placed.clear()
        this.reading++
        this.update({ airport: null, loading: false, error: '', objects: [], notams: [], placed: 0, missingModels: false })
      }
      this.update({ link: state, simulator })
      // A plan loaded before the simulator opened: start at its origin.
      if (state === 'connected' && this.state.simbrief.airports.length) void this.readAirport(this.state.simbrief.airports[0])
    })
  }

  start(everyMs = 30_000) {
    this.o.link.start()
    this.clock = setInterval(() => void this.sync(), everyMs)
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
      this.update({ loading: false, airport, error: airport ? '' : `no-airport ${icao}` })
      await this.sync()
    } catch (problem) {
      this.o.note?.(problem)
      if (turn === this.reading) this.update({ loading: false, error: `unread ${icao}` })
    }
  }

  /** The latest plan of a SimBrief user. An empty name forgets it. */
  async loadPlan(typed: string): Promise<void> {
    const user = typed.trim(), before = this.state.simbrief
    if (!user) {
      this.planned = []
      this.update({ simbrief: { user, status: 'off', airports: [] } })
      return this.sync()
    }
    if (before.status === 'loading') return
    this.update({ simbrief: { user, status: 'loading', airports: before.airports } })
    try {
      const plan = await this.o.simbrief(user)
      this.planned = plan.notams
      this.update({ simbrief: { user, status: plan.notams.length ? 'ok' : 'no-notams', airports: plan.airports } })
      if (this.state.airport) await this.sync()
      else await this.readAirport(plan.airports[0])
    } catch (problem) {
      this.o.note?.(problem) // what was there stays
      this.update({ simbrief: { user, status: problem instanceof UnknownUser ? 'unknown-user' : 'failed', airports: before.airports } })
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
    const mine = [...this.pasted, ...this.planned].filter((n, i, all) => (!n.icao || n.icao === airport.icao) && all.findIndex((x) => x.id === n.id && x.text === n.text) === i)
    // Two pasted sentences may have the same made-up number, so the position tells them apart.
    const views = mine.map((notam, i) => {
      const source = String(i), own = { source, works: worksIn(notam.text), lasts: lasts(notam), stage: stageAt(notam, now) }
      return { notam, status: statusAt(notam, now), closures: readClosures(notam.text).map((c) => ({ ...c, ...own })), sites: readSites(notam.text).map((s) => ({ ...s, source, lasts: own.lasts })) }
    })
    const active = views.filter((v) => v.status === 'active')
    const plan = planNotices(airport, active.flatMap((v) => v.closures), active.flatMap((v) => v.sites))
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
