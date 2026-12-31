import { describe, expect, it } from 'vitest'
import { alongRunway, delta, distance, offset, runwayEnds } from '../src/shared/geo.ts'
import type { Runway } from '../src/shared/types.ts'

const here = { lat: -23.4356, lon: -46.4731 }
const runway = (heading: number): Runway => ({ ...here, altitude: 0, heading, length: 3000, width: 45, ends: ['09', '27'] })

describe('distances at airport scale', () => {
  it('goes out and back', () => {
    const { east, north } = delta(here, offset(here, 1500, -800))
    expect(east).toBeCloseTo(1500, 3)
    expect(north).toBeCloseTo(-800, 3)
  })
  it('puts north up and east to the right', () => {
    expect(offset(here, 0, 100).lat).toBeGreaterThan(here.lat)
    expect(offset(here, 100, 0).lon).toBeGreaterThan(here.lon)
  })
})

describe('points on a runway', () => {
  it('starts at the end you land on', () => {
    const [start, end] = runwayEnds(runway(90))
    expect(start.lon).toBeLessThan(end.lon) // landing on 09 is flying east
    expect(distance(start, end)).toBeCloseTo(3000, 1)
  })
  it('knows its right side at any heading', () => {
    for (const heading of [0, 74, 90, 180, 254, 359]) {
      const p = alongRunway(runway(heading), 0, 50)
      const { east, north } = delta(here, p)
      const bearing = ((heading + 90) * Math.PI) / 180
      expect(east).toBeCloseTo(50 * Math.sin(bearing), 3)
      expect(north).toBeCloseTo(50 * Math.cos(bearing), 3)
      expect(distance(here, p)).toBeCloseTo(50, 3)
    }
  })
})
