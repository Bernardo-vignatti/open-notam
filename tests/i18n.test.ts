import { readdirSync, readFileSync } from 'node:fs'
import { describe, expect, it } from 'vitest'
import { pt } from '../src/shared/pt.ts'

const files = readdirSync('src', { recursive: true, encoding: 'utf8' }).filter((f) => /\.tsx?$/.test(f) && !/[\\/](pt|i18n)\.ts$/.test(f))
const code = files.map((f) => readFileSync(`src/${f}`, 'utf8')).join('\n')
const used = new Set([...code.matchAll(/\bt\('((?:[^'\\]|\\.)*)'/g)].map((m) => m[1]))
const holes = (s: string) => [...s.matchAll(/\{\w+\}/g)].map((m) => m[0]).sort()

describe('languages', () => {
  it('has Portuguese for every text, and no leftovers', () => {
    expect(used.size).toBeGreaterThan(10)
    expect(Object.keys(pt).sort()).toEqual([...used].sort())
  })
  it('keeps the same blanks in both languages', () => {
    for (const [en, br] of Object.entries(pt)) expect(holes(br), en).toEqual(holes(en))
  })
})
