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

export interface AppState {
  version: string
  link: LinkState
  simulator: string
  airport: Airport | null
  loading: boolean
  error: string
}
