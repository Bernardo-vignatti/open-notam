import type { Closure, Notam, NotamView, Point, Stage } from '../types.ts'
import { hoursInText } from './closures.ts'
import { covers, parseSchedule, spans } from './schedule.ts'

/** `place`: where the sun rises and sets, for the notices that depend on it. */
export function statusAt(notam: Notam, now: number, place?: Point): NotamView['status'] {
  // An end that is only a guess does not end it: somebody has to say that it is over.
  if (notam.to !== null && !notam.estimated && now > notam.to) return 'over'
  const inText = notam.schedule ? null : hoursInText(notam.text)
  const rules = parseSchedule(notam.schedule || inText?.schedule || '')
  if (!rules) return 'unclear'
  if (notam.from !== null && now < notam.from) return 'later'
  const covered = covers(rules, now, place)
  if (covered === null) return 'unclear'
  return (inText?.when === 'except' ? !covered : covered) ? 'active' : 'later'
}

const DAY = 86_400_000, HOUR = 3_600_000

/** Whether it is in force at some other hour of today: within half a day of now, so that today is the same everywhere. */
export const todayAt = (notam: Notam, now: number, place?: Point) => Array.from({ length: 49 }, (_, i) => now + (i - 24) * HOUR / 2).some((t) => statusAt(notam, t, place) === 'active')

/** When the status of a notice changes next. Null when it does not in the next ten days. */
export function changesAt(notam: Notam, now: number, place?: Point): number | null {
  const { from, to, estimated, schedule, text } = notam, status = statusAt(notam, now, place)
  if (status === 'over' || status === 'unclear') return null
  const rules = parseSchedule(schedule || hoursInText(text)?.schedule || '') ?? [], midnight = Math.floor(now / DAY) * DAY
  const edges = rules.length ? Array.from({ length: 12 }, (_, day) => spans(rules, midnight + (day - 1) * DAY, place) ?? []).flat(2) : []
  // It is still active at the last moment, and no longer after it.
  return [...edges, ...(from === null ? [] : [from]), ...(to === null || estimated ? [] : [to + 1])].sort((a, b) => a - b).find((t) => t > now && statusAt(notam, t, place) !== status) ?? null
}

/** How long it stays closed at a time: some hours, some days, or for so long that it may as well be permanent. */
export function lasts({ from, to, schedule, text }: Notam): Closure['lasts'] {
  const inText = schedule ? null : hoursInText(text)
  const rules = inText?.when === 'except' ? [] : parseSchedule(schedule || inText?.schedule || '')
  if (rules?.some((r) => r.times.some(([a, b]) => typeof a !== 'number' || typeof b !== 'number' || a > 0 || b < 1439))) return 'hours'
  if (from === null) return 'days'
  if (to === null) return 'months'
  return to - from <= DAY ? 'hours' : to - from > 30 * DAY ? 'months' : 'days'
}

/** How far the works of a notice are, from its dates alone. By whole days, so that everybody who flies on one day sees the same. */
export function stageAt({ from, to }: Notam, now: number): Stage {
  // With no dates, or when it is over in a day or two, there is always work to see.
  if (from === null || to === null) return 2
  const day = (t: number) => Math.floor(t / DAY), days = day(to) - day(from) + 1
  if (days < 3) return 2
  const done = (day(now) - day(from) + 0.5) / days
  return done < 0.15 ? 1 : done < 0.5 ? 2 : done < 0.8 ? 3 : 4
}
