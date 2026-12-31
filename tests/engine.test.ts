import { afterEach, beforeEach, describe, expect, it } from 'vitest'
import { Engine, TITLES } from '../src/main/engine.ts'
import { MsfsLink } from '../src/main/msfs/link.ts'
import { loadPlan } from '../src/main/simbrief.ts'
import { parsePlan } from '../src/shared/notam/simbrief.ts'
import { FakeMsfs } from '../src/sim/server.ts'

const at = (s: string) => Date.parse(`${s}Z`)
const CLOSED = `(F6028/26 NOTAMN
A) SBGR B) 2612240000 C) 2702150900
D) DLY 0200-0900
E) PISTA 10R/28L FECHADA DEVIDO SERVICO DE MANUTENCAO)`
let asked = '', sim: FakeMsfs, engine: Engine, now: number, port: number, answer: Response

const until = async (ok: () => boolean) => { for (let i = 0; i < 300 && !ok(); i++) await new Promise((r) => setTimeout(r, 10)); expect(ok()).toBe(true) }
const inSim = (title: string) => [...sim.objects.values()].filter((o) => o.title === title).length
const status = () => engine.state.notams.map((n) => n.status)

async function start(titles = Object.values(TITLES)) {
  sim = new FakeMsfs({ titles })
  port = await sim.listen()
  engine = new Engine({ link: new MsfsLink({ remote: { host: '127.0.0.1', port }, retryMs: 50, replyMs: 1_000 }), version: '0', simbrief: (user) => loadPlan(user, async (url) => { asked = url; return answer }), now: () => now })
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
    sim = new FakeMsfs({ titles: Object.values(TITLES) })
    await sim.listen(port)
    await until(() => engine.state.link === 'connected')
    await engine.readAirport('SBGR') // the pasted notice is still there
    expect(sim.objects.size).toBe(count)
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
    expect(asked).toBe('https://www.simbrief.com/api/xml.fetcher.php?username=some+pilot&json=1')
    expect(engine.state.simbrief).toEqual({ user: 'some pilot', status: 'ok', airports: ['SBGR', 'SBRJ', 'SBGL'] })
    expect(engine.state.airport?.icao).toBe('SBGR')
    expect(engine.state.notams.map((n) => [n.notam.id, n.notam.schedule, n.status])).toEqual([['F6028/26', 'DLY 0200-0900', 'active']])
    expect(inSim(TITLES['runway-x'])).toBe(2)
  })
  it('reads the separate fields when the message is not there', () => {
    expect(parsePlan(plan).notams[1]).toEqual({ id: 'G0001/26', icao: 'SBRJ', from: at('2026-12-01T00:00'), to: at('2027-01-01T00:00'), schedule: '', text: 'TWY A CLSD' })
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
