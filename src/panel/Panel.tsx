import { useEffect, useRef, useState } from 'preact/hooks'
import { limitOf, REACH, type Engine } from '../shared/engine.ts'
import { t } from '../shared/i18n.ts'
import type { Amount, AppState, Choices, Group } from '../shared/types.ts'
import { AirportMap } from './Map.tsx'
import { Notices, Switch } from './Notices.tsx'
import type { Saved, TextSize } from './start.tsx'

interface Props { engine: Engine; saved: Saved; save: (s: Partial<Saved>) => void; now: () => number }
type Tab = 'notices' | 'settings' | 'about'

const PLAN = {
  off: () => '', loading: () => t('Reading your plan…'), ok: () => '',
  'no-notams': () => t('This plan has no NOTAMs. Turn on NOTAMs in SimBrief and generate it again.'),
  'unknown-user': () => t('SimBrief does not know this user, or they have no plan yet.'),
  failed: () => t('SimBrief did not answer. Try again.'),
}

/** Where the notices come from. */
function Sources({ engine, state, saved, save }: Omit<Props, 'now'> & { state: AppState }) {
  const { simbrief } = state, [user, setUser] = useState(saved.user), [text, setText] = useState(saved.pasted)
  const plan = (e: Event) => { e.preventDefault(); save({ user: user.trim() }); void engine.loadPlan(user) }
  const paste = (e: Event) => { e.preventDefault(); save({ pasted: text }); void engine.paste(text) }
  const clear = () => { setText(''); save({ pasted: '' }); void engine.paste('') }
  const problem = PLAN[simbrief.status](), forget = !user.trim() && saved.user !== ''
  return (
    <div class="sources">
      <form class="plan" onSubmit={plan}>
        <label for="notam-user">{t('From your SimBrief plan')}</label>
        <div class="row">
          <input id="notam-user" value={user} onInput={(e) => setUser(e.currentTarget.value)} maxLength={60} autocomplete="off" spellcheck={false} placeholder={t('Username or Pilot ID')} />
          <button class="go" disabled={simbrief.status === 'loading' || (!user.trim() && !forget)}>{forget ? t('Forget') : t('Load plan')}</button>
        </div>
        {problem && <p class="note" role="status">{problem}</p>}
      </form>
      <form class="paste" onSubmit={paste}>
        <label for="notam-text">{t('Or paste them here')}</label>
        <textarea id="notam-text" rows={4} value={text} onInput={(e) => setText(e.currentTarget.value)} spellcheck={false} placeholder="A) SBGR B) 2612240000 C) 2702150900 E) RWY 10R/28L CLSD" />
        <div class="row end">
          {saved.pasted !== '' && <button type="button" class="plain" onClick={clear}>{t('Clear')}</button>}
          <button class="go" disabled={!text.trim()}>{t('Use these notices')}</button>
        </div>
      </form>
    </div>
  )
}

/** As on the signs of an airport: black with yellow letters is where you are, yellow with black letters is where you can go. */
function Airports({ engine, state }: { engine: Engine; state: AppState }) {
  const [typed, setTyped] = useState(''), { airport, loading, link, simbrief } = state
  const all = [...new Set([...(airport && !simbrief.airports.includes(airport.icao) ? [airport.icao] : []), ...simbrief.airports])]
  const open = (e: Event) => { e.preventDefault(); void engine.readAirport(typed); setTyped('') }
  return (
    <div class="airports">
      <div class="posts">
        {all.map((icao) => <button key={icao} type="button" class={`post ${airport?.icao === icao ? 'here' : ''}`} aria-pressed={airport?.icao === icao ? 'true' : 'false'} disabled={link !== 'connected' || loading} onClick={() => void engine.readAirport(icao)}>{icao}</button>)}
      </div>
      <form class="other" onSubmit={open}>
        <input aria-label={t('Another airport (ICAO)')} value={typed} onInput={(e) => setTyped(e.currentTarget.value.toUpperCase())} maxLength={4} autocomplete="off" spellcheck={false} placeholder="ICAO" />
        <button class="go" disabled={link !== 'connected' || loading || typed.trim().length < 3}>{loading ? t('Reading…') : t('Open')}</button>
      </form>
    </div>
  )
}

const trouble = (error: string) => {
  const [what, icao] = error.split(' ')
  return what === 'no-airport' ? t('The simulator has no airport {icao}.', { icao }) : t('Could not read {icao}. Try again.', { icao })
}

function Today(props: Props & { state: AppState }) {
  const { engine, state, save, saved, now } = props, { airport, objects, placed } = state
  const [picked, setPicked] = useState<string | null>(null)
  const fresh = state.simbrief.airports.length === 0 && !saved.pasted
  useEffect(() => setPicked(null), [airport?.icao, state.notams.map((v) => v.key).join()])
  const turn = (key: string, on: boolean) => {
    // The oldest ones are forgotten: their notices are long over.
    const hidden = on ? saved.hidden.filter((k) => k !== key) : [...saved.hidden.filter((k) => k !== key), key].slice(-60)
    save({ hidden })
    void engine.choose({ hidden })
  }
  return (
    <div class="today">
      <div class="field">
        <Airports engine={engine} state={state} />
        {airport && (
          <AirportMap airport={airport} objects={objects} picked={picked} pick={(s) => setPicked(picked === s ? null : s)}>
            <p class="name">{airport.name}</p>
            <p class="placed" role="status">{state.missingModels || state.away ? '' : placed < objects.length ? t('Placing {placed} of {total}', { placed, total: objects.length }) : objects.length === 1 ? t('1 object in the simulator') : t('{n} objects in the simulator', { n: objects.length })}</p>
          </AirportMap>
        )}
      </div>
      <div class="scroll">
        {state.link !== 'connected' && <p class="alert">{t('Waiting for the simulator. If this does not change after the flight loads, check that the whole Open-NOTAM folder is inside Community.')}</p>}
        {state.missingModels && <p class="alert">{t('The simulator does not have the Open-NOTAM models. Check the Community folder.')}</p>}
        {state.refused && <p class="alert">{t('The simulator refused some objects. Other add-ons may be using all the room there is. Choose fewer objects in Settings.')}</p>}
        {state.away && objects.length > 0 && <p class="calm">{t('The objects appear when you are within {n} km of {icao}.', { n: REACH / 1000, icao: airport!.icao })}</p>}
        {state.error && <p class="alert">{trouble(state.error)}</p>}
        {airport && !fresh && state.notams.length > 0 && <Notices state={state} now={now()} picked={picked} pick={(s) => setPicked(picked === s ? null : s)} turn={turn} />}
        {airport && !fresh && !state.notams.length && <p class="calm">{t('No notices for {icao} in what you loaded.', { icao: airport.icao })}</p>}
        {fresh && <div class="first"><h2>{t('Which notices do you want to see?')}</h2><Sources {...props} /></div>}
      </div>
    </div>
  )
}

const SHOW: [Group, () => string, () => string][] = [
  ['runways', () => t('Closed runways'), () => t('The lighted X at each end, and barriers at the entrances')],
  ['taxiways', () => t('Closed taxiways and stands'), () => t('Barriers, cones and drums')],
  ['works', () => t('Works'), () => t('Machines, crews, holes and material')],
  ['cranes', () => t('Cranes'), () => t('Where the notice gives the position')],
]
const AMOUNTS: [Amount, () => string, () => string][] = [
  ['few', () => t('Few'), () => t('The closure and the main machines. Lightest for the simulator.')],
  ['normal', () => t('Normal'), () => t('The whole scene of each notice.')],
  ['many', () => t('Many'), () => t('For airports with many notices at once. Weighs more on the simulator.')],
]
const CLOCKS: [Choices['clock'], () => string, () => string][] = [
  ['real', () => t('Real time'), () => t('A notice counts when it is in force right now.')],
  ['flight', () => t('Time of the flight'), () => t('The date is today, and the hour is the one in the simulator. For who flies by night during the day.')],
]
const SIZES: [TextSize, string][] = [['small', 'A'], ['normal', 'A'], ['large', 'A'], ['huge', 'A']]
const SIZE_NAME: Record<TextSize, () => string> = { small: () => t('Small text'), normal: () => t('Normal text'), large: () => t('Large text'), huge: () => t('Huge text') }

function Settings(props: Props & { state: AppState }) {
  const { engine, state, saved, save } = props, { show, amount, clock, allDay } = state.choices
  const only = (group: Group, on: boolean) => { const next = { ...show, [group]: on }; save({ show: next }); void engine.choose({ show: next }) }
  return (
    <div class="scroll settings">
      <section><h2>{t('Where the notices come from')}</h2><Sources {...props} /></section>
      <section>
        <h2>{t('What to show')}</h2>
        {SHOW.map(([group, name, what]) => (
          <div class="choice" key={group}><p><b>{name()}</b><br />{what()}</p><Switch on={show[group]} label={name()} turn={(on) => only(group, on)} /></div>
        ))}
      </section>
      <section>
        <h2>{t('How many objects')}</h2>
        <div class="options" role="group" aria-label={t('How many objects')}>
          {AMOUNTS.map(([key, name]) => <button key={key} type="button" aria-pressed={amount === key ? 'true' : 'false'} onClick={() => { save({ amount: key }); void engine.choose({ amount: key }) }}>{name()}</button>)}
        </div>
        <p class="hint">{AMOUNTS.find(([key]) => key === amount)![2]()} {t('Up to {n}.', { n: limitOf(amount) })}</p>
      </section>
      <section>
        <h2>{t('When')}</h2>
        <div class="options" role="group" aria-label={t('Which hour counts')}>
          {CLOCKS.map(([key, name]) => <button key={key} type="button" aria-pressed={clock === key ? 'true' : 'false'} onClick={() => { save({ clock: key }); void engine.choose({ clock: key }) }}>{name()}</button>)}
        </div>
        <p class="hint">{CLOCKS.find(([key]) => key === clock)![2]()}</p>
        <div class="choice"><p><b>{t('All of today')}</b><br />{t('Also what is closed today at another hour')}</p><Switch on={allDay} label={t('All of today')} turn={(on) => { save({ allDay: on }); void engine.choose({ allDay: on }) }} /></div>
      </section>
      <section class="pair">
        <div>
          <h2>{t('Text size')}</h2>
          <div class="options sizes" role="group" aria-label={t('Text size')}>
            {SIZES.map(([size, letter]) => <button key={size} type="button" class={size} aria-label={SIZE_NAME[size]()} aria-pressed={saved.text === size ? 'true' : 'false'} onClick={() => save({ text: size })}>{letter}</button>)}
          </div>
        </div>
        <div>
          <h2>{t('Language')}</h2>
          <div class="options" role="group" aria-label={t('Language')}>
            {(['en', 'pt'] as const).map((l) => <button key={l} type="button" aria-pressed={saved.language === l ? 'true' : 'false'} onClick={() => save({ language: l })}>{l === 'en' ? 'English' : 'Português'}</button>)}
          </div>
        </div>
      </section>
    </div>
  )
}

function About({ version }: { version: string }) {
  return (
    <div class="scroll about">
      <p class="big">{t('Real NOTAMs, at the airport you are at.')}</p>
      <p>{t('Open-NOTAM reads real notices and builds what they say in the simulator: a closed runway, works on a taxiway, a crane.')}</p>
      <section>
        <h2>{t('Inspired by NOTAMO')}</h2>
        <p>{t('The idea comes from NOTAMO, by Flying Art, and the credit for it is theirs. This is not a copy or a version of it: it is an independent project, much smaller, with its own code and its own models. If you want the full product, go to theirs.')}</p>
        <p class="address">notamo.flyingart.dev</p>
      </section>
      <section>
        <h2>{t('Free and open source')}</h2>
        <p>{t('Report what looks wrong, or help build it:')}</p>
        <p class="address">github.com/Bernardo-vignatti/open-notam</p>
      </section>
      <section>
        <h2>{t('For simulation only')}</h2>
        <p>{t('Never use it to plan or fly a real flight. Your SimBrief name stays on this computer.')}</p>
      </section>
      <p class="version">Open-NOTAM {version}</p>
    </div>
  )
}

export function Panel(props: Props) {
  const { engine } = props, [state, setState] = useState(engine.state), [tab, setTab] = useState<Tab>('notices'), root = useRef<HTMLDivElement>(null), [shape, setShape] = useState(''), [keys, setKeys] = useState(false)
  // It may have changed between the first drawing and now.
  useEffect(() => { setState(engine.state); return engine.listen(setState) }, [engine])
  useEffect(() => {
    const look = () => {
      const r = root.current
      if (!r) return
      const letters = r.clientWidth / parseFloat(getComputedStyle(r).fontSize)
      setShape(letters > 52 && r.clientHeight < r.clientWidth * 1.1 ? 'wide' : letters < 24 ? 'tight' : '')
    }
    look()
    window.addEventListener('resize', look)
    return () => window.removeEventListener('resize', look)
  }, [props.saved.text])
  const tabs: [Tab, string][] = [['notices', t('Notices')], ['settings', t('Settings')], ['about', t('About')]]
  return (
    <div class={`open-notam ${shape} ${keys ? 'keys' : ''}`} data-text={props.saved.text} ref={root} onKeyDown={(e) => { if (e.key === 'Tab') setKeys(true) }} onMouseDown={() => setKeys(false)}>
      <div class="tabs" role="tablist">
        {tabs.map(([key, name]) => <button key={key} type="button" role="tab" aria-selected={tab === key ? 'true' : 'false'} onClick={() => setTab(key)}>{name}</button>)}
        <span class={`link ${state.link}`} title={state.link === 'connected' ? t('Connected to the simulator') : t('Waiting for the simulator')} />
      </div>
      {tab === 'notices' ? <Today {...props} state={state} /> : tab === 'settings' ? <Settings {...props} state={state} /> : <About version={state.version} />}
    </div>
  )
}
