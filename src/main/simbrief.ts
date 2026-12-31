import { parsePlan } from '../shared/notam/simbrief.ts'
import type { Plan } from '../shared/types.ts'

export const SIMBRIEF = 'https://www.simbrief.com/api/xml.fetcher.php'

/** The latest plan of a user. SimBrief needs no key for this, only the username or the Pilot ID. */
export async function loadPlan(user: string, request: (url: string, init: RequestInit) => Promise<Response>, address = SIMBRIEF): Promise<Plan> {
  const query = new URLSearchParams({ [/^\d+$/.test(user) ? 'userid' : 'username']: user, json: '1' })
  const reply = await request(`${address}?${query}`, { signal: AbortSignal.timeout(20_000), headers: { 'user-agent': 'Open-NOTAM' } })
  const body = await reply.json() as Record<string, unknown>
  const problem = (body.fetch as { status?: string } | undefined)?.status ?? ''
  if (/unknown user/i.test(problem)) throw new UnknownUser(problem)
  if (!reply.ok) throw new Error(`SimBrief answered HTTP ${reply.status} ${problem}`)
  return parsePlan(body)
}

export class UnknownUser extends Error {}
