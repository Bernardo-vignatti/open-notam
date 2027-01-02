// The airport from above, north up, in metres, with every object at its real size.
import type { ComponentChildren } from 'preact'
import { memo } from 'preact/compat'
import { useEffect, useMemo, useRef, useState } from 'preact/hooks'
import { delta, distance, runwayEnds } from '../shared/geo.ts'
import { t } from '../shared/i18n.ts'
import { objectAt } from '../shared/notam/acts.ts'
import { roomOf } from '../shared/notam/works.ts'
import type { Airport, ObjectKind, PlannedObject, Point } from '../shared/types.ts'
import { paintOf } from './words.ts'

/** `size` is how many metres fit on the shorter side of the frame. */
interface View { x: number; y: number; size: number }
interface Box { x: number; y: number; width: number; height: number }
type Spot = readonly [number, number]

/** Metres from the tower of a crane to the end of its jib, and to the end of the other side. */
const JIB = { crane: [30, 0], 'tower-crane': [50, 14] } as Partial<Record<ObjectKind, [number, number]>>

const box = (spots: Spot[], least: number): Box => {
  const xs = spots.map((p) => p[0]), ys = spots.map((p) => p[1])
  const left = Math.min(...xs), right = Math.max(...xs), top = Math.min(...ys), bottom = Math.max(...ys)
  return { x: (left + right) / 2, y: (top + bottom) / 2, width: Math.max(right - left, least), height: Math.max(bottom - top, least) }
}

/** What does not change while the objects do. The widths grow as it moves away, so that nothing disappears. */
const Ground = memo(({ airport, at, scale }: { airport: Airport; at: (p: Point) => Spot; scale: number }) => {
  const line = (a: Spot, b: Spot) => ({ x1: a[0], y1: a[1], x2: b[0], y2: b[1] })
  const taxiways = airport.taxiways.filter((x) => x.kind !== 'runway')
  // The name of each taxiway goes on its longest piece.
  const names = new Map<string, { at: Spot; length: number }>()
  for (const x of taxiways) {
    const length = distance(x.from, x.to), a = at(x.from), b = at(x.to)
    if (x.name && length > (names.get(x.name)?.length ?? 0)) names.set(x.name, { at: [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], length })
  }
  const font = scale * 0.024
  return (
    <g>
      {taxiways.map((x, i) => <line key={i} class={`taxi ${x.kind}`} {...line(at(x.from), at(x.to))} stroke-width={Math.max(x.width, scale / 200)} />)}
      {taxiways.map((x, i) => <line key={i} class="taxi-line" {...line(at(x.from), at(x.to))} stroke-width={Math.max(0.4, scale / 1400)} />)}
      {airport.runways.map((r) => {
        const ends = runwayEnds(r).map(at), width = Math.max(r.width, scale / 70)
        return (
          <g key={r.ends.join('-')}>
            <line class="runway-edge" {...line(ends[0], ends[1])} stroke-width={width} />
            <line class="runway" {...line(ends[0], ends[1])} stroke-width={width * 0.9} />
            <line class="runway-line" {...line(ends[0], ends[1])} stroke-width={Math.max(0.9, scale / 900)} stroke-dasharray={`${Math.max(30, scale / 60)} ${Math.max(20, scale / 90)}`} />
          </g>
        )
      })}
      {scale < 700 && airport.stands.map((s, i) => { const [x, y] = at(s); return <text key={i} class="stand-name" x={x} y={y} font-size={scale * 0.03}>{s.name}</text> })}
      {scale > 420 && scale < 5000 && [...names].map(([name, spot]) => spot.length > font * 2.4 && (
        <g key={name}>
          <rect class="taxi-sign" x={spot.at[0] - font * (0.35 + 0.33 * name.length)} y={spot.at[1] - font * 0.72} width={font * (0.7 + 0.66 * name.length)} height={font * 1.44} rx={font * 0.2} stroke-width={font * 0.1} />
          <text class="taxi-name" x={spot.at[0]} y={spot.at[1] + font * 0.36} font-size={font}>{name}</text>
        </g>
      ))}
      {airport.runways.map((r) => {
        const ends = runwayEnds(r).map(at), size = scale * 0.032
        return [0, 1].map((i) => {
          const [a, b] = [ends[i], ends[1 - i]], far = distance(...runwayEnds(r)) || 1
          return <text key={r.ends[i]} class="runway-name" x={a[0] + ((a[0] - b[0]) / far) * size * 1.5} y={a[1] + ((a[1] - b[1]) / far) * size * 1.5 + size * 0.35} font-size={size}>{r.ends[i]}</text>
        })
      })}
    </g>
  )
})

function Thing({ o, spot: [x, y], scale, faded, pick }: { o: PlannedObject; spot: Spot; scale: number; faded: boolean; pick: () => void }) {
  const paint = paintOf(o.kind), turn = `translate(${x.toFixed(2)} ${y.toFixed(2)}) rotate(${Math.round(o.heading)})`, least = scale * 0.0045, jib = JIB[o.kind]
  if (o.kind === 'runway-x') {
    const arm = Math.max(3, scale * 0.015)
    return <g class={faded ? 'faded' : ''} transform={turn} onClick={pick}><path class="lit-x-glow" d={`M${-arm} ${-arm}L${arm} ${arm}M${arm} ${-arm}L${-arm} ${arm}`} stroke-width={arm * 1.1} /><path class="lit-x" d={`M${-arm} ${-arm}L${arm} ${arm}M${arm} ${-arm}L${-arm} ${arm}`} stroke-width={arm * 0.55} /></g>
  }
  const { front, back, side } = roomOf(o, o.kind), half = Math.max(side, least), ahead = Math.max(front, least), behind = Math.max(back, least)
  return (
    <g class={faded ? 'faded' : ''} transform={turn} onClick={pick}>
      {jib && <line class="jib" x1="0" y1={-jib[0]} x2="0" y2={jib[1]} stroke-width={Math.max(1.4, scale / 420)} />}
      {jib ? <circle class="crane" r={Math.max(side, scale * 0.009)} stroke-width={Math.max(0.8, scale * 0.003)} /> : <rect class={paint} x={-half} y={-ahead} width={2 * half} height={ahead + behind} rx={Math.min(half, ahead) * 0.25} />}
    </g>
  )
}

/** The frame in pixels, and how big the person wants the letters. */
const useSize = (ref: { current: Element | null }) => {
  const [shape, setShape] = useState({ width: 400, height: 240, letters: 1 })
  useEffect(() => {
    const look = () => { const r = ref.current?.getBoundingClientRect(); if (r && r.width && r.height) setShape({ width: r.width, height: r.height, letters: parseFloat(getComputedStyle(ref.current!).fontSize) / 16 }) }
    look()
    window.addEventListener('resize', look)
    return () => window.removeEventListener('resize', look)
  }, [])
  return shape
}

export function AirportMap({ airport, objects: given, picked, pick, children }: { airport: Airport; objects: PlannedObject[]; picked: string | null; pick: (source: string) => void; children?: ComponentChildren }) {
  const frame = useRef<HTMLDivElement>(null), { width, height, letters } = useSize(frame), shorter = Math.min(width, height)
  // What goes about is where it would be at the start of the clock, where no two of them are in one place.
  const objects = useMemo(() => given.map((o) => objectAt(o, 0)), [given])
  const at = useMemo(() => (p: Point): Spot => { const { east, north } = delta(airport, p); return [east, -north] }, [airport])
  const everything = useMemo(() => {
    const all = [...airport.runways.flatMap((r) => runwayEnds(r).map(at)), ...airport.taxiways.flatMap((x) => [at(x.from), at(x.to)])]
    return box(all.length ? all : [[0, 0]], 400)
  }, [airport])
  /** Where an object is and, for a crane, how far its jib goes. */
  const reach = (o: PlannedObject): Spot[] => { const [x, y] = at(o), jib = JIB[o.kind]?.[0] ?? 0, turn = (o.heading * Math.PI) / 180; return [[x, y], [x + jib * Math.sin(turn), y - jib * Math.cos(turn)]] }
  const mine = picked === null ? [] : objects.filter((o) => o.source === picked)
  // There are names around the runways.
  const fit = (b: Box): View => ({ x: b.x, y: b.y, size: Math.max((b.width * shorter) / Math.max(width - 92 * letters, width / 2), (b.height * shorter) / Math.max(height - 60 * letters, height / 2)) })
  const whole = fit(everything)
  // A notice with nothing placed has nowhere to go to.
  const [view, setView] = useState(whole), drag = useRef<{ x: number; y: number; view: View; moved: boolean } | null>(null)
  useEffect(() => setView(mine.length ? fit(box(mine.flatMap(reach), 90)) : whole), [airport, picked, mine.length, width, height])

  const perPixel = view.size / shorter, wide = perPixel * width, tall = perPixel * height, scale = perPixel * 420 * letters
  const zoom = (times: number) => setView((v) => ({ ...v, size: Math.min(whole.size * 1.5, Math.max(40, v.size * times)) }))
  const start = (e: MouseEvent) => { drag.current = { x: e.clientX, y: e.clientY, view, moved: false } }
  const move = (e: MouseEvent) => {
    const d = drag.current
    if (!d || !e.buttons) { drag.current = null; return }
    if (Math.abs(e.clientX - d.x) + Math.abs(e.clientY - d.y) > 4) d.moved = true
    if (d.moved) setView({ ...d.view, x: d.view.x - (e.clientX - d.x) * perPixel, y: d.view.y - (e.clientY - d.y) * perPixel })
  }
  return (
    <>
      <div class="map" ref={frame} onMouseDown={start} onMouseMove={move} onWheel={(e) => { e.preventDefault(); zoom(e.deltaY > 0 ? 1.25 : 0.8) }}>
        <svg role="img" aria-label={t('Map of {icao}', { icao: airport.icao })} width={width} height={height} viewBox={`${view.x - wide / 2} ${view.y - tall / 2} ${wide} ${tall}`}>
          <Ground airport={airport} at={at} scale={scale} />
          {objects.map((o, i) => <Thing key={i} o={o} spot={at(o)} scale={scale} faded={picked !== null && mine.length > 0 && o.source !== picked} pick={() => { if (!drag.current?.moved && o.source !== undefined) pick(o.source) }} />)}
        </svg>
      </div>
      <div class="legend">
        {children}
        <div class="zoom">
          <button type="button" aria-label={t('Zoom in')} onClick={() => zoom(0.6)}>+</button>
          <button type="button" aria-label={t('Zoom out')} onClick={() => zoom(1.7)}>−</button>
          <button type="button" aria-label={t('Whole airport')} onClick={() => setView(whole)}><i class="fit" /></button>
        </div>
      </div>
    </>
  )
}
