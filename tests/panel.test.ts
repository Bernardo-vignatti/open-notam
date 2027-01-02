import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { ANSWER, ASK, ModuleLink, type Bus } from '../src/panel/module.ts'
import { countsOf, groupOf, moment, notesOf, signsOf, titleOf, periodOf, whenOf } from '../src/panel/words.ts'
import { Engine } from '../src/shared/engine.ts'
import { BLOCKS, type BlockName } from '../src/shared/facility.ts'
import { setLanguage } from '../src/shared/i18n.ts'
import type { Link, NotamView } from '../src/shared/types.ts'
import { world } from '../src/sim/world.ts'

const NOW = Date.parse('2026-12-31T03:00Z')
const lists = (icao: string) => Object.fromEntries(Object.entries(world[icao]).map(([name, rows]) => [name, rows.map((row) => Object.keys(BLOCKS[name as BlockName]).map((f) => row[f]))]))

/** A module that answers at once, and remembers what it was told. */
function module() {
  const told: Record<string, unknown>[] = []
  let hear = (_: string) => {}
  const m = {
    told, flight: 1, silent: false, messages: 0,
    bus: {
      on: (event: string, ear: (text: string) => void) => { if (event === ANSWER) hear = ear },
      call: (event: string, text: string) => {
        expect(event).toBe(ASK)
        const all = JSON.parse(text) as { id: number; ask: string; icao?: string; title?: string }[]
        told.push(...all)
        m.messages++
        if (m.silent) return
        const answers = all.map((asked) => { const { id, ask } = asked; return ask === 'hello' ? { id, flight: m.flight } : ask === 'airport' ? { id, airport: asked.icao === 'SBGR' ? lists('SBGR') : null } : ask === 'place' ? (asked.title === 'Nothing' ? { id, error: 'CREATE_OBJECT_FAILED' } : { id, object: 500 + id }) : null }).filter(Boolean)
        if (answers.length) queueMicrotask(() => hear(JSON.stringify(answers) + '\0')) // the module sends the zero at the end too
      },
    } satisfies Bus,
  }
  return m
}

describe('the conversation with the module in the game', () => {
  beforeEach(() => { vi.useFakeTimers() })
  afterEach(() => { vi.useRealTimers() })

  it('reads an airport, places and removes', async () => {
    const m = module(), link = new ModuleLink(m.bus), states: string[] = [], soon = async <T,>(answer: Promise<T>) => (await Promise.all([answer, vi.advanceTimersByTimeAsync(50)]))[0]
    link.on('state', () => states.push(link.state))
    link.start()
    await vi.advanceTimersByTimeAsync(50)
    expect(states).toEqual(['connected'])
    expect(m.told.map((x) => x.ask)).toEqual(['hello', 'clear']) // what an earlier panel left goes away
    const airport = await soon(link.airport('SBGR'))
    expect(airport?.runways.map((r) => r.ends.join('/'))).toEqual(['10L/28R', '10R/28L'])
    expect(airport?.stands.map((s) => s.name)).toEqual(['50', '51', '52', '53A'])
    expect(await soon(link.airport('ZZZZ'))).toBeNull()
    const at = { lat: -23.4, lon: -46.4, heading: 90 }, before = m.messages, [id, , failed] = await soon(Promise.all([link.place('OpenNOTAM_Cone', at), link.place('OpenNOTAM_Cone', at), link.place('Nothing', at).catch((e: Error) => e.message)]))
    expect(m.messages).toBe(before + 1) // together: of several in a row, some get lost in the game
    expect(m.told.at(-3)).toMatchObject({ ask: 'place', title: 'OpenNOTAM_Cone', ...at })
    expect(failed).toBe('CREATE_OBJECT_FAILED')
    link.remove(id as number)
    await vi.advanceTimersByTimeAsync(50)
    expect(m.told.at(-1)).toMatchObject({ ask: 'remove', object: id })
    link.stop()
    expect(m.told.at(-1)).toMatchObject({ ask: 'clear' })
  })
  it('notices a new flight, and a module that stopped answering', async () => {
    const m = module(), link = new ModuleLink(m.bus, { beatMs: 1_000 }), states: string[] = []
    link.on('state', () => states.push(link.state))
    link.start()
    await vi.advanceTimersByTimeAsync(3_500)
    expect(states).toEqual(['connected'])
    m.flight = 2
    await vi.advanceTimersByTimeAsync(1_000)
    expect(states).toEqual(['connected', 'searching', 'connected'])
    m.silent = true
    await vi.advanceTimersByTimeAsync(2_000) // busy for a moment
    expect(link.state).toBe('connected')
    await vi.advanceTimersByTimeAsync(3_000)
    expect(link.state).toBe('searching')
    await expect(Promise.all([link.airport('SBGR'), vi.advanceTimersByTimeAsync(20_000)])).rejects.toThrow('did not answer')
    m.silent = false
    await vi.advanceTimersByTimeAsync(1_500)
    expect(link.state).toBe('connected')
    link.stop()
  })
})

describe('what the panel says', () => {
  /** The views of some notices, as the engine gives them. */
  async function views(...texts: string[]): Promise<NotamView[]> {
    const m = module(), link = new ModuleLink(m.bus)
    const engine = new Engine({ link: link as Link, version: '0', simbrief: async () => ({}), now: () => NOW })
    link.start()
    await vi.waitFor(() => expect(engine.state.link).toBe('connected'))
    await engine.paste(texts.map((t, i) => `(F000${i + 1}/26 NOTAMN\nA) SBGR ${t.startsWith('B)') ? t : `B) 2612240000 C) 2702150900\nE) ${t}`})`).join('\n\n'))
    link.stop()
    return engine.state.notams
  }
  const signs = (v: NotamView) => signsOf(v).map((s) => `${s.kind} ${s.text}`).join(', ')
  afterEach(() => setLanguage('en'))

  it('gives each notice the signs of an airport and a title', async () => {
    const all = await views('RWY 10R/28L CLSD DUE WIP RESURFACING', 'TWY B, C AND F CLSD', 'STAND 51 CLSD', 'TWY E1 CLSD FOR ACFT WITH WINGSPAN ABV 36M', 'TOWER CRANE PSN 232520S0462900W HGT 60M AGL', 'AD CLSD', 'ILS RWY 10L U/S', 'RWY 10L FST 300M CLSD')
    expect(all.map(signs)).toEqual(['runway 10R-28L', 'taxiway B, taxiway C, taxiway F', 'stand 51', 'taxiway E1', 'crane TOWER CRANE', 'airport AIRPORT', '', 'runway 10L'])
    expect(all.map(titleOf)).toEqual(['Runway 10R/28L closed · resurfacing', 'Taxiways B, C and F closed', 'Stand 51 closed', 'Taxiway E1 restricted', 'Tower crane', 'Airport closed', '', 'Part of runway 10L closed'])
    expect(all.map(groupOf)).toEqual(['now', 'now', 'now', 'now', 'now', 'now', 'rest', 'now'])
    setLanguage('pt')
    expect(all.slice(0, 3).map(titleOf)).toEqual(['Pista 10R/28L fechada · recapeamento', 'Taxiways B, C e F fechadas', 'Posição 51 fechada'])
  })
  it('says until when, and from when', async () => {
    const all = await views('B) 2612240000 C) 2702150900\nD) DLY 0200-0900\nE) TWY B CLSD', 'B) 2612240000 C) 2701050900\nE) TWY C CLSD', 'B) 2612240000 C) PERM\nE) TWY F CLSD', 'B) 2701010200 C) 2801050900\nE) TWY G CLSD', 'B) 2612010000 C) 2612300000\nE) TWY H CLSD')
    expect(all.map((v) => whenOf(v, NOW))).toEqual(['Until 09:00 UTC, 6 h left', 'Until 5 Jan 2027 09:00 UTC, 5 days left', 'Active, with no end date', 'From tomorrow 02:00 UTC, in 23 h', 'Over'])
    setLanguage('pt')
    expect(whenOf(all[3], NOW)).toBe('A partir de amanhã 02:00 UTC, daqui a 23 h')
    expect(moment(Date.parse('2026-02-15T09:05Z'), NOW)).toBe('15 fev 09:05')
  })
  it('says when the end is only estimated, and when there are no dates', async () => {
    const all = await views('B) 2612240000 C) 2701050900 EST\nE) TWY B CLSD', 'B) 2612010000 C) 2612300000 EST\nE) TWY C CLSD', 'B) 2612010000 C) 2612300000 EST\nD) DLY 0200-0900\nE) TWY F CLSD', 'B) C)\nE) TWY G CLSD')
    expect(all.map((v) => whenOf(v, NOW))).toEqual(['Until about 5 Jan 2027 09:00 UTC, or until it is cancelled', 'In force until it is cancelled', 'Until 09:00 UTC, 6 h left', 'No dates in the text, so it counts as in force'])
    expect(periodOf(all[0].notam, NOW)).toBe('From 24 Dec 00:00 to 5 Jan 2027 09:00 (estimated)')
    setLanguage('pt')
    expect(whenOf(all[1], NOW)).toBe('Valendo até ser cancelado')
  })
  it('counts what each one placed, and says what is missing', async () => {
    const [runway, k] = await views('RWY 10R/28L CLSD DUE WIP', 'TWY K CLSD')
    const counts = countsOf(runway.placed)
    expect(counts[0]).toEqual({ paint: 'x', text: '2 lighted Xs' })
    expect(counts.map((c) => c.paint)).toEqual(['x', 'block', 'machine', 'crew', 'dug'])
    expect(counts.reduce((n, c) => n + parseInt(c.text), 0)).toBe(runway.objects)
    expect(notesOf(k)).toEqual(['This scenery has no taxiway K.'])
    expect(notesOf({ ...runway, off: ['works'] })).toEqual(['Works are turned off in Settings.'])
  })
})
