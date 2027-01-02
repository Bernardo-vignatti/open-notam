// Works that close nothing: beside a taxiway, along a runway, or the mowing of the grass. Where they are, in words, when a notice gives no position.
import type { Beside, Reference } from '../types.ts'
import { stretchOf } from './closures.ts'
import { normalize } from './words.ts'

/** Somebody cuts the grass. Not that it is tall. */
export const MOWS = /\b(?:(?:GRASS|WEED|VEGETATION|LAWN)S? ?-?(?:CUTTING|MOWING|TRIMMING|MAINT(?:ENANCE)?|CONTROL)|MOWING|MOWERS?|CUTTING OF (?:THE )?(?:GRASS|VEGETATION)|(?:CORTE|PODA|CONTROLE|MANUTENCAO|MANTENIMIENTO|CONTROL) (?:DE|DA|DO|DEL) (?:LA )?(?:GRAMAD?[AO]?|CAPIM|VEGETACAO|MATO|PASTO|PASTIZAL(?:ES)?|CESPED|HIERBAS?|MALEZAS?|VEGETACION|ZACATE|AREAS? VERDES?)|CAPINA|ROCA(?:DA|GEM|DEIRAS?)|DESBROZ(?:E|ADO|AMIENTO)|DESMALEZ(?:ADO|AMIENTO)|CHAPEO|SEGADO)\b/
/** People at work, when the notice has no better word for it. */
const PEOPLE = /\b(?:(?:MEN|WORKERS|PERSONNEL|PERSONS?|STAFF|WORKMEN) (?:AND|&) (?:EQPT|EQUIP(?:MENT)?|MACHINERY|MACHINES?|VEHICLES?)|(?:HOMENS|PESSOAL|PESSOAS|OPERARIOS|TRABALHADORES) (?:AND|E) (?:MAQUINAS?|EQUIPAMENTOS?|EQPT|VEICULOS?)|(?:PERSONAL|HOMBRES|OPERARIOS|OBREROS) (?:AND|Y) (?:MAQUINAS?|MAQUINARIAS?|EQUIPOS?|VEHICULOS?)|(?:MEN|PERSONNEL|HOMENS|PESSOAL|PERSONAL|MAQUINAS|MAQUINARIA|MACHINERY|EQPT|EQUIPMENT) (?:WORKING|AT WORK|TRABALHANDO|TRABAJANDO))\b/
/** Next to it, and not on it. */
const NEXT = /\b(?:ADJ(?:ACENTE?S?)?|ALONG(?:SIDE)?|BESIDE|NEAR|CLOSE (?:TO|BY)|VCY|VICINITY|PROX(?:IM[AO]S?|IMIDADES?|IMITY|IMIDAD(?:ES)?)?|CERCAN[OA]S?|CERCA DE|JUNTO|PARALEL[OA]S?|PARALLEL|ABM|ABEAM|MARGE(?:M|NS)|MARGEN(?:ES)?|COSTADOS?|STRIPS?|SHOULDERS?|ACOSTAMENTOS?|FRANJAS?|FAIXAS?|INFIELD|OUTSIDE)\b/
const LEFT = /\b(?:LEFT|ESQUERD[AO]|IZQUIERD[AO])\b/, RIGHT = /\b(?:RIGHT(?= (?:SIDE|HAND|PORTION|OF))|DIREIT[AO]|DERECH[AO])\b/
const COMPASS: [string, number][] = [
  ['N|NORTH|NORTE', 0], ['NE|NORTHEAST|NORDESTE|NORESTE', 45], ['E|EAST|LESTE|ESTE', 90], ['SE|SOUTHEAST|SUDESTE|SURESTE', 135],
  ['S|SOUTH|SUL|SUR', 180], ['SW|SOUTHWEST|SUDOESTE|SUROESTE', 225], ['W|WEST|OESTE', 270], ['NW|NORTHWEST|NOROESTE', 315],
]
const SIDE = '(?:SIDE|PORTION|COSTADO|MARGEM|MARGEN)'
/** "North edge", but not "TWY N edge", which is the edge of taxiway N. */
const edgeOf = (words: string) => { const long = words.split('|').filter((w) => w.length > 2).join('|'); return `(?:${long})(?:ERN)? EDGE|(?:EDGE|BORD[AEO]) (?:${long})` }
const sideIn = (t: string): Beside['side'] => (LEFT.test(t) ? 'left' : RIGHT.test(t) ? 'right'
  : COMPASS.find(([words]) => new RegExp(`\\b(?:(?:${words})(?:ERN)? (?:${SIDE}|OF|D[EAO]S?)|${SIDE} (?:${words})|${edgeOf(words)})\\b`).test(t))?.[1])

const PLACE = /\b(?:(RWY|THR) (\d{2}[LRCW]?(?:\/\d{2}[LRCW]?)?)|TWY ([A-Z]{1,2}\d{0,2}))(?![\w/])/g
const placesIn = (t: string): { ref: Reference; at: number }[] => {
  const found: { ref: Reference; at: number }[] = []
  t.replace(PLACE, (all, word: string | undefined, end: string, twy: string, at: number) => { found.push({ at, ref: twy ? { kind: 'taxiway', name: twy } : { kind: word === 'THR' ? 'threshold' : 'runway', name: end } }); return all })
  return found
}
/** The first runway or taxiway that is named there. */
export const placeIn = (t: string): Reference | undefined => placesIn(t)[0]?.ref

/** What people work next to. `kind`: why they are there. People on a runway in use are not next to it, so nothing is known of where they stand. */
export function readBeside(text: string, kind: 'works' | 'repairs' | 'mowing' | null): Beside | null {
  const mows = kind === 'mowing', body = normalize(text).split(/ (?:RMKS?|REMARKS?|OBS) /)[0]
  for (const t of body.split(/\.(?=\s|$)|;/)) {
    const people = kind || PEOPLE.test(t)
    if (!people) continue
    const between = stretchOf(t), ends = between?.map((r) => r.name) ?? [], next = NEXT.exec(t), side = sideIn(t)
    const all = placesIn(t), named = all.filter(({ ref }) => !ends.includes(ref.name)), places = named.length ? named : all
    // "South of RWY 09/27 abeam TWY E": the second one only tells how far along.
    const off = places.filter((p) => /\b(?:ABM|ABEAM|INT|AT|NEAR|PROX\w*|ALTURA)(?: (?:WITH|OF|DE|COM|DA|AO?|INT|THE))*\s*$/.test(t.slice(0, p.at))), own = places.filter((p) => !off.includes(p)), some = own.length ? own : places
    // What comes right after "next to" is the place. In American notices that word comes last.
    const place = (next && some.find((p) => p.at > next.index)) || some[0]
    if (!place) continue
    const { ref } = place, near = (own.length && named.length ? off : places.slice(1)).find((p) => p.ref.kind !== 'threshold')
    const beside: Beside = { of: ref, ...(between && named.length && { between }), ...(side !== undefined && { side }), ...(near && { near: near.ref }) }
    if (ref.kind === 'taxiway' ? kind !== 'repairs' || next || side !== undefined : mows || next || side !== undefined) return beside
  }
  // All the grass of the airport.
  return mows ? {} : null
}
