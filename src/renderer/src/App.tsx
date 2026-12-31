import { useEffect, useState, type FormEvent } from 'react'
import { t } from '../../shared/i18n.ts'
import type { AppState } from '../../shared/types.ts'
import { Layout } from './Layout.tsx'

export function App() {
  const [state, setState] = useState<AppState | null>(null)
  const [icao, setIcao] = useState('')
  useEffect(() => { void window.notam.state().then(setState); return window.notam.onState(setState) }, [])
  if (!state) return null
  const { airport } = state
  const connected = state.link === 'connected'
  const read = (e: FormEvent) => { e.preventDefault(); void window.notam.readAirport(icao) }

  return (
    <>
      <header>
        <h1>Open-NOTAM</h1>
        <p role="status" className={state.link}>{connected ? t('Connected to the simulator') : t('Waiting for the simulator')}</p>
        <form onSubmit={read}>
          <label htmlFor="icao">{t('Airport (ICAO)')}</label>
          <input id="icao" value={icao} onChange={(e) => setIcao(e.target.value.toUpperCase())} maxLength={4} autoComplete="off" placeholder="SBGR" />
          <button disabled={!connected || state.loading || icao.trim().length < 3}>{state.loading ? t('Reading…') : t('Read airport')}</button>
        </form>
      </header>
      <main>
        {airport ? (
          <>
            <Layout airport={airport} />
            <aside>
              <h2><b>{airport.icao}</b> {airport.name}</h2>
              <h3>{t('Runways')}</h3>
              <ul>{airport.runways.map((r) => <li key={r.ends.join()}><b>{r.ends.join(' / ')}</b> {t('{length} × {width} m', { length: Math.round(r.length), width: Math.round(r.width) })}</li>)}</ul>
            </aside>
          </>
        ) : <p className="empty">{state.error || (connected ? t('Type an airport to see the layout your simulator has loaded.') : t('Open MSFS 2020 and load a flight. The app connects by itself.'))}</p>}
      </main>
      <footer>{t('Early version: it reads airports, but does not place NOTAMs yet.')} {t('For simulation only.')} <span>v{state.version}</span></footer>
    </>
  )
}
