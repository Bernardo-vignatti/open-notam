import { useState } from 'preact/hooks'
import { t } from '../shared/i18n.ts'
import type { AppState, NotamView } from '../shared/types.ts'
import { countsOf, groupOf, notesOf, periodOf, signsOf, titleOf, whenOf } from './words.ts'

export function Switch({ on, label, turn }: { on: boolean; label: string; turn: (on: boolean) => void }) {
  return <button type="button" class="switch" role="switch" aria-checked={on ? 'true' : 'false'} aria-label={label} onClick={() => turn(!on)}><i /></button>
}

function Notice({ view, now, open, pick, turn }: { view: NotamView; now: number; open: boolean; pick: () => void; turn: (on: boolean) => void }) {
  const { notam, status } = view, signs = signsOf(view), title = titleOf(view), lit = status === 'active' && view.shown, notes = notesOf(view), counts = countsOf(view.placed)
  return (
    <li class={`notice ${open ? 'open' : ''} ${view.shown ? '' : 'hidden'}`} data-status={status}>
      <div class="signs">
        {signs.slice(0, 3).map((s) => <span key={s.kind + s.text} class={`sign ${s.kind} ${lit ? 'lit' : ''} ${s.text.length > 7 ? 'long' : ''}`}>{s.text}</span>)}
        {signs.length > 3 && <span class="more">+{signs.length - 3}</span>}
      </div>
      <div class="told">
        <button type="button" class="title" aria-expanded={open ? 'true' : 'false'} onClick={pick}>{title || notam.text}</button>
        <p class="when">{view.shown ? whenOf(view, now) : t('You turned this one off')}</p>
        {counts.length > 0 && <p class="counts">{counts.map((c) => <span key={c.paint}><i class={c.paint} />{c.text}</span>)}</p>}
        {notes.map((n) => <p key={n} class="note">{n}</p>)}
        {open && (
          <div class="source">
            <p class="raw">{notam.text}</p>
            <p><b>{notam.id}</b> {periodOf(notam, now)}</p>
            {notam.schedule && <p>{notam.schedule}</p>}
          </div>
        )}
      </div>
      {title !== '' && status !== 'over' && <Switch on={view.shown} label={t('Show this notice in the simulator')} turn={turn} />}
    </li>
  )
}

export function Notices({ state, now, picked, pick, turn }: { state: AppState; now: number; picked: string | null; pick: (source: string) => void; turn: (key: string, on: boolean) => void }) {
  const [all, setAll] = useState(false)
  const views = state.notams.map((view, i) => ({ view, source: String(i) }))
  const of = (group: ReturnType<typeof groupOf>) => views.filter(({ view }) => groupOf(view) === group)
  const list = (some: typeof views) => <ul>{some.map(({ view, source }) => <Notice key={view.key} view={view} now={now} open={picked === source} pick={() => pick(source)} turn={(on) => turn(view.key, on)} />)}</ul>
  const here = of('now'), later = of('later').sort((a, b) => (a.view.next ?? Infinity) - (b.view.next ?? Infinity)), rest = of('rest')
  return (
    <div class="notices">
      {here.length > 0 && <section><h2>{t('Now')}</h2>{list(here)}</section>}
      {later.length > 0 && <section><h2>{t('Later')}</h2>{list(later)}</section>}
      {!here.length && !later.length && <p class="calm">{t('Nothing at {icao} that can be shown in the simulator.', { icao: state.airport?.icao ?? '' })}</p>}
      {rest.length > 0 && (
        <section class="rest">
          <button type="button" class="unfold" aria-expanded={all ? 'true' : 'false'} onClick={() => setAll(!all)}>{rest.length === 1 ? t('1 notice that changes nothing outside') : t('{n} notices that change nothing outside', { n: rest.length })}</button>
          {all && list(rest)}
        </section>
      )}
    </div>
  )
}
