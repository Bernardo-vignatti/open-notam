import type { Notam, Plan, Point } from '../types.ts'
import { ofFAA, parsePasted, parseTime } from './parse.ts'

type Json = Record<string, unknown>
/** SimBrief comes from XML: one item is not in a list, and an empty field is an empty object. */
const list = (v: unknown): Json[] => (Array.isArray(v) ? v : [v]).filter((x): x is Json => !!x && typeof x === 'object' && Object.keys(x).length > 0)
const text = (v: unknown) => (typeof v === 'string' || typeof v === 'number' ? String(v).trim() : '')

/** '2026-12-31T02:00:00Z', '202612310200' or '2612310200'. */
const time = (v: unknown): number | null => {
  const s = text(v)
  if (/^\d{4}-\d\d-\d\d[T ]/.test(s)) return Date.parse(/(Z|[+-]\d\d:?\d\d)$/.test(s) ? s.replace(' ', 'T') : `${s.replace(' ', 'T')}Z`) || null
  return parseTime(/^20\d{10}/.test(s) ? s.slice(2) : s)
}

function notam(n: Json, airport: string): Notam[] {
  const icao = text(n.location_icao) || text(n.icao_id) || airport, id = text(n.notam_id)
  // The original message says it all. The separate fields fill what it does not. When it is about more than one airport, SimBrief lists it under each of them.
  const all = /\bE\)\s/.test(text(n.notam_raw)) ? parsePasted(text(n.notam_raw), icao) : [], raw = all.find((x) => x.icao === icao) ?? all[0]
  const words = raw?.text ?? text(n.notam_text).replace(/\s+/g, ' ')
  if (!words) return []
  return [{
    id: raw && !raw.id.startsWith('#') ? raw.id : id || '#', icao, text: words,
    from: raw?.from ?? time(n.date_effective ?? n.notam_effective_dtg),
    to: raw ? raw.to : time(n.date_expire ?? n.notam_expire_dtg),
    ...((raw ? raw.estimated : text(n.date_expire_is_estimated) === '1' && !ofFAA(icao)) ? { estimated: true } : {}),
    schedule: raw?.schedule || text(n.notam_schedule),
  }]
}

export class UnknownUser extends Error {}

/** Where the latest plan of a user is. SimBrief needs no key for this, only the username or the Pilot ID. */
export const planAddress = (user: string, site = 'https://www.simbrief.com') => `${site}/api/xml.fetcher.php?${/^\d+$/.test(user) ? 'userid' : 'username'}=${encodeURIComponent(user)}&json=1`

/** The latest flight plan of a SimBrief user: its airports and their notices. */
export function parsePlan(plan: Json): Plan {
  const problem = text(list(plan.fetch)[0]?.status)
  if (/unknown user/i.test(problem)) throw new UnknownUser(problem)
  const stops = [plan.origin, plan.destination, ...list(plan.alternate), ...list(plan.takeoff_altn)].flatMap(list)
  const airports = [...new Set(stops.map((s) => text(s.icao_code)).filter((s) => /^[A-Z0-9]{3,4}$/.test(s)))]
  if (airports.length < 2) throw new Error('Not a SimBrief flight plan')
  const where: Record<string, Point> = {}
  for (const s of stops) {
    const lat = parseFloat(text(s.pos_lat)), lon = parseFloat(text(s.pos_long))
    if (Math.abs(lat) <= 90 && Math.abs(lon) <= 180) where[text(s.icao_code)] = { lat, lon }
  }
  const all = [...stops.flatMap((s) => list(s.notam).flatMap((n) => notam(n, text(s.icao_code)))), ...list(list(plan.notams)[0]?.notamdrec).flatMap((n) => notam(n, ''))]
  // The same notice may be listed twice in the plan.
  return { airports, where, notams: all.filter((n, i) => all.findIndex((x) => x.icao === n.icao && (x.id === n.id || x.text === n.text)) === i) }
}
