// The stamp of something made: one number for everything it was made from. While it stays the same, there is no need to make it again.
import { createHash } from 'node:crypto'
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs'
import { join } from 'node:path'

const TEXT = /\.(py|sculta|ts|tsx|mjs|cpp|h|txt|json|md|html|css|xml|cmd|ps1)$/
const filesOf = (path) => (statSync(path).isDirectory() ? readdirSync(path).filter((name) => name !== '__pycache__').sort().flatMap((name) => filesOf(join(path, name))) : [path])

/** Of these files and folders, and of what else is given. Git may change the ends of the lines on Windows, and that makes no difference. */
export function stampOf(paths, ...more) {
  const hash = createHash('sha256').update(JSON.stringify(more))
  // In the same order everywhere: on Windows a \ would put some of them after the others.
  for (const file of paths.flatMap(filesOf).map((f) => f.replaceAll('\\', '/')).sort()) {
    const bytes = readFileSync(file)
    hash.update(`\n${file}\n`).update(TEXT.test(file) ? bytes.toString('utf8').replaceAll('\r\n', '\n') : bytes)
  }
  return hash.digest('hex').slice(0, 24)
}

/** A Python file of models/ and the others that it brings in. */
export function pythonOf(file, found = new Set()) {
  if (found.has(file)) return [...found]
  found.add(file)
  for (const [, from, all] of readFileSync(file, 'utf8').matchAll(/^\s*(?:from (\w+) import|import ([\w, ]+))/gm)) {
    for (const name of (from ?? all).split(',')) {
      const other = `models/${name.trim().split(' ')[0]}.py`
      if (existsSync(other)) pythonOf(other, found)
    }
  }
  return [...found]
}
