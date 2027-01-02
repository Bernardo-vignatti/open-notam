// Keeps the simulator showing what the notices say right now, for one airport at a time.
import { distance } from './geo.ts'
import { ACTS, ALWAYS, baseOf } from './notam/acts.ts'
import { changesAt, lasts, stageAt, statusAt, todayAt } from './notam/active.ts'
import { readClosures } from './notam/closures.ts'
import { parsePasted } from './notam/parse.ts'
import { objectKey, planNotices, type Plan as Scene } from './notam/plan.ts'
import { parsePlan, UnknownUser } from './notam/simbrief.ts'
import { readLights } from './notam/unlit.ts'
import { readSites, worksIn } from './notam/works.ts'
import type { Airport, Amount, AppState, Choices, Closure, Group, Link, Notam, NotamView, ObjectKind, PlannedObject, Point, Site } from './types.ts'

/** Container titles of the models, from their sim.cfg. */
export const TITLES: Record<ObjectKind, string> = {
  'runway-x': 'OpenNOTAM_RunwayX', barrier: 'OpenNOTAM_Barrier', cone: 'OpenNOTAM_Cone', fence: 'OpenNOTAM_Fence', excavator: 'OpenNOTAM_Excavator', roller: 'OpenNOTAM_Roller',
  'dump-truck': 'OpenNOTAM_DumpTruck', 'tipping-truck': 'OpenNOTAM_TippingTruck', crane: 'OpenNOTAM_Crane', 'tower-crane': 'OpenNOTAM_TowerCrane', 'light-tower': 'OpenNOTAM_LightTower', pickup: 'OpenNOTAM_Pickup', workers: 'OpenNOTAM_Workers',
  'workers-survey': 'OpenNOTAM_WorkersSurvey', 'workers-kneel': 'OpenNOTAM_WorkersKneel', 'workers-rake': 'OpenNOTAM_WorkersRake', 'workers-guide': 'OpenNOTAM_WorkersGuide', 'workers-talk': 'OpenNOTAM_WorkersTalk', 'workers-walk': 'OpenNOTAM_WorkersWalk',
  van: 'OpenNOTAM_Van', 'wheel-loader': 'OpenNOTAM_WheelLoader', paver: 'OpenNOTAM_Paver', 'milling-machine': 'OpenNOTAM_MillingMachine', 'backhoe-loader': 'OpenNOTAM_BackhoeLoader', 'concrete-mixer': 'OpenNOTAM_ConcreteMixer', 'crane-lorry': 'OpenNOTAM_CraneLorry',
  'skid-steer': 'OpenNOTAM_SkidSteer', 'mini-excavator': 'OpenNOTAM_MiniExcavator', 'utility-cart': 'OpenNOTAM_UtilityCart', 'hood-truck': 'OpenNOTAM_HoodTruck', sweeper: 'OpenNOTAM_Sweeper', 'paint-truck': 'OpenNOTAM_PaintTruck',
  'water-truck': 'OpenNOTAM_WaterTruck', mower: 'OpenNOTAM_Mower', tug: 'OpenNOTAM_Tug', 'fire-truck': 'OpenNOTAM_FireTruck',
  'soil-heap': 'OpenNOTAM_SoilHeap', 'gravel-heap': 'OpenNOTAM_GravelHeap', 'traffic-drum': 'OpenNOTAM_TrafficDrum', 'red-cone': 'OpenNOTAM_RedCone', 'red-flag': 'OpenNOTAM_RedFlag',
  'marker-board': 'OpenNOTAM_MarkerBoard', 'striped-barrier': 'OpenNOTAM_StripedBarrier', 'white-cone': 'OpenNOTAM_WhiteCone', 'lit-cone': 'OpenNOTAM_LitCone', 'a-barricade': 'OpenNOTAM_ABarricade',
  'concrete-barrier': 'OpenNOTAM_ConcreteBarrier', pipes: 'OpenNOTAM_Pipes', pallets: 'OpenNOTAM_Pallets', container: 'OpenNOTAM_Container', 'portable-toilet': 'OpenNOTAM_PortableToilet',
  'cable-drum': 'OpenNOTAM_CableDrum', 'arrow-board': 'OpenNOTAM_ArrowBoard', generator: 'OpenNOTAM_Generator', barricade: 'OpenNOTAM_Barricade',
  cracks: 'OpenNOTAM_Cracks', pit: 'OpenNOTAM_Pit', pothole: 'OpenNOTAM_Pothole', patch: 'OpenNOTAM_Patch', 'milled-strip': 'OpenNOTAM_MilledStrip', 'fresh-asphalt': 'OpenNOTAM_FreshAsphalt', 'white-line': 'OpenNOTAM_WhiteLine', 'yellow-line': 'OpenNOTAM_YellowLine', 'new-slab': 'OpenNOTAM_NewSlab', trench: 'OpenNOTAM_Trench', 'cable-cut': 'OpenNOTAM_CableCut',
}

/** The name of the model that does this. Each act has one of its own, next to the one that does what its kind does by itself. */
export const modelOf = ({ kind, act }: Pick<PlannedObject, 'kind' | 'act'>) => `${TITLES[kind]}${act ? `_${act[0].toUpperCase()}${act.slice(1)}` : ''}`
export const MODELS = (Object.keys(TITLES) as ObjectKind[]).flatMap((kind) => [...(ALWAYS.includes(kind) ? [] : [undefined]), ...Object.keys(ACTS[kind] ?? {})].map((act) => modelOf({ kind, act })))

/** How many objects at most, and how far it goes: with few, the closure and the main machines, but not the material and the rest of the camp. */
const AMOUNT: Record<Amount, { limit: number; upTo: number }> = { few: { limit: 60, upTo: 3 }, normal: { limit: 150, upTo: 9 }, many: { limit: 300, upTo: 9 } }
export const limitOf = (amount: Amount) => AMOUNT[amount].limit
export const DEFAULTS: Choices = { show: { runways: true, taxiways: true, works: true, cranes: true }, amount: 'normal', clock: 'real', allDay: false, hidden: [] }

/** In metres: how close the aircraft has to be for objects to appear, and how far for them to go. From further away the ground may not be loaded, nothing can be seen, and each object still costs time. */
export const REACH = 10_000, LEAVE = 15_000
const DAY = 86_400_000, TRIES = 3 // airports around the aircraft

const groupOf = ({ kind }: Closure | Site): Group => (kind === 'aerodrome' || kind === 'runway' ? 'runways' : kind === 'works' ? 'works' : kind === 'crane' ? 'cranes' : 'taxiways')

interface Options {
  link: Link
  version: string
  /** The answer of SimBrief about the latest plan of a user. */
  simbrief: (user: string) => Promise<Record<string, unknown>>
  choices?: Partial<Choices>
  now?: () => number
  note?: (problem: unknown) => void
}

export class Engine {
  state: AppState
  private readonly o: Options
  private pasted: Notam[] = []
  private planned: Notam[] = []
  private readonly placed = new Map<string, number>()
  /** Where the airports of the flight are. Null when the simulator has no such airport. */
  private readonly where = new Map<string, Point | null>()
  /** The airport of the flight that the aircraft is at. */
  private here: string | null = null
  /** Models that the simulator refused. They go last the next time. */
  private readonly unwelcome = new Set<string>()
  private scene: { of: string; at: Airport; plan: Scene } | null = null
  private clock?: ReturnType<typeof setInterval>
  private readonly listeners = new Set<(s: AppState) => void>()
  private syncing: Promise<void> = Promise.resolve()
  private reading = 0

  constructor(o: Options) {
    this.o = o
    this.state = { version: o.version, link: o.link.state, simulator: '', airport: null, loading: false, error: '', notams: [], choices: { ...DEFAULTS, ...o.choices }, objects: [], placed: 0, away: false, missingModels: false, refused: false, simbrief: { user: '', status: 'off', airports: [] } }
    o.link.on('state', () => {
      const { state, simulator } = o.link
      if (state === 'searching') {
        // The simulator took its objects with it.
        this.placed.clear()
        this.unwelcome.clear()
        this.here = null
        this.reading++
        this.update({ airport: null, loading: false, error: '', objects: [], notams: [], placed: 0, away: false, missingModels: false, refused: false })
      }
      this.update({ link: state, simulator })
      if (state === 'connected') void this.first()
    })
  }

  /** The moment that counts: now, or that of the day in the flight which is closest to now. So a flight by night at noon sees what is closed tonight or was last night. */
  now(): number {
    const real = (this.o.now ?? Date.now)(), { zulu } = this.o.link
    if (this.state.choices.clock === 'real' || zulu === null || zulu === undefined) return real
    const that = Math.floor(real / DAY) * DAY + zulu * 1000
    return that + Math.round((real - that) / DAY) * DAY
  }

  start(everyMs = 30_000) {
    this.o.link.start()
    this.clock = setInterval(() => void this.tick(), everyMs)
  }

  stop() {
    clearInterval(this.clock)
    this.o.link.stop()
  }

  /** What happens every so often: the aircraft may have arrived somewhere, and notices start and end. */
  async tick(): Promise<void> {
    await this.follow()
    if (!this.state.airport && !this.state.simbrief.airports.length && !this.pasted.some((n) => n.icao)) await this.around()
    await this.sync()
  }

  /** Notices that came before the simulator: start where the aircraft is, at the origin of the plan, or at the airport they are about. */
  private async first() {
    await this.follow()
    const icao = this.state.simbrief.airports[0] ?? this.pasted.find((n) => n.icao)?.icao
    if (icao && !this.state.airport) await this.readAirport(icao)
    if (!icao && !this.state.airport) await this.around()
  }

  /** With no plan and no airport in the notices: the one where the aircraft is. Heliports have no runways, and are not what anybody means. */
  private async around() {
    const { link } = this.o, turn = this.reading
    try {
      const all = link.aircraft && link.state === 'connected' && !this.state.loading ? await link.near?.() ?? [] : []
      for (const icao of all.filter((x) => this.where.get(x) !== null).slice(0, TRIES)) {
        const at = await link.airport(icao)
        // Somebody may have opened one meanwhile.
        if (turn !== this.reading || this.state.airport || !link.aircraft) return
        if (!at?.runways.length) { this.where.set(icao, null); continue }
        if (distance(link.aircraft, at) > REACH) continue
        this.where.set(icao, { lat: at.lat, lon: at.lon })
        this.update({ airport: at, error: '' })
        return await this.sync()
      }
    } catch (problem) { this.o.note?.(problem) }
  }

  /** Opens the airport of the flight that the aircraft came to. Another one that a person opens stays until the next arrival. */
  private async follow() {
    const { link } = this.o, { aircraft } = link, { airport } = this.state
    if (!aircraft || link.state !== 'connected' || this.state.loading) return
    const mine = [...new Set([...this.state.simbrief.airports, ...this.pasted.flatMap((n) => n.icao || [])])].slice(0, 8)
    // The plan says where its airports are. Of the others only the simulator knows, and it is asked once.
    if (!airport || distance(aircraft, airport) > LEAVE) for (const icao of mine) if (!this.where.has(icao)) {
      try { this.where.set(icao, await link.airport(icao)) } catch (problem) { return this.o.note?.(problem) }
    }
    const far = (icao: string) => { const at = this.where.get(icao); return at ? distance(aircraft, at) : Infinity }
    const near = mine.filter((icao) => far(icao) < REACH).sort((a, b) => far(a) - far(b))[0] ?? null
    if (near === this.here) return
    this.here = near
    if (!near || near === this.state.airport?.icao) return
    await this.readAirport(near)
    if (this.state.error) this.here = null // the next time it tries again
  }

  private update(s: Partial<AppState>) {
    this.state = { ...this.state, ...s }
    for (const tell of this.listeners) tell(this.state)
  }

  listen(tell: (s: AppState) => void): () => void {
    this.listeners.add(tell)
    return () => { this.listeners.delete(tell) }
  }

  /** What to show and how much of it. */
  choose(c: Partial<Choices>): Promise<void> {
    this.update({ choices: { ...this.state.choices, ...c } })
    return this.sync()
  }

  async readAirport(typed: string): Promise<void> {
    const icao = typed.trim().toUpperCase()
    if (!/^[A-Z0-9]{3,4}$/.test(icao) || this.state.loading || this.state.link !== 'connected') return
    const turn = ++this.reading
    this.update({ loading: true, error: '', missingModels: false })
    try {
      const airport = await this.o.link.airport(icao)
      if (turn !== this.reading) return
      if (airport) this.where.set(icao, { lat: airport.lat, lon: airport.lon })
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
      const plan = parsePlan(await this.o.simbrief(user))
      this.planned = plan.notams
      for (const icao of Object.keys(plan.where)) this.where.set(icao, plan.where[icao])
      this.update({ simbrief: { user, status: plan.notams.length ? 'ok' : 'no-notams', airports: plan.airports } })
      if (this.state.airport) await this.tick()
      else await this.first()
    } catch (problem) {
      this.o.note?.(problem) // what was there stays
      this.update({ simbrief: { user, status: problem instanceof UnknownUser ? 'unknown-user' : 'failed', airports: before.airports } })
    }
  }

  /** Replaces the pasted notices. Reads the airport they are about when none is open. */
  async paste(text: string): Promise<void> {
    this.pasted = parsePasted(text, '', this.now())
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
    const { airport } = this.state, { aircraft } = this.o.link, now = this.now()
    const gone = this.o.link.gone?.() ?? []
    for (const [key, id] of this.placed) if (gone.includes(id)) this.placed.delete(key)
    if (!airport) {
      this.clear([])
      return this.update({ objects: [], notams: [], placed: this.placed.size, away: false })
    }
    const away = !!aircraft && distance(aircraft, airport) > (this.state.away ? REACH : LEAVE)
    const mine = [...this.pasted, ...this.planned].filter((n, i, all) => (!n.icao || n.icao === airport.icao) && all.findIndex((x) => x.id === n.id && x.text === n.text) === i)
    // Two pasted sentences may have the same made-up number, so the position tells them apart.
    const { choices } = this.state
    const views = mine.map((notam, i): NotamView => {
      const source = String(i), key = `${notam.icao} ${notam.id} ${notam.text}`, own = { source, works: worksIn(notam.text), lasts: lasts(notam), stage: stageAt(notam, now) }
      const closures = readClosures(notam.text).map((c) => ({ ...c, ...own })), sites = [...readSites(notam.text), ...readLights(notam.text)].map((s) => ({ ...s, source, lasts: own.lasts }))
      const about = new Set<Group>([...closures, ...sites.filter((s) => s.kind !== 'lights')].map(groupOf))
      if (closures.length && own.works) about.add('works')
      const status = statusAt(notam, now, airport)
      return { key, notam, status, early: choices.allDay && status === 'later' && todayAt(notam, now, airport), next: changesAt(notam, now, airport), closures, sites, shown: !choices.hidden.includes(key), off: [...about].filter((g) => !choices.show[g]), objects: 0, placed: {}, problems: [] }
    })
    const active = views.filter((v) => (v.status === 'active' || v.early) && v.shown), { limit, upTo } = AMOUNT[choices.amount]
    const wanted = <T extends Closure | Site>(all: T[]) => all.filter((x) => choices.show[groupOf(x)])
    const closures = wanted(active.flatMap((v) => v.closures)).map((c) => (choices.show.works ? c : { ...c, works: null }))
    const plan = this.planFor(airport, closures, wanted(active.flatMap((v) => v.sites)), limit, upTo)
    this.update({
      away,
      objects: plan.objects,
      notams: views.map((v, i) => {
        const own = plan.objects.filter((o) => o.source === String(i)), placed: NotamView['placed'] = {}
        for (const { kind } of own) placed[kind] = (placed[kind] ?? 0) + 1
        return { ...v, objects: own.length, placed, problems: plan.problems.filter((p) => p.source === String(i)) }
      }),
    })
    this.clear(away ? [] : plan.objects)
    if (!away) await this.place(plan.objects)
    this.update({ placed: this.placed.size })
  }

  /** Planning again is a lot of work for the page of the game, and most of the time nothing changed. */
  private planFor(airport: Airport, closures: Closure[], sites: Site[], limit: number, upTo: number): Scene {
    const of = JSON.stringify([closures, sites, limit, upTo])
    if (this.scene?.of !== of || this.scene.at !== airport) this.scene = { of, at: airport, plan: planNotices(airport, closures, sites, limit, upTo) }
    return this.scene.plan
  }

  /** Removes what should no longer be there. */
  private clear(keep: PlannedObject[]) {
    const keys = new Set(keep.map(objectKey))
    for (const [key, id] of this.placed) if (!keys.has(key)) { this.o.link.remove(id); this.placed.delete(key) }
  }

  private async place(objects: PlannedObject[]) {
    if (this.o.link.state !== 'connected' || this.state.missingModels) return
    const late = (o: PlannedObject) => Number(this.unwelcome.has(modelOf(o))), missing = objects.filter((o) => !this.placed.has(objectKey(o))).sort((a, b) => late(a) - late(b))
    // In small groups, so the simulator does not stutter.
    for (let i = 0; i < missing.length; i += 10) {
      const some = missing.slice(i, i + 10), results = await Promise.allSettled(some.map(async (o) => { this.placed.set(objectKey(o), await this.o.link.place(modelOf(o), baseOf(o))) }))
      this.update({ placed: this.placed.size })
      const problems = results.map((r) => (r.status === 'rejected' ? String(r.reason) : '')), first = problems.find((p) => p)
      if (!first) continue
      this.o.note?.(first)
      if (/CREATE_OBJECT_FAILED|TOO_MANY/.test(first)) {
        problems.forEach((p, k) => { if (p) this.unwelcome.add(modelOf(some[k])) })
        // When it takes none of them, they are not there. When it takes some, it tries again later.
        this.update(this.placed.size ? { refused: true } : { missingModels: true })
      }
      return
    }
    if (this.state.refused) this.update({ refused: false })
  }
}
