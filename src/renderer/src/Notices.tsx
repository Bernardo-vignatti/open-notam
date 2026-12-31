import { useState, type FormEvent } from 'react'
import { t } from '../../shared/i18n.ts'
import type { AppState, NotamView, Problem } from '../../shared/types.ts'

const STATUS = { active: () => t('Active now'), later: () => t('Not now'), over: () => t('Over'), unclear: () => t('Hours not understood') }

const why = ({ what, name }: Problem): string => ({
  'no-runway': () => t('This scenery has no runway {name}.', { name: name || '?' }),
  'no-taxiway': () => t('This scenery has no taxiway {name}.', { name }),
  'unknown-stretch': () => t('Only a part of {name} is closed, and the app cannot tell which.', { name }),
  'open-runway': () => t('Some objects were left out to keep runway {name} free.', { name }),
  'not-shown': () => t('Stands and aprons are not shown yet.'),
  'only-for-some': () => t('Closed only for some aircraft or operations.'),
  'too-many': () => t('Some objects were left out: the limit is {name}.', { name }),
  repeated: () => t('Another notice already closes this.'),
})[what]()

function Notice({ view }: { view: NotamView }) {
  const { notam, status } = view
  const notes = [...new Set(view.problems.map(why))]
  if (status === 'active' && !view.closures.length) notes.push(t('Nothing to show in the simulator.'))
  return (
    <li className={`notam ${status}`}>
      <p><b>{notam.id}</b> <span>{STATUS[status]()}{view.objects ? ` · ${t('{n} objects', { n: view.objects })}` : ''}</span></p>
      <p className="text">{notam.text}</p>
      {notam.schedule && <p className="hours">{notam.schedule}</p>}
      {notes.map((n) => <p key={n} className="note">{n}</p>)}
    </li>
  )
}

export function Notices({ state }: { state: AppState }) {
  const [text, setText] = useState('')
  const [key, setKey] = useState(''), [pass, setPass] = useState('')
  const paste = (e: FormEvent) => { e.preventDefault(); void window.notam.paste(text) }
  const save = (e: FormEvent) => { e.preventDefault(); void window.notam.setKey(key, pass); setKey(''); setPass('') }
  const aisweb = { 'no-key': t('no key'), ready: t('ready'), loading: t('reading'), ok: t('up to date'), failed: t('failed, check the key') }[state.aisweb]
  return (
    <aside>
      <form className="paste" onSubmit={paste}>
        <label htmlFor="text">{t('Paste NOTAMs from your briefing')}</label>
        <textarea id="text" rows={5} value={text} onChange={(e) => setText(e.target.value)} spellCheck={false} placeholder="A) SBGR B) 2612240000 C) 2702150900 E) RWY 10R/28L CLSD" />
        <button disabled={state.link !== 'connected'}>{t('Use these NOTAMs')}</button>
      </form>
      <details>
        <summary>{t('Brazil, automatically (AISWEB)')}: {aisweb}</summary>
        <form onSubmit={save}>
          <p>{t('Ask DECEA for your free key on the AISWEB website. It stays encrypted on this PC.')}</p>
          <input aria-label="apiKey" placeholder="apiKey" type="password" value={key} onChange={(e) => setKey(e.target.value)} />
          <input aria-label="apiPass" placeholder="apiPass" type="password" value={pass} onChange={(e) => setPass(e.target.value)} />
          <button>{key || pass || state.aisweb === 'no-key' ? t('Save key') : t('Forget key')}</button>
        </form>
      </details>
      <ul>{state.notams.map((v, i) => <Notice key={i} view={v} />)}</ul>
    </aside>
  )
}
