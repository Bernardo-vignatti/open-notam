// Puts the panel on a page: the same one inside the game, in the window used for development and in the demonstration.
import '@fontsource/b612-mono/400.css'
import '@fontsource/b612/400.css'
import '@fontsource/b612/700.css'
import { render } from 'preact'
import { DEFAULTS, Engine } from '../shared/engine.ts'
import { setLanguage, type Language } from '../shared/i18n.ts'
import type { Choices, Link } from '../shared/types.ts'
import { Panel } from './Panel.tsx'

export type TextSize = 'small' | 'normal' | 'large' | 'huge'
/** What the panel remembers from one flight to the next, on this computer only. */
export interface Saved extends Choices { user: string; pasted: string; text: TextSize; language: Language }

export interface Store { read(): string | null; write(text: string): void }

interface Options {
  root: HTMLElement
  link: Link
  simbrief: (user: string) => Promise<Record<string, unknown>>
  store: Store
  version: string
  language: Language
  now?: () => number
  note?: (problem: unknown) => void
}

export function startPanel({ root, store, language, now = Date.now, ...rest }: Options): Engine {
  let saved: Saved = { ...DEFAULTS, user: '', pasted: '', text: 'normal', language }
  try { saved = { ...saved, ...(JSON.parse(store.read() ?? '{}') as Partial<Saved>) } } catch { /* written by something else */ }
  const engine = new Engine({ ...rest, now, choices: { show: { ...DEFAULTS.show, ...saved.show }, amount: saved.amount, clock: saved.clock, allDay: saved.allDay, hidden: saved.hidden } })
  const save = (s: Partial<Saved>) => {
    saved = { ...saved, ...s }
    try { store.write(JSON.stringify(saved)) } catch (problem) { rest.note?.(problem) }
    draw()
  }
  const draw = () => {
    setLanguage(saved.language)
    document.documentElement.lang = saved.language === 'pt' ? 'pt-BR' : 'en'
    render(<Panel engine={engine} saved={saved} save={save} now={() => engine.now()} />, root)
  }
  draw()
  engine.start()
  if (saved.pasted) void engine.paste(saved.pasted)
  if (saved.user) void engine.loadPlan(saved.user)
  return engine
}
