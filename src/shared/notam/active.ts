import type { Notam, NotamView } from '../types.ts'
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
