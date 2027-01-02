// When the sun rises and sets at a place, for the notices that say "SR-SS". The usual sunrise equation: it is right to less than a minute where people fly, which is how they are published.
import type { Point } from '../types.ts'

/** SR and SS are sunrise and sunset. BCMT and ECET are the beginning and the end of civil twilight, with the sun 6 degrees below the horizon. */
export type SunEvent = 'SR' | 'SS' | 'BCMT' | 'ECET'

const DAY = 86_400_000, RAD = Math.PI / 180
/** Noon of 1 January 2000, UTC. */
const J2000 = Date.UTC(2000, 0, 1, 12)
/** How high the centre of the sun is, in degrees: its upper edge on the horizon, bent by the air. */
const HEIGHT: Record<SunEvent, number> = { SR: -0.833, SS: -0.833, BCMT: -6, ECET: -6 }
const sin = (deg: number) => Math.sin(deg * RAD), cos = (deg: number) => Math.cos(deg * RAD)

/** The event of the n-th solar day since 2000 at this place. When there is none, whether the sun stays above that height or below it. */
function onDay(event: SunEvent, { lat, lon }: Point, n: number): number | 'above' | 'below' {
  const early = event === 'SR' || event === 'BCMT'
  let t = n - lon / 360
  // The sun moves a little between noon and the event, so the second time it is where it really was.
  for (let again = 0; ; again++) {
    const anomaly = 357.5291 + 0.98560028 * t, centre = 1.9148 * sin(anomaly) + 0.02 * sin(2 * anomaly) + 0.0003 * sin(3 * anomaly), longitude = anomaly + centre + 282.9374 + 0.0000471 * t
    const noon = n - lon / 360 + 0.0053 * sin(anomaly) - 0.0069 * sin(2 * longitude)
    const up = sin(longitude) * sin(23.4393), angle = (sin(HEIGHT[event]) - sin(lat) * up) / (cos(lat) * Math.sqrt(1 - up * up))
    if (angle < -1) return 'above'
    if (angle > 1) return 'below'
    t = noon + ((early ? -1 : 1) * Math.acos(angle)) / RAD / 360
    if (again === 2) return J2000 + t * DAY
  }
}

/** The first time of the event at or after `from`, in the next two days. 'above' or 'below' where the sun does not get there. */
export function nextSun(event: SunEvent, at: Point, from: number): number | 'above' | 'below' {
  const first = Math.floor((from - J2000) / DAY + at.lon / 360) - 1
  let none: 'above' | 'below' = 'below'
  for (let n = first; n < first + 5; n++) {
    const t = onDay(event, at, n)
    if (typeof t !== 'number') none = t
    else if (t >= from) return t - from < 2 * DAY ? t : none
  }
  return none
}
