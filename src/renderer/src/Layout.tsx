import { delta, runwayEnds } from '../../shared/geo.ts'
import { t } from '../../shared/i18n.ts'
import type { Airport, PlannedObject, Point } from '../../shared/types.ts'

/** The airport from above, north up, in metres. */
export function Layout({ airport, objects }: { airport: Airport; objects: PlannedObject[] }) {
  const at = (p: Point) => { const { east, north } = delta(airport, p); return [east, -north] as const }
  const runways = airport.runways.map((r) => ({ r, ends: runwayEnds(r).map(at) }))
  const all = [...runways.flatMap((x) => x.ends), ...airport.taxiways.flatMap((x) => [at(x.from), at(x.to)])]
  if (!all.length) all.push([-500, -500], [500, 500])
  const xs = all.map((p) => p[0]), ys = all.map((p) => p[1])
  const left = Math.min(...xs), top = Math.min(...ys), width = Math.max(...xs) - left, height = Math.max(...ys) - top
  const size = Math.max(width, height), edge = size * 0.08, font = size * 0.026
  const line = (a: readonly [number, number], b: readonly [number, number]) => ({ x1: a[0], y1: a[1], x2: b[0], y2: b[1] })
  return (
    <svg role="img" aria-label={t('Layout of {icao}', { icao: airport.icao })} viewBox={`${left - edge} ${top - edge} ${width + 2 * edge} ${height + 2 * edge}`}>
      {airport.taxiways.map((x, i) => <line key={i} className={`taxi ${x.kind}`} {...line(at(x.from), at(x.to))} strokeWidth={Math.max(x.width, size / 250)} />)}
      {runways.map(({ r, ends: [a, b] }) => (
        <g key={r.ends.join()}>
          <line className="runway" {...line(a, b)} strokeWidth={Math.max(r.width, size / 90)} />
          {[a, b].map((p, i) => {
            const other = i ? a : b, d = Math.hypot(p[0] - other[0], p[1] - other[1]) || 1
            return <text key={i} x={p[0] + ((p[0] - other[0]) / d) * font * 1.6} y={p[1] + ((p[1] - other[1]) / d) * font * 1.6} fontSize={font} textAnchor="middle" dominantBaseline="middle">{r.ends[i]}</text>
          })}
        </g>
      ))}
      {objects.map((o, i) => {
        const [x, y] = at(o), arm = size * 0.013, crane = o.kind === 'crane' || o.kind === 'tower-crane'
        return o.kind === 'runway-x'
          ? <path key={i} className="closed-x" d={`M${x - arm} ${y - arm}l${2 * arm} ${2 * arm}M${x + arm} ${y - arm}l${-2 * arm} ${2 * arm}`} strokeWidth={arm * 0.7} />
          : <circle key={i} className={crane ? 'crane' : ['barrier', 'barricade', 'traffic-drum'].includes(o.kind) ? 'barrier' : 'works'} cx={x} cy={y} r={size * (crane ? 0.008 : 0.0035)} />
      })}
    </svg>
  )
}
