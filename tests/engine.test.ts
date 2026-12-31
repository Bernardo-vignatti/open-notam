import { mkdtempSync, readFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { afterEach, beforeEach, describe, expect, it } from 'vitest'
import { loadAisweb } from '../src/main/aisweb.ts'
import { Engine, TITLES } from '../src/main/engine.ts'
import { MsfsLink } from '../src/main/msfs/link.ts'
import { KeyStore } from '../src/main/store.ts'
import type { Notam } from '../src/shared/types.ts'
import { FakeMsfs } from '../src/sim/server.ts'

const at = (s: string) => Date.parse(`${s}Z`)
const CLOSED = `(F6028/26 NOTAMN
A) SBGR B) 2612240000 C) 2702150900
D) DLY 0200-0900
E) PISTA 10R/28L FECHADA DEVIDO SERVICO DE MANUTENCAO)`
let sim: FakeMsfs, engine: Engine, now: number, port: number, aisweb: ((icao: string) => Promise<Notam[]>) | null

const until = async (ok: () => boolean) => { for (let i = 0; i < 300 && !ok(); i++) await new Promise((r) => setTimeout(r, 10)); expect(ok()).toBe(true) }
const inSim = (title: string) => [...sim.objects.values()].filter((o) => o.title === title).length
const status = () => engine.state.notams.map((n) => n.status)

async function start(titles = Object.values(TITLES)) {
  sim = new FakeMsfs({ titles })
  port = await sim.listen()
  engine = new Engine({ link: new MsfsLink({ remote: { host: '127.0.0.1', port }, retryMs: 50, replyMs: 1_000 }), version: '0', aisweb: () => aisweb, now: () => now })
  engine.start(1e8)
  await until(() => engine.state.link === 'connected')
}
beforeEach(() => { now = at('2026-12-31T03:00'); aisweb = null })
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

describe('AISWEB', () => {
  const xml = '<aisweb><notam><item><n>F6028/26</n><loc>SBGR</loc><b>2612240000</b><c>2702150900</c><d>DLY 0200-0900</d><e>RWY 10R/28L CLSD</e></item></notam></aisweb>'
  const answer = (body: string, status = 200) => async (url: string) => { expect(url).toBe('https://aisweb.decea.mil.br/api/?apiKey=k&apiPass=p&area=notam&icaocode=SBGR'); return new Response(body, { status }) }
  const key = { apiKey: 'k', apiPass: 'p' }

  it('fills an airport by itself', async () => {
    aisweb = (icao) => loadAisweb(icao, key, answer(xml))
    await start()
    await engine.readAirport('SBGR')
    expect(engine.state.aisweb).toBe('ok')
    expect(inSim(TITLES['runway-x'])).toBe(2)
  })
  it('keeps what it had when it fails', async () => {
    aisweb = (icao) => loadAisweb(icao, key, answer(xml))
    await start()
    await engine.readAirport('SBGR')
    aisweb = (icao) => loadAisweb(icao, key, answer('Erro nos parametros obrigatórios')) // what a wrong key gets, with HTTP 200
    await engine.fetch()
    expect(engine.state.aisweb).toBe('failed')
    expect(inSim(TITLES['runway-x'])).toBe(2)
  })
  it('keeps the key encrypted, and forgets it when asked', async () => {
    await start()
    const file = join(mkdtempSync(join(tmpdir(), 'open-notam-')), 'aisweb')
    const cipher = { encrypt: (s: string) => Buffer.from(s).toString('hex'), decrypt: (s: string) => Buffer.from(s, 'hex').toString() }
    new KeyStore(file, cipher).set(' secret ', 'pass')
    expect(readFileSync(file, 'utf8')).not.toContain('secret')
    expect(new KeyStore(file, cipher).get()).toEqual({ apiKey: 'secret', apiPass: 'pass' })
    new KeyStore(file, cipher).set('', '')
    expect(new KeyStore(file, cipher).get()).toBeNull()
    const none = new KeyStore(file, { encrypt: () => null, decrypt: () => null })
    none.set('secret', 'pass')
    expect(() => readFileSync(file)).toThrow() // without encryption it is never written
  })
})
