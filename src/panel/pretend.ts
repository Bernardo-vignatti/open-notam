// A make-believe MSFS for the panel, in the page itself: what its pages have, the module, and a plan. For the tests and the demonstration.
import './old.ts'
import { BLOCKS, type BlockName } from '../shared/facility.ts'
import { TITLES } from '../shared/engine.ts'
import { world, type Row } from '../sim/world.ts'
import { ANSWER, ASK } from './module.ts'

interface Asked { id: number; ask: string; icao?: string; title?: string; object?: number }

const ears: Record<string, ((text: string) => void)[]> = {}, objects = new Map<number, string>()
const pretend = { objects, calls: [] as unknown[][], flight: 1, away: false, models: true, next: 1000 }
export type Pretend = typeof pretend

const lists = (rows: Record<string, Row[]>) => {
  const out: Record<string, (number | string)[][]> = {}
  for (const name of Object.keys(rows)) out[name] = rows[name].map((row) => Object.keys(BLOCKS[name as BlockName]).map((field) => row[field]))
  return out
}

function answer({ id, ask, icao = '', title = '', object = 0 }: Asked): Record<string, unknown> | null {
  if (ask === 'hello') return { id, flight: pretend.flight }
  if (ask === 'airport') return { id, airport: world[icao] ? lists(world[icao]) : null }
  if (ask === 'place') {
    if (!pretend.models || !Object.values(TITLES).includes(title)) return { id, error: 'CREATE_OBJECT_FAILED' }
    objects.set(++pretend.next, title)
    return { id, object: pretend.next }
  }
  if (ask === 'remove') objects.delete(object)
  if (ask === 'clear') objects.clear()
  return null
}

// The demonstration starts with a plan already loaded, and the tests with nothing.
const fresh = location.hash === '#empty', memory: Record<string, string> = fresh ? {} : { OPEN_NOTAM: '{"user":"pilot"}' }
try { if (!fresh) Object.assign(memory, JSON.parse(localStorage.getItem('open-notam-demo') ?? '{}')) } catch { /* not allowed here */ }
Object.assign(window, {
  pretend,
  Coherent: {
    trigger: (...given: unknown[]) => { pretend.calls.push(given) },
    call: (event: string, name: string, text: string) => {
      if (event !== 'COMM_BUS_WASM_CALLBACK' || name !== ASK || pretend.away) return
      const reply = answer(JSON.parse(text) as Asked)
      if (reply) setTimeout(() => (ears[ANSWER] ?? []).forEach((hear) => hear(JSON.stringify(reply))), 3)
    },
  },
  RegisterViewListener: () => ({ on: (event: string, hear: (text: string) => void) => { (ears[event] = ears[event] ?? []).push(hear) } }),
  GetStoredData: (key: string) => memory[key] ?? null,
  SetStoredData: (key: string, text: string) => {
    memory[key] = text
    try { if (!fresh) localStorage.setItem('open-notam-demo', JSON.stringify(memory)) } catch { /* not allowed here */ }
  },
})

// Notices written for the demonstration, always around the present moment.
const HOUR = 3_600_000, now = Date.now(), two = (n: number) => String(n).padStart(2, '0')
const stamp = (hours: number) => { const d = new Date(Math.floor(now / HOUR) * HOUR + hours * HOUR); return two(d.getUTCFullYear() % 100) + two(d.getUTCMonth() + 1) + two(d.getUTCDate()) + two(d.getUTCHours()) + '00' }
const hour = (hours: number) => stamp(hours).slice(6)
const notice = (id: string, icao: string, from: number, to: number, text: string, daily = '') => ({
  notam_id: id, location_icao: icao, notam_raw: `(${id} NOTAMN\nA) ${icao} B) ${stamp(from)} C) ${stamp(to)}${daily ? `\nD) ${daily}` : ''}\nE) ${text})`,
})
const plan = {
  origin: { icao_code: 'SBGR', notam: [
    notice('F6028/26', 'SBGR', -75, 900, 'RWY 10R/28L CLSD DUE WIP RESURFACING', `DLY ${hour(-2)}-${hour(5)}`),
    notice('F6031/26', 'SBGR', -50, 170, 'TWY F CLSD DUE WIP SLAB REPLACEMENT'),
    notice('F6044/26', 'SBGR', -8, 60, 'STAND 51 CLSD'),
    notice('F5870/26', 'SBGR', -900, 2600, 'TOWER CRANE ERECTED PSN 232558S0462742W HGT 48M AGL LGTD'),
    notice('F6052/26', 'SBGR', 20, 44, 'TWY E4 CLSD DUE WIP'),
    notice('F6012/26', 'SBGR', -30, 400, 'TWY K CLSD DUE WIP'),
    notice('F5991/26', 'SBGR', -200, 300, 'ILS GP RWY 10L U/S'),
    notice('F6003/26', 'SBGR', -100, 500, 'BIRD CONCENTRATION IN THE VICINITY OF AD'),
    notice('F6040/26', 'SBGR', -20, 90, 'AERODROME OBST LGT U/S ON BUILDING PSN 232710S0462810W'),
  ] },
  destination: { icao_code: 'SBGL', notam: [notice('F2201/26', 'SBGL', -12, 30, 'RWY 15/33 CLSD'), notice('F2207/26', 'SBGL', -40, 200, 'TWY N CLSD DUE PAVEMENT REPAIR')] },
}
const real = window.fetch
window.fetch = (input, init) => {
  const url = String(input)
  if (!/simbrief\.com/.test(url)) return real(input, init)
  const known = !/=nobody&/.test(url)
  return Promise.resolve(new Response(JSON.stringify(known ? plan : { fetch: { status: 'Error: Unknown UserID' } }), { status: known ? 200 : 400 }))
}
