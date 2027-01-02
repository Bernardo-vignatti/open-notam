import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { MsfsLink } from '../src/main/msfs/link.ts'
import { Engine, MODELS, TITLES } from '../src/shared/engine.ts'
import { changesAt } from '../src/shared/notam/active.ts'
import { parsePasted } from '../src/shared/notam/parse.ts'
import { parsePlan, planAddress } from '../src/shared/notam/simbrief.ts'
import { buildAirport, noRows, type Rows } from '../src/shared/facility.ts'
import type { LinkState, Point } from '../src/shared/types.ts'
import { FakeMsfs } from '../src/sim/server.ts'
import { world } from '../src/sim/world.ts'

const at = (s: string) => Date.parse(`${s}Z`)
const CLOSED = `(F6028/26 NOTAMN
A) SBGR B) 2612240000 C) 2702150900
D) DLY 0200-0900
E) PISTA 10R/28L FECHADA DEVIDO SERVICO DE MANUTENCAO)`
let asked = '', sim: FakeMsfs, engine: Engine, now: number, port: number, answer: Response

const until = async (ok: () => boolean) => { for (let i = 0; i < 300 && !ok(); i++) await new Promise((r) => setTimeout(r, 10)); expect(ok()).toBe(true) }
const inSim = (title: string) => [...sim.objects.values()].filter((o) => o.title === title).length
const status = () => engine.state.notams.map((n) => n.status)

async function start(titles = MODELS) {
  sim = new FakeMsfs({ titles })
  port = await sim.listen()
  engine = new Engine({ link: new MsfsLink({ remote: { host: '127.0.0.1', port }, retryMs: 50, replyMs: 1_000 }), version: '0', simbrief: async (user) => { asked = planAddress(user); return answer.json() }, now: () => now })
  engine.start(1e8)
  await until(() => engine.state.link === 'connected')
}
beforeEach(() => { now = at('2026-12-31T03:00') })
afterEach(async () => { engine.stop(); await sim.close() })

describe('a real closure, in the simulator', () => {
  it('appears at its hour, goes away after it, and comes back the next day', async () => {
    await start()
    now = at('2026-12-31T01:59')
    await engine.paste(CLOSED)
    expect(engine.state.airport?.icao).toBe('SBGR') // read by itself, from the notice
    expect([status(), sim.objects.size]).toEqual([['later'], 0])

    now = at('2026-12-31T02:00')
    await engine.sync()
    expect(status()).toEqual(['active'])
    expect(inSim(TITLES['runway-x'])).toBe(2)
    expect(inSim(TITLES.barrier)).toBeGreaterThan(20)
    expect(engine.state.placed).toBe(sim.objects.size)
    expect(engine.state.notams[0].objects).toBe(sim.objects.size)

    now = at('2026-12-31T09:00')
    await engine.sync()
    await until(() => sim.objects.size === 0)
    now = at('2027-01-01T02:00')
    await engine.sync()
    expect(inSim(TITLES['runway-x'])).toBe(2)
    now = at('2027-02-16T03:00')
    await engine.sync()
    await until(() => sim.objects.size === 0)
    expect(status()).toEqual(['over'])
    expect(sim.complaints).toEqual([])
  })
  it('stays put while nothing changes, and only the difference moves', async () => {
    await start()
    await engine.paste(CLOSED)
    const before = [...sim.objects.keys()]
    await Promise.all([engine.sync(), engine.sync()])
    expect([...sim.objects.keys()]).toEqual(before)
    await engine.paste(`${CLOSED}\n\n(A0001/26 NOTAMN\nA) SBGR B) 2612240000 C) PERM\nE) RWY 10L/28R CLSD)`)
    expect(inSim(TITLES['runway-x'])).toBe(4)
    for (const id of before) expect(sim.objects.has(id)).toBe(true)
  })
  it('is taken away with the airport and with the text', async () => {
    await start()
    await engine.paste(CLOSED)
    await engine.readAirport('ZZZZ')
    await until(() => sim.objects.size === 0)
    expect(engine.state.error).toBe('no-airport ZZZZ')
    await engine.readAirport('SBGR')
    expect(sim.objects.size).toBeGreaterThan(0)
    await engine.paste('')
    await until(() => sim.objects.size === 0)
  })
  it('ignores notices from other airports', async () => {
    await start()
    await engine.readAirport('SBGR')
    await engine.paste('(A1/26 NOTAMN\nA) SBGL B) 2612240000 C) PERM\nE) RWY 10L/28R CLSD)')
    expect(engine.state.notams).toEqual([])
  })
})

describe('what the person chooses', () => {
  const two = `${CLOSED}\n\n(A0001/26 NOTAMN\nA) SBGR B) 2612240000 C) PERM\nE) CRANE PSN 232520S0462900W HGT 45M AGL)`
  const count = (...titles: string[]) => titles.reduce((n, t) => n + inSim(t), 0)
  const settled = async () => { await engine.sync(); await until(() => sim.objects.size === engine.state.objects.length) }

  it('turns one notice off and on again', async () => {
    await start()
    await engine.paste(two)
    const [runway, crane] = engine.state.notams
    expect(runway.placed['runway-x']).toBe(2)
    expect(Object.values(runway.placed).reduce((a, b) => a + b, 0)).toBe(runway.objects)
    await engine.choose({ hidden: [runway.key] })
    await settled()
    expect(engine.state.notams.map((n) => [n.shown, n.objects > 0])).toEqual([[false, false], [true, true]])
    expect(count(TITLES['runway-x'], TITLES.barrier)).toBe(0)
    await engine.choose({ hidden: [] })
    await settled()
    expect(engine.state.notams[0].objects).toBe(runway.objects)
    expect(engine.state.notams[1].objects).toBe(crane.objects)
  })
  it('turns off a kind of thing for every notice, and says so', async () => {
    await start()
    await engine.paste(two)
    const show = engine.state.choices.show
    await engine.choose({ show: { ...show, works: false, cranes: false } })
    await settled()
    expect(count(TITLES['runway-x'], TITLES.barrier)).toBe(sim.objects.size) // closed, and nobody working
    expect(engine.state.notams.map((n) => n.off)).toEqual([['works'], ['cranes']])
    await engine.choose({ show: { ...show, runways: false, cranes: false } })
    await settled()
    expect(sim.objects.size).toBe(0)
  })
  it('shows all of today at any hour, but not what is over or for another day', async () => {
    await start()
    now = at('2026-12-31T12:00')
    await engine.paste(`${CLOSED}\n\n(A0002/26 NOTAMN\nA) SBGR B) 2701031000 C) 2701031200\nE) TWY B CLSD)\n\n(A0003/26 NOTAMN\nA) SBGR B) 2612301000 C) 2612311100\nE) TWY C CLSD)`)
    expect(sim.objects.size).toBe(0)
    await engine.choose({ allDay: true })
    await settled()
    expect(engine.state.notams.map((n) => [n.status, n.early, n.objects > 0])).toEqual([['later', true, true], ['later', false, false], ['over', false, false]])
    expect(inSim(TITLES['runway-x'])).toBe(2)
  })
  it('goes by the hour of the flight, on the day that is closest', async () => {
    await start()
    const link = { state: 'searching' as LinkState, simulator: '', zulu: null as number | null, on() {}, start() {}, stop() {}, airport: async () => null, place: async () => 1, remove() {} }, by = new Engine({ link, version: '0', simbrief: async () => ({}), now: () => now, choices: { clock: 'flight' } }), hour = () => new Date(by.now()).toISOString().slice(0, 16)
    now = at('2026-12-31T14:00')
    expect(hour()).toBe('2026-12-31T14:00') // nobody knows yet
    const seen = ([['14:00', 21], ['14:00', 3], ['23:50', 0], ['00:10', 23]] as const).map(([real, zulu]) => { now = at(`2026-12-31T${real}`); link.zulu = zulu * 3600; return hour() })
    expect(seen).toEqual(['2026-12-31T21:00', '2026-12-31T03:00', '2027-01-01T00:00', '2026-12-30T23:00'])
    await by.choose({ clock: 'real' })
    expect(hour()).toBe('2026-12-31T00:10')
  })
  it('places fewer, and keeps the closure', async () => {
    await start()
    await engine.paste(CLOSED)
    const all = sim.objects.size
    await engine.choose({ amount: 'few' })
    await settled()
    expect(sim.objects.size).toBeLessThan(Math.min(all, 61))
    expect(inSim(TITLES['runway-x'])).toBe(2)
  })
})

describe('when a notice starts and ends', () => {
  const next = (text: string, when: string) => { const t = changesAt(parsePasted(text)[0], at(when)); return t && new Date(Math.floor(t / 60_000) * 60_000).toISOString().slice(0, 16) }
  it('follows its hours and its dates', () => {
    expect(next(CLOSED, '2026-12-31T03:00')).toBe('2026-12-31T09:00')
    expect(next(CLOSED, '2026-12-31T10:00')).toBe('2027-01-01T02:00')
    expect(next(CLOSED, '2026-12-20T10:00')).toBe('2026-12-24T02:00')
    expect(next(CLOSED, '2027-02-15T08:00')).toBe('2027-02-15T09:00')
    expect(next('A) SBGR B) 2612240000 C) 2702150900\nE) TWY C CLSD', '2027-02-14T12:00')).toBe('2027-02-15T09:00')
  })
  it('does not when it is permanent, over or not understood', () => {
    expect(next('A) SBGR B) 2612240000 C) PERM\nE) TWY C CLSD', '2026-12-31T03:00')).toBeNull()
    expect(next(CLOSED, '2027-03-01T03:00')).toBeNull()
    expect(next('A) SBGR B) 2612240000 C) 2702150900\nD) WHEN NEEDED\nE) TWY C CLSD', '2026-12-31T03:00')).toBeNull()
  })
})

describe('when the simulator does not help', () => {
  it('says that the models are missing, and does not insist', async () => {
    await start([])
    await engine.paste(CLOSED)
    expect(engine.state.missingModels).toBe(true)
    const asked = sim.complaints.length
    await engine.sync()
    expect(sim.complaints.length).toBe(asked)
  })
  it('places everything again after the simulator restarts', async () => {
    await start()
    await engine.paste(CLOSED)
    const count = sim.objects.size
    await sim.close()
    await until(() => engine.state.link === 'searching')
    expect(engine.state).toMatchObject({ airport: null, placed: 0, objects: [] })
    sim = new FakeMsfs({ titles: MODELS })
    await sim.listen(port)
    await until(() => engine.state.link === 'connected')
    await until(() => sim.objects.size === count) // by itself: the pasted notice is still there
    expect(engine.state.airport?.icao).toBe('SBGR')
  })
})

describe('SimBrief', () => {
  const reply = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status })
  const raw = '(F6028/26 NOTAMN\nQ) SBBS/QMRLC/IV/NBO/A/000/999/2326S04628W005\nA) SBGR B) 2612240000 C) 2702150900\nD) DLY 0200-0900\nE) RWY 10R/28L CLSD)'
  const plan = {
    origin: { icao_code: 'SBGR', notam: { notam_id: 'F6028/26', location_icao: 'SBGR', notam_raw: raw, notam_text: 'RWY 10R/28L CLSD' } }, // only one: not in a list
    destination: { icao_code: 'SBRJ', notam: [{ notam_id: 'G0001/26', location_icao: 'SBRJ', notam_text: 'TWY A\nCLSD', notam_schedule: {}, date_effective: '2026-12-01T00:00:00Z', date_expire: '2027-01-01T00:00:00Z' }] },
    alternate: { icao_code: 'SBGL', notam: {} },
    notams: { notamdrec: [{ notam_id: 'F6028/26', icao_id: 'SBGR', notam_text: 'RWY 10R/28L CLSD', notam_effective_dtg: '202612240000' }] },
  }

  it('fills the origin by itself, and lists the other airports', async () => {
    await start()
    answer = reply(plan)
    await engine.loadPlan(' some pilot ')
    expect(asked).toBe('https://www.simbrief.com/api/xml.fetcher.php?username=some%20pilot&json=1')
    expect(engine.state.simbrief).toEqual({ user: 'some pilot', status: 'ok', airports: ['SBGR', 'SBRJ', 'SBGL'] })
    expect(engine.state.airport?.icao).toBe('SBGR')
    expect(engine.state.notams.map((n) => [n.notam.id, n.notam.schedule, n.status])).toEqual([['F6028/26', 'DLY 0200-0900', 'active']])
    expect(inSim(TITLES['runway-x'])).toBe(2)
  })
  it('reads the separate fields when the message is not there', () => {
    expect(parsePlan(plan).notams[1]).toEqual({ id: 'G0001/26', icao: 'SBRJ', from: at('2026-12-01T00:00'), to: at('2027-01-01T00:00'), schedule: '', text: 'TWY A CLSD' })
  })
  it('knows when the end is only estimated, except in the United States', () => {
    const one = (icao: string, more: object) => ({ notam_id: 'A1/27', location_icao: icao, notam_text: 'TWY A CLSD', date_effective: '2026-12-01T00:00:00Z', date_expire: '2027-01-01T00:00:00Z', ...more })
    const read = (icao: string, more: object) => parsePlan({ origin: { icao_code: icao, notam: one(icao, more) }, destination: { icao_code: 'SBRJ' } }).notams.map((n) => !!n.estimated)
    const message = (icao: string) => ({ notam_raw: `A1/27 NOTAMN\nA) ${icao} B) 2612010000 C) 2701010000 EST\nE) TWY A CLSD` })
    for (const more of [() => ({ date_expire_is_estimated: '1' }), message]) expect([read('CYYZ', more('CYYZ')), read('KJFK', more('KJFK'))]).toEqual([[true], [false]])
    expect(read('CYYZ', { date_expire_is_estimated: {} })).toEqual([false])
  })
  it('keeps what it had when it fails, and says why', async () => {
    await start()
    answer = reply(plan)
    await engine.loadPlan('123456')
    expect(asked).toContain('?userid=123456&')
    answer = reply({ fetch: { status: 'Error: Unknown UserID' } }, 400) // the real answer
    await engine.loadPlan('nobody')
    expect(engine.state.simbrief.status).toBe('unknown-user')
    expect(inSim(TITLES['runway-x'])).toBe(2)
    answer = reply({ ...plan, origin: { icao_code: 'SBGR' }, destination: { icao_code: 'SBRJ' }, notams: {} })
    await engine.loadPlan('pilot')
    expect(engine.state.simbrief.status).toBe('no-notams')
    answer = new Response('<html>')
    await engine.loadPlan('pilot')
    expect(engine.state.simbrief.status).toBe('failed')
    await engine.loadPlan('')
    expect(engine.state.simbrief).toEqual({ user: '', status: 'off', airports: [] })
    await until(() => sim.objects.size === 0)
  })
})

describe('where the aircraft is', () => {
  const FAR = { lat: -10, lon: -50 }, SBGR = { lat: -23.435556, lon: -46.473056 }, SBGL = { lat: -22.81, lon: -43.2506 }
  /** A connection with an aircraft to fly, and some room for objects. */
  function flying(aircraft: Point | null, room = Infinity) {
    const objects = new Map<number, string>(), asked: string[] = []
    let tell = () => {}, next = 1, gone: number[] = []
    const link = {
      state: 'searching' as LinkState, simulator: '', aircraft, objects, asked, room,
      on: (_: string, listener: () => void) => { tell = listener }, start() { link.state = 'connected'; tell() }, stop() {},
      gone: () => { const all = gone; gone = []; return all },
      takeAway: (...ids: number[]) => { for (const id of ids) objects.delete(id); gone.push(...ids) },
      airport: async (icao: string) => { asked.push(icao); return world[icao] ? buildAirport(icao, { ...noRows(), ...world[icao] } as Rows) : null },
      place: async (title: string) => { if (objects.size >= link.room) throw new Error('CREATE_OBJECT_FAILED'); objects.set(next, title); return next++ },
      remove: (id: number) => { objects.delete(id) },
    }
    return link
  }
  const plan = { origin: { icao_code: 'SBGR', pos_lat: '-23.435556', pos_long: '-46.473056' }, destination: { icao_code: 'SBGL', pos_lat: '-22.810000', pos_long: '-43.250600' } }
  const notices = (...list: [string, string][]) => list.map(([icao, e], i) => `(A000${i + 1}/26 NOTAMN\nA) ${icao} B) 2612240000 C) PERM\nE) ${e})`).join('\n\n')
  const begin = (link: ReturnType<typeof flying>) => { const e = new Engine({ link, version: '0', simbrief: async () => plan, now: () => at('2026-12-31T03:00') }); e.start(1e8); return e }
  afterEach(() => vi.restoreAllMocks())
  let e: Engine
  beforeEach(async () => { await start(); e = engine })
  afterEach(() => e.stop())

  it('starts at the airport where it is, when nothing says which one', async () => {
    const around = vi.fn(async () => ['HELI', 'SBGR', 'SBGL']), link = { ...flying(null), near: around, airport: async (icao: string) => { link.asked.push(icao); return icao === 'HELI' ? { ...buildAirport('SBGR', { ...noRows(), ...world.SBGR } as Rows)!, runways: [] } : world[icao] ? buildAirport(icao, { ...noRows(), ...world[icao] } as Rows) : null } }
    link.start = () => { link.state = 'connected' }
    e = begin(link)
    await e.tick()
    expect([e.state.airport, around.mock.calls.length]).toEqual([null, 0]) // where is it?
    link.aircraft = SBGR
    await e.tick()
    // A heliport is not it, and is not asked about again.
    expect([e.state.airport?.icao, link.asked]).toEqual(['SBGR', ['HELI', 'SBGR']])
    await e.paste('TWY B CLSD')
    expect(e.state.notams.map((n) => [n.status, n.objects > 0])).toEqual([['active', true]])
    await e.tick()
    expect(around).toHaveBeenCalledTimes(1)
  })
  it('follows a flight from one airport to the other, with nothing placed on the way', async () => {
    const link = flying(SBGR)
    e = begin(link)
    await e.paste(notices(['SBGR', 'RWY 10R/28L CLSD'], ['SBGL', 'RWY 10/28 CLSD']))
    await e.loadPlan('pilot')
    expect([e.state.airport?.icao, e.state.away]).toEqual(['SBGR', false])
    expect(link.objects.size).toBe(e.state.objects.length)
    link.aircraft = { lat: -23.34, lon: -46.47 } // still in sight
    await e.tick()
    expect(link.objects.size).toBeGreaterThan(10)
    link.aircraft = FAR
    await e.tick()
    expect([e.state.airport?.icao, e.state.away, e.state.placed, link.objects.size]).toEqual(['SBGR', true, 0, 0])
    expect(e.state.objects.length).toBeGreaterThan(10) // the map still shows them
    link.aircraft = SBGL
    await e.tick()
    expect([e.state.airport?.icao, e.state.away]).toEqual(['SBGL', false])
    expect(link.objects.size).toBe(e.state.objects.length)
    expect(link.asked).toEqual(['SBGR', 'SBGL'])
  })
  it('asks the simulator once where the airports of pasted notices are', async () => {
    const link = flying(SBGL)
    e = begin(link)
    await e.paste(notices(['SBGR', 'RWY 10R/28L CLSD'], ['SBGL', 'RWY 10/28 CLSD'], ['SBBS', 'AD CLSD']))
    await e.tick()
    expect(e.state.airport?.icao).toBe('SBGL')
    await e.tick()
    expect(link.asked.filter((icao) => icao === 'SBBS')).toHaveLength(1)
  })
  it('leaves open the airport that a person chose, until the next arrival', async () => {
    const link = flying(SBGR)
    e = begin(link)
    await e.loadPlan('pilot')
    await e.readAirport('SBGL')
    await e.tick()
    expect([e.state.airport?.icao, e.state.away]).toEqual(['SBGL', true])
  })
  it('puts back what the simulator took away by itself', async () => {
    const link = flying(SBGR)
    e = begin(link)
    await e.paste(notices(['SBGR', 'RWY 10R/28L CLSD']))
    const all = link.objects.size
    link.takeAway(...[...link.objects.keys()].slice(0, 7))
    await e.sync()
    expect([link.objects.size, e.state.placed]).toEqual([all, all])
  })
  it('says when there is no more room, and goes on when there is', async () => {
    const link = flying(SBGR, 15)
    e = begin(link)
    await e.paste(notices(['SBGR', 'RWY 10R/28L CLSD']))
    expect(e.state).toMatchObject({ refused: true, missingModels: false, placed: 15 })
    link.room = Infinity
    await e.sync()
    expect(e.state.refused).toBe(false)
    expect(link.objects.size).toBe(e.state.objects.length)
  })
  it('works as before when nobody knows where it is', async () => {
    const link = flying(null)
    e = begin(link)
    await e.paste(notices(['SBGR', 'RWY 10R/28L CLSD']))
    expect(link.objects.size).toBe(e.state.objects.length)
    expect(e.state.away).toBe(false)
  })
})
