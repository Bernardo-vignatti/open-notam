import { parseAisweb } from '../shared/notam/parse.ts'
import type { Notam } from '../shared/types.ts'

export interface Key { apiKey: string; apiPass: string }

/** Real NOTAMs for Brazil. Each user brings their own free DECEA key. */
export async function loadAisweb(icao: string, key: Key, request: (url: string, init: RequestInit) => Promise<Response>): Promise<Notam[]> {
  const query = new URLSearchParams({ ...key, area: 'notam', icaocode: icao })
  const reply = await request(`https://aisweb.decea.mil.br/api/?${query}`, { signal: AbortSignal.timeout(15_000), headers: { 'user-agent': 'Open-NOTAM' } })
  if (!reply.ok) throw new Error(`AISWEB answered HTTP ${reply.status}`)
  // A wrong key also comes with HTTP 200 and a sentence instead of the XML.
  return parseAisweb(await reply.text())
}
