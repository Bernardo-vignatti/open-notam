// The words of notices. English, Portuguese, Spanish and the abbreviations of each country become one small vocabulary, so that the rest only has to know that one.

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

/** Words that only Spanish has. With one of them, the short ones (LA, EL, EN, Y) are words too, and not taxiways. */
const SPANISH = /\b(?:CERRAD[AO]S?|CIERRES?|CIERRAN?|CLAUSURAD[AO]S?|(?:IN)?HABILITAD[AO]S?|CALLES?|RODAJES?|PLATAFORMAS?|POSICION(?:ES)?|PUESTOS?|PUERTAS?|ESTACIONAMIENTOS?|UMBRAL(?:ES)?|CABECERAS?|AEROPUERTO|(?:IN)?DISPONIBLES?|INOPERATIV[AO]S?|INUTILIZABLES?|FUERA DE SERVICIO|INTERSECCION(?:ES)?|DESDE|HASTA|DEBIDO|EXCEPTO|ACCESOS?|CUANDO|MIENTRAS|PRIMEROS|TRAMOS?|ATERRIZAJES?|DESPEGUES?|DECOLAJES?|TRABAJOS?|MANTENIMIENTO|REPARACION(?:ES)?|REPAVIMENTACION|AVERIAD[AO]S?|LUCES|EN (?:EL|LA|LAS|LOS|PISTAS?|AERODROMO|PROXIMIDAD(?:ES)?)|ABIERT[AO]S?)\b/
/** In capitals, and without accents. */
export const isSpanish = (text: string) => SPANISH.test(text)
/** Spanish into the same vocabulary, in this order. */
const FROM_SPANISH: [RegExp, string][] = [
  [/(\bTWY )?\b(?:EL|LA|LAS|LOS)\b (?!CLSD|CERRAD)/g, '$1'], [/\bDEL\b/g, 'DE'],
  [/\b(?:PUNTOS?|POSICION(?:ES)?) DE ESPERA\b/g, 'HOLDING POINT'], [/\bPLATAFORMAS? DE (?:VIRAJE|GIRO)\b/g, 'TURN PAD'],
  [/\bCALLES? DE (?:RODAJE|RODADURA|(?:SALIDA|ENTRADA)(?: RAPIDA)?|ENLACE|ACCESO)\b(?: DE SALIDA RAPIDA\b)?|\bRODAJES?\b|\bCALLES?(?= [A-Z]{1,2}\d{0,2}\b)/g, 'TWY'],
  [/\bPISTAS? DE ATERRIZAJES?(?: Y DESPEGUES?)?\b/g, 'RWY'], [/\bPLATAFORMAS?\b/g, 'APN'],
  [/\b(?:PUESTOS?|POSICION(?:ES)?|PUERTAS?)(?: (?:DE )?(?:ESTACIONAMIENTOS?|PARQUEO|PRKG|CONTACTO|EMBARQUE))?(?: (?:DE )?(?:AERONAVES?|ACFT))?(?: REMOT[AO]S?)?\b|\bESTACIONAMIENTOS?(?= (?:N|[A-Z]{0,2}\d))/g, 'STAND'],
  [/\b(?:UMBRAL(?:ES)?|CABECERAS?)\b/g, 'THR'], [/\bAEROPUERTO\b/g, 'AD'],
  [/\b(?:CERRAD[AO]S?|CLAUSURAD[AO]S?|INHABILITAD[AO]S?)\b/g, 'CLSD'],
  [/\bNO (?:(?:ESTAN?|ESTARAN?|SE ENCUENTRAN?) )?(?:DISPONIBLES?|UTILIZABLES?|OPERATIV[AO]S?|HABILITAD[AO]S?)\b|\bFUERA DE SERV(?:ICIO)?\b|\b(?:INOPERATIV[AO]S?|INUTILIZABLES?|INDISPONIBLES?)\b/g, 'NAVBL'],
  [/\bDISPONIBLES?\b/g, 'AVBL'], [/\b(?:(?:RE)?ABIERT[AO]S?|HABILITAD[AO]S?|OPERATIV[AO]S?)\b/g, 'OPN'],
  [/\bINTERSECCION(?:ES)?\b|\bCRUCES?(?= (?:DE|CON|ENTRE)\b)/g, 'INT'], [/\bCRUCES?\b/g, 'XNG'], [/\bCON EXCEPCION DE\b|\b(?:EXCEPTO|SALVO)\b/g, 'EXC'],
  [/\b(?:A PARTIR DE|DESDE)\b/g, 'FM'], [/\bHASTA\b/g, 'UNTIL'], [/(\d[A-Z]?) AL (?=[A-Z]{0,2}\d)/g, '$1 TO '],
  [/\b(?:DEBIDO AL?|DEBIDO|(?:POR|CON) MOTIVOS? DE|[AP]O?R? ?CAUSA DE|EN RAZON DE)\b/g, 'DUE'], [/\bPOR(?= (?:TWY|RWY|PISTAS?|APN)\b)/g, 'VIA'], [/\bPOR\b(?! \d)/g, 'DUE'],
  [/\bACCESOS?(?: AL?)?(?= (?:RWY|TWY|APN|STAND|PISTAS?|PRKG)\b)/g, 'ACCESS TO'], [/\b(?:CUANDO|MIENTRAS)\b/g, 'WHEN'], [/\bPRIMEROS\b/g, 'FST'], [/\bSIGUIENTES?\b/g, 'FLW'], [/\bVER\b/g, 'SEE'], [/\bEN\b/g, 'ON'], [/\bCON\b/g, 'WITH'],
  [/\b(?:TRAMOS?|SECTOR(?:ES)?|SECCION(?:ES)?|MITAD|EXTREMOS?|LADO)\b/g, 'PORTION'],
  [/\bATERRIZAJES?\b/g, 'LDG'], [/\b(?:DESPEGUES?|DECOLAJES?)\b/g, 'TKOF'],
]

/** "E" is "and" in Portuguese, and "Y" in Spanish, but they are also taxiways: only between two things that can be joined. */
function joined(text: string, spanish: boolean): string {
  const all = text.split(' ')
  return all.map((w, i) => {
    if (w !== 'Y' && w !== 'E' && w !== '&') return w
    const before = all[i - 1] ?? '', next = all[i + 1] ?? '', after = /^(?:A|AS|O|OS)$/.test(next) ? all[i + 2] ?? '' : next
    if (!/[\w)]$/.test(before) || before === 'TWY' || before === 'AND') return w
    if (/^(?:RWY|TWY|APN|STAND|THR|AD|TKOF|LDG|DECOLAGEM|POUSO|INT)\b/.test(after) || /^(?:\d|[A-Z]{1,2}\d)/.test(next)) return 'AND'
    // "TWY X Y Z" may be three of them, and "TWY A Y B" cannot.
    return /^[A-Z]{1,2}\b/.test(next) && !/^(?:[NS][EW]|DE|DO|DA|NO|NA|EM|AD)\b/.test(next) && (w === 'Y' ? spanish || (before < 'Y') !== (next > 'Y') : !spanish && /^[A-Z]\b/.test(next)) ? 'AND' : w
  }).join(' ')
}

const WORDS: [RegExp, string][] = [
  [/\b(?:PISTAS?|FAIXAS?) DE (?:TAXI|TAXIAMENTO|ROLAMENTO)\b|\bTAXI ?(?:WAY|LANE|LINE)S?\b|\bTWY(?:S|'S)\b|\bTXLS?\b|\bT\/L\b/g, 'TWY'],
  [/\bRUNWAYS?\b|\bPISTAS?(?: DE POUSOS?(?: E DECOLAGE(?:M|NS))?)?\b|\bRWYS\b/g, 'RWY'],
  [/\b(?:PATIOS?|APRONS?|RAMPAS?|RAMPS?|TARMAC)\b/g, 'APN'],
  [/\bHOLDING BAYS?\b/g, 'HOLDING AREA'],
  [/\b(?:(?:(?:ACFT|AIRCRAFT|AIRCAFT|ACTF|PRKG|PARKING|PARK|REMOTE) )*(?:STANDS*|BAYS?|SPOTS?)|(?:ACFT|AIRCRAFT|PRKG|PARKING) STDS?|(?:(?:ACFT|AIRCRAFT) ?)?(?:PRKG|PARKING) (?:PSNS?|POSITIONS?|PLACES?)|PSNS? (?:PRKG|PARKING)|(?:POSICAO|POSICOES)(?: DE (?:ESTACIONAMENTO|PARADA))?(?: DE AERONAVES?)?|GATES?|BOX(?:ES)?)\b(?: (?:PSNS?|POSITIONS?)\b)?(?: (?:NRS?|NROS?|NO|N|NUMEROS?|NUMBERS?)\b\.?)?(?: D[EO] (?=[A-Z]?\d))?/g, 'STAND'],
  // In Brazil the parking itself has the number: "PRKG 3 AO 6", "VAGA 12", "PSN ESTACIONAMENTO 7".
  [/\b(?:(?:PSNS?|POSICAO|POSICOES|VAGAS?) (?:DE )?)?(?:PRKG(?: ACFT)?|ESTACIONAMENTOS?|VAGAS?)\b(?: (?:NRS?|N)\b\.?)?(?= [A-Z]{0,2}\d{1,3}[A-Z]?\b(?! ?(?:M|MIN|HR|KG|T|FT)\b))/g, 'STAND'],
  [/\bNR[OS]?\b\.? ?(?=[A-Z]{0,2}\d)/g, ''],
  [/\b(?:AERODROMO|AERODROME|AEROPORTO|AIRPORT|AIRFIELD|AP)\b/g, 'AD'],
  [/\b(?:CABECEIRAS?|THRESHOLDS?)\b/g, 'THR'],
  [/\bCLOSE(?= (?:FOR|DUE|TILL|UNTIL)\b)|\b(?:FECHAD[AO]S?|INTERDITAD[AO]S?|IMPRATICAVE(?:L|IS)|CLOSED|CLDS)\b/g, 'CLSD'],
  [/\b(?:NOT|NO LONGER|NAO(?: EST(?:A|AO|ARA|ARAO))?) (?:AVBL|AVAILABLE|AVAILBLE|AVLB|USABLE|USEABLE|ACCESSIBLE|IN USE|TO BE USED|DISPONIVE(?:L|IS))\b|\b(?:UNAVBL|UNAVAILABLE|UNUSABLE|INDISPONIVE(?:L|IS)|OUT OF SER(?:VICE)?|FORA DE SERVICO|UNSERVICEABLE|UNSERV|INOPERANTES?)\b|\bU\/S\b/g, 'NAVBL'],
  [/\b(?:BLOCKED|BLKD|BLOQUEAD[AO]S?|OBSTRUID[AO]S?|OBSTRUCTED)\b/g, 'BLOCKED'],
  [/\b(?:AVAILABLE|AVLB|DISPONIVE(?:L|IS))\b/g, 'AVBL'],
  [/\b(?:OPEN|OPENED|OPND|OPERATIONAL|RE-?OPENED|ABERT[AO]S?|LIBERAD[AO]S?)\b/g, 'OPN'],
  [/\b(?:INTERSECTIONS?|INTXN|JUNCTIONS?|INTERSEC?CAO|INTERSEC?COES|JUNCAO|CRUZAMENTOS?(?= (?:D[AEO]S?|COM|ENTRE)\b))\b/g, 'INT'],
  [/\b(?:ENTRE|BETWEEN|BTW|BTWN)\b/g, 'BTN'],
  [/\bFROM\b/g, 'FM'], [/\b(?:UNTIL|TILL|TIL|UP TO|ATE)\b/g, 'UNTIL'], [/\b(?:THROUGH|THROUGHT)\b/g, 'THRU'],
  [/\b(?:DEVIDO|DUE TO|DUE|POR MOTIVOS? DE|POR CAUSA D[AEO]|EM (?:VIRTUDE|RAZAO|FUNCAO) D[AEO]S?)\b/g, 'DUE'],
  [/\b(?:EXCETO|SALVO|(?:COM )?EXCECAO D[AEO]S?|EXCEPT|EXCEPTING|EXCP|EXCLUDING)\b/g, 'EXC'],
  [/\b(?:PRIMEIROS|FIRST)\b/g, 'FST'], [/\bULTIMOS\b/g, 'LAST'], [/\b(?:METADE|SETOR(?:ES)?|LADO|LATERAL|EXTREMIDADE)\b/g, 'PORTION'],
  [/\b(\d+) ?(?:METROS|METRES|METERS|METER|MTS)\b/g, '$1M'], [/\b(FST|LAST) (\d+) M\b/g, '$1 $2M'],
]

const SHUTS = /\b(?:CLSD|CLOSED|CERRAD[AO]S?|FECHAD[AO]S?|INTERDITAD[AO]S?|NAVBL|(?:NOT|NAO) (?:AVBL|AVAILABLE|DISPONIVE(?:L|IS))|FUERA DE SERVICIO|FORA DE SERVICO)\b/
const PLACE = /^\s*(?:RWY|RUNWAY|PISTA|TWY|TAXI|CALLES? DE|RODAJE|(?:ACFT |AIRCRAFT |PRKG |PARKING )?(?:STAND|BAY)|GATE|BOX|POSICION|PUESTO|POSICAO|POSICOES|APN|APRON|PATIO|PLATAFORMA|PRKG|CIERRE|FECHAMENTO)/
/** Two notices pasted one under the other, with an empty line between them and no dot. Some notices have empty lines in the middle of a sentence. */
function apart(text: string): string {
  return text.split(/\r?\n\s*\n/).reduce((all, part, i, parts) => {
    const last = parts[i - 1]
    const ends = SHUTS.test(last) && PLACE.test(part) && !/(?:[.,;:/(-]|\b(?:AND|Y|E|OR|TO|OF|ON|BTN|FM|FOR|WITH|DUE|DE|DA|DO|POR|ENTRE|DESDE|HASTA))\s*$/.test(last)
    return `${all}${ends ? '.' : ''}\n${part}`
  })
}

/** One vocabulary for everything that reads notices: RWY, TWY, APN, STAND, AD, THR, INT, CLSD, NAVBL (not available), AVBL, OPN, BTN, FM, AND, EXC, DUE. */
export function normalize(text: string): string {
  let t = ` ${apart(text.toUpperCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/X-RAY/g, 'XRAY').replace(/\bN ?[°º] ?/g, 'NR ').replace(/\bNO AVBL\b/g, 'NAVBL'))} `
    // "CLSD.TWY B" and "17AND 18" miss a space.
    .replace(/([A-Z]{3,})\.(?=[A-Z]{2})/g, '$1. ').replace(/(\d)(?=(?:AND|THRU|NOT|CLSD|CLOSED)\b)/g, '$1 ').replace(/\)(?=[A-Z])/g, ') ')
    // A list with one item on each line.
    .replace(/\n\s*[-*•]\s*/g, ' , ').replace(/\s+/g, ' ')
  const spanish = isSpanish(t)
  if (spanish) for (const [from, to] of FROM_SPANISH) t = t.replace(from, to)
  for (const [from, to] of WORDS) t = t.replace(from, to)
  t = t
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
    // "Setor norte do pátio" is "the north half of the apron".
    .replace(/\bPORTION (NORTE|SUL|SUR|LESTE|ESTE|OESTE|NORTH|SOUTH|EAST|WEST)(?= (?:D[EAO]S?|OF) )/g, '$1 PORTION')
    // Between two hours or two dates, and not two places.
    .replace(/\bBTN (?=\d{8,10}\b|(?:[01]\d|2[0-4])[0-5]\d\b)/g, 'FM ')
  return joined(t, spanish)
    // The crossings stay open, and "closed from TWY D to the north, closed" says it twice.
    .replace(/,? (?:NOT INCLUD(?:ED|ING)|NO INCLU(?:YE|IDAS?)) (?=INT\b)/g, ' EXC ').replace(/ CLSD (FM [^,.;]* (?:TO|UNTIL) (?:[NSEW]|NORTH|SOUTH|EAST|WEST|NORTE|SUR|ESTE|OESTE)) CLSD(?= |$)/g, ' CLSD $1')
    // "Closure of RWY 10/28" is "closed RWY 10/28".
    .replace(/(^ ?|[.;] )(?:CLOSURE|CIERRES?|SE CIERRAN?|FECHAMENTOS?|INTERDICAO)(?: (?:TEMPORAL|TEMPORARI[AO]|TOTAL|COMPLETO|PROGRAMAD[AO]|H24))*( PARCIAL)?(?: (?:OF|D[AEO]S?))?(?: THE)? (?=(?:PORTION|RWY|TWY|STAND|APN|AD)\b)/g, (_, start: string, part?: string) => `${start}CLSD ${part ? 'PORTION OF ' : ''}`)
    .replace(/\s+/g, ' ')
}
