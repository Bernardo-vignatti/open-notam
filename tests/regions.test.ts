import { describe, expect, it } from 'vitest'
import { REGIONS, regionOf } from '../src/shared/regions.ts'

describe('the region of an airport', () => {
  it.each([
    ['SBGR', 'americas'], ['KJFK', 'americas'], ['CYYZ', 'americas'], ['MMMX', 'americas'], ['PANC', 'americas'], ['TJSJ', 'americas'],
    ['EGLL', 'british-isles'], ['EIDW', 'british-isles'], ['LFPG', 'europe'], ['EDDF', 'europe'], ['BIKF', 'europe'], ['UKBB', 'europe'],
    ['YSSY', 'oceania'], ['NZAA', 'oceania'], ['AYPY', 'oceania'], ['RJTT', 'japan'], ['ROAH', 'japan'],
    ['ZBAA', 'east-asia'], ['RKSI', 'east-asia'], ['RCTP', 'east-asia'], ['VHHH', 'east-asia'],
    ['WSSS', 'southeast-asia'], ['VTBS', 'southeast-asia'], ['RPLL', 'southeast-asia'], ['VIDP', 'south-asia'], ['VCBI', 'south-asia'], ['OPKC', 'south-asia'],
    ['OMDB', 'middle-east'], ['LLBG', 'middle-east'], ['HECA', 'africa'], ['FAOR', 'africa'], ['GMMN', 'africa'], ['DNMM', 'africa'], ['UUEE', 'north-asia'], ['UAAA', 'north-asia'],
  ])('%s is in %s', (icao, id) => expect(regionOf(icao)?.id).toBe(id))

  it('reads small letters, and has nothing for what is no code', () => {
    expect(regionOf(' sbfl ')?.id).toBe('americas')
    for (const code of ['', 'GRU', 'XXXX', '9999', 'SBGRX']) expect(regionOf(code)).toBeUndefined()
  })

  it('has every first letter ICAO gives out, each code in one region only', () => {
    const codes = REGIONS.flatMap((r) => r.icao)
    expect(new Set(codes).size).toBe(codes.length)
    for (const letter of 'ABCDEFGHKLMNOPSTUVWYZ') expect(regionOf(`${letter}AAA`), letter).toBeDefined()
  })
})
