// The words of notices. English, Portuguese and the abbreviations of each country become one small vocabulary, so that the rest only has to know that one.

const LETTERS: Record<string, string> = {
  ALPHA: 'A', ALFA: 'A', BRAVO: 'B', CHARLIE: 'C', DELTA: 'D', ECHO: 'E', FOXTROT: 'F', FOXTROTT: 'F', GOLF: 'G', HOTEL: 'H', INDIA: 'I', JULIETT: 'J', JULIET: 'J', JULIETTE: 'J',
  KILO: 'K', LIMA: 'L', MIKE: 'M', NOVEMBER: 'N', OSCAR: 'O', PAPA: 'P', QUEBEC: 'Q', ROMEO: 'R', SIERRA: 'S', TANGO: 'T', UNIFORM: 'U', VICTOR: 'V', WHISKEY: 'W', WHISKY: 'W', XRAY: 'X', YANKEE: 'Y', ZULU: 'Z',
}
const DIGITS = ['ONE', 'TWO', 'THREE', 'FOUR', 'FIVE', 'SIX', 'SEVEN', 'EIGHT', 'NINE']
const SPOKEN = `(?:${Object.keys(LETTERS).join('|')})`, SPOKEN_NAME = new RegExp(`\\b${SPOKEN}(?: ${SPOKEN})*\\b(?: (\\d{1,2}|${DIGITS.join('|')})\\b)?`, 'g')

/** '9' and '27L' as '09' and '27L'. */
const padded = (end: string) => (/^\d(?!\d)/.test(end) ? `0${end}` : end)
/** Both directions of a runway are always half a turn apart, which tells '16C-34C' from a date. */
const opposite = (a: string, b: string) => Math.abs(parseInt(a, 10) - parseInt(b, 10)) === 18

const WORDS: [RegExp, string][] = [
  [/\b(?:PISTAS?|FAIXAS?) DE (?:TAXI|TAXIAMENTO|ROLAMENTO)\b|\bTAXI ?(?:WAY|LANE|LINE)S?\b|\bTWY(?:S|'S)\b|\bTXLS?\b|\bT\/L\b/g, 'TWY'],
  [/\bRUNWAYS?\b|\bPISTAS?\b|\bRWYS\b/g, 'RWY'],
  [/\b(?:PATIOS?|APRONS?|RAMPAS?|RAMPS?|TARMAC)\b/g, 'APN'],
  [/\bHOLDING BAYS?\b/g, 'HOLDING AREA'],
  [/\b(?:(?:(?:ACFT|AIRCRAFT|AIRCAFT|ACTF|PRKG|PARKING|PARK|REMOTE) )*(?:STANDS*|BAYS?|SPOTS?)|(?:ACFT|AIRCRAFT|PRKG|PARKING) STDS?|(?:(?:ACFT|AIRCRAFT) ?)?(?:PRKG|PARKING) (?:PSNS?|POSITIONS?|PLACES?)|PSNS? (?:PRKG|PARKING)|(?:POSICAO|POSICOES)(?: DE (?:ESTACIONAMENTO|PARADA))?|GATES?|BOX(?:ES)?)\b(?: (?:PSNS?|POSITIONS?)\b)?(?: (?:NRS?|NO|N|NUMEROS?|NUMBERS?)\b\.?)?/g, 'STAND'],
  // In Brazil the parking itself has the number: "PRKG 3 AO 6", "VAGA 12", "PSN ESTACIONAMENTO 7".
  [/\b(?:(?:PSNS?|POSICAO|POSICOES|VAGAS?) (?:DE )?)?(?:PRKG|ESTACIONAMENTOS?|VAGAS?)\b(?: (?:NRS?|N)\b\.?)?(?= [A-Z]{0,2}\d{1,3}[A-Z]?\b(?! ?(?:M|MIN|HR|KG|T|FT)\b))/g, 'STAND'],
  [/\bNRS?\b\.? ?(?=[A-Z]{0,2}\d)/g, ''],
  [/\b(?:AERODROMO|AERODROME|AEROPORTO|AIRPORT|AIRFIELD|AP)\b/g, 'AD'],
  [/\b(?:CABECEIRAS?|THRESHOLDS?)\b/g, 'THR'],
  [/\bCLOSE(?= (?:FOR|DUE|TILL|UNTIL)\b)|\b(?:FECHAD[AO]S?|INTERDITAD[AO]S?|IMPRATICAVE(?:L|IS)|CLOSED|CLDS)\b/g, 'CLSD'],
  [/\b(?:NOT|NO LONGER|NAO) (?:AVBL|AVAILABLE|AVAILBLE|AVLB|USABLE|USEABLE|ACCESSIBLE|IN USE|TO BE USED|DISPONIVE(?:L|IS))\b|\b(?:UNAVBL|UNAVAILABLE|UNUSABLE|INDISPONIVE(?:L|IS)|OUT OF SER(?:VICE)?|FORA DE SERVICO|UNSERVICEABLE|UNSERV)\b|\bU\/S\b/g, 'NAVBL'],
  [/\b(?:BLOCKED|BLKD|BLOQUEAD[AO]S?|OBSTRUID[AO]S?|OBSTRUCTED)\b/g, 'BLOCKED'],
  [/\b(?:AVAILABLE|AVLB|DISPONIVE(?:L|IS))\b/g, 'AVBL'],
  [/\b(?:OPEN|OPENED|OPND|OPERATIONAL|RE-?OPENED|ABERT[AO]S?|LIBERAD[AO]S?)\b/g, 'OPN'],
  [/\b(?:INTERSECTIONS?|INTXN|JUNCTIONS?|INTERSEC?CAO|INTERSEC?COES|JUNCAO)\b/g, 'INT'],
  [/\b(?:ENTRE|BETWEEN|BTW|BTWN)\b/g, 'BTN'],
  [/\bFROM\b/g, 'FM'], [/\b(?:UNTIL|TILL|TIL|UP TO|ATE)\b/g, 'UNTIL'], [/\b(?:THROUGH|THROUGHT)\b/g, 'THRU'],
  [/\b(?:DEVIDO|DUE TO|DUE)\b/g, 'DUE'],
  [/\b(?:EXCETO|EXCEPT|EXCEPTING|EXCP|EXCLUDING)\b/g, 'EXC'],
  [/\b(?:PRIMEIROS|FIRST)\b/g, 'FST'], [/\bULTIMOS\b/g, 'LAST'],
  [/\b(\d+) ?(?:METROS|METRES|METERS|METER|MTS)\b/g, '$1M'], [/\b(FST|LAST) (\d+) M\b/g, '$1 $2M'],
]

/** One vocabulary for everything that reads notices: RWY, TWY, APN, STAND, AD, THR, INT, CLSD, NAVBL (not available), AVBL, OPN, BTN, FM, AND, EXC, DUE. */
export function normalize(text: string): string {
  let t = ` ${text.toUpperCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/X-RAY/g, 'XRAY')} `
    // "CLSD.TWY B" and "17AND 18" miss a space.
    .replace(/([A-Z]{3,})\.(?=[A-Z]{2})/g, '$1. ').replace(/(\d)(?=(?:AND|THRU|NOT|CLSD|CLOSED)\b)/g, '$1 ').replace(/\)(?=[A-Z])/g, ') ')
    // A list with one item on each line.
    .replace(/\n\s*[-*•]\s*/g, ' , ').replace(/\s+/g, ' ')
  for (const [from, to] of WORDS) t = t.replace(from, to)
  return t
    .replace(/\b(\d+) ?(?:FT|FEET|PES)\b/g, (_, feet: string) => `${Math.round(Number(feet) * 0.3048)}M`)
    .replace(SPOKEN_NAME, (all, n?: string) => all.split(' ').map((w) => LETTERS[w] ?? '').join('') + (n ? (DIGITS.indexOf(n) + 1 || n) : ''))
    // Names between quotes or dashes, and glued to the word before: TWY 'C', TWY -NW-, RWY07, TWYC6, U4-CLSD.
    .replace(/['"`´]([A-Z\d]{1,5})['"`´]/g, ' $1 ').replace(/['"`´]/g, '').replace(/ -([A-Z\d]{1,4})-(?=[ ,.)]|$)/g, ' $1 ')
    .replace(/ ?-+ ?(?=(?:CLSD|NAVBL)\b)/g, ' ').replace(/([\w)])(?=\()/g, '$1 ')
    .replace(/\b(RWY|TWY|STAND|APN)-?(?=\d)/g, '$1 ').replace(/\bTWY-?(?=[A-Z]{1,2}\d{0,2}\b)/g, 'TWY ')
    // Items of a list: "-TWY A", "2. TWY B".
    .replace(/(^|[ :;,])(?:-|\(?\d{1,2}[.)] ?)(?=(?:RWY|TWY|STAND|APN|INT|PORTION|PART)\b)/g, '$1, ')
    // M2-GWY is the gateway on M2. "A7 AND A6 STANDS" are STANDS A7 AND A6.
    .replace(/\b([A-Z]{1,2}\d{1,2}[A-Z]?)-GWY\b/g, '$1')
    .replace(/(^ ?|[.,;] )((?:[A-Z]?\d{1,3}[A-Z]?|[A-Z])(?:(?: ?,| AND) (?:[A-Z]?\d{1,3}[A-Z]?|[A-Z]))*) (TWY|STAND) (?=CLSD|NAVBL|BTN)/g, '$1$3 $2 ')
    // "PSN 8, PSN 10" and "NR 8, NR 10" say the word again.
    .replace(/(,|\bAND) (?:PSN|POSITION) (?=[A-Z]?\d{1,3}[A-Z]?\b)/g, '$1 ')
    .replace(/\bRWY (?:RWY|GRASS|PAVED|ASPH|STRIP) (?=\d)/g, 'RWY ')
    .replace(/\bRWY (\d{1,2}[LRCW]?) ?- ?(\d{1,2}[LRCW]?)(?![\w/])/g, (all, a: string, b: string) => (opposite(a, b) ? `RWY ${padded(a)}/${padded(b)}` : all))
    .replace(/\b(\d{1,2}[LRCW]?) ?\/ ?(\d{1,2}[LRCW]?)(?![\w/])/g, (all, a: string, b: string) => (opposite(a, b) ? `${padded(a)}/${padded(b)}` : all))
    .replace(/\bRWY (\d[LRCW]?)(?![\w/])/g, 'RWY 0$1')
    // E-5 and OUT-3 are names with a dash, and INTL 5 and LINK 7 with a space.
    .replace(/\b(?!CAT|CODE)([A-Z]{1,4})-(\d{1,3}[A-Z]?)\b(?!-)/g, '$1$2').replace(/\bTWY (INTL|LINK|INN|OUT|INNER|OUTER|DOM) (\d{1,2})\b/g, 'TWY $1$2').replace(/\bTWY LINKS? (?=[A-Z]{1,2}\d)/g, 'TWY ')
    // "First 400 m of RWY 27" is "RWY 27 first 400 m".
    .replace(/\b(FST|LAST) (\d+M) (?:(?:OF|FM|D[AEO]|N[AO]) )?(?:THE )?RWY (\d{2}[LRC]?)(?![\w/])/g, 'RWY $3 $1 $2')
    // "E" is "and" in Portuguese, and "Y" in Spanish, but they are also taxiways: only between two things that can be joined.
    .replace(/([\w)]) (?:E|&) (?=(?:A |AS |O |OS )?(?:RWY|TWY|APN|STAND|THR|AD|TKOF|LDG|DECOLAGEM|POUSO|\d|[A-Z]\d{0,2}\b))/g, '$1 AND ').replace(/(\d[A-Z]?) Y (?=[A-Z]{0,2}\d)/g, '$1 AND ')
    .replace(/\s+/g, ' ')
}
