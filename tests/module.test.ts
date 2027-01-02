// The module that goes inside MSFS, compiled, next to a make-believe MSFS. `npm run test:module` builds it first; without it there is nothing to test.
import { existsSync, readFileSync } from 'node:fs'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { ANSWER, ASK, ModuleLink } from '../src/panel/module.ts'
import { Engine, MODELS, TITLES } from '../src/shared/engine.ts'
import { BLOCKS, buildAirport, definition, noRows, type Rows } from '../src/shared/facility.ts'
import type { Link } from '../src/shared/types.ts'
import { ModuleHost } from '../src/sim/host.ts'
import { world, type World } from '../src/sim/world.ts'

const FILE = '.module/OpenNOTAM.wasm', NOW = Date.parse('2026-12-31T03:00Z')
type Answer = { id: number; error?: string; flight?: number; at?: [number, number, number]; near?: string[]; gone?: number[]; object?: number; airport?: Record<string, (number | string)[][]> | null }

describe.skipIf(!existsSync(FILE))('the module inside MSFS', () => {
  const hosts: ModuleHost[] = []
  afterEach(() => {
    for (const h of hosts.splice(0)) { h.deaf = false; h.unload(); expect(h.complaints).toEqual([]); expect(h.most).toBeLessThanOrEqual(1) }
    vi.useRealTimers()
  })
  async function start(given: World = world) {
    const heard: Answer[] = [], ears: ((text: string) => void)[] = [(text) => heard.push(...(JSON.parse(text.replace(/\0$/, '')) as Answer[]))]
    const host = await new ModuleHost({ titles: MODELS, world: given, hear: (event, text) => { expect(event).toBe(ANSWER); for (const ear of ears) ear(text) } }).load(readFileSync(FILE))
    hosts.push(host)
    const frames = (n = 1) => { while (n--) host.frame() }
    /** What it answers to some asks, in the order of the asks. */
    const ask = (...asks: Record<string, unknown>[]) => { heard.length = 0; host.call(ASK, JSON.stringify(asks.map((a, i) => ({ id: i + 1, ...a })))); frames(4); return [...heard].sort((a, b) => a.id - b.id) }
    return { host, heard, ears, frames, ask }
  }
  const cone = { ask: 'place', title: TITLES.cone, lat: -23.435556, lon: -46.473056, heading: 271.25 }

  it('asks for the same fields the panel knows how to read', async () => {
    const { host, ask } = await start()
    expect(host.fields).toEqual(definition())
    const [{ airport }] = ask({ ask: 'airport', icao: 'SBGR' })
    for (const [name, rows] of Object.entries(world.SBGR)) {
      expect(airport![name]).toHaveLength(rows.length)
      rows.forEach((row, i) => Object.entries(BLOCKS[name as keyof typeof BLOCKS]).forEach(([field, type], f) => {
        const got = airport![name][i][f]
        if (type === 's32') expect(got).toBe(row[field])
        else expect(Math.abs(Number(got) - Number(row[field]))).toBeLessThan(type === 'f32' ? Math.abs(Number(row[field])) * 1e-7 + 1e-9 : 1e-9)
      }))
    }
    expect(ask({ ask: 'airport', icao: 'ZZZZ' })).toEqual([{ id: 1, airport: null }])
    expect(ask({ ask: 'airport', icao: 'not one' })).toEqual([{ id: 1, error: 'EXCEPTION_1' }])
  })

  it('places an object on the ground, exactly where it was asked, and removes only what is its own', async () => {
    const { host, ask } = await start()
    const [first, wrong, last] = ask(cone, { ...cone, title: 'Nothing' }, { ...cone, lat: 1e-7, lon: 179.9999999999, heading: 0 })
    expect(wrong).toEqual({ id: 2, error: 'CREATE_OBJECT_FAILED' })
    expect(host.objects.get(first.object!)).toEqual({ title: TITLES.cone, lat: -23.435556, lon: -46.473056, heading: 271.25, onGround: true })
    expect(host.objects.get(last.object!)!.lat).toBeCloseTo(1e-7, 15)
    expect(host.objects.get(last.object!)!.lon).toBeCloseTo(179.9999999999, 10)
    ask({ ask: 'remove', object: 12345 }, { ask: 'remove', object: first.object })
    expect([...host.objects.keys()]).toEqual([last.object])
    host.takeAway(last.object!)
    ask({ ask: 'remove', object: last.object }) // it went away by itself, which is not a mistake
  })

  it('gives names as valid text, whatever the scenery has', async () => {
    const named = (NAME: string): World => ({ TEST: { AIRPORT: [{ LATITUDE: 1, LONGITUDE: 2, ALTITUDE: 3, NAME }] } })
    const name = async (text: string) => (await start(named(text))).ask({ ask: 'airport', icao: 'TEST' })[0].airport!.AIRPORT[0][3]
    expect(await name('Galeão — 東京')).toBe('Galeão — 東京')
    expect(await name('A "quoted\\name"\n')).toBe('A "quoted\\name"')
    expect(await name('x'.repeat(31) + 'ã')).toBe('x'.repeat(31)) // cut in the middle of a letter
    expect(await name('\u{1}Galeão')).toBe('Galeão') // Latin-1, from an old scenery
    expect(await name('')).toBe('')
  })

  it('takes everything away for a new flight, and says it is another one', async () => {
    const { host, ask } = await start()
    const [{ flight }] = ask({ ask: 'hello' })
    ask(cone, cone)
    host.newFlight()
    const [next] = ask({ ask: 'hello' })
    expect(next.flight).not.toBe(flight)
    ask(cone)
    host.happen('SimStart') // the end of a menu
    expect(ask({ ask: 'hello' })[0].flight).toBe(next.flight)
    expect(host.objects.size).toBe(1)
    // The simulator may also keep what was there.
    host.happen('FlightLoaded')
    expect(host.objects.size).toBe(0)
  })

  it('says where the aircraft is, and what the simulator took away by itself', async () => {
    const { host, ask } = await start(), at = { lat: -23.4355561234, lon: 179.1234567891 }
    expect(ask({ ask: 'hello' })).toEqual([{ id: 1, flight: 1 }])
    host.aircraft = at
    host.zulu = 75_600.5
    host.happen('1sec')
    expect(ask({ ask: 'hello' })[0]).toEqual({ id: 1, flight: 1, at: [expect.closeTo(at.lat, 9), expect.closeTo(at.lon, 9), expect.closeTo(75_600.5, 3)] })
    const [one, two, three] = ask(cone, cone, cone).map((a) => a.object!)
    ask({ ask: 'remove', object: one }) // the panel knows of this one
    host.takeAway(two)
    host.takeAway(three)
    expect(ask({ ask: 'hello' })[0].gone).toEqual([two, three])
    expect(ask({ ask: 'hello' })[0].gone).toBeUndefined()
    host.newFlight()
    expect(ask({ ask: 'hello' })[0]).toEqual({ id: 1, flight: expect.any(Number) }) // until it hears again
  })

  it('names the airports around the aircraft, the closest one first', async () => {
    const at = (LATITUDE: number, LONGITUDE: number) => ({ AIRPORT: [{ LATITUDE, LONGITUDE, ALTITUDE: 3, NAME: 'X' }] })
    const { host, ask } = await start({ AAAA: at(60, 179.96), BBBB: at(60.01, 179.99), CCCC: at(60, -179.995), DDDD: at(60.5, 180), EEEE: at(59.95, 179.99), F1: at(60.02, 180), GGGG: at(60.03, 180), HHHH: at(60.04, 180) })
    expect(ask({ ask: 'near' })).toEqual([{ id: 1, near: [] }]) // nobody knows yet where it is
    host.aircraft = { lat: 60, lon: 180 }
    host.happen('1sec')
    // Over the line where the days change, and the one that is 55 km away is not there.
    expect(ask({ ask: 'near' })[0].near).toEqual(['CCCC', 'BBBB', 'AAAA', 'F1', 'GGGG'])
    host.deaf = true
    ask({ ask: 'near' })
    for (let i = 0; i < 11; i++) host.happen('1sec')
  })

  it('does not wait for ever, and lets nothing behind that came too late', async () => {
    const { host, heard, ask, frames } = await start()
    ask({ ask: 'clear' })
    host.call(ASK, JSON.stringify([{ id: 1, ...cone }, { id: 2, ask: 'clear' }])) // changed its mind before the object came
    frames(4)
    expect(heard).toEqual([{ id: 1, error: 'CLEARED' }])
    expect(host.objects.size).toBe(0)
    host.deaf = true
    expect(ask(cone, { ask: 'airport', icao: 'SBGR' })).toEqual([])
    for (let i = 0; i < 11; i++) host.happen('1sec')
    frames()
    expect(heard).toEqual([{ id: 1, error: 'NO_REPLY' }, { id: 2, error: 'NO_REPLY' }])
    for (let i = 0; i < 120; i++) host.happen('1sec')
    frames()
    expect(heard).toHaveLength(2)
  })

  it('answers while paused, and survives messages that make no sense', async () => {
    const { host, heard, ask, frames } = await start()
    host.paused = true
    expect(ask({ ask: 'hello' })[0].flight).toBe(1)
    heard.length = 0
    for (const text of ['', '{', '[', '[{', '[{}]', '[{"id":', '[{"id":9,"ask":"place"', '[{"a":"\\', 'null', '[1,2]', '\0', '[{"id":1e99,"ask":{"x":1}}]', `[{"ask":"${'x'.repeat(100_000)}`]) host.call(ASK, text)
    frames(3)
    expect(heard.filter((a) => a.error !== 'UNKNOWN_ASK')).toEqual([])
    expect(ask({ ask: 'dance' })).toEqual([{ id: 1, error: 'UNKNOWN_ASK' }])
    expect(ask({ ask: 'hello' })).toHaveLength(1)
  })

  it('reads an airport with thousands of taxi points', async () => {
    const many = (n: number, row: (i: number) => Record<string, number>) => Array.from({ length: n }, (_, i) => row(i))
    const big: World = { KBIG: { ...world.SBGR, TAXI_POINT: many(6000, (i) => ({ BIAS_X: i / 3, BIAS_Z: -i / 7 })), TAXI_PATH: many(8000, (i) => ({ TYPE: 1, WIDTH: 23, START: i % 6000, END: (i + 1) % 6000, NAME_INDEX: 1 })) } }
    const { ask } = await start(big), at = performance.now(), [{ airport }] = ask({ ask: 'airport', icao: 'KBIG' })
    expect(airport!.TAXI_PATH).toHaveLength(8000)
    expect(airport!.TAXI_POINT[5999]).toEqual([expect.closeTo(5999 / 3, 3), expect.closeTo(-5999 / 7, 3)])
    expect(performance.now() - at).toBeLessThan(3_000)
  })

  it('works with the real panel: the same airport, and the objects of each notice', async () => {
    const { host, ears, frames } = await start()
    vi.useFakeTimers({ now: NOW })
    const link = new ModuleLink({ on: (_, hear) => { ears.push(hear) }, call: (event, text) => host.call(event, text) })
    const engine = new Engine({ link: link as Link, version: '0', simbrief: async () => ({}), now: () => NOW })
    const run = async (seconds: number) => { for (let i = 0; i < seconds * 30; i++) { frames(); if (i % 30 === 0) host.happen('1sec'); await vi.advanceTimersByTimeAsync(33) } }
    link.start()
    await run(1)
    expect(link.state).toBe('connected')
    const read = link.airport('SBGR')
    await run(1)
    const [a, b] = [await read, buildAirport('SBGR', Object.assign(noRows(), world.SBGR) as Rows)]
    expect(a!.runways.map((r) => r.ends)).toEqual(b!.runways.map((r) => r.ends))
    expect(a!.taxiways.map((t) => t.name)).toEqual(b!.taxiways.map((t) => t.name))

    void engine.paste('(F0001/26 NOTAMN\nA) SBGR B) 2612240000 C) 2702150900\nE) RWY 10R/28L CLSD DUE WIP RESURFACING)\n\n(F0002/26 NOTAMN\nA) SBGR B) 2612240000 C) 2702150900\nE) STAND 51 CLSD)')
    await run(4)
    const count = () => engine.state.notams.reduce((sum, n) => sum + Object.values(n.placed).reduce((x, y) => x + (y ?? 0), 0), 0), full = host.objects.size
    expect(full).toBeGreaterThan(50)
    expect(count()).toBe(full)
    expect([...host.objects.values()].filter((o) => o.title === TITLES['runway-x'])).toHaveLength(2)

    host.newFlight()
    expect(host.objects.size).toBe(0)
    await run(8)
    expect(host.objects.size).toBe(full)

    void engine.choose({ show: { ...engine.state.choices.show, works: false, runways: false } })
    await run(1)
    expect(host.objects.size).toBeLessThan(10)
    link.stop()
    frames(2)
    expect(host.objects.size).toBe(0)
  })
})
