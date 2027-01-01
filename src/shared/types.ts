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

/** One notice, with the items of the ICAO format. Times are UTC, in milliseconds. */
export interface Notam {
  id: string
  icao: string
  from: number | null
  /** Null when it is permanent. */
  to: number | null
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
export type Job = 'resurfacing' | 'slab' | 'repair' | 'trench' | 'lights' | 'general'
/** 1: getting ready. 2: opening the pavement. 3: building it again. 4: finishing. */
export type Stage = 1 | 2 | 3 | 4

/** Something a notice puts at the airport. `at` is null when it does not give coordinates. */
export interface Site {
  /** `blocked`: something lies in the way, such as an aircraft that broke down or a hole. */
  kind: 'crane' | 'works' | 'blocked'
  at: Point | null
  /** Where two of them meet, or the stand, when that is how the notice says the place. */
  meets?: [Reference, Reference]
  stand?: string
  /** As big as an aircraft. */
  wide?: boolean
  /** The notice says nobody gets past. */
  shut?: boolean
  /** It is a hole in the pavement. */
  hole?: boolean
  /** For a crane: a tower crane, or surely not one. Unset when the notice does not say. */
  tower?: boolean
  /** How long it stays. */
  lasts?: Closure['lasts']
  /** For `works`: what people do there. */
  job?: Job
  source?: string
}

export type ObjectKind =
  | 'runway-x' | 'barrier' | 'cone' | 'fence' | 'excavator' | 'roller' | 'dump-truck' | 'crane' | 'tower-crane' | 'light-tower' | 'pickup'
  | 'workers' | 'workers-survey' | 'workers-kneel' | 'workers-rake' | 'workers-guide' | 'workers-talk' | 'workers-walk'
  | 'traffic-drum' | 'van' | 'wheel-loader' | 'paver' | 'milling-machine' | 'backhoe-loader' | 'concrete-mixer' | 'crane-lorry' | 'soil-heap' | 'gravel-heap' | 'concrete-barrier' | 'pipes' | 'pallets' | 'container' | 'portable-toilet' | 'cable-drum' | 'arrow-board' | 'generator' | 'barricade'
  | 'cracks' | 'pothole' | 'patch' | 'milled-strip' | 'fresh-asphalt' | 'new-slab' | 'trench' | 'cable-cut'
export interface PlannedObject extends Placement { kind: ObjectKind; source?: string }

/** Why something in a notice is not in the simulator, or not all of it. */
export interface Problem {
  what: 'no-runway' | 'no-taxiway' | 'no-stand' | 'which-apron' | 'unknown-stretch' | 'open-runway' | 'still-open' | 'only-for-some' | 'too-many' | 'repeated' | 'no-place' | 'too-far' | 'in-the-way'
  name: string
  source?: string
}

export interface NotamView {
  notam: Notam
  /** `unclear`: the hours could not be understood. */
  status: 'active' | 'later' | 'over' | 'unclear'
  closures: Closure[]
  sites: Site[]
  objects: number
  problems: Problem[]
}

/** A flight plan from SimBrief. */
export interface Plan { airports: string[]; notams: Notam[] }

export interface AppState {
  version: string
  link: LinkState
  simulator: string
  airport: Airport | null
  loading: boolean
  error: string
  notams: NotamView[]
  /** What should be in the simulator now, and how much of it is. */
  objects: PlannedObject[]
  placed: number
  /** The simulator refused an object: the models are not in the Community folder. */
  missingModels: boolean
  simbrief: {
    user: string
    status: 'off' | 'loading' | 'ok' | 'no-notams' | 'unknown-user' | 'failed'
    /** Of the latest plan: origin, destination and alternates. */
    airports: string[]
  }
}
