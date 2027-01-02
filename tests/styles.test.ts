import { describe, expect, it } from 'vitest'
import { offset } from '../src/shared/geo.ts'
import { towerOf } from '../src/shared/notam/acts.ts'
import { readClosures } from '../src/shared/notam/closures.ts'
import { planNotices, touching } from '../src/shared/notam/plan.ts'
import { readSites } from '../src/shared/notam/works.ts'
import type { Airport, Closure } from '../src/shared/types.ts'

const origin = { lat: 45.47, lon: -73.74 }
const airport = (icao: string): Airport => ({
  icao, name: 'Test', ...origin, altitude: 0, stands: [],
  runways: [{ ...origin, altitude: 0, heading: 90, length: 3000, width: 45, ends: ['09', '27'] }],
  taxiways: ([['A', [-1200, -200], [-400, -200]], ['A', [-400, -200], [400, -200]], ['A', [400, -200], [1200, -200]], ['B', [-400, -200], [-400, -420]], ['B', [-400, -420], [-400, -640]], ['C', [-400, -640], [400, -640]], ['C', [400, -640], [1200, -640]]] as [string, [number, number], [number, number]][])
    .map(([name, from, to]) => ({ kind: 'taxi' as const, name, width: 23, from: offset(origin, ...from), to: offset(origin, ...to) })),
})
const plan = (icao: string, text: string, lasts?: Closure['lasts']) =>
  planNotices(airport(icao), readClosures(text).map((c) => ({ ...c, lasts, source: '0' })), readSites(text).map((s) => ({ ...s, source: '0' }))).objects
const count = (objects: { kind: string }[], ...kinds: string[]) => objects.filter((o) => kinds.includes(o.kind)).length

describe('what is closed in Canada', () => {
  const closed = (['hours', 'days', 'months'] as const).map((lasts) => plan('CYUL', 'TWY B CLSD', lasts))
  it('has red flags or red cones on every edge, and none of the cones of the road', () => {
    for (const objects of closed) {
      expect(count(objects, 'red-cone', 'red-flag')).toBeGreaterThanOrEqual(4)
      expect(count(objects, 'cone', 'traffic-drum')).toBe(0)
    }
  })
  it('waves all of its flags the same way, with the wind along the runway', () => {
    const flags = closed.flat().filter((o) => o.kind === 'red-flag')
    expect(flags.length).toBeGreaterThan(4)
    expect(new Set(flags.map((o) => o.heading))).toEqual(new Set([105]))
  })
  it('keeps everything where it was, and nothing touches', () => {
    for (const lasts of ['hours', 'days', 'months'] as const) {
      const [here, there] = [plan('CYUL', 'TWY B CLSD', lasts), plan('KBOS', 'TWY B CLSD', lasts)]
      expect(here.map(({ lat, lon }) => [lat, lon])).toEqual(there.map(({ lat, lon }) => [lat, lon]))
      expect(here.flatMap((a, i) => here.slice(i + 1).filter((b) => touching(a, b)))).toEqual([])
    }
  })
  it('does not change any other country', () => {
    expect(count(['KBOS', 'SBGR', 'EGLL', 'RJTT'].flatMap((icao) => plan(icao, 'TWY B CLSD', 'hours')), 'red-cone', 'red-flag')).toBe(0)
  })
})

describe('a tower crane', () => {
  const at = (() => { const p = offset(origin, 900, 900), angle = (v: number, digits: number) => { const s = Math.round(Math.abs(v) * 3600); return [Math.floor(s / 3600), Math.floor(s / 60) % 60, s % 60].map((n, i) => String(n).padStart(i ? 2 : digits, '0')).join('') }; return `${angle(p.lat, 2)}N${angle(p.lon, 3)}W` })()
  const act = (text: string) => plan('KBOS', text).find((o) => o.kind === 'tower-crane')?.act
  it('is as tall as the notice says, give or take a few metres', () => {
    expect([undefined, 20, 36, 42, 43, 48, 54, 55, 65, 70, 80, 95, 300].map((h) => towerOf(h))).toEqual([undefined, 'low', 'low', 'low', undefined, undefined, undefined, 'tall', 'tall', 'taller', 'taller', 'tallest', 'tallest'])
  })
  it('gets its height from the text, in metres or in feet', () => {
    expect(act(`TOWER CRANE ERECTED AT ${at} HGT 80M AGL`)).toBe('taller')
    expect(act(`TOWER CRANE ERECTED AT ${at} HGT 300FT AGL`)).toBe('tallest')
    expect(act(`TOWER CRANE ERECTED AT ${at}`)).toBeUndefined()
  })
})
