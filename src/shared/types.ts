export interface Point { lat: number; lon: number }

export interface Runway extends Point {
  /** Metres. */
  altitude: number
  /** Degrees, true. */
  heading: number
  length: number
  width: number
  /** The end you land on flying the heading, then the opposite one: ['10L', '28R']. */
  ends: [string, string]
}

export type TaxiKind = 'taxi' | 'runway' | 'parking' | 'closed' | 'other'

export interface TaxiSegment { kind: TaxiKind; name: string; width: number; from: Point; to: Point }

/** Where an aircraft parks. `at` is the middle of the place. */
export interface Stand extends Point {
  /** '51', 'A5', '12B'. */
  name: string
  /** Where the nose of a parked aircraft points. Degrees, true. */
  heading: number
  /** Metres. */
  radius: number
}

/** An airport the way the simulator has it loaded, which may be an add-on scenery. */
export interface Airport extends Point {
  icao: string
  name: string
  altitude: number
  runways: Runway[]
  taxiways: TaxiSegment[]
  stands: Stand[]
}

export interface Placement extends Point {
  heading: number
  /** Metres. Only used when the object is in the air. */
  altitude?: number
}

export type LinkState = 'searching' | 'connected'

/** Whoever talks to the simulator: the module inside the game or, in development, the program outside it. */
export interface Link {
  readonly state: LinkState
  readonly simulator: string
  /** Where the aircraft of the person is. Nothing when that is not known. */
  readonly aircraft?: Point | null
  /** How late it is in the flight: seconds of the day, UTC. Nothing when that is not known. */
  readonly zulu?: number | null
  /** The airports closest to the aircraft, the first one the closest. */
  near?(): Promise<string[]>
  /** The objects that the simulator took away by itself since the last time somebody asked. */
  gone?(): number[]
  /** When the simulator comes or goes. */
  on(event: 'state', listener: () => void): unknown
  start(): void
  stop(): void
  /** The airport as loaded in the simulator, or null if it has no such airport. */
  airport(icao: string): Promise<Airport | null>
  /** Places an object by its container title. Resolves to its id in the simulator. */
  place(title: string, at: Placement): Promise<number>
  remove(object: number): void
}

/** One notice, with the items of the ICAO format. Times are UTC, in milliseconds. */
export interface Notam {
  id: string
  icao: string
  from: number | null
  /** Null when it is permanent. */
  to: number | null
  /** The end is a guess: it goes on after it, until another notice cancels it or takes its place. */
  estimated?: boolean
  /** Item D, as written. Empty means the whole period. */
  schedule: string
  text: string
}

/** A place a notice refers to: the end of a runway, a runway, a taxiway or the apron. */
export interface Reference { kind: 'threshold' | 'runway' | 'taxiway' | 'apron'; name: string }

export interface Closure {
  kind: 'aerodrome' | 'runway' | 'taxiway' | 'stand' | 'apron'
  /** '10R/28L', 'B', '51'. Empty when the notice does not say. */
  name: string
  /** Only the stretch between two places. */
  between?: [Reference, Reference]
  /** Only some metres, counted from the start of a runway direction, or up to its end. */
  part?: { direction: string; which: 'first' | 'last'; metres: number }
  /** Closed for landing and takeoff only: aircraft may still taxi on it. */
  taxiable?: boolean
  /** Closed only for some: a type of aircraft, IFR, landing only... Nothing is placed for these. */
  limited?: boolean
  /** What people and machines are doing on it, if they are. */
  works?: Job | null
  /** How far those works are. */
  stage?: Stage
  /** How long it stays closed at a time. */
  lasts?: 'hours' | 'days' | 'months'
  /** The notice it came from. */
  source?: string
}

/** `general` is when the notice only says there are works. */
export type Job = 'resurfacing' | 'slab' | 'repair' | 'trench' | 'lights' | 'painting' | 'cleaning' | 'mowing' | 'general'
/** 1: getting ready. 2: opening the pavement. 3: building it again. 4: finishing. */
export type Stage = 1 | 2 | 3 | 4

/** Something a notice puts at the airport. `at` is null when it does not give coordinates. */
/** Next to what people work, when they close nothing. Without `of`, on the grass of the airport. */
export interface Beside {
  of?: Reference
  between?: [Reference, Reference]
  /** As somebody sees it who goes from the first of those places to the second, or lands that way. Or where it lies, in degrees from the north. */
  side?: 'left' | 'right' | number
  /** What it is abeam of. */
  near?: Reference
}

export interface Site {
  /** `blocked`: something lies in the way, such as an aircraft that broke down or a hole. `lights`: some are out of service. */
  kind: 'crane' | 'works' | 'blocked' | 'lights'
  at: Point | null
  /** Where two of them meet, or the stand, when that is how the notice says the place. */
  meets?: [Reference, Reference]
  stand?: string
  /** As big as an aircraft. */
  wide?: boolean
  /** The notice says nobody gets past. */
  shut?: boolean
  /** It burnt, it broke or it leaks: the fire truck comes. */
  fire?: boolean
  /** It is a hole in the pavement. */
  hole?: boolean
  /** For a crane: a tower crane, or surely not one. Unset when the notice does not say. */
  tower?: boolean
  /** For a crane: how tall it is, in metres, when the notice says it. */
  height?: number
  /** How long it stays. */
  lasts?: Closure['lasts']
  /** For `lights`: which ones. */
  lamps?: 'papi' | 'approach' | 'others'
  /** For `works` without a position: what they are next to. And where those lights are. */
  beside?: Beside
  /** For `works`: what people do there. */
  job?: Job
  source?: string
}

export type ObjectKind =
  | 'runway-x' | 'barrier' | 'cone' | 'fence' | 'excavator' | 'roller' | 'dump-truck' | 'tipping-truck' | 'crane' | 'tower-crane' | 'light-tower' | 'pickup'
  | 'workers' | 'workers-survey' | 'workers-kneel' | 'workers-rake' | 'workers-guide' | 'workers-talk' | 'workers-walk'
  | 'marker-board' | 'striped-barrier' | 'white-cone' | 'lit-cone' | 'a-barricade'
  | 'traffic-drum' | 'red-cone' | 'red-flag' | 'van' | 'wheel-loader' | 'paver' | 'milling-machine' | 'backhoe-loader' | 'concrete-mixer' | 'crane-lorry' | 'skid-steer' | 'mini-excavator' | 'utility-cart' | 'hood-truck' | 'sweeper' | 'paint-truck' | 'water-truck' | 'mower' | 'tug' | 'fire-truck' | 'soil-heap' | 'gravel-heap' | 'concrete-barrier' | 'pipes' | 'pallets' | 'container' | 'portable-toilet' | 'cable-drum' | 'arrow-board' | 'generator' | 'barricade'
  | 'cracks' | 'pit' | 'pothole' | 'patch' | 'milled-strip' | 'fresh-asphalt' | 'new-slab' | 'trench' | 'cable-cut' | 'white-line' | 'yellow-line'
/** Who works the machines: the people inside them (scripts/crew.ts). */
export type Crew = 'crew-cap' | 'crew-bun' | 'crew-helmet' | 'crew-stand'
/** `act`: what it does there, if that is not what it always does (src/shared/notam/acts.ts). One that goes about is here where its way starts. */
export interface PlannedObject extends Placement { kind: ObjectKind; act?: string; source?: string }

/** Why something in a notice is not in the simulator, or not all of it. */
export interface Problem {
  what: 'no-runway' | 'no-taxiway' | 'no-stand' | 'which-apron' | 'unknown-stretch' | 'open-runway' | 'still-open' | 'only-for-some' | 'too-many' | 'repeated' | 'no-place' | 'too-far' | 'in-the-way' | 'stays-lit'
  name: string
  source?: string
}

/** What a person may turn off: closed runways, closed taxiways and stands, people and machines at work, and cranes. */
export type Group = 'runways' | 'taxiways' | 'works' | 'cranes'
export type Amount = 'few' | 'normal' | 'many'
export interface Choices {
  show: Record<Group, boolean>
  amount: Amount
  /** `flight`: the hour is that of the flight, for who flies at another time of the day than it really is. */
  clock: 'real' | 'flight'
  /** Also what is in force today at another hour. */
  allDay: boolean
  /** The notices turned off one by one, by their key. */
  hidden: string[]
}

export interface NotamView {
  /** The same notice has the same key in the next plan. */
  key: string
  notam: Notam
  /** `unclear`: the hours could not be understood. */
  status: 'active' | 'later' | 'over' | 'unclear'
  /** It is there although it is not its hour: the person wants all of today. */
  early: boolean
  /** When that changes, if it does soon. */
  next: number | null
  closures: Closure[]
  sites: Site[]
  /** False when the person turned this one off. */
  shown: boolean
  /** What this notice is about and the person turned off for all of them. */
  off: Group[]
  objects: number
  /** How many of each it has in the simulator. */
  placed: Partial<Record<ObjectKind, number>>
  problems: Problem[]
}

/** A flight plan from SimBrief. */
export interface Plan { airports: string[]; where: Record<string, Point>; notams: Notam[] }

export interface AppState {
  version: string
  link: LinkState
  simulator: string
  airport: Airport | null
  loading: boolean
  error: string
  notams: NotamView[]
  choices: Choices
  /** What should be in the simulator now, and how much of it is. */
  objects: PlannedObject[]
  placed: number
  /** The aircraft is too far from the airport for anything to be there. */
  away: boolean
  /** The simulator refused an object: the models are not in the Community folder. */
  missingModels: boolean
  /** It took some and refused others, as when the add-ons together have placed all that it allows. */
  refused: boolean
  simbrief: {
    user: string
    status: 'off' | 'loading' | 'ok' | 'no-notams' | 'unknown-user' | 'failed'
    /** Of the latest plan: origin, destination and alternates. */
    airports: string[]
  }
}
