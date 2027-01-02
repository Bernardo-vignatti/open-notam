// Draws the world map of the roadmap, in both languages: how far each region is (see src/shared/regions.ts). Needs Playwright with Chromium.
import { readFile } from 'node:fs/promises'
import { createRequire } from 'node:module'
import { execSync } from 'node:child_process'
import { REGIONS } from '../src/shared/regions.ts'

const TEXTS = {
  'docs/world.png': { lang: 'en', stages: { beta: 'The only one in the beta', next: 'Its own cones and barriers, after the beta', later: 'Later' } },
  'docs/world.pt-BR.png': { lang: 'pt', stages: { beta: 'A única na beta', next: 'Cones e barreiras próprios, depois da beta', later: 'Mais adiante' } },
}
const FILL = { beta: '#f5b81f', next: '#8a7436', later: '#3b4047' }, NEXT_TO = { 'middle-east': '#474d56', 'southeast-asia': '#474d56', 'north-asia': '#424850', 'east-asia': '#3b4047' } // two neighbours that wait are told apart
/** The countries of each region as the map calls them, and where its name goes: degrees east and north, or beside a line to there. What is not here is not drawn. */
const PLACES = {
  americas: [-58, -11, 'Argentina,Bahamas,Belize,Bolivia,Brazil,Canada,Chile,Colombia,Costa Rica,Cuba,Dominican Rep.,Ecuador,El Salvador,Falkland Is.,Guatemala,Guyana,Haiti,Honduras,Jamaica,Mexico,Nicaragua,Panama,Paraguay,Peru,Puerto Rico,Suriname,Trinidad and Tobago,United States of America,Uruguay,Venezuela'],
  'british-isles': [-4, 54, 'Ireland,United Kingdom', -27, 60],
  europe: [16, 49, 'Albania,Austria,Belgium,Bosnia and Herz.,Bulgaria,Croatia,Cyprus,N. Cyprus,Czechia,Denmark,Estonia,Finland,France,Germany,Greece,Greenland,Hungary,Iceland,Italy,Kosovo,Latvia,Lithuania,Luxembourg,Macedonia,Moldova,Montenegro,Netherlands,Norway,Poland,Portugal,Romania,Serbia,Slovakia,Slovenia,Spain,Sweden,Switzerland,Turkey,Ukraine'],
  'north-asia': [90, 61, 'Armenia,Azerbaijan,Belarus,Georgia,Kazakhstan,Kyrgyzstan,Russia,Tajikistan,Turkmenistan,Uzbekistan'],
  'middle-east': [46, 25, 'Iran,Iraq,Israel,Jordan,Kuwait,Lebanon,Oman,Palestine,Qatar,Saudi Arabia,Syria,United Arab Emirates,Yemen'],
  africa: [20, 6, "Algeria,Angola,Benin,Botswana,Burkina Faso,Burundi,Cameroon,Central African Rep.,Chad,Congo,Côte d'Ivoire,Dem. Rep. Congo,Djibouti,Egypt,Eq. Guinea,Eritrea,Ethiopia,Gabon,Gambia,Ghana,Guinea,Guinea-Bissau,Kenya,Lesotho,Liberia,Libya,Madagascar,Malawi,Mali,Mauritania,Morocco,Mozambique,Namibia,Niger,Nigeria,Rwanda,S. Sudan,Senegal,Sierra Leone,Somalia,Somaliland,South Africa,Sudan,Tanzania,Togo,Tunisia,Uganda,W. Sahara,Zambia,Zimbabwe,eSwatini"],
  'south-asia': [78, 17, 'Afghanistan,Bangladesh,Bhutan,India,Nepal,Pakistan,Sri Lanka', 67, -4],
  'east-asia': [104, 36, 'China,Mongolia,North Korea,South Korea,Taiwan'],
  japan: [138, 37, 'Japan', 158, 41],
  'southeast-asia': [113, 4, 'Brunei,Cambodia,Indonesia,Laos,Malaysia,Myanmar,Philippines,Thailand,Timor-Leste,Vietnam'],
  oceania: [134, -25, 'Australia,Fiji,New Caledonia,New Zealand,Papua New Guinea,Solomon Is.,Vanuatu'],
}

const W = 1200, H = 560, K = 205
/** Natural Earth's own projection: x and y on the picture. */
function at([east, north]) {
  const l = (east - 8) * Math.PI / 180, p = north * Math.PI / 180, q = p * p, r = q * q
  return [W / 2 - 4 + K * l * (0.8707 - 0.131979 * q + r * (-0.013791 + r * (0.003971 * q - 0.001529 * r))), 300 - K * p * (1.007226 + q * (0.015085 + r * (-0.044475 + 0.028874 * q - 0.005916 * r)))]
}

const { transform: { scale, translate }, arcs, objects } = JSON.parse(await readFile('node_modules/world-atlas/countries-110m.json', 'utf8'))
const lines = arcs.map((arc) => { let x = 0, y = 0; return arc.map(([a, b]) => [(x += a) * scale[0] + translate[0], (y += b) * scale[1] + translate[1]]) })
const ring = (ids) => ids.flatMap((i, n) => { const line = i < 0 ? [...lines[~i]].reverse() : lines[i]; return n ? line.slice(1) : line })
// Russia and Fiji go over the line where the map ends. They stay in one piece, to the east.
const whole = (points) => { let turn = points[0][0] < -170 ? 360 : 0; return points.map(([x, y], i) => { const jump = i ? x - points[i - 1][0] : 0; turn += jump > 180 ? -360 : jump < -180 ? 360 : 0; return [x + turn, y] }) }
const shapesOf = ({ type, arcs: parts }) => (type === 'Polygon' ? [parts] : parts).map((rings) => rings.map((ids) => whole(ring(ids))))
const pathOf = (rings) => rings.map((points) => `M${points.map((p) => at(p).map((v) => v.toFixed(1)).join()).join('L')}Z`).join('')
/** ICAO gives some places a code of the region around them: French Guiana is SO, and Crimea UK. */
const elsewhere = { France: [-53, 4, 'americas'], Russia: [34, 45, 'europe'] }
const shapes = new Map(REGIONS.map(({ id }) => [id, '']))
for (const { properties: { name }, ...geometry } of objects.countries.geometries) {
  const home = Object.keys(PLACES).find((id) => PLACES[id][2].split(',').includes(name))
  if (!home) continue
  for (const rings of shapesOf(geometry)) {
    const [east, north, other] = elsewhere[name] ?? [], middle = [0, 1].map((k) => rings[0].reduce((sum, p) => sum + p[k], 0) / rings[0].length), id = other && Math.hypot(middle[0] - east, middle[1] - north) < 3 ? other : home
    shapes.set(id, shapes.get(id) + pathOf(rings))
  }
}
const known = new Set(objects.countries.geometries.map((g) => g.properties.name)), lost = Object.values(PLACES).flatMap((p) => p[2].split(',')).filter((name) => !known.has(name))
if (lost.length) throw new Error(`The map has no ${lost.join(', ')}`)

let chromium
try { ({ chromium } = await import('playwright')) } catch { ({ chromium } = createRequire(execSync('npm root -g').toString().trim() + '/')('playwright')) }
const font = async (weight) => `@font-face{font-family:B612;font-weight:${weight};src:url(data:font/woff2;base64,${(await readFile(`node_modules/@fontsource/b612/files/b612-latin-${weight}-normal.woff2`)).toString('base64')})}`
const fonts = (await font(400)) + (await font(700))

function picture({ lang, stages }) {
  const label = ({ id, stage, [lang]: name }) => {
    const [east, north, , e = east, n = north] = PLACES[id], [x, y] = at([e, n]), [u, v] = at([east, north]), wide = name.length * 9.1 + 20, done = stage === 'beta'
    return `${e === east ? '' : `<path d="M${x} ${y}L${u} ${v}" stroke="#c9cdd2" stroke-width="1.5"/><circle cx="${u}" cy="${v}" r="3.5" fill="#c9cdd2"/>`}
      <rect x="${x - wide / 2}" y="${y - 14}" width="${wide}" height="27" rx="5" fill="${done ? '#16181b' : '#1d2024'}" stroke="${done ? '#f5b81f' : '#555b64'}" stroke-width="1.5" fill-opacity=".92"/>
      <text x="${x}" y="${y + 5}" text-anchor="middle" font-size="15" font-weight="${done ? 700 : 400}" fill="${done ? '#f5b81f' : '#e3e5e8'}">${name}</text>`
  }
  let x = 64
  const key = Object.entries(stages).map(([stage, name]) => { const from = x; x += name.length * 11 + 76; return `<rect x="${from}" y="${H - 50}" width="22" height="22" rx="5" fill="${FILL[stage]}"/><text x="${from + 33}" y="${H - 32}" font-size="19" fill="#e3e5e8">${name}</text>` }).join('')
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" font-family="B612"><rect width="${W}" height="${H}" rx="20" fill="#1a1c20"/>
    ${REGIONS.map(({ id, stage }) => { const ink = (stage === 'later' && NEXT_TO[id]) || FILL[stage]; return `<path d="${shapes.get(id)}" fill="${ink}" stroke="${ink}" stroke-width=".8" stroke-linejoin="round"/>` }).join('')}
    ${REGIONS.map(label).join('')}${key}</svg>`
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
