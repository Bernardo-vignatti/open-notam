// What the panel says about a notice: its signs, a title, when it is active and what it put at the airport.
import { isPortuguese, t } from '../shared/i18n.ts'
import type { Group, Job, NotamView, ObjectKind, Problem } from '../shared/types.ts'

export type SignKind = 'airport' | 'runway' | 'taxiway' | 'stand' | 'apron' | 'works' | 'crane' | 'blocked' | 'lights'
export interface Sign { kind: SignKind; text: string }

/** What a notice is about, as the signs of an airport say it. */
export function signsOf({ closures, sites }: NotamView): Sign[] {
  const signs = [
    ...closures.map((c): Sign => (c.kind === 'aerodrome' ? { kind: 'airport', text: t('AIRPORT') } : c.kind === 'apron' ? { kind: 'apron', text: c.name || t('APRON') } : { kind: c.kind, text: c.name.replace('/', '-') || '?' })),
    ...sites.map((s): Sign => (s.kind === 'crane' ? { kind: 'crane', text: s.tower ? t('TOWER CRANE') : t('CRANE') } : s.kind === 'works' ? { kind: 'works', text: t('WORKS') } : s.kind === 'lights' ? { kind: 'lights', text: s.lamps === 'papi' ? 'PAPI' : t('LIGHTS') } : { kind: 'blocked', text: s.stand ?? t('BLOCKED') })),
  ]
  return signs.filter((s, i) => signs.findIndex((x) => x.kind === s.kind && x.text === s.text) === i)
}

const listed = (names: string[]) => (names.length < 2 ? names.join('') : t('{some} and {last}', { some: names.slice(0, -1).join(', '), last: names[names.length - 1] }))

const WORK: Record<Job, () => string> = {
  resurfacing: () => t('resurfacing'), slab: () => t('new concrete slabs'), repair: () => t('pavement repair'), trench: () => t('trench'), lights: () => t('lights and cables'), painting: () => t('new markings'), cleaning: () => t('cleaning'), mowing: () => t('mowing'), general: () => t('works'),
}

/** 'Runway 10R/28L closed · resurfacing'. Empty when the notice is not about anything the panel knows. */
export function titleOf({ closures, sites }: NotamView): string {
  const say: string[] = []
  const names = (kind: string) => [...new Set(closures.filter((c) => c.kind === kind).map((c) => c.name).filter(Boolean))]
  const about = (kind: string, one: (name: string) => string, many: (name: string) => string, part: (name: string) => string, some: (name: string) => string) => {
    const all = closures.filter((c) => c.kind === kind), named = names(kind)
    if (!all.length) return
    const name = listed(named)
    say.push(all.every((c) => c.limited) ? some(name) : all.every((c) => c.between || c.part) ? part(name) : named.length > 1 ? many(name) : one(name))
  }
  if (closures.some((c) => c.kind === 'aerodrome')) say.push(closures.every((c) => c.limited) ? t('Airport restricted') : t('Airport closed'))
  about('runway', (name) => t('Runway {name} closed', { name }), (name) => t('Runways {name} closed', { name }), (name) => t('Part of runway {name} closed', { name }), (name) => t('Runway {name} restricted', { name }))
  about('taxiway', (name) => t('Taxiway {name} closed', { name }), (name) => t('Taxiways {name} closed', { name }), (name) => t('Part of taxiway {name} closed', { name }), (name) => t('Taxiway {name} restricted', { name }))
  about('stand', (name) => t('Stand {name} closed', { name }), (name) => t('Stands {name} closed', { name }), (name) => t('Part of stand {name} closed', { name }), (name) => t('Stand {name} restricted', { name }))
  about('apron', (name) => t('Apron {name} closed', { name }).replace('  ', ' '), (name) => t('Aprons {name} closed', { name }), (name) => t('Part of apron {name} closed', { name }).replace('  ', ' '), (name) => t('Apron {name} restricted', { name }).replace('  ', ' '))
  const works = closures.find((c) => c.works)?.works
  if (!say.length) {
    const crane = sites.find((s) => s.kind === 'crane')
    if (crane) say.push(crane.tower ? t('Tower crane') : t('Crane'))
    const beside = sites.find((s) => s.kind === 'works')
    if (beside) say.push(beside.job === 'mowing' ? t('Grass cutting') : t('Works beside the runway or taxiway'))
    if (sites.some((s) => s.kind === 'blocked')) say.push(t('Something in the way'))
    const unlit = sites.find((s) => s.kind === 'lights'), of = unlit?.beside?.of
    if (unlit && of) say.push(unlit.lamps === 'papi' ? t('PAPI out of service') : unlit.lamps === 'approach' ? t('Approach lights out of service') : t('Lights out of service'), of.kind === 'taxiway' ? t('taxiway {name}', { name: of.name }) : t('runway {name}', { name: of.name }))
  } else if (works) say.push(WORK[works]())
  return say.join(' · ')
}

const MONTHS = { en: 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(' '), pt: 'jan fev mar abr mai jun jul ago set out nov dez'.split(' ') }
const DAY = 86_400_000
const two = (n: number) => `0${n}`.slice(-2)

/** '09:00', 'tomorrow 02:00', '15 Feb 09:00' or '15 Feb 2028 09:00', in UTC, as seen from now. */
export function moment(at: number, now: number): string {
  const d = new Date(at), time = `${two(d.getUTCHours())}:${two(d.getUTCMinutes())}`, days = Math.floor(at / DAY) - Math.floor(now / DAY)
  if (days === 0) return time
  if (days === 1) return t('tomorrow {time}', { time })
  const year = d.getUTCFullYear() === new Date(now).getUTCFullYear() ? '' : ` ${d.getUTCFullYear()}`
  return `${d.getUTCDate()} ${MONTHS[isPortuguese() ? 'pt' : 'en'][d.getUTCMonth()]}${year} ${time}`
}

/** '40 min', '6 h', '3 days'. */
function span(ms: number): string {
  const min = Math.max(1, Math.round(ms / 60_000)), h = Math.round(min / 60), days = Math.round(ms / DAY)
  return min < 90 ? t('{n} min', { n: min }) : h < 48 ? t('{n} h', { n: h }) : t('{n} days', { n: days })
}

export function whenOf({ notam, status, early, next }: NotamView, now: number): string {
  if (status === 'over') return t('Over')
  if (early) return t('In force today at another hour')
  if (status === 'unclear') return t('Hours not understood')
  if (status === 'active' && next === null) {
    if (notam.from === null && notam.to === null) return t('No dates in the text, so it counts as in force')
    if (notam.estimated && notam.to !== null) return now > notam.to ? t('In force until it is cancelled') : t('Until about {time} UTC, or until it is cancelled', { time: moment(notam.to, now) })
  }
  const at = next ?? (status === 'active' ? notam.to : notam.from)
  if (at === null) return status === 'active' ? t('Active, with no end date') : t('Not now')
  return status === 'active' ? t('Until {time} UTC, {left} left', { time: moment(at, now), left: span(at - now) }) : t('From {time} UTC, in {left}', { time: moment(at, now), left: span(at - now) })
}

/** The whole time it is valid, from item B to item C. */
export const periodOf = ({ from, to, estimated }: NotamView['notam'], now: number) => t('From {from} to {to}', { from: from === null ? '?' : moment(from, now), to: to === null ? t('no end date') : estimated ? t('{time} (estimated)', { time: moment(to, now) }) : moment(to, now) })

/** How things look on the map, and how the list says how many there are. */
export type Paint = 'x' | 'block' | 'crane' | 'machine' | 'crew' | 'dug'
const PAINTS: [Exclude<Paint, 'machine'>, ObjectKind[]][] = [
  ['x', ['runway-x']], ['block', ['barrier', 'barricade', 'concrete-barrier', 'fence', 'cone', 'traffic-drum', 'red-cone', 'red-flag']], ['crane', ['crane', 'tower-crane']],
  ['crew', ['workers', 'workers-survey', 'workers-kneel', 'workers-rake', 'workers-guide', 'workers-talk', 'workers-walk']],
  ['dug', ['cracks', 'pit', 'pothole', 'patch', 'milled-strip', 'fresh-asphalt', 'new-slab', 'trench', 'cable-cut', 'white-line', 'yellow-line']],
]
/** What is in no other group is a machine, or its material. */
export const paintOf = (kind: ObjectKind): Paint => PAINTS.find(([, kinds]) => kinds.includes(kind))?.[0] ?? 'machine'
const SAY: [Paint, (n: number) => string][] = [
  ['x', (n) => (n === 1 ? t('1 lighted X') : t('{n} lighted Xs', { n }))],
  ['block', (n) => (n === 1 ? t('1 barrier or cone') : t('{n} barriers and cones', { n }))],
  ['crane', (n) => (n === 1 ? t('1 crane') : t('{n} cranes', { n }))],
  ['machine', (n) => (n === 1 ? t('1 machine or item') : t('{n} machines and items', { n }))],
  ['crew', (n) => (n === 1 ? t('1 crew') : t('{n} crews', { n }))],
  ['dug', (n) => (n === 1 ? t('1 pavement repair') : t('{n} pavement repairs', { n }))],
]

/** What a notice put at the airport: '2 lighted Xs', '30 barriers and cones', '9 machines and items'. */
export function countsOf(placed: NotamView['placed']): { paint: Paint; text: string }[] {
  const sums: Partial<Record<Paint, number>> = {}
  for (const kind of Object.keys(placed) as ObjectKind[]) sums[paintOf(kind)] = (sums[paintOf(kind)] ?? 0) + placed[kind]!
  return SAY.flatMap(([paint, say]) => (sums[paint] ? [{ paint, text: say(sums[paint]) }] : []))
}

const why = ({ what, name }: Problem): string => ({
  'no-runway': () => t('This scenery has no runway {name}.', { name: name || '?' }),
  'no-taxiway': () => t('This scenery has no taxiway {name}.', { name }),
  'unknown-stretch': () => (name && name !== '?' ? t('Only a part of {name} is closed, and it is not clear which.', { name }) : t('Something is closed, but it is not clear what, so nothing was placed.')),
  'open-runway': () => t('Some objects were left out to keep runway {name} free.', { name }),
  'no-stand': () => t('This scenery has no stand {name}.', { name }),
  'which-apron': () => t('The simulator does not say which apron is which, so nothing was placed.'),
  'still-open': () => t('Something is reported on the pavement, but it is still in use, so nothing was placed.'),
  'only-for-some': () => t('Closed only for some aircraft or operations.'),
  'too-many': () => t('Some objects were left out: the limit is {name}.', { name }),
  'no-place': () => (name === 'crane' ? t('There is a crane, but the notice does not give its exact position.')
    : name === 'blocked' ? t('Something is in the way, but the notice does not give its exact position.') : t('There are works, but the notice does not give their exact position.')),
  'too-far': () => t('The position given is too far from the airport.'),
  'in-the-way': () => t('There is no room beside a runway or taxiway in use, so nothing was placed there.'),
  repeated: () => t('Another notice already closes this.'),
  'stays-lit': () => t('These lights belong to the scenery, so they stay on in the simulator.'),
})[what]()

const OFF: Record<Group, () => string> = {
  runways: () => t('Closed runways are turned off in Settings.'), taxiways: () => t('Closed taxiways and stands are turned off in Settings.'),
  works: () => t('Works are turned off in Settings.'), cranes: () => t('Cranes are turned off in Settings.'),
}

/** Why something in the notice is not there, or not all of it. */
export const notesOf = (view: NotamView): string[] => [...new Set([...(view.shown ? view.off.map((g) => OFF[g]()) : []), ...view.problems.map(why)])]

/** Whether the list shows it up front: it is at the airport now, or it will be. The others go under "the rest". */
export function groupOf(view: NotamView): 'now' | 'later' | 'rest' {
  if (!view.closures.length && !view.sites.length) return 'rest'
  return view.status === 'active' || view.early ? 'now' : view.status === 'later' ? 'later' : 'rest'
}
