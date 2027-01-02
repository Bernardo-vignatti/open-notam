// Works, cranes and things in the way: what a notice says about them, and what stands there.
import type { Crew, Job, ObjectKind, Point, Reference, Site } from '../types.ts'
import { MOWS, readBeside } from './beside.ts'
import { readClosures } from './closures.ts'
import { scaleOf } from './acts.ts'
import { isSpanish, normalize } from './words.ts'

const WORKS = /\b(?:WIP|WORKS? IN PROGRESS|OBRAS?|CONSTRUCTION|CONSTRUCAO|CONSTRUCCION|TRABAJOS? EN (?:PROGRESO|EJECUCION|CURSO|PROCESO)|CONST(?: DE)? ZANJAS?)\b/
/** Reasons that bring machines to a closed pavement. A hole or an inspection does not. */
const REPAIRS = /\b(?:CONST|MAINT|MNT|MAINTENANCE|MANUTENCAO|REPAIRS?|REPAROS?|RESURFACING|REPAVING|PAVING|OVERLAY|MILLING|PATCHING|REHABILITATION|DRAINAGE|TRENCHING|EXCAVATIONS?|RECAPEAMENTO|FRESAGEM|DRENAGEM|ESCAVACAO|TAPA[- ]BURACOS?|PAVIMENTACAO|REFORMA|WORKS|SLABS? REPLACEMENT|REPLACEMENT OF (?:CONCRETE )?SLABS?|CONCRETING|CONCRETAGEM|(?:SUBSTITUICAO|TROCA|RECUPERACAO) (?:DE|DAS) PLACAS?(?! DE SINALIZACAO)|TRABAJOS?|MANTENIMIENTO|REPARACION(?:ES)?|REPAVIMENTACION|PAVIMENTACION|RECARPETEO|REENCARPETADO|RECAPADO|FRESADO|BACHEO|REHABILITACION|REMODELACION|EXCAVACION(?:ES)?|DRENAJES?|ZANJ(?:AS?|EO)|HORMIGONADO|TENDIDO DE CABLES?|(?:CAMBIO|REEMPLAZO|RECAMBIO|SUSTITUCION|REPOSICION) DE LOSAS?)\b/
const CRANE = /\b(?:CRANES?|GUINDASTES?|GRUAS?)\b/
const TOWER = /\b(?:TOWER CRANES?|(?:FIXED|STATIC|HAMMERHEAD) (?:TOWER )?CRANES?|(?:TORRE )?GRUAS?|GUINDASTES? (?:DE |TIPO )?(?:TORRES?|GRUAS?)|GUINDASTES? FIXOS?)\b/
const MOBILE = /\b(?:(?:MOBILE|CRAWLER|TRUCK|LORRY|TELESCOPIC)(?: MOUNTED)? CRANES?|(?:GUINDASTES?|GRUAS?) (?:MOVE(?:L|IS)|MOVILE?S?|TELESCOPIC[AO]S?|SOBRE (?:RODAS|ESTEIRAS|CAMINHAO)))\b/
/** No lorry has a boom like this one. Metres. */
const TALL = 50
/** Metres above the ground, when the notice says it. A height above the sea is something else. */
function heightIn(t: string): number | null {
  const m = /\b(?:HGT|HEIGHT|ALTURA)(?: (?:MAX|MAXIMA|OF|DE|IS))*[ :]*(\d{1,4})(?:[.,]\d+)? ?(M|MTS?|METROS|METRES|METERS|FT|FEET|PES)\b(?! ?A?MSL)/.exec(t) ?? /(?:^|[^\d.,])(\d{1,4})(?:[.,]\d+)? ?(M|MTS?|METROS|METRES|METERS|FT|FEET|PES) ?(?:AGL|HGT|HIGH|DE ALTURA)\b/.exec(t)
  return m && Number(m[1]) * (/^(?:F|P)/.test(m[2]) ? 0.3048 : 1)
}
/** Whether it is a tower crane: what the notice calls it, or else how tall it is. "Grúa" is any crane in Spanish. */
const towerIn = (t: string): { tower?: boolean; height?: number } => ({ ...(heightIn(t) && { height: Math.round(heightIn(t)!) }), ...kindIn(t) })
const kindIn = (t: string): { tower?: boolean } => (MOBILE.test(t) ? { tower: false } : (TOWER.test(t) && !(/\bGRUAS?\b/.test(t) && !/\b(?:TORRE|TOWER)\b/.test(t) && (isSpanish(t) || /\b(?:EN|DEL|EL|LA|AL|CENTRADO|COSTADO)\b/.test(t)))) || (heightIn(t) ?? 0) > TALL ? { tower: true } : {})
const GONE = /\b(?:REMOVED|WITHDRAWN|DISMANTLED|COMPLETED|CONCLUID[AO]S?|RETIRAD[AO]S?|REMOVID[AO]S?|DESMONTAD[AO]S?|FINALIZAD[AO]S?|TERMINAD[AO]S?)\b/
const plain = (text: string) => text.toUpperCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '')

const has = (...words: string[]) => new RegExp(`\\b(?:${words.join('|')})\\b`)
const LAMPS = '(?:LGTS?|LIGHTS?|LIGHTING|AGL|BALIZAMENTO|LUZES|LUMINARIAS|LUCES|ILUMINACION|BALIZAMIENTO)', DOING = '(?:WORKS?|WIP|MAINT|MAINTENANCE|MANUTENCAO|REPAIRS?|REPAROS?|REPLACEMENT|INSTALLATION|INSTALACAO|UPGRADE|SUBSTITUICAO|TROCA|OBRAS?|TRABAJOS?|MANTENIMIENTO|REPARACION(?:ES)?|INSTALACION|REEMPLAZO|CAMBIO|RECAMBIO|SUSTITUCION)'
const WORN = '(?! (?:DEFICIENTE|DEGRADAD|DESGASTAD|APAGAD|BORRAD|DESVANECID|INEXISTENTE|INVISIVE|POCO VISIBLE|EN MAL|EM MAS)\\w*)'
/** Somebody paints it, or cleans it. Not that it is marked, painted or dirty. */
const PAINTS = has('(?:RE-?)?PAINTING', 'RE-?MARKING', `(?:RE)?PINTURA${WORN}`, `DEMARCAC(?:AO|ION)${WORN}`, 'REPINTADO', 'PINTADO')
const CLEANS = has('SWEEP(?:ING)?', 'CLEANING', 'CLEAN ?-?UP', 'RUBBER (?:DEPOSITS? )?REMOVAL', 'REMOVAL OF (?:THE )?RUBBER', 'DE-?RUBBERI[SZ](?:ING|ATION)', 'FOD', 'VARREDURA', 'VARRICAO', 'LIMPEZA', 'DESEMBORRACHAMENTO', '(?:REMOCAO|RETIRADA) D[EA] BORRACHA', 'BARRIDO', 'LIMPIEZA', '(?:REMOCION|ELIMINACION|RETIRO|LIMPIEZA) DEL? (?:CAUCHO|HULE)', 'DESCAUCHADO', 'DESHULE')
const JOBS: [Job, RegExp][] = [
  ['mowing', MOWS],
  // Not the barriers and blocks of concrete around it.
  ['slab', has('SLABS?', 'PCC', 'RIGID PAVEMENT', 'CONCRETING', 'CONCRETE (?:PAVEMENT|PAVING|REPAIRS?|REPLACEMENT|REHABILITATION|WORKS?|POUR(?:ING)?)', 'CONCRETAGEM', 'PAVIMENTO (?:RIGIDO|DE CONCRETO)', 'PLACAS? DE CONCRETO', '(?:SUBSTITUICAO|TROCA|RECUPERACAO|REPAROS?) (?:DE|DAS|NAS) PLACAS?(?! DE SINALIZACAO)', 'LOSAS?', 'HORMIGON(?:ADO)?', 'PAVIMENTO (?:DE HORMIGON|DE CONCRETO HIDRAULICO)')],
  ['resurfacing', has('RESURFACING', 'REPAVING', 'PAVING', 'OVERLAY', 'MILLING', 'ASPHALT(?:ING)?', 'RECAPEAMENTO', 'FRESAGEM', 'PAVIMENTACAO', 'REPAVIMENTACAO', 'ASFALT\\w+', '(?:RE)?PAVIMENTACION', 'RECARPETEO', 'REENCARPETADO', 'RECAPADO', 'FRESADO')],
  ['trench', has('DRAINAGE', 'TRENCH(?:ES|ING)?', 'EXCAVATIONS?', 'PIPES?', 'PIPELINE', 'DUCTS?', 'CABLE (?:LAYING|WORKS?|INSTALLATION)', 'DRENAGEM', 'VALAS?', 'ESCAVACAO', 'ESCAVACOES', 'TUBULACAO', '(?:LANCAMENTO|PASSAGEM) DE CABOS?', 'DRENAJES?', 'ZANJ(?:AS?|EO)', 'EXCAVACION(?:ES)?', 'TUBERIAS?', 'CANALIZACION(?:ES)?', '(?:TENDIDO|INSTALACION) DE CABLES?')],
  // Not "marked and lighted": the lamps have to be what people work on.
  ['lights', new RegExp(`\\b(?:${LAMPS} (?:SYSTEM )?${DOING}|${DOING}(?: (?:OF|ON|TO|DE|DEL|DO|DA|DAS|DOS|NO|NAS|EN|LA|LAS|LOS|EL|THE|RWY|TWY|EDGE|CENTRE ?LINE|CENTERLINE|CL|TDZ|APCH|SISTEMA))* ${LAMPS})\\b`)],
  ['repair', has('POT ?HOLES?', 'HOLES?', 'PATCHING', 'CRACKS?', '(?:PAVEMENT|SURFACE) REPAIRS?', 'BURACOS?', 'TAPA[- ]BURACOS?', 'REMENDOS?', 'TRINCAS?', 'REPAROS? (?:NO|DO|DE) (?:PAVIMENTO|PISO)', 'BACHES?', 'BACHEO', 'GRIETAS?', 'FISURAS?', 'REPARACION(?:ES)? (?:DEL?|EN)(?: EL| LA)? (?:PAVIMENTO|SUPERFICIE|CARPETA)')],
  // These come last: whatever else is done there needs more than a brush.
  ['painting', new RegExp(`${PAINTS.source}|${has('(?:RE)?PAINT(?:ED|S)?', 'MARKINGS? (?:WORKS?|WIP|MAINT|MAINTENANCE|REPAIRS?|RENEWAL|REFRESH(?:MENT|ING)?)', '(?:MAINTENANCE|REPAIRS?|RENEWAL|REFRESH(?:MENT|ING)?|APPLICATION) OF (?:THE )?(?:\\w+ ){0,2}MARKINGS?', 'SINALIZACAO HORIZONTAL', 'SENALIZACION HORIZONTAL', 'SENAL(?:ES|AMIENTO) HORIZONTAL(?:ES)?').source}`)],
  ['cleaning', CLEANS],
]
/** What people are doing there. */
const jobIn = (text: string): Job => JOBS.find(([, words]) => words.test(text))?.[0] ?? 'general'

const hasWorks = (text: string) => { const t = plain(text); return (WORKS.test(t) || REPAIRS.test(t) || PAINTS.test(t) || CLEANS.test(t)) && !GONE.test(t) }
/** The grass is not on the pavement: who cuts it has a place of their own (readSites). */
export const worksIn = (text: string): Job | null => { const job = hasWorks(text) ? jobIn(plain(text)) : null; return job === 'mowing' ? null : job }

/** Positions to the second: 232614S0462830W, 23 26 14.5S 046 28 30W, S232614 W0462830. To the minute is a kilometre off, and is left out. */
export function readPositions(text: string): Point[] {
  const number = (digits: string) => `(\\d{${digits}})[ °º]?([0-5]\\d)[ '’′]?([0-5]\\d(?:[.,]\\d+)?)["”″'’]*`
  const forms: [RegExp, number[]][] = [
    [new RegExp(`(?:^|[^\\d.])${number('2')} ?([NS])[ ,/-]*${number('3')} ?([EW])\\b`, 'g'), [1, 2, 3, 4, 5, 6, 7, 8]],
    [new RegExp(`\\b([NS]) ?${number('2')}[ ,/-]*([EW]) ?${number('3')}(?!\\d)`, 'g'), [2, 3, 4, 1, 6, 7, 8, 5]],
  ]
  const found: Point[] = []
  for (const [form, [a, b, c, ns, d, e, f, ew]] of forms) {
    for (const m of plain(text).matchAll(form)) {
      const angle = (i: number, j: number, k: number) => Number(m[i]) + Number(m[j]) / 60 + Number(m[k].replace(',', '.')) / 3600
      const at = { lat: angle(a, b, c) * (m[ns] === 'S' ? -1 : 1), lon: angle(d, e, f) * (m[ew] === 'W' ? -1 : 1) }
      if (Math.abs(at.lat) <= 90 && Math.abs(at.lon) <= 180) found.push(at)
    }
  }
  return found
}

const MACHINE = '(?:ACFT|AIRCRAFT|AEROPLANE|AIRPLANE|HELICOPTER|VEHICLE|AERONAVES?|AVIAO|AVION|HELICOPTERO|VEICULO|VEHICULO)'
/** An aircraft that cannot leave by itself. */
const STRANDED = new RegExp(`\\b(?:(?:DISABLED|STRANDED|STUCK|IMMOBILI[SZ]ED|CRASHED|DAMAGED|BROKEN DOWN) ${MACHINE}|${MACHINE} (?:IS |ESTA |SE ENCUENTRA )?(?:DISABLED|STRANDED|STUCK|IMMOBILI[SZ]ED|CRASHED|BROKEN DOWN|ACIDENTAD[AO]|AVARIAD[AO]|DANIFICAD[AO]|INOPERANTE|IMOBILIZAD[AO]|ATOLAD[AO]|ENGUICAD[AO]|SINISTRAD[AO]|EM PANE|AVERIAD[AO]|ACCIDENTAD[AO]|INMOVILIZAD[AO]|INOPERATIV[AO]|VARAD[AO]|DESCOMPUEST[AO]|EN PANNE)|${MACHINE} (?:PARKED|STOPPED|PARAD[AO]|ESTACIONAD[AO]|DETENID[AO]) (?:ON|NA|NO|EN) (?:THE |LA |EL )?(?:TWY|TAXIWAY|RWY|RUNWAY|PISTA|CALLE|RODAJE))\\b`)
/** Small things on the pavement. An obstacle beside the airport is a mast or a building, and does not count. */
const HAZARD = /\b(?:POT ?HOLES?|HOLES?|SINK ?HOLES?|BURACOS?|CRATERAS?|DEBRIS|DETRITOS|STANDING WATER|FLOOD(?:ED|ING)|ALAGAD[AO]S?|ALAGAMENTO|POCAS? D(?:E |['’])?AGUA|(?:OIL|FUEL|HYDRAULIC FLUID) SPILL(?:AGE)?|(?:DERRAMAMENTO|VAZAMENTO) DE \w+|(?:OBST|OBSTACLES?|OBSTACULOS?|OBJECTS?|OBJETOS?) (?:ON|NA|NO|EN) (?:THE |LA |EL )?(?:TWY|TAXIWAY|RWY|RUNWAY|PISTA|APN|APRON|PATIO|CALLE|RODAJE|PLATAFORMA)|AFUNDAMENTOS?|BACHES?|POZOS?|HUNDIMIENTOS?|SOCAVON(?:ES)?|ESCOMBROS|INUNDAD[AO]S?|ANEGAD[AO]S?|CHARCOS?|AGUA (?:ACUMULADA|ESTANCADA)|DERRAME DE \w+)\b/
const HOLE = /\b(?:(?:POT|SINK)? ?HOLES?|BURACOS?|CRATERAS?|BACHES?|POZOS?|SOCAVON(?:ES)?)\b/
/** What the firefighters stay for. */
const FIRE = /\b(?:CRASH(?:ED)?|ON FIRE|FIRE|BURN(?:T|ED|ING)?|INCENDI\w+|FOGO|ACIDENTAD[AO]|ACCIDENTAD[AO]|SINISTRAD[AO]|SINIESTRAD[AO]|(?:OIL|FUEL|HYDRAULIC FLUID) SPILL(?:AGE)?|(?:DERRAMAMENTO|VAZAMENTO|DERRAME) DE (?:COMBUSTIVE(?:L|IS)|COMBUSTIBLES?|QUEROSENE|OLEO|ACEITE|FLUIDO))\b/
const BLOCKS = /\b(?:BLOCK(?:ED|ING|S)|BLKD|OBSTRUCTING|BLOQUEAD[AO]S?|BLOQUEANDO|OBSTRUID[AO]S?|OBSTRUINDO|OBSTRUYENDO)\b/

/** Where two of them meet: "INT TWY A AND TWY B", "TWY A AT INT RWY 10/28", "TWY A ABM TWY C". */
function readMeeting(text: string): [Reference, Reference] | undefined {
  const RWY = '(\\d{2}[LRC]?(?:/\\d{2}[LRC]?)?)', TWY = '([A-Z]{1,2}\\d{0,2})', place = `(?:RWY ${RWY}|TWY ${TWY})(?![A-Z\\d])`, end = '(?![\\w/])'
  const crossing = '(?:INT|INTXN|INTERSECTION|JUNCTION|CRUZAMENTO|INTERSEC?CAO|JUNCAO)', link = '(?: (?:OF|WITH|COM|DAS?|DOS?|DE|AS?|O|THE|BTN))*'
  const t = normalize(text)
  const m = new RegExp(` ${crossing}${link} ${place}(?: ?/ ?| (?:AND|WITH|COM|E|X)${link} )(?:RWY ${RWY}|(?:TWY )?${TWY})${end}`).exec(t)
    ?? new RegExp(` ${place}(?:(?!RWY|TWY)[^.;]){0,60}? (?:${crossing}|ABM|ABEAM|AT|ALTURA)${link} ${place}${end}`).exec(t)
  if (!m) return undefined
  const one = (rwy?: string, twy?: string): Reference => (rwy ? { kind: 'runway', name: rwy } : { kind: 'taxiway', name: twy! })
  return [one(m[1], m[2]), one(m[3], m[4])]
}

/** Something in the way. Where people already work on it, the work site shows it. */
function readBlocked(text: string): Site[] {
  const t = plain(text), wide = STRANDED.test(t)
  if (GONE.test(t) || hasWorks(text) || (!wide && !HAZARD.test(t))) return []
  const places = readPositions(t), meets = readMeeting(text), stand = / (?:ON|AT|IN|NO|NA|EM) (?:THE )?STAND ([A-Z]{0,2}\d{1,3}[A-Z]?)(?!\w)/.exec(normalize(text))?.[1]
  const more = { ...(wide && { wide }), ...(BLOCKS.test(t) && { shut: true }), ...(FIRE.test(t) && { fire: true }), ...(!wide && HOLE.test(t) && { hole: true }) }
  if (places.length) return [{ kind: 'blocked', at: middleOf(places), ...more }]
  // The cones at a closed stand already say it.
  if (!meets && !stand && readClosures(text).some((c) => c.kind === 'stand')) return []
  return [{ kind: 'blocked', at: null, ...(meets ? { meets } : stand && { stand }), ...more }]
}

const middleOf = (places: Point[]): Point => {
  const mean = (of: (p: Point) => number) => places.reduce((sum, p) => sum + of(p), 0) / places.length
  return { lat: mean((p) => p.lat), lon: mean((p) => p.lon) }
}

/** Cranes, works that close nothing, and things in the way. A place the notice does not give is null. */
export function readSites(text: string): Site[] {
  const t = plain(text), mows = MOWS.test(t), closed = readClosures(text), works = WORKS.test(t) && !closed.length, kind = CRANE.test(t) ? 'crane' : works || mows ? 'works' : null
  if (GONE.test(t)) return []
  // "Works south of taxiway B. Cranes operating": nobody knows where the cranes are, but the works are somewhere.
  if (kind === 'crane' && works && !readPositions(t).length) {
    const rest = text.split(/\.(?=\s|$)|;/).filter((s) => !CRANE.test(plain(s))).join('. '), [site] = WORKS.test(plain(rest)) ? readSites(rest) : []
    if (site?.beside) return [site]
  }
  if (kind !== 'crane' && (mows || !closed.length) && !readPositions(t).length) {
    // What is closed for it is also where it is.
    const [shut] = closed.filter((c) => c.kind === 'runway' || c.kind === 'taxiway'), of = mows && shut ? { kind: shut.kind as 'runway' | 'taxiway', name: shut.name } : undefined
    const beside = of ? { of } : readBeside(text, mows ? 'mowing' : works ? 'works' : hasWorks(text) ? 'repairs' : null)
    if (beside) return [{ kind: 'works', at: null, job: jobIn(t), beside }]
  }
  if (!kind) return readBlocked(text)
  const places = readPositions(t)
  const job = kind === 'works' ? { job: jobIn(t) } : towerIn(t)
  if (!places.length) return [{ kind, at: null, ...job }]
  // The corners of an area are not one crane each.
  if (/\b(?:AREA|BOUNDED|POLYGON|POLIGONO|DELIMITAD[AO]|LIMITAD[AO])\b/.test(t) || kind === 'works') return [{ kind, at: middleOf(places), ...job }]
  return places.map((at) => ({ kind, at, ...job }))
}

/** Metres each model takes ahead of its origin, behind it, and to each side. Measured on the models. */
export const SIZE: Record<ObjectKind | Crew, { front: number; back: number; side: number }> = {
  'runway-x': { front: 1.25, back: 3.2, side: 2.6 }, barrier: { front: 0.45, back: 0.45, side: 1.55 }, cone: { front: 0.25, back: 0.25, side: 0.25 }, fence: { front: 0.4, back: 0.4, side: 1.8 },
  excavator: { front: 5.9, back: 2.85, side: 1.7 }, roller: { front: 2.55, back: 2.85, side: 1.25 }, 'dump-truck': { front: 3.9, back: 4.4, side: 1.6 }, 'tipping-truck': { front: 3.9, back: 4.4, side: 1.6 }, crane: { front: 12.4, back: 5.7, side: 3.6 },
  // On the ground. Its jib goes over everything.
  'tower-crane': { front: 2.8, back: 2.8, side: 2.8 },
  'light-tower': { front: 1.25, back: 2.75, side: 1.6 }, pickup: { front: 2.85, back: 2.85, side: 1.15 }, workers: { front: 0.75, back: 0.5, side: 1.1 },
  'workers-survey': { front: 0.95, back: 0.7, side: 1.1 }, 'workers-kneel': { front: 0.85, back: 0.8, side: 1 }, 'workers-rake': { front: 1.4, back: 0.75, side: 1.1 }, 'workers-guide': { front: 0.6, back: 0.25, side: 0.55 },
  'workers-talk': { front: 0.65, back: 0.55, side: 1 }, 'workers-walk': { front: 0.65, back: 0.6, side: 0.5 },
  van: { front: 2.8, back: 3, side: 1.3 }, 'wheel-loader': { front: 4.4, back: 3.45, side: 1.4 }, 'soil-heap': { front: 2.6, back: 2.8, side: 3.4 }, 'gravel-heap': { front: 2.7, back: 2.7, side: 3 },
  'traffic-drum': { front: 0.4, back: 0.4, side: 0.4 }, 'red-cone': { front: 0.25, back: 0.25, side: 0.25 }, 'red-flag': { front: 0.3, back: 0.65, side: 0.4 }, 'marker-board': { front: 0.4, back: 0.4, side: 0.8 }, 'striped-barrier': { front: 0.3, back: 0.3, side: 1.55 }, 'white-cone': { front: 0.4, back: 0.4, side: 0.4 }, 'lit-cone': { front: 0.2, back: 0.2, side: 0.2 }, 'a-barricade': { front: 0.4, back: 0.4, side: 1.3 }, 'concrete-barrier': { front: 0.3, back: 0.3, side: 1.6 }, pipes: { front: 1.25, back: 1.25, side: 1 }, pallets: { front: 0.45, back: 0.5, side: 1.35 },
  container: { front: 3.15, back: 3.05, side: 1.35 }, 'portable-toilet': { front: 0.65, back: 0.65, side: 0.6 }, 'cable-drum': { front: 1.25, back: 0.75, side: 0.5 }, 'arrow-board': { front: 0.75, back: 2.7, side: 1.25 }, generator: { front: 2.15, back: 2.95, side: 0.95 }, barricade: { front: 0.33, back: 0.33, side: 1.2 },
  cracks: { front: 2, back: 2, side: 2 }, pit: { front: 2.8, back: 2.8, side: 2.5 }, pothole: { front: 1.6, back: 1.6, side: 1.6 }, patch: { front: 1.9, back: 1.9, side: 1.4 }, 'milled-strip': { front: 3, back: 3, side: 1.04 }, 'fresh-asphalt': { front: 3, back: 3, side: 2.4 }, 'white-line': { front: 3, back: 3, side: 0.6 }, 'yellow-line': { front: 3, back: 3, side: 0.45 },
  paver: { front: 3.4, back: 3.4, side: 2.15 }, 'milling-machine': { front: 10.1, back: 3.8, side: 1.4 }, 'backhoe-loader': { front: 4.1, back: 4.4, side: 1.25 }, 'concrete-mixer': { front: 3.9, back: 5.8, side: 1.6 }, 'crane-lorry': { front: 3.9, back: 4.15, side: 2.35 },
  'skid-steer': { front: 2.45, back: 1.55, side: 1 }, 'mini-excavator': { front: 2.15, back: 0.75, side: 0.6 }, 'utility-cart': { front: 1.85, back: 1.95, side: 0.8 }, 'hood-truck': { front: 5, back: 4.3, side: 1.6 }, sweeper: { front: 3.9, back: 4.3, side: 1.6 }, 'paint-truck': { front: 7.2, back: 4.9, side: 1.9 },
  // With its water on.
  'water-truck': { front: 6.1, back: 7.3, side: 3.6 }, mower: { front: 2.45, back: 4.25, side: 1.5 }, tug: { front: 2.7, back: 7.1, side: 1.3 }, 'fire-truck': { front: 6.25, back: 5.85, side: 1.8 },
  'new-slab': { front: 2.9, back: 2.9, side: 2.3 }, trench: { front: 2.8, back: 2.8, side: 1.85 }, 'cable-cut': { front: 2.3, back: 2.3, side: 0.8 },
  // They never stand on a site by themselves: they are inside a machine.
  'crew-cap': { front: 0.85, back: 0.35, side: 0.5 }, 'crew-bun': { front: 0.85, back: 0.35, side: 0.5 }, 'crew-helmet': { front: 0.85, back: 0.35, side: 0.5 }, 'crew-stand': { front: 0.65, back: 0.35, side: 0.5 },
}

/** What hangs over something else: the conveyor of a milling machine over the lorry it loads, the chute of a mixer over the slab it pours, a hoe over what it takes. */
const OVER: Partial<Record<ObjectKind, { others: ObjectKind[]; room: { front?: number; back?: number } }>> = {
  'milling-machine': { others: ['tipping-truck'], room: { front: 4.3 } }, 'concrete-mixer': { others: ['new-slab'], room: { back: 4.1 } }, 'backhoe-loader': { others: ['gravel-heap', 'pit', 'trench'], room: { back: 2.5 } }, excavator: { others: ['pit', 'trench'], room: { front: 2.6 } },
  // The body of a lorry goes over the foot of the heap that it tips on, which is round, and its wheels do not.
  'dump-truck': { others: ['soil-heap', 'gravel-heap'], room: { back: 2.4 } }, 'hood-truck': { others: ['soil-heap', 'gravel-heap'], room: { back: 2.4 } }, 'tipping-truck': { others: ['gravel-heap'], room: { back: 2.4 } },
}
/** Water touches nothing. People still keep away from it: see SWEPT. */
const DRY: Partial<typeof SIZE> = { 'water-truck': { front: 5, back: 4.4, side: 1.6 } }
/** The room an object takes beside another. */
export function roomOf({ kind, act }: Pick<Prop, 'kind' | 'act'>, other: ObjectKind) {
  const whole = DRY[kind] ?? SIZE[kind], room = OVER[kind]?.others.includes(other) ? { ...whole, ...OVER[kind].room } : whole, s = scaleOf(kind, act)
  return s === 1 ? room : { front: room.front * s, back: room.back * s, side: room.side * s }
}

/** What a machine, or what somebody holds, goes over as it works: from `from` to `to` metres of the point it turns about, which is `about` metres ahead of its
 * origin, looking `turn` degrees to its right, and `side` metres to both sides of that line. Measured on the models. */
export interface Swept { turn: number; from: number; to: number; side: number; about?: number }
export const SWEPT: Partial<Record<ObjectKind, Swept[]>> = {
  // It digs ahead, and opens its bucket on its left.
  excavator: [...[0, -12, -24, -36, -48, -60, -70].map((turn) => ({ turn, from: 2, to: 8, side: 0.85 })), { turn: 110, from: 0, to: 2.85, side: 1.35 }],
  // It digs behind, and opens the bucket on its right.
  'backhoe-loader': [180, 167, 154, 141, 128].map((turn) => ({ turn, from: 1, to: 4.8, side: 0.5, about: -1.8 })),
  'wheel-loader': [{ turn: 0, from: 3, to: 8.4, side: 1.4 }], 'skid-steer': [{ turn: 0, from: 1, to: 5.8, side: 1 }],
  // It digs ahead, lets the earth go on its left, and its own back goes round with it.
  'mini-excavator': [...[0, -14, -28, -42, -56, -70].map((turn) => ({ turn, from: 0.5, to: 2.5, side: 0.4 })), { turn: 0, from: -0.85, to: 0.85, side: 0.85 }],
  roller: [{ turn: 0, from: 2, to: 5.6, side: 1.25 }],
  // Nobody stands where its water falls.
  'water-truck': [{ turn: 180, from: 4.2, to: 7.3, side: 3.6 }],
  // Their gates swing out behind, over what they fill.
  'tipping-truck': [{ turn: 180, from: 4, to: 5.8, side: 1.3 }], 'dump-truck': [{ turn: 180, from: 4, to: 6, side: 1.3 }], 'hood-truck': [{ turn: 180, from: 4, to: 6, side: 1.3 }],
  // A shovel, a rake, the light sticks and a hand that points. The last one goes up and down, and round at both ends.
  workers: [{ turn: 0, from: 0, to: 1.05, side: 1.15 }], 'workers-rake': [{ turn: 0, from: 0, to: 1.55, side: 1.2 }], 'workers-guide': [{ turn: 0, from: 0, to: 0.8, side: 1.05 }], 'workers-talk': [{ turn: 0, from: 0, to: 0.75, side: 1 }],
  'workers-walk': [{ turn: 0, from: -7.2, to: 7.2, side: 0.7 }],
}
/** What may be under that: what a bucket digs, where it opens, the heap it takes from, and what somebody stands beside. */
export const UNDER: Partial<Record<ObjectKind, ObjectKind[]>> = { excavator: ['dump-truck', 'hood-truck', 'trench', 'pit'], 'backhoe-loader': ['soil-heap', 'gravel-heap', 'trench', 'pit'], 'wheel-loader': ['gravel-heap', 'pit'], 'skid-steer': ['soil-heap', 'gravel-heap'], 'mini-excavator': ['trench', 'soil-heap'], 'tipping-truck': ['paver', 'gravel-heap', 'milling-machine'], 'dump-truck': ['soil-heap', 'gravel-heap'], 'hood-truck': ['soil-heap', 'gravel-heap'], workers: ['trench', 'pit'], 'workers-rake': ['pit'], 'workers-guide': ['new-slab', 'trench'] }

/** What marks off a closed place. All of it is low: arms and wings go over it. */
export const EDGES: ObjectKind[] = ['cone', 'barrier', 'barricade', 'concrete-barrier', 'fence', 'traffic-drum', 'red-cone', 'red-flag', 'marker-board', 'striped-barrier', 'white-cone', 'lit-cone', 'a-barricade']
/** Pictures on the ground: a machine may stand on them. */
export const FLAT: ObjectKind[] = ['cracks', 'pothole', 'patch', 'milled-strip', 'fresh-asphalt', 'cable-cut', 'white-line', 'yellow-line']

/** Something in a work site: metres ahead of its centre, metres to the right, and where it points. `act`: what it does there, if that is not what it always does (acts.ts). One that goes about is here where its way starts. */
export interface Prop { kind: ObjectKind; ahead: number; right: number; heading: number; act?: string }
export interface Scene { props: Prop[] }

export const prop = (kind: ObjectKind, ahead: number, right: number, heading = 0, act?: string): Prop => ({ kind, ahead, right, heading, ...(act && { act }) })

/** Cones around a point, wider ahead than across, and the operations car next to them, its beacons on. */
const around = (long: number, wide: number, count: number, car: number): Scene => ({
  props: [
    ...Array.from({ length: count }, (_, i) => { const a = ((i + 0.5) / count) * 2 * Math.PI; return prop('cone', long * Math.cos(a), wide * Math.sin(a)) }),
    prop('pickup', -car, 0, 12),
  ],
})
/** Water, something that fell. */
export const AROUND_SPOT = around(3.2, 3.2, 8, 8)
/** A hole has its own model inside the cones. */
export const AROUND_HOLE: Scene = { props: [prop('pothole', 0, 0), ...AROUND_SPOT.props] }
/** An aircraft that cannot leave by itself. */
export const AROUND_AIRCRAFT = around(13, 8, 14, 18)
/** Who comes to help, each where there is pavement for it: the tug that takes the aircraft away, its bar to the nose, and the fire truck behind the car, or in front of what leaked. */
export const TOWS = prop('tug', 22.6, 0.3, 1), FIGHTS = { aircraft: prop('fire-truck', -31.5, 0.4, 5), spill: prop('fire-truck', 13, 0.2, 183) }
