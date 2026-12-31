import { useEffect, useState, type FormEvent } from 'react'
import { t } from '../../shared/i18n.ts'
import type { AppState } from '../../shared/types.ts'
import { Layout } from './Layout.tsx'
import { Notices } from './Notices.tsx'

const message = (error: string) => {
  const [what, icao] = error.split(' ')
  return what === 'no-airport' ? t('The simulator has no airport {icao}.', { icao }) : t('Could not read {icao}. Try again.', { icao })
}

export function App() {
  const [state, setState] = useState<AppState | null>(null)
  const [icao, setIcao] = useState('')
  useEffect(() => { void window.notam.state().then(setState); return window.notam.onState(setState) }, [])
  if (!state) return null
  const { airport, objects } = state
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
        <section className="map">
          {airport ? (
            <>
              <h2><b>{airport.icao}</b> {airport.name}</h2>
              <Layout airport={airport} objects={objects} />
              <p className="placed">
                {state.missingModels ? t('The simulator does not have the Open-NOTAM models. Check the Community folder.')
                  : objects.length ? t('{placed} of {total} objects in the simulator', { placed: state.placed, total: objects.length }) : t('Nothing to place right now.')}
              </p>
            </>
          ) : <p className="empty">{state.error ? message(state.error) : connected ? t('Load your SimBrief plan, or type an airport.') : t('Open MSFS 2020 and load a flight. The app connects by itself.')}</p>}
        </section>
        <Notices state={state} />
      </main>
      <footer>{t('Early version, not tried in MSFS yet.')} {t('For simulation only.')} <span>v{state.version}</span></footer>
    </>
  )
}
