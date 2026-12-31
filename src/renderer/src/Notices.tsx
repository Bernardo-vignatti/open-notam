import { useState, type FormEvent } from 'react'
import { t } from '../../shared/i18n.ts'
import type { AppState, NotamView, Problem } from '../../shared/types.ts'

const STATUS = { active: () => t('Active now'), later: () => t('Not now'), over: () => t('Over'), unclear: () => t('Hours not understood') }

const why = ({ what, name }: Problem): string => ({
  'no-runway': () => t('This scenery has no runway {name}.', { name: name || '?' }),
  'no-taxiway': () => t('This scenery has no taxiway {name}.', { name }),
  'unknown-stretch': () => name && name !== '?' ? t('Only a part of {name} is closed, and the app cannot tell which.', { name }) : t('Only a part is closed, and the app cannot tell which.'),
  'open-runway': () => t('Some objects were left out to keep runway {name} free.', { name }),
  'no-stand': () => t('This scenery has no stand {name}.', { name }),
  'which-apron': () => t('The simulator does not say which apron is which, so nothing was placed.'),
  'still-open': () => t('Something is reported on the pavement, but it is still in use, so nothing was placed.'),
  'only-for-some': () => t('Closed only for some aircraft or operations.'),
  'too-many': () => t('Some objects were left out: the limit is {name}.', { name }),
  'no-place': () => name === 'crane' ? t('There is a crane, but the notice does not give its exact position.')
    : name === 'blocked' ? t('Something is in the way, but the notice does not give its exact position.') : t('There are works, but the notice does not give their exact position.'),
  'too-far': () => t('The position given is too far from the airport.'),
  'in-the-way': () => t('There is no room beside a runway or taxiway in use, so nothing was placed there.'),
  repeated: () => t('Another notice already closes this.'),
})[what]()

function Notice({ view }: { view: NotamView }) {
  const { notam, status } = view
  const notes = [...new Set(view.problems.map(why))]
  if (status === 'active' && !view.closures.length && !view.sites.length) notes.push(t('Nothing to show in the simulator.'))
  return (
    <li className={`notam ${status}`}>
      <p><b>{notam.id}</b> <span>{STATUS[status]()}{view.objects ? ` · ${t('{n} objects', { n: view.objects })}` : ''}</span></p>
      <p className="text">{notam.text}</p>
      {notam.schedule && <p className="hours">{notam.schedule}</p>}
      {notes.map((n) => <p key={n} className="note">{n}</p>)}
    </li>
  )
}

const PLAN = {
  off: () => '', loading: () => t('Reading your plan…'), ok: () => '',
  'no-notams': () => t('This plan has no NOTAMs. Turn on NOTAMs in SimBrief and generate it again.'),
  'unknown-user': () => t('SimBrief does not know this user, or they have no plan yet.'),
  failed: () => t('SimBrief did not answer. Try again.'),
}

export function Notices({ state }: { state: AppState }) {
  const { simbrief, airport, link, loading } = state
  const [text, setText] = useState(''), [user, setUser] = useState(simbrief.user)
  const plan = (e: FormEvent) => { e.preventDefault(); void window.notam.loadPlan(user) }
  const paste = (e: FormEvent) => { e.preventDefault(); void window.notam.paste(text) }
  const problem = PLAN[simbrief.status]()
  return (
    <aside>
      <form className="plan" onSubmit={plan}>
        <label htmlFor="user">{t('SimBrief user')}</label>
        <div className="row">
          <input id="user" value={user} onChange={(e) => setUser(e.target.value)} maxLength={60} autoComplete="off" spellCheck={false} />
          <button disabled={simbrief.status === 'loading' || (!user.trim() && !simbrief.user)}>{user.trim() || !simbrief.user ? t('Load plan') : t('Forget')}</button>
        </div>
        {problem && <p className="note" role="status">{problem}</p>}
        {simbrief.airports.length > 0 && (
          <div className="stops">
            {simbrief.airports.map((icao) => <button key={icao} type="button" aria-pressed={airport?.icao === icao} disabled={link !== 'connected' || loading} onClick={() => void window.notam.readAirport(icao)}>{icao}</button>)}
          </div>
        )}
      </form>
      <details>
        <summary>{t('Paste NOTAMs')}</summary>
        <form className="paste" onSubmit={paste}>
          <textarea aria-label={t('Paste NOTAMs')} rows={5} value={text} onChange={(e) => setText(e.target.value)} spellCheck={false} placeholder="A) SBGR B) 2612240000 C) 2702150900 E) RWY 10R/28L CLSD" />
          <button disabled={link !== 'connected'}>{t('Use these NOTAMs')}</button>
        </form>
      </details>
      <ul>{state.notams.map((v, i) => <Notice key={i} view={v} />)}</ul>
    </aside>
  )
}
