import { once } from 'node:events'
import { afterEach, beforeEach, describe, expect, it } from 'vitest'
import { runwayName } from '../src/main/msfs/facility.ts'
import { MsfsLink } from '../src/main/msfs/link.ts'
import { alongRunway, distance, runwayEnds } from '../src/shared/geo.ts'
import { FakeMsfs } from '../src/sim/server.ts'

const X = 'OpenNOTAM_RunwayX'
let sim: FakeMsfs, link: MsfsLink, port: number

const connect = () => { link = new MsfsLink({ remote: { host: '127.0.0.1', port }, retryMs: 50, replyMs: 1_000 }); link.start() }
const until = async (ok: () => boolean) => { for (let i = 0; i < 200 && !ok(); i++) await new Promise((r) => setTimeout(r, 10)); expect(ok()).toBe(true) }

beforeEach(async () => {
  sim = new FakeMsfs({ titles: [X] })
  port = await sim.listen()
  connect()
  await once(link, 'state')
})
afterEach(async () => { link.stop(); await sim.close() })

describe('the airport, read from the simulator', () => {
  it('has runways with names, size and both ends in place', async () => {
    const a = (await link.airport('SBGR'))!
    expect(a.name).toBe('Guarulhos')
    expect(a.runways.map((r) => r.ends.join('/'))).toEqual(['10L/28R', '10R/28L'])
    expect(a.runways[0].length).toBeCloseTo(3700, 0)
    expect(a.runways[0].heading).toBeCloseTo(73.6, 0)
    // The published threshold of 10L; OurAirports' length is a little over the distance between the two.
    expect(distance(runwayEnds(a.runways[0])[0], { lat: -23.434059, lon: -46.482548 })).toBeLessThan(100)
    expect(sim.complaints).toEqual([])
  })
  it('joins taxiways to their points and names, and stands to the parking list', async () => {
    const { taxiways, runways } = (await link.airport('SBGR'))!
    expect(new Set(taxiways.map((t) => `${t.name} ${t.kind}`))).toEqual(new Set([' runway', 'B taxi', 'C taxi', 'E1 taxi', 'E2 taxi', 'E3 taxi', 'E4 taxi', 'F taxi', 'G taxi', 'H taxi', ' parking']))
    const b = taxiways.filter((t) => t.name === 'B')
    expect(b[0].to).toEqual(b[1].from)
    expect(distance(taxiways.find((t) => t.kind === 'parking')!.to, alongRunway(runways[1], 600, 380))).toBeLessThan(0.1)
  })
  it('has the stands aircraft use, with the names and the size they have there', async () => {
    const { stands, runways } = (await link.airport('SBGR'))!
    expect(stands.map((s) => [s.name, s.radius])).toEqual([['50', 26], ['51', 26], ['52', 26], ['53A', 26]])
    expect(stands[1].heading).toBeCloseTo(runways[1].heading + 90, 1)
    expect(distance(stands[1], alongRunway(runways[1], -200, 350))).toBeLessThan(0.1)
  })
  it('is null when the simulator does not have it', async () => expect(await link.airport('ZZZZ')).toBeNull())
  it('keeps two requests apart', async () => {
    const [a, none] = await Promise.all([link.airport('SBGR'), link.airport('ZZZZ')])
    expect(a?.runways).toHaveLength(2)
    expect(none).toBeNull()
  })
  it('names runways the way charts do', () => {
    expect([runwayName(9, 0), runwayName(28, 2), runwayName(37, 0), runwayName(44, 0)]).toEqual(['09', '28R', 'N', 'NW'])
  })
})

describe('objects in the simulator', () => {
  it('go on the ground where they were asked, and away again', async () => {
    const runway = (await link.airport('SBGR'))!.runways[1]
    const at = alongRunway(runway, -1400)
    const id = await link.place(X, { ...at, heading: runway.heading })
    expect(sim.objects.get(id)).toMatchObject({ title: X, onGround: true, lat: at.lat, lon: at.lon, heading: runway.heading })
    link.remove(id)
    await until(() => sim.objects.size === 0)
    link.remove(id) // twice is harmless
    expect(sim.complaints).toEqual([])
  })
  it('take the altitude in metres when they are in the air', async () => {
    const id = await link.place(X, { lat: 0, lon: 0, heading: 0, altitude: 100 })
    expect(sim.objects.get(id)).toMatchObject({ onGround: false })
    expect(sim.objects.get(id)!.altitude).toBeCloseTo(328.08, 1)
  })
  it('say so when the model is not installed, without losing the others', async () => {
    const [bad, good] = await Promise.allSettled([link.place('Not_Installed', { lat: 0, lon: 0, heading: 0 }), link.place(X, { lat: 0, lon: 0, heading: 0 })])
    expect(bad).toMatchObject({ status: 'rejected', reason: { message: 'CREATE_OBJECT_FAILED' } })
    expect(good.status).toBe('fulfilled')
  })
  it('all leave when the app closes', async () => {
    await Promise.all([1, 2, 3].map((n) => link.place(X, { lat: n, lon: 0, heading: 0 })))
    expect(sim.objects.size).toBe(3)
    link.stop()
    await until(() => sim.objects.size === 0)
  })
})

describe('the simulator closing', () => {
  it('fails what was waiting, forgets the objects and connects again', async () => {
    await link.place(X, { lat: 0, lon: 0, heading: 0 })
    const down = once(link, 'state')
    await sim.close()
    await down
    expect([link.state, link.objects.size]).toEqual(['searching', 0])
    await expect(link.airport('SBGR')).rejects.toThrow('not connected')
    sim = new FakeMsfs({ titles: [X] })
    await sim.listen(port)
    await until(() => link.state === 'connected')
    expect((await link.airport('SBGR'))?.runways).toHaveLength(2)
  })
})
