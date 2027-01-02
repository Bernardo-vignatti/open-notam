// The regions of the world, by the first letters of an ICAO code. Each will have its own machines, barriers and way of setting up a site.

/** `beta`: its style is made. `next`: it has its own cones and barriers (src/shared/notam/styles.ts), and its machines come after the beta. `later`: not started. */
export type Stage = 'beta' | 'next' | 'later'
export interface Region { id: string; en: string; pt: string; stage: Stage; icao: string[] }

// The longest code that fits wins: VT is in Southeast Asia, and the rest of V in South Asia.
export const REGIONS: Region[] = [
  { id: 'americas', en: 'Americas', pt: 'Américas', stage: 'beta', icao: ['K', 'C', 'P', 'M', 'T', 'S'] },
  { id: 'british-isles', en: 'UK and Ireland', pt: 'Reino Unido e Irlanda', stage: 'next', icao: ['EG', 'EI'] },
  { id: 'europe', en: 'Europe', pt: 'Europa', stage: 'next', icao: ['E', 'L', 'B', 'UK'] },
  { id: 'oceania', en: 'Oceania', pt: 'Oceania', stage: 'next', icao: ['Y', 'N', 'A'] },
  { id: 'japan', en: 'Japan', pt: 'Japão', stage: 'next', icao: ['RJ', 'RO'] },
  { id: 'east-asia', en: 'East Asia', pt: 'Leste da Ásia', stage: 'later', icao: ['Z', 'RK', 'RC', 'VH', 'VM'] },
  { id: 'southeast-asia', en: 'Southeast Asia', pt: 'Sudeste Asiático', stage: 'later', icao: ['W', 'RP', 'VT', 'VV', 'VL', 'VD', 'VY'] },
  { id: 'south-asia', en: 'South Asia', pt: 'Sul da Ásia', stage: 'later', icao: ['V', 'OP', 'OA'] },
  { id: 'middle-east', en: 'Middle East', pt: 'Oriente Médio', stage: 'later', icao: ['O', 'LL', 'LV'] },
  { id: 'africa', en: 'Africa', pt: 'África', stage: 'later', icao: ['D', 'F', 'G', 'H'] },
  { id: 'north-asia', en: 'North and Central Asia', pt: 'Norte e Centro da Ásia', stage: 'later', icao: ['U'] },
]

const starts = new Map(REGIONS.flatMap((region) => region.icao.map((code) => [code, region] as const)))

/** The region an airport is in, or nothing for a code that is not ICAO's. */
export function regionOf(icao: string): Region | undefined {
  const code = icao.trim().toUpperCase()
  return /^[A-Z][A-Z0-9]{3}$/.test(code) ? starts.get(code.slice(0, 2)) ?? starts.get(code[0]) : undefined
}
