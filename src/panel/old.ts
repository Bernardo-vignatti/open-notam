// What the browser inside MSFS 2020 (Coherent GT, as Chrome 49) does not have and this code uses.
// tsconfig.panel.json makes sure that nothing else from after 2015 gets in.
type Any = any // eslint-disable-line
const add = (to: Any, name: string, value: unknown) => { if (!(name in to)) Object.defineProperty(to, name, { value, configurable: true, writable: true }) }

const flat = (list: Any[], depth: number): Any[] => list.reduce((all: Any[], x) => all.concat(Array.isArray(x) && depth > 1 ? flat(x, depth - 1) : x), [])
add(Array.prototype, 'flat', function (this: Any[], depth = 1) { return flat(this, depth) })
add(Array.prototype, 'flatMap', function (this: Any[], each: Any, self?: unknown) { return flat(Array.prototype.map.call(this, each, self), 1) })
add(Array.prototype, 'includes', function (this: Any[], x: unknown) { return this.some((y) => y === x || (x !== x && y !== y)) })
add(Array.prototype, 'at', function (this: Any[], i: number) { return this[i < 0 ? this.length + i : i] })
add(Array.prototype, 'toSorted', function (this: Any[], by?: Any) { return this.slice().sort(by) })
add(Object, 'entries', (o: Any) => Object.keys(o).map((k) => [k, o[k]]))
add(Object, 'values', (o: Any) => Object.keys(o).map((k) => o[k]))
add(String.prototype, 'padStart', function (this: string, length: number, fill = ' ') { let s = String(this); while (s.length < length) s = fill + s; return s })
add(String.prototype, 'matchAll', function (this: string, search: RegExp) {
  const text = String(this), again = new RegExp(search.source, search.flags), found: RegExpExecArray[] = []
  for (let m = again.exec(text); m; m = again.exec(text)) { found.push(m); if (!m[0]) again.lastIndex++ }
  return found
})
add(Promise, 'allSettled', (all: Any[]) => Promise.all(all.map((p) => Promise.resolve(p).then((value) => ({ status: 'fulfilled', value }), (reason) => ({ status: 'rejected', reason })))))
add(window, 'queueMicrotask', (work: () => void) => { void Promise.resolve().then(work) })
