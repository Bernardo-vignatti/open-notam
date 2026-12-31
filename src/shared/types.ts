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

/** An airport the way the simulator has it loaded, which may be an add-on scenery. */
export interface Airport extends Point {
  icao: string
  name: string
  altitude: number
  runways: Runway[]
  taxiways: TaxiSegment[]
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
  /** There are people and machines working on it. */
  works?: boolean
  /** The notice it came from. */
  source?: string
}

/** Something a notice puts at the airport. `at` is null when it does not say where. */
export interface Site { kind: 'crane' | 'works'; at: Point | null; source?: string }

export type ObjectKind =
  | 'runway-x' | 'barrier' | 'cone' | 'fence' | 'excavator' | 'roller' | 'dump-truck' | 'crane' | 'light-tower' | 'pickup' | 'workers'
  // Modelled, and not placed by any scene yet: how a work site is laid out is still to be decided (docs/PLANO.md).
  | 'van' | 'wheel-loader' | 'soil-heap' | 'gravel-heap' | 'traffic-drum' | 'concrete-barrier' | 'pipes' | 'pallets' | 'container' | 'portable-toilet' | 'cable-drum' | 'arrow-board'
export interface PlannedObject extends Placement { kind: ObjectKind; source?: string }

/** Why something in a notice is not in the simulator, or not all of it. */
export interface Problem {
  what: 'no-runway' | 'no-taxiway' | 'unknown-stretch' | 'open-runway' | 'not-shown' | 'only-for-some' | 'too-many' | 'repeated' | 'no-place' | 'too-far' | 'in-the-way'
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
