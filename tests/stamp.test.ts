import { mkdtempSync, mkdirSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { afterAll, describe, expect, it } from 'vitest'
// @ts-expect-error plain JavaScript, used by the scripts
import { pythonOf, stampOf } from '../scripts/stamp.mjs'

const dir = mkdtempSync(join(tmpdir(), 'stamp-'))
afterAll(() => rmSync(dir, { recursive: true, force: true }))

describe('what has to be made again', () => {
  const file = (name: string, text: string) => writeFileSync(join(dir, name), text)
  it('only changes when the files do', () => {
    mkdirSync(join(dir, '__pycache__'))
    file('model.py', 'a\nb\n')
    const first = stampOf([dir], 1)
    expect(stampOf([dir], 1)).toBe(first)
    // Git on Windows writes other ends of line, and Python leaves things of its own.
    file('model.py', 'a\r\nb\r\n')
    file('__pycache__/model.pyc', 'x')
    expect(stampOf([dir], 1)).toBe(first)
    expect(stampOf([dir], 2)).not.toBe(first)
    file('model.py', 'a\nc\n')
    expect(stampOf([dir], 1)).not.toBe(first)
    file('model.py', 'a\nb\n')
    file('more.py', '')
    expect(stampOf([dir], 1)).not.toBe(first)
  })
  it('does not mind the order, which is not the same on Windows', () => {
    expect(stampOf(['scripts/stamp.mjs', 'models/lib.sculta'])).toBe(stampOf(['models/lib.sculta', 'scripts/stamp.mjs']))
  })
  it('knows which shared files each model uses', () => {
    expect(pythonOf('models/workers/model.py')).toEqual(expect.arrayContaining(['models/people.py', 'models/figure.py', 'models/acts.py', 'models/kit.py', 'models/shape.py']))
    expect(pythonOf('models/excavator/model.py')).not.toContain('models/people.py')
    expect(pythonOf('models/pothole/model.py')).toContain('models/ground.py')
    expect(pythonOf('models/bake.py')).toEqual(expect.arrayContaining(['models/moves.py', 'models/pieces.py', 'models/device.py']))
  })
})
