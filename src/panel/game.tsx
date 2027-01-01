// The panel inside the game.
import './old.ts'
import './panel.css'
import { planAddress } from '../shared/notam/simbrief.ts'
import { ModuleLink, type Bus } from './module.ts'
import { startPanel } from './start.tsx'

/** What the pages of MSFS have. Nothing of it is copied: it is there, by these names. */
declare global {
  interface Window {
    Coherent?: { trigger(event: string, ...given: unknown[]): void; call(event: string, ...given: unknown[]): unknown }
    RegisterViewListener?: (name: string) => { on(event: string, hear: (text: string) => void): void }
    GetStoredData?: (key: string) => string | null
    SetStoredData?: (key: string, text: string) => void
  }
}
declare const VERSION: string

const KEY = 'OPEN_NOTAM'

function bus(): Bus {
  const ears = window.RegisterViewListener?.('JS_LISTENER_COMM_BUS')
  return { on: (event, hear) => ears?.on(event, hear), call: (event, text) => { window.Coherent?.call('COMM_BUS_WASM_CALLBACK', event, text) } }
}

async function simbrief(user: string) {
  const late = new Promise<never>((_, fail) => { setTimeout(() => fail(new Error('SimBrief did not answer')), 20_000) })
  // An unknown user comes as an error 400 that says so.
  return (await Promise.race([fetch(planAddress(user)), late])).json() as Promise<Record<string, unknown>>
}

/** While a person types, the keys are not for the aircraft. They go back to it when the field is left or the panel closes. */
function keepKeys(root: HTMLElement) {
  const field = (e: FocusEvent) => { const x = e.target as HTMLInputElement; return /^(INPUT|TEXTAREA)$/.test(x.tagName) ? x : null }
  root.addEventListener('focus', (e) => { const x = field(e); if (x) window.Coherent?.trigger('FOCUS_INPUT_FIELD', x.id || 'open-notam-field', '', '', x.value, false) }, true)
  root.addEventListener('blur', (e) => { const x = field(e); if (x) window.Coherent?.trigger('UNFOCUS_INPUT_FIELD', x.id || 'open-notam-field') }, true)
  root.addEventListener('keydown', (e) => { if (e.key === 'Escape' || (e.key === 'Enter' && (e.target as HTMLElement).tagName === 'INPUT')) setTimeout(() => (document.activeElement as HTMLElement | null)?.blur(), 0) })
  const frame = document.querySelector('ingame-ui')
  if (frame) new MutationObserver(() => { if (frame.classList.contains('panelInvisible')) (document.activeElement as HTMLElement | null)?.blur() }).observe(frame, { attributes: true, attributeFilter: ['class'] })
}

// The frame of the game puts itself together first.
window.addEventListener('load', () => {
  const root = document.getElementById('open-notam')!
  keepKeys(root)
  startPanel({
    root, link: new ModuleLink(bus()), simbrief, version: VERSION, language: /^pt/i.test(navigator.language) ? 'pt' : 'en',
    store: { read: () => window.GetStoredData?.(KEY) || null, write: (text) => { window.SetStoredData?.(KEY, text) } },
    note: (problem) => console.warn('Open-NOTAM', problem),
  })
})
