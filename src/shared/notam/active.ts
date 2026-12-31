import type { Closure, Notam, NotamView } from '../types.ts'
import { hoursInText } from './closures.ts'
import { covers, parseSchedule } from './schedule.ts'

export function statusAt(notam: Notam, now: number): NotamView['status'] {
  if (notam.to !== null && now > notam.to) return 'over'
  const inText = notam.schedule ? null : hoursInText(notam.text)
  const rules = parseSchedule(notam.schedule || inText?.schedule || '')
  if (!rules) return 'unclear'
  if (notam.from !== null && now < notam.from) return 'later'
  const covered = covers(rules, now)
  return (inText?.when === 'except' ? !covered : covered) ? 'active' : 'later'
}

const DAY = 86_400_000

/** How long it stays closed at a time: some hours, some days, or for so long that it may as well be permanent. */
export function lasts({ from, to, schedule, text }: Notam): Closure['lasts'] {
  const inText = schedule ? null : hoursInText(text)
  const rules = inText?.when === 'except' ? [] : parseSchedule(schedule || inText?.schedule || '')
  if (rules?.some((r) => r.times.some(([a, b]) => a > 0 || b < 1439))) return 'hours'
  if (from === null) return 'days'
  if (to === null) return 'months'
  return to - from <= DAY ? 'hours' : to - from > 30 * DAY ? 'months' : 'days'
}
