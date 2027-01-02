// Lights that a notice says are out of service. They belong to the scenery and nothing can turn them off there, but whoever flies wants to know.
import type { Site } from '../types.ts'
import { placeIn } from './beside.ts'
import { readClosures } from './closures.ts'
import { normalize } from './words.ts'

const LAMP = '(?:LGTS?|LGTG|LIGHTS?|LIGHTING|LUZES|LUCES|ILUMINACAO|ILUMINACION|BALIZAMENTO|BALIZAMIENTO)'
const KINDS: [NonNullable<Site['lamps']>, RegExp][] = [
  ['papi', /\b(?:A?PAPI|[ATV]*-?VASIS?)\b/],
  ['approach', new RegExp(`\\b(?:(?:HI|MI|LI|SI|S)?ALSF?(?:-?\\d)?|MALS[RF]?|SSAL[RFS]?|ODALS|(?:APCH|APP|APPROACH) ${LAMP}|${LAMP} (?:DE |DA )?(?:APROXIMACAO|APROXIMACION|APCH|APROX))\\b`)],
  ['others', new RegExp(`\\b(?:${LAMP}|REILS?|RTILS?|RCLL|[HML]IRL|[HM]ITL|TDZL|STOP ?BARS?|BARRAS? DE PARADA|RGL)\\b`)],
]
/** Out of service, in the words that only lights have: in American notices, taken away for a time, or only some of them lit. */
const OFF = / (?:NAVBL|OTS|INOP|WITHDRAWN|(?:LIMITED|LTD|REDUCED|SHORTENED) TO)\b/
/** These are not on a runway or a taxiway. */
const ELSEWHERE = new RegExp(`\\b(?:OBST\\w*|CRANE|TOWER|TORRE|ANTENNA|ANTENA|MAST|BUILDING|WIND ?(?:SOCK|CONE)|BIRUTA|WDI|FLOOD|APN|AD)(?: \\w+){0,2} ${LAMP}\\b|\\b${LAMP} (?:OF |DE |DA |DO |ON |DEL )(?:THE )?(?:OBST|CRANE|TOWER|TORRE|ANTEN|MAST|BUILDING|WIND|BIRUTA)|\\bFLOOD ?LIGHT`)

export function readLights(text: string): Site[] {
  if (readClosures(text).length) return []
  for (const t of normalize(text).split(/ (?:RMKS?|REMARKS?|OBS) /)[0].split(/\.(?=\s|$)|;/)) {
    const before = OFF.test(t) ? t.split(OFF)[0] : '', found = KINDS.find(([, words]) => words.test(before)), of = placeIn(t)
    if (found && of && !ELSEWHERE.test(before)) return [{ kind: 'lights', at: null, lamps: found[0], beside: { of } }]
  }
  return []
}
