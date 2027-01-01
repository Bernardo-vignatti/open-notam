import type { Closure, Notam, NotamView, Stage } from '../types.ts'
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

/** How far the works of a notice are, from its dates alone. By whole days, so that everybody who flies on one day sees the same. */
export function stageAt({ from, to }: Notam, now: number): Stage {
  // With no dates, or when it is over in a day or two, there is always work to see.
  if (from === null || to === null) return 2
  const day = (t: number) => Math.floor(t / DAY), days = day(to) - day(from) + 1
  if (days < 3) return 2
  const done = (day(now) - day(from) + 0.5) / days
  return done < 0.15 ? 1 : done < 0.5 ? 2 : done < 0.8 ? 3 : 4
}
