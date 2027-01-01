// Draws the map of the roadmap, in both languages: the Americas, whose way of setting up works comes in the beta. Needs Playwright with Chromium.
import { readFile } from 'node:fs/promises'
import { createRequire } from 'node:module'
import { execSync } from 'node:child_process'

const TEXTS = {
  'docs/americas.png': { title: 'The Americas', stage: 'In the beta', parts: ['North America', 'Central America and Caribbean', 'South America'] },
  'docs/americas.pt-BR.png': { title: 'Américas', stage: 'Na beta', parts: ['América do Norte', 'América Central e Caribe', 'América do Sul'] },
}
/** The countries of each part as the map calls them, where its name goes (degrees east and north), and where a line from there leads to. */
const PARTS = [
  [[-100, 50], null, 'Canada,United States of America,Mexico,Bermuda,St. Pierre and Miquelon'],
  [[-121, 3], [-85.5, 13], 'Anguilla,Antigua and Barb.,Aruba,Bahamas,Barbados,Belize,British Virgin Is.,Cayman Is.,Costa Rica,Cuba,Curaçao,Dominica,Dominican Rep.,El Salvador,Grenada,Guatemala,Haiti,Honduras,Jamaica,Montserrat,Nicaragua,Panama,Puerto Rico,Saint Lucia,Sint Maarten,St-Barthélemy,St-Martin,St. Kitts and Nevis,St. Vin. and Gren.,Trinidad and Tobago,Turks and Caicos Is.,U.S. Virgin Is.'],
  [[-58, -12], null, 'Argentina,Bolivia,Brazil,Chile,Colombia,Ecuador,Falkland Is.,Guyana,Paraguay,Peru,Suriname,Uruguay,Venezuela'],
]
const FRENCH = [-75, -50, 2, 20] // French Guiana, Guadeloupe and Martinique are a part of France there: degrees west, east, south and north

const W = 1200, H = 760, K = 303, MIDDLE = [-84, 15]
const rad = (v) => v * Math.PI / 180
/** Lambert's projection, which keeps every country as big as it is: x and y on the picture. */
function at([east, north]) {
  const l = rad(east - MIDDLE[0]), p = rad(north), o = rad(MIDDLE[1]), k = K * Math.sqrt(2 / (1 + Math.sin(o) * Math.sin(p) + Math.cos(o) * Math.cos(p) * Math.cos(l)))
  return [715 + k * Math.cos(p) * Math.sin(l), 374 - k * (Math.cos(o) * Math.sin(p) - Math.sin(o) * Math.cos(p) * Math.cos(l))]
}

const { transform: { scale, translate }, arcs, objects } = JSON.parse(await readFile('node_modules/world-atlas/countries-50m.json', 'utf8'))
const lines = arcs.map((arc) => { let x = 0, y = 0; return arc.map(([a, b]) => [(x += a) * scale[0] + translate[0], (y += b) * scale[1] + translate[1]]) })
const ring = (ids) => ids.flatMap((i, n) => { const line = i < 0 ? [...lines[~i]].reverse() : lines[i]; return n ? line.slice(1) : line })
const names = PARTS.flatMap((part) => part[2].split(',')), there = new Map(objects.countries.geometries.map((g) => [g.properties.name, g]))
const lost = names.filter((name) => !there.has(name))
if (lost.length) throw new Error(`The map has no ${lost.join(', ')}`)
const shape = [...names, 'France'].flatMap((name) => {
  const { type, arcs: pieces } = there.get(name)
  return (type === 'Polygon' ? [pieces] : pieces).map((rings) => rings.map(ring)).filter(([[[x, y]]]) => name !== 'France' || (x > FRENCH[0] && x < FRENCH[1] && y > FRENCH[2] && y < FRENCH[3]))
}).map((rings) => `<path d="${rings.map((points) => `M${points.map((p) => at(p).map((v) => v.toFixed(1)).join()).join('L')}Z`).join('')}"/>`).join('')

let chromium
try { ({ chromium } = await import('playwright')) } catch { ({ chromium } = createRequire(execSync('npm root -g').toString().trim() + '/')('playwright')) }
const font = async (weight) => `@font-face{font-family:B612;font-weight:${weight};src:url(data:font/woff2;base64,${(await readFile(`node_modules/@fontsource/b612/files/b612-latin-${weight}-normal.woff2`)).toString('base64')})}`
const fonts = (await font(400)) + (await font(700))

function picture({ title, stage, parts }) {
  const label = (name, i) => {
    const [x, y] = at(PARTS[i][0]), to = PARTS[i][1] && at(PARTS[i][1]), wide = name.length * 10.2 + 28
    return `${to ? `<path d="M${x} ${y}L${to}" stroke="#e3e5e8" stroke-width="1.5"/><circle cx="${to[0]}" cy="${to[1]}" r="4" fill="#e3e5e8"/>` : ''}
      <rect x="${x - wide / 2}" y="${y - 17}" width="${wide}" height="34" rx="6" fill="#1a1c20"/><text x="${x}" y="${y + 6}" text-anchor="middle" font-size="17" fill="#e3e5e8">${name}</text>`
  }
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" font-family="B612"><rect width="${W}" height="${H}" rx="20" fill="#1a1c20"/>
    <g fill="#f5b81f" stroke="#1a1c20" stroke-width=".9" stroke-linejoin="round">${shape}</g>
    ${parts.map(label).join('')}
    <text x="64" y="${H - 104}" font-size="46" font-weight="700" fill="#f5b81f">${title}</text><rect x="64" y="${H - 73}" width="20" height="20" rx="5" fill="#f5b81f"/><text x="96" y="${H - 56}" font-size="21" fill="#e3e5e8">${stage}</text></svg>`
}

const browser = await chromium.launch()
for (const [path, texts] of Object.entries(TEXTS)) {
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 2 })
  await page.setContent(`<style>${fonts}*{margin:0}svg{display:block}</style>${picture(texts)}`)
  await page.evaluate(() => document.fonts.ready)
  await page.screenshot({ path, omitBackground: true })
  await page.close()
}
await browser.close()
