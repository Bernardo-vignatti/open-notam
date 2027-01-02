import { readFileSync } from 'node:fs'
import { describe, expect, it } from 'vitest'
import { changesAt, lasts, statusAt } from '../src/shared/notam/active.ts'
import { hoursInText, readClosures } from '../src/shared/notam/closures.ts'
import { parsePasted, parseTime } from '../src/shared/notam/parse.ts'
import { covers, parseSchedule, spans } from '../src/shared/notam/schedule.ts'
import { readSites, worksIn } from '../src/shared/notam/works.ts'
import { nextSun, type SunEvent } from '../src/shared/notam/sun.ts'
import type { Closure, Notam } from '../src/shared/types.ts'

const at = (s: string) => Date.parse(`${s}Z`)
const show = (c: Closure) => [
  c.kind, c.name, c.between && `${c.between.map((r) => `${r.kind} ${r.name}`.trim()).join(' to ')}`, c.part && `${c.part.which} ${c.part.metres}`, c.taxiable && 'taxiable', c.limited && 'limited',
].filter(Boolean).join(' | ')
const read = (text: string) => readClosures(text).map(show)

/** Official notices in force on 31 December 2026, from DECEA's AIP supplements. */
const official = (JSON.parse(readFileSync('tests/fixtures/decea-supplements.json', 'utf8')) as { sup: string; icao: string; b: string; c: string; d: string; e: string }[])
  .map((s) => ({ ...s, notam: { id: s.sup, icao: s.icao, from: parseTime(s.b), to: parseTime(s.c), schedule: s.d, text: s.e } satisfies Notam }))
const sup = (id: string) => official.find((s) => s.sup === id)!.notam

describe('official Brazilian notices', () => {
  it('say what is closed', () => {
    expect(Object.fromEntries(official.map((s) => [`${s.sup} ${s.icao}`, read(s.e)]))).toEqual({
      'N1 SSZR': ['aerodrome'], 'N2 SNPD': ['runway | 09/27'], 'N3 SBSV': ['runway | 10/28'], 'N121 SBSP': ['runway | 17R/35L'], 'N122 SNRU': ['aerodrome'],
      'N126 SBCF': ['runway | 16/34'], 'N108 SWPI': [], 'N111 SBME': ['runway | 05/23'], 'N112 SBTA': ['runway | 08 | first 100', 'runway | 26 | last 100'],
      'N114 SBSV': ['runway | 17/35'], 'N116 SBSP': ['taxiway | J'], 'N117 SBFZ': ['runway | 13/31'], 'N100 SBCF': ['taxiway | Q | taxiway J to taxiway F2'],
      'N76 SBTA': ['stand | 51'], 'N81 SBCI': ['aerodrome | limited'], 'N82 SBAA': ['aerodrome | limited'], 'N63 SBRF': ['runway | 18/36'], 'N70 SBEG': ['aerodrome'],
      'N57 SBSM': ['runway | 02/20'], 'N35 SSZR': ['aerodrome'], 'N20 SNCP': ['runway | 09/27'], 'N22 SNGI': ['runway | 14/32'],
    })
  })
  it('all have hours the app understands', () => {
    expect(official.filter((s) => statusAt(s.notam, at('2026-12-31T12:00')) === 'unclear').map((s) => s.sup)).toEqual([])
  })
  it.each([
    // Congonhas, every day 0200-0900 from 24 December.
    ['N121', '2026-12-24T01:59', 'later'], ['N121', '2026-12-24T02:00', 'active'], ['N121', '2026-12-31T08:59', 'active'], ['N121', '2026-12-31T09:00', 'later'], ['N121', '2027-02-15T09:01', 'over'],
    // Confins, some days of three months.
    ['N126', '2027-01-11T05:00', 'active'], ['N126', '2027-01-16T05:00', 'later'], ['N126', '2027-02-15T05:00', 'active'], ['N126', '2027-02-14T05:00', 'later'],
    // Salvador: weekdays inside ranges of dates, two sets of hours for the same dates, and holidays.
    ['N3', '2027-01-23T09:30', 'active'], ['N3', '2027-01-24T09:30', 'later'], // Saturday, Sunday
    ['N3', '2027-02-16T05:30', 'active'], ['N3', '2027-02-17T05:30', 'active'], ['N3', '2027-02-17T09:30', 'later'], ['N3', '2027-02-18T09:30', 'active'],
    ['N3', '2027-03-26T09:30', 'later'], ['N3', '2027-03-27T09:30', 'active'], ['N3', '2027-05-01T09:30', 'later'], ['N3', '2027-12-25T09:30', 'later'], ['N3', '2027-12-24T09:30', 'active'],
    // Fortaleza: lone days, a month carried over, and days that only have a number.
    ['N117', '2026-12-23T09:00', 'active'], ['N117', '2026-12-24T09:00', 'later'], ['N117', '2027-01-08T11:30', 'active'], ['N117', '2027-01-15T10:49', 'active'], ['N117', '2027-01-15T11:30', 'later'],
    ['N117', '2027-02-24T08:30', 'active'], ['N117', '2027-02-24T13:30', 'later'], ['N117', '2027-02-27T13:30', 'active'], ['N117', '2027-02-28T13:30', 'later'],
    // Caruaru is closed except for some hours, written in the text. 30 December 2026 is a Wednesday.
    ['N122', '2026-12-30T13:59', 'active'], ['N122', '2026-12-30T14:00', 'later'], ['N122', '2026-12-31T14:30', 'active'],
    // Recife, Thursdays.
    ['N63', '2026-12-31T08:00', 'active'], ['N63', '2027-01-01T08:00', 'later'],
  ])('%s at %s is %s', (id, when, status) => expect(statusAt(sup(id), at(when))).toBe(status))
})

describe('closure texts', () => {
  it.each([
    // Lists without commas, and from one to another.
    ['TWY L1 L2 L3 CLSD', ['taxiway | L1', 'taxiway | L2', 'taxiway | L3']],
    ['TWY A1 THRU A3 CLSD', ['taxiway | A1', 'taxiway | A2', 'taxiway | A3']],
    ['TWY A1-A3 AND B CLSD', ['taxiway | A1', 'taxiway | A2', 'taxiway | A3', 'taxiway | B']],
    ['TWY B2 A B4 FECHADAS', ['taxiway | B2', 'taxiway | B3', 'taxiway | B4']],
    ['TWY A THRU C CLSD', ['taxiway | A | apron ? to apron ?']],
    ['TWY C1, C2 AND TWY D CLSD', ['taxiway | C1', 'taxiway | C2', 'taxiway | D']],
    // Only a stretch: never the whole runway.
    ['FIRST 400M OF RWY 27 CLSD', ['runway | 27 | first 400']],
    ['LAST 1000FT OF RWY 05 CLSD DUE WIP', ['runway | 05 | last 305']],
    ['RWY 09/27 LAST 500 M CLSD', ['runway | 09/27 | apron ? to apron ?']],
    ['RWY 05/23 NORTH 1000FT CLSD', ['runway | 05/23 | apron ? to apron ?']],
    ['INTERSECTION TWY A AND TWY C CLSD', ['taxiway | A | apron ? to apron ?']],
    ['CRANE 45M HGT NEAR RWY 10/28. RWY 10/28 CLSD', ['runway | 10/28']],
    // Words of Brazil.
    ['RAMPA 2 FECHADA', ['apron | 2']], ['TWY E IMPRATICAVEL', ['taxiway | E']], ['AD IMPRATICAVEL DEVIDO CHUVAS', ['aerodrome']],
    // It says so when it does not know what is closed.
    ['ALL TWY CLSD EXC TWY A', ['taxiway | ? | apron ? to apron ?']], ['TWY LINK 23 CLSD', ['taxiway | LINK23']],
    ['RWY 10R/28L CLSD', ['runway | 10R/28L']],
    ['RWY 10R/28L CLSD DUE WIP', ['runway | 10R/28L']],
    ['RWY 11/29 E RWY 15/33 CLSD DEVIDO SER MAINT', ['runway | 11/29', 'runway | 15/33']],
    ['TWY A CLSD. RWY 11/29 CLSD', ['taxiway | A', 'runway | 11/29']],
    ['TWY A, B AND C1 CLSD', ['taxiway | A', 'taxiway | B', 'taxiway | C1']],
    ['TWY B E C FECHADAS', ['taxiway | B', 'taxiway | C']],
    ['TWY E CLSD', ['taxiway | E']],
    ['TWY B BTN TWY B3 AND B5 CLSD', ['taxiway | B | taxiway B3 to taxiway B5']],
    ['TWY C CLSD BTN TWY B AND RWY 15/33', ['taxiway | C | taxiway B to runway 15/33']],
    ['TWY C ENTRE O PATIO E A RWY 11/29 FECHADA', ['taxiway | C | apron to runway 11/29']],
    ['RWY 15/33 CLSD BTN THR 15 AND TWY C', ['runway | 15/33 | threshold 15 to taxiway C']],
    ['PISTA DE TÁXI ALFA INTERDITADA', ['taxiway | A']],
    ['RWY 10/28 CLSD PARA POUSO E DECOLAGEM', ['runway | 10/28 | taxiable']],
    ['RWY 10/28 CLSD FOR MAINT', ['runway | 10/28']],
    ['RWY 10/28 CLSD PARA OBRAS', ['runway | 10/28']],
    ['RWY 13L/31R CLSD EXC XNG TWY K', ['runway | 13L/31R | taxiable']],
    ['OBST NEAR RWY 10/28. TAXILANE T3 CLSD', ['taxiway | T3']],
    ['AD CLSD', ['aerodrome']],
    ['RWY 17L/35R CLSD. REST DATA UNCHG.', ['runway | 17L/35R']],
  ])('%s', (text, closed) => expect(read(text)).toEqual(closed))

  // How each country writes it.
  it.each([
    // Japan and South Korea: one list, and what is special about a taxiway comes between parentheses.
    ['TWY C(BTN D AND E),F,G1 THRU G3,H(INT OF F)-CLSD DUE TO CONST', ['taxiway | C | taxiway D to taxiway E', 'taxiway | F', 'taxiway | G1', 'taxiway | G2', 'taxiway | G3', 'taxiway | H | apron ? to apron ?']],
    ['SPOT 10 THRU 12,20,K-CLSD', ['stand | 10', 'stand | 11', 'stand | 12', 'stand | 20', 'stand | K']],
    ['TWY B(BTN M2-GWY AND B4)-CLSD', ['taxiway | B | taxiway M2 to taxiway B4']],
    // Italy: which ends count, and other aprons and stands to say where.
    ['TWY W BTN TWY BW (INCLUDED) AND APN TWY N (EXCLUDED) CLSD DUE TO WIP', ['taxiway | W | taxiway BW to taxiway N']],
    ['TXL R ABM STAND D11 AND STAND D12 CLSD', ['taxiway | R | apron ? to apron ?']],
    ['PATIO 1 PRKG 3 AO 6 FECHADO', ['stand | 3', 'stand | 4', 'stand | 5', 'stand | 6']],
    ['PATIO 1 PRKG 3, 4 E 7 AO 9 FECHADOS DEVIDO OBRAS', ['stand | 3', 'stand | 4', 'stand | 7', 'stand | 8', 'stand | 9']],
    ['VAGAS 12 E 13 INTERDITADAS', ['stand | 12', 'stand | 13']],
    ['PSN ESTACIONAMENTO 7 FECHADA', ['stand | 7']],
    ['APN 2 PRKG PSN 3 CLSD', ['stand | 3']],
    ['ACFT PRKG 24 HR CLSD', []],
    ['PRKG PSN 1-3, D AND G4-G5 CLOSED', ['stand | 1', 'stand | 2', 'stand | 3', 'stand | D', 'stand | G4', 'stand | G5']],
    // Lists on lines of their own, after what happens to them.
    ['THE FLW TWY CLSD DUE WIP:\n- TWY A\n- TWY B BTN TWY C AND TWY D', ['taxiway | A', 'taxiway | B | taxiway C to taxiway D']],
    ['FOLLOWING TWYS CLOSED DUE WIP\nTWY A BTW C2 TO C8\nTWY G EAST OF TWY M', ['taxiway | A | taxiway C2 to taxiway C8', 'taxiway | G | apron ? to apron ?']],
    // United States: names spelled out, and the runway with a dash.
    ['TWY KILO ALPHA CLSD', ['taxiway | KA']], ['TWY E-5 AND OUT-3 CLSD', ['taxiway | E5', 'taxiway | OUT3']], ['RWY 16C-34C CLSD', ['runway | 16C/34C']], ['RWY 3/21 CLSD', ['runway | 03/21']],
    // India and the Gulf.
    ['PORTION OF TWY A FM 50M NORTH OF ITS INT WITH TWY B TO RWY 19R HLDG POINT NOT AVBL', ['taxiway | A | apron ? to apron ?']],
    ['ACFT STAND NR 17AND 18 NOT AVBL', ['stand | 17', 'stand | 18']], ['RWY 14R/32L OPN AND 14L/32R CLSD DUE SNOW', ['runway | 14L/32R']],
    ['A07 AND A06 STANDS CLSD', ['stand | A07', 'stand | A06']], ['STANDS 13A-15A CLSD', ['stand | 13A', 'stand | 14A', 'stand | 15A']],
    // Where it is, and not what is closed.
    ['APRON 2, STAND 51 CLSD', ['stand | 51']], ['TWY B1 CLSD.TWY B2 OPN', ['taxiway | B1']], ['TWY L CLSD DRG 0200-0400', ['taxiway | L']],
    ['TWY A CLSD. RMK: TWY B AVBL, TWY C CLSD NEXT WEEK', ['taxiway | A']],
  ])('%s', (text, closed) => expect(read(text)).toEqual(closed))

  it('closed only for some is not closed', () => {
    for (const text of ['RWY 15 CLSD FOR LDG', 'TWY A CLSD FOR ACFT WITH WINGSPAN ABV 36M', 'TWY B CLSD TO ACFT CODE E', 'AD CLSD FOR IFR OPS', 'TWY A CLSD WHEN RWY 09/27 IN USE', 'TWY L CLSD DRG TOWING OF BANNER']) expect(readClosures(text).every((c) => c.limited), text).toBe(true)
  })
  it('leaves everything else alone', () => {
    for (const text of ['PAPI RWY 33 INOPERANTE', 'RWY 15/33 LENGTH REDUCED TO 2400M DUE WIP', 'TWY B NOT CLSD', 'RWY 08/26 NOT CLSD AS SPECIFIED IN AIP', 'RWY 07R/25L CLOSURE CNL', 'TWY J LTD TO CODE C ACFT', 'REDL RWY 07/25 U/S', 'ILS RWY 10L U/S', 'CRANE ERECTED 300M FM THR 28. RMK: RWY 10/28 CLSD SOON']) expect(read(text), text).toEqual([])
  })
  it('does not close the runway that only says where', () => {
    expect(read('TWY K WEST OF RWY 04/22 CLSD')).toEqual(['taxiway | K | apron ? to apron ?'])
  })
  it('knows when only an unknown part is closed', () => {
    for (const text of ['TWY L CLSD SOUTH OF TWY B', 'PART OF TWY L CLSD', 'TWY L PARCIALMENTE FECHADA']) expect(read(text), text).toEqual(['taxiway | L | apron ? to apron ?'])
  })
  it('never closes a whole taxiway when it cannot tell which stretch', () => {
    expect(readClosures('TWY A CLSD BTN HANGAR 3 AND TWY B')[0].between?.[0]).toEqual({ kind: 'apron', name: '?' })
  })
})

/** `usual`: sentences in the usual wording of Latin American notices. `chile`: real ones, from the public page of the DGAC on 2 January 2027. */
const latin = JSON.parse(readFileSync('tests/fixtures/latin-america.json', 'utf8')) as Record<string, { text: string; closed: string[]; works?: string }[]>

describe('notices of Latin America', () => {
  it.each(Object.values(latin).flat())('$text', ({ text, closed, works }) => {
    expect(read(text)).toEqual(closed)
    expect(worksIn(text)).toBe(works ?? null)
  })
  it('know "and" from the taxiways Y and E', () => {
    for (const [text, names] of [['TWY A Y B CERRADAS', 'A B'], ['TWY Y CERRADA', 'Y'], ['TWY Y Y Z CERRADAS', 'Y Z'], ['TWY D, E Y F CERRADAS', 'D E F'], ['TWY E E F FECHADAS', 'E F'], ['TWY X Y Z CLSD', 'X Y Z'], ['TWY Z Y X CLSD', 'Z Y X'], ['TWY A Y B CLSD WIP', 'A B']]) expect(readClosures(text).map((c) => c.name).join(' '), text).toBe(names)
  })
  it('have things in the way', () => {
    expect(readSites('AERONAVE INMOVILIZADA EN CALLE DE RODAJE B')).toEqual([{ kind: 'blocked', at: null, wide: true }])
    expect(readSites('BACHES EN CALLE DE RODAJE B')).toEqual([{ kind: 'blocked', at: null, hole: true }])
    // "Grúa" is any crane in Spanish, and a tower crane in Portuguese.
    expect(readSites('GRUA EN PROXIMIDADES DE PISTA 10, ALTURA 25 M').map((s) => s.tower)).toEqual([undefined])
    expect(readSites('GRUA TORRE EN PROXIMIDADES DE PISTA 10').map((s) => s.tower)).toEqual([true])
  })
})

it('a stretch may start or end at taxiway A', () => {
  for (const text of ['TWY F BTN TWY A AND TWY C CLSD', 'TWY F CLSD BTN TWY A AND TWY C', 'TWY F FECHADA ENTRE A TWY A E A TWY C']) expect(read(text), text).toEqual(['taxiway | F | taxiway A to taxiway C'])
})
it('what limits a stretch is not closed by the next closure', () => {
  expect(read('TWY B CLSD BTN TWY C AND TWY D STAND 5 CLSD')).toEqual(['taxiway | B | taxiway C to taxiway D', 'stand | 5'])
  expect(read('TWY A CLSD BTN TWY A19 AND STAND F09, TWY A18 CLSD')).toEqual(['taxiway | A | apron ? to apron ?', 'taxiway | A18'])
})
it('an empty line ends a notice, unless it is in the middle of a sentence', () => {
  expect(read('CALLE DE RODAJE B CERRADA POR REPAVIMENTACION\n\nPOSICIONES 5 AL 6 CERRADAS')).toEqual(['taxiway | B', 'stand | 5', 'stand | 6'])
  expect(read('TWY A CLSD BTN TWY B AND\n\nTWY C')).toEqual(['taxiway | A | taxiway B to taxiway C'])
  expect(read('STAND 8,\n\nSTAND 10\n\nCLSD')).toEqual(['stand | 8', 'stand | 10'])
})
it('a holding point of a runway, or the way to it, is not the runway', () => {
  expect(read('HOLDING POINT RWY 10 CLSD')).toEqual([])
  expect(read('ACCESS TO RWY 10 VIA TWY C CLSD')).toEqual(['taxiway | C'])
})

describe('hours', () => {
  it.each([
    ['RWY 10/28 CERRADA DIARIAMENTE DE 0300 A 0800 UTC', 'only', 'DLY 0300-0800'], ['RWY 10/28 CERRADA LUN A VIE 0300-0800', 'only', 'MON A FRI 0300-0800'], ['RWY 10/28 CERRADA EXCEPTO LUN MAR MIE 1400-1600', 'except', 'MON TUE WED 1400-1600'],
    ['TWY B FECHADA DE SEGUNDA A SEXTA DAS 03:00 AS 08:00', 'only', 'MON A FRI 0300-0800'], ['PISTA 10/28 CERRADA 15 MAR 0300-0800', 'only', '0300-0800'], ['RWY 06/24 CLSD FM 1140 UNTIL 1430', 'only', '1140-1430'],
  ])('%s', (text, when, schedule) => {
    expect(hoursInText(text)).toEqual({ when, schedule })
    expect(parseSchedule(schedule)).not.toBeNull()
  })
  it('of another sentence are not when it is closed', () => {
    expect(hoursInText('AD CLSD. AD AVBL FOR EMERG ONLY BTN 0730 AND 1630')).toBeNull()
  })
  it('as Chile writes them, and days without a month', () => {
    const on = (d: string, ...times: string[]) => times.map((t) => covers(parseSchedule(d)!, at(t)))
    expect(on('DLY BTN 1200-2100', '2027-01-04T12:30', '2027-01-04T21:30')).toEqual([true, false])
    expect(on('02 1300-1500, 03 1230-1330', '2027-01-02T14:00', '2027-01-03T14:00', '2027-01-03T13:00', '2027-01-04T13:00')).toEqual([true, false, true, false])
    expect(on('30-02 1000-1200', '2027-01-31T11:00', '2027-02-02T11:00', '2027-02-03T11:00')).toEqual([true, true, false])
  })
  it('have the days in Spanish, and MAR is March next to a number', () => {
    expect(parseSchedule('LUN MAR MIE 0900-1200')![0].weekdays).toEqual([1, 2, 3])
    expect(parseSchedule('MAR 10-20 0900-1200')![0].dates).toEqual([[310, 320]])
  })
  it('may pass midnight, and belong to the day they start', () => {
    const rules = parseSchedule('FRI 2200-0500')!
    expect(['2027-01-01T23:00', '2027-01-02T04:59', '2027-01-02T05:00', '2027-01-01T04:00'].map((t) => covers(rules, at(t)))).toEqual([true, true, false, false]) // 1 January is a Friday
  })
  it('in Portuguese and with several per day', () => {
    const rules = parseSchedule('SEG A SEX 0900-1200 1300-1700')!
    expect(['2027-01-04T11:00', '2027-01-04T12:30', '2027-01-04T16:59', '2027-01-03T11:00'].map((t) => covers(rules, at(t)))).toEqual([true, false, true, false])
  })
  it('that are not understood are unclear, not guessed', () => {
    for (const d of ['DLY HS', 'MON-FRI', '0900-2561', 'DAY AFTER HOLIDAY 0900-1000']) expect(parseSchedule(d), d).toBeNull()
  })
  it('are found in the text when item D is empty', () => {
    const n = { id: '', icao: '', from: null, to: null, schedule: '', text: 'RWY 17L/35R CLSD DLY 0200-0800' }
    expect([statusAt(n, at('2027-01-01T03:00')), statusAt(n, at('2027-01-01T08:00'))]).toEqual(['active', 'later'])
  })
})

/** Event, place, from when to look for it, and when it is. */
const SUN: [SunEvent, { lat: number; lon: number }, string, string][] = [
  ['SR', { lat: -27.67, lon: -48.55 }, '2027-01-04T00:00', '2027-01-04T08:24:01'], ['ECET', { lat: -27.67, lon: -48.55 }, '2027-01-04T00:00', '2027-01-04T22:40:24'],
  ['SS', { lat: -27.67, lon: -48.55 }, '2027-06-21T00:00', '2027-06-21T20:27:40'], ['BCMT', { lat: -27.67, lon: -48.55 }, '2027-06-21T00:00', '2027-06-21T09:38:36'],
  ['SR', { lat: 2.84, lon: -60.69 }, '2027-03-20T00:00', '2027-03-20T10:07:01'], ['ECET', { lat: 2.84, lon: -60.69 }, '2027-03-20T00:00', '2027-03-20T22:34:11'],
  ['SS', { lat: 2.84, lon: -60.69 }, '2027-09-23T00:00', '2027-09-23T21:58:19'], ['BCMT', { lat: 2.84, lon: -60.69 }, '2027-09-23T00:00', '2027-09-23T09:31:13'],
  ['SR', { lat: -53.0, lon: -70.85 }, '2027-01-04T00:00', '2027-01-04T08:25:47'], ['ECET', { lat: -53.0, lon: -70.85 }, '2027-01-04T00:00', '2027-01-04T02:00:39'],
  ['SS', { lat: -53.0, lon: -70.85 }, '2027-07-01T00:00', '2027-07-01T20:36:48'], ['BCMT', { lat: -53.0, lon: -70.85 }, '2027-07-01T00:00', '2027-07-01T12:15:54'],
  ['SR', { lat: 47.45, lon: -122.31 }, '2027-02-10T00:00', '2027-02-10T15:22:35'], ['ECET', { lat: 47.45, lon: -122.31 }, '2027-02-10T00:00', '2027-02-10T01:55:30'],
  ['SS', { lat: 47.45, lon: -122.31 }, '2027-11-05T00:00', '2027-11-05T00:47:33'], ['BCMT', { lat: 47.45, lon: -122.31 }, '2027-11-05T00:00', '2027-11-05T14:26:26'],
  ['SR', { lat: -37.0, lon: 174.79 }, '2027-04-15T00:00', '2027-04-15T18:46:48'], ['ECET', { lat: -37.0, lon: 174.79 }, '2027-04-15T00:00', '2027-04-15T06:21:52'],
  ['SS', { lat: -37.0, lon: 174.79 }, '2027-12-22T00:00', '2027-12-22T07:40:15'], ['BCMT', { lat: -37.0, lon: 174.79 }, '2027-12-22T00:00', '2027-12-22T16:27:25'],
  ['SR', { lat: 60.32, lon: 24.96 }, '2027-03-01T00:00', '2027-03-01T05:20:17'], ['ECET', { lat: 60.32, lon: 24.96 }, '2027-03-01T00:00', '2027-03-01T16:28:20'],
  ['SS', { lat: 60.32, lon: 24.96 }, '2027-10-10T00:00', '2027-10-10T15:26:21'], ['BCMT', { lat: 60.32, lon: 24.96 }, '2027-10-10T00:00', '2027-10-10T04:04:43'],
]

describe('the sun', () => {
  const florianopolis = { lat: -27.67, lon: -48.55 }, puntaArenas = { lat: -53, lon: -70.85 }, auckland = { lat: -37, lon: 174.79 }, svalbard = { lat: 78.25, lon: 15.47 }
  const day = at('2027-01-04T00:00'), clock = (t: number) => new Date(t).toISOString().slice(8, 16), on = (d: string, place?: typeof svalbard) => spans(parseSchedule(d)!, day, place)?.map((s) => s.map(clock).join(' ')) ?? null
  it('rises and sets when the almanac says', () => {
    // From PyEphem, which has nothing to do with this code. Within a minute.
    for (const [event, place, from, want] of SUN) expect(Math.abs((nextSun(event, place, at(from)) as number) - at(want)), `${event} ${from}`).toBeLessThan(60_000)
  })
  it.each([
    ['SR-SS', florianopolis, ['04T08:23 04T22:13']], ['HJ', florianopolis, ['04T08:23 04T22:13']], ['DLY SS-SR', florianopolis, ['04T22:13 05T08:24']], ['HN', florianopolis, ['04T22:13 05T08:24']],
    // The day of the sun is not the day of UTC.
    ['DLY BTN CCCM-FCCV', puntaArenas, ['04T07:35 05T01:59']], ['SS-SR', auckland, ['04T07:43 04T17:07']],
    ['SR MINUS30-SS PLUS30', florianopolis, ['04T07:53 04T22:43']], ['30 MIN BFR SR TO 30 MIN AFT SS', florianopolis, ['04T07:53 04T22:43']], ['SR-30MIN TO SS+30MIN', florianopolis, ['04T07:53 04T22:43']],
    ['0530-SS', florianopolis, ['04T05:30 04T22:13']], ['SS-0110', florianopolis, ['04T22:13 05T01:10']], ['MON-FRI SR-1200 1500-SS', florianopolis, ['04T08:23 04T12:00', '04T15:00 04T22:13']],
    // The sun sets after 2130 there.
    ['SS-2130', florianopolis, []],
    // It does not rise in January.
    ['SR-SS', svalbard, []], ['SS-SR', svalbard, ['04T00:00 05T00:00']], ['SS-2130', svalbard, null],
    ['SR-SS', undefined, null],
  ] as const)('%s', (d, place, want) => expect(on(d, place)).toEqual(want))
  it('says when a notice starts and ends', () => {
    const n = { id: '', icao: '', from: null, to: null, schedule: 'SS-SR', text: 'TWY A CLSD' }
    expect(['04T03:00', '04T12:00', '04T23:00'].map((t) => statusAt(n, at(`2027-01-${t}`), florianopolis))).toEqual(['active', 'later', 'active'])
    expect(clock(changesAt(n, at('2027-01-04T12:00'), florianopolis)!)).toBe('04T22:13')
    expect(lasts(n)).toBe('hours')
    // Without the place there is no telling, and nothing is guessed.
    expect(statusAt(n, at('2027-01-04T12:00'))).toBe('unclear')
  })
  it.each([
    ['TWY A CLSD SS-SR', 'only', 'SS-SR'], ['TWY A CLSD DUE WIP HJ', 'only', 'SR-SS'], ['RWY 10/28 CLSD EXC SR-SS', 'except', 'SR-SS'], ['RWY 10/28 CLSD DUE MAINT 2200-SR', 'only', '2200-SR'], ['RWY 10/28 CLSD FM SUNSET TO SUNRISE', 'only', 'SS-SR'],
    ['TWY A FECHADA DO PÔR AO NASCER DO SOL', 'only', 'SS-SR'], ['RWY 10/28 FECHADA ENTRE O PÔR DO SOL E O NASCER DO SOL', 'only', 'SS-SR'], ['PISTA 10/28 CERRADA DESDE LA PUESTA HASTA LA SALIDA DEL SOL', 'only', 'SS-SR'],
  ])('%s', (text, when, schedule) => expect(hoursInText(text)).toEqual({ when, schedule }))
  it('is not in the taxiways HJ and HN, nor in the lights of another place', () => {
    for (const text of ['TWY B CLSD BTN TWY HJ AND TWY HN', 'TWY HN CLSD', 'TWY B CLSD BTN A AND HN', 'RWY 01/19 N END CLSD DUE WIP. VEE-BARS HJ, 5 GREEN LIGHTS HN']) expect(hoursInText(text), text).toBeNull()
  })
})

describe('reading', () => {
  it('takes several pasted notices in the ICAO format', () => {
    const [a, b] = parsePasted(`(A1234/26 NOTAMN
Q) SBBS/QMRLC/IV/NBO/A/000/999/2326S04628W005
A) SBGR B) 2612300300 C) 2701150900
D) DLY 0300-0900
E) RWY 10R/28L CLSD DUE WIP
F) SFC G) UNL)

(A1235/26 NOTAMN
Q) SBBS/QMXLC/IV/M/A/000/999/2326S04628W005
A) SBGR B) 2612300300 C) PERM
E) TWY B CLSD (SEE CHART))`)
    expect(a).toEqual({ id: 'A1234/26', icao: 'SBGR', from: at('2026-12-30T03:00'), to: at('2027-01-15T09:00'), schedule: 'DLY 0300-0900', text: 'RWY 10R/28L CLSD DUE WIP' })
    expect(b).toMatchObject({ id: 'A1235/26', to: null, text: 'TWY B CLSD (SEE CHART)' })
  })
  it('takes a loose sentence for the airport on screen', () => {
    expect(parsePasted('RWY 10R/28L CLSD', 'SBGR')).toEqual([{ id: '#1', icao: 'SBGR', from: null, to: null, schedule: '', text: 'RWY 10R/28L CLSD' }])
    expect(parsePasted('  ')).toEqual([])
  })
})

describe('notices as the FAA writes them', () => {
  const at = (s: string) => Date.parse(`${s}Z`), read = (text: string) => parsePasted(text).map((n) => [n.id, n.icao, n.from, n.to, n.text])

  it('reads each one of a list, with its airport and its dates', () => {
    expect(read('!JFK 01/123 JFK RWY 04L/22R CLSD 2701021100-2701022200\n!SEA 01/030 SEA TWY B, TWY A BTN TWY A1 AND\nTWY A4 CLSD 2701011200-2703312200EST\r\n\r\n!ORD 01/012 ORD TWY K CLSD 2701011200-PERM')).toEqual([
      ['JFK 01/123', 'KJFK', at('2027-01-02T11:00'), at('2027-01-02T22:00'), 'RWY 04L/22R CLSD'],
      ['SEA 01/030', 'KSEA', at('2027-01-01T12:00'), at('2027-03-31T22:00'), 'TWY B, TWY A BTN TWY A1 AND TWY A4 CLSD'],
      ['ORD 01/012', 'KORD', at('2027-01-01T12:00'), null, 'TWY K CLSD'],
    ])
  })
  it('knows the airports that do not start with K', () => {
    const icao = (place: string) => parsePasted(`!${place} 01/001 ${place} AD AP CLSD 2701011200-2701312200`)[0].icao
    expect(['ANC', 'HNL', 'SJU', 'GUM', 'KATL', '1B9', 'DEN'].map(icao)).toEqual(['PANC', 'PHNL', 'TJSJ', 'PGUM', 'KATL', '1B9', 'KDEN'])
  })
  it('follows the hours in the text', () => {
    const [n] = parsePasted('!LAX 01/010 LAX RWY 07L/25R CLSD DLY 0700-1400 2701010700-2701311400')
    expect(['2027-01-05T06:59', '2027-01-05T07:00', '2027-01-05T14:01', '2027-02-01T08:00'].map((t) => statusAt(n, at(t)))).toEqual(['later', 'active', 'later', 'over'])
  })
})

describe('a notice that ends another', () => {
  const one = (head: string, text: string) => `(${head}\nA) SBGR B) 2701010000 C) 2701100000\nE) ${text})`
  it('cancels it', () => {
    expect(parsePasted([one('A0001/27 NOTAMN', 'TWY B CLSD'), one('A0002/27 NOTAMC A0001/27', 'TWY B CLSD CNL'), one('A0005/27 NOTAMN', 'TWY C CLSD')].join('\n\n')).map((n) => n.id)).toEqual(['A0005/27'])
  })
  it('takes its place, in any order', () => {
    const both = [one('A0003/27 NOTAMR A0001/27', 'TWY C CLSD'), one('A0001/27 NOTAMN', 'TWY B CLSD')]
    for (const order of [both, [...both].reverse()]) expect(parsePasted(order.join('\n\n')).map((n) => n.text)).toEqual(['TWY C CLSD'])
  })
})

describe('an end that is only estimated', () => {
  const one = (place: string, c: string) => parsePasted(`(A0001/27 NOTAMN\nA) ${place} B) 2701010000 C) ${c}\nE) RWY 10/28 CLSD)`)[0]
  const status = (place: string, c: string, when: string) => statusAt(one(place, c), at(when))

  it('does not end the notice: somebody has to cancel it', () => {
    expect(one('SBGR', '2701100000 EST')).toMatchObject({ to: at('2027-01-10T00:00'), estimated: true })
    expect(status('SBGR', '2701100000 EST', '2027-01-10T00:01')).toBe('active')
    expect(status('SBGR', '2701100000', '2027-01-10T00:01')).toBe('over')
  })
  it('ends it in the United States', () => {
    for (const place of ['KJFK', 'PHNL', 'TJSJ']) expect([status(place, '2701092359 EST', '2027-01-09T23:00'), status(place, '2701092359 EST', '2027-01-10T00:01')], place).toEqual(['active', 'over'])
  })
  it('still follows the hours of the day', () => {
    const [n] = parsePasted('(A0001/27 NOTAMN\nA) SBGR B) 2701010000 C) 2701100000 EST\nD) DLY 0300-0900\nE) RWY 10/28 CLSD)')
    expect(['2027-01-12T05:00', '2027-01-12T10:00'].map((t) => statusAt(n, at(t)))).toEqual(['active', 'later'])
  })
})

describe('what a notice is about', () => {
  it('is every airport of item A', () => {
    expect(parsePasted('(A0001/27 NOTAMN\nA) SBGR SBSP/SBKP B) 2701010000 C) PERM\nE) TWY A CLSD)').map((n) => [n.id, n.icao])).toEqual([['A0001/27', 'SBGR'], ['A0001/27', 'SBSP'], ['A0001/27', 'SBKP']])
    expect(parsePasted('A) SBGR GUARULHOS INTL B) 2701010000 C) PERM\nE) TWY A CLSD').map((n) => n.icao)).toEqual(['SBGR'])
  })
  it('is not the notice of another country with the same number', () => {
    const text = '(A0100/27 NOTAMN\nA) SBGR B) 2701010000 C) PERM\nE) TWY A CLSD)\n\n(A0200/27 NOTAMR A0100/27\nA) SAEZ B) 2701010000 C) PERM\nE) TWY B CLSD)'
    expect(parsePasted(text).map((n) => n.id)).toEqual(['A0100/27', 'A0200/27'])
  })
  it('goes on after an empty line, and after a taxiway that looks like an item', () => {
    const text = '(A0001/27 NOTAMN\nA) RJTT B) 2701010000 C) PERM\nE) TWY N(BTN N2 AND F),TWY P BTN A AND D)\n\nCLSD DUE TO CONST\nF) SFC G) UNL)\n\n(A0002/27 NOTAMN\nA) RJTT B) 2701010000 C) PERM\n\nE) TWY C CLSD)'
    expect(parsePasted(text).map((n) => n.text)).toEqual(['TWY N(BTN N2 AND F),TWY P BTN A AND D) CLSD DUE TO CONST', 'TWY C CLSD'])
  })
})

// The same three notices as each kind of briefing writes them. The texts are made up, in the shapes that the briefings have.
describe('notices copied from other briefings', () => {
  const now = at('2027-01-10T12:00'), read = (text: string) => parsePasted(text, '', now).map((n) => [n.id, n.icao, n.from, n.to, !!n.estimated, n.schedule, n.text])
  const from = at('2027-01-01T10:00'), to = at('2027-01-31T23:59')

  it('with the dates after the text, and when it was written', () => {
    expect(read(`SBGR   GUARULHOS INTL
A0011/27 - TWY C CLSD. 01 JAN 10:00 2027 UNTIL 31 JAN 23:59 2027. CREATED:
30 DEC 14:00 2026
A0012/27 - RWY 10R/28L CLSD DUE WIP. 01 JAN 10:00 2027 UNTIL 31 JAN 23:59 2027 ESTIMATED.
CREATED: 30 DEC 14:00 2026

SBSP   CONGONHAS
A0013/27 - TWY H CLSD. 01 JAN 10:00 2027 UNTIL UFN. CREATED: 30 DEC 14:00 2026`)).toEqual([
      ['A0011/27', 'SBGR', from, to, false, '', 'TWY C CLSD.'],
      ['A0012/27', 'SBGR', from, to, true, '', 'RWY 10R/28L CLSD DUE WIP.'],
      ['A0013/27', 'SBSP', from, null, false, '', 'TWY H CLSD.'],
    ])
  })
  it('with the dates before the text, and hours in a line of their own', () => {
    expect(read(`SBGR/GRU GUARULHOS INTL
-----------------------
1A0011/27 VALID: 01-JAN-27 1000 - 31-JAN-27 2359
TWY C CLSD DUE WIP

1A0012/27 VALID: 01-JAN-27 1000 - UFN
DAILY 0300-0900
RWY 10R/28L CLSD

KJFK/JFK NEW YORK
-----------------------
1A0013/27 VALID: 01-JAN-27 1000 - 31-JAN-27 2359 EST
TWY B CLSD`)).toEqual([
      ['A0011/27', 'SBGR', from, to, false, '', 'TWY C CLSD DUE WIP'],
      ['A0012/27', 'SBGR', from, null, false, 'DAILY 0300-0900', 'RWY 10R/28L CLSD'],
      ['A0013/27', 'KJFK', from, to, false, '', 'TWY B CLSD'],
    ])
  })
  it('with the number at the end', () => {
    const one = (id: string, twy: string) => `Q) EGTT/QMXLC/IV/M/A/000/999/5128N00027W005\nA) EGLL\nB) FROM: 27/01/01 10:00C) TO: 27/01/31 23:59 EST\nE) TWY ${twy} CLSD\n${id}`
    expect(read(`${one('A0011/27', 'B')}\n\n${one('A0012/27', 'C')}`)).toEqual([['A0011/27', 'EGLL', from, to, true, '', 'TWY B CLSD'], ['A0012/27', 'EGLL', from, to, true, '', 'TWY C CLSD']])
  })
  it.each([
    ['01/01/2027 10:00', '31/01/2027 23:59'], ['01/01/27 1000', '31/01/27 2359'], ['27/01/01 10:00', '27/01/31 23:59'], ['2027-01-01 10:00', '2027-01-31 23:59'], ['2027-01-01T10:00Z', '2027-01-31T23:59Z'],
    ['202701011000', '202701312359'], ['1 JAN 2027 10:00', '31 JAN 2027 23:59'], ['01JAN27 1000Z', '31JAN27 2359Z'], ['Jan 1, 2027 at 1000 UTC', 'Jan 31, 2027 at 2359 UTC'], ['01 ENE 2027 10:00', '31 ENE 2027 23:59'],
  ])('with a date like %s', (b, c) => {
    const wanted = [['#1', 'SBGR', from, to, false, '', 'TWY C CLSD']]
    expect(read(`A) SBGR B) ${b} C) ${c}\nE) TWY C CLSD`), 'in the items').toEqual(wanted)
    for (const text of [`TWY C CLSD\nFrom ${b} to ${c}`, `TWY C CLSD DE ${b} ATÉ ${c}`, `VALID: ${b} - ${c}\nTWY C CLSD`, `TWY C CLSD\nEffective: ${b}\nExpires: ${c}`]) expect(read(`SBGR\n${text}`), text).toEqual(wanted)
  })
  it('with the month first in the United States, and the day first elsewhere', () => {
    const when = (place: string) => parsePasted(`A) ${place} B) 02/03/2027 1000 C) 04/05/2027 1000\nE) TWY C CLSD`)[0]
    expect([when('KJFK').from, when('SBGR').from]).toEqual([at('2027-02-03T10:00'), at('2027-03-02T10:00')])
  })
  it('without taking the date of a chart for the one of the notice', () => {
    const text = 'RWY 35R CLSD. REF AIP SUP 8/23 EFFECTIVE FROM 23 MAR 2023 UNTIL 02 NOV 2023, PAGE 4'
    expect(read(text)).toEqual([['#1', '', null, null, false, '', text]])
  })
  it('without taking a word for an airport', () => {
    expect(read('(A0011/27 NOTAMN\nA) SBGR B) 2701011000 C) 2701312359\nE) TWY C CLSD\n)\nNNNN\n\n(A0012/27 NOTAMN\nB) 2701011000 C) 2701312359\nE) TWY D CLSD)').map((n) => n.slice(0, 2))).toEqual([['A0011/27', 'SBGR'], ['A0012/27', '']])
  })
  it('leaves hours alone when the line before asks for them', () => {
    expect(read('SBGR\nTWY C CLSD EXC\nMON 0300-0900')).toEqual([['#1', 'SBGR', null, null, false, '', 'TWY C CLSD EXC MON 0300-0900']])
  })
})
