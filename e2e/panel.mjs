// Opens the page of the add-on as the game would, in a browser with what the one of MSFS 2020 lacks taken away, next to a make-believe module.
// Usage: npm run test:panel     (SHOTS=folder keeps the screens; PANEL_LANGUAGE=pt-BR for Portuguese)
import assert from 'node:assert/strict'
import { execSync } from 'node:child_process'
import { existsSync, mkdirSync, readFileSync } from 'node:fs'
import { createServer } from 'node:http'
import { createRequire } from 'node:module'
import { extname, join } from 'node:path'

let chromium
try { ({ chromium } = await import('playwright')) } catch { ({ chromium } = createRequire(execSync('npm root -g').toString().trim() + '/')('playwright')) }
const shots = process.env.SHOTS, locale = process.env.PANEL_LANGUAGE ?? 'en-US', pt = locale === 'pt-BR', say = (en, br) => (pt ? br : en)
if (shots) mkdirSync(shots, { recursive: true })

// The simulator has its own files at /JS, /SCSS and /templates: here one of them is the make-believe module, and the others are empty.
const TYPE = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.woff2': 'font/woff2' }
const site = createServer((q, a) => {
  const path = decodeURIComponent(new URL(q.url, 'http://x').pathname), file = path === '/JS/coherent.js' ? '.package/demo/Pretend.js' : join('.package/PackageSources/html_ui', path)
  const ours = path === '/JS/coherent.js' || path.startsWith('/InGamePanels/OpenNOTAM/')
  a.writeHead(ours && !existsSync(file) ? 404 : 200, { 'content-type': TYPE[extname(path)] ?? 'application/octet-stream' }).end(ours && existsSync(file) ? readFileSync(file) : '')
})
await new Promise((done) => site.listen(0, '127.0.0.1', done))

/** Chrome 49 has none of these. Taken from the page before anything of it runs. */
const age = () => {
  for (const name of ['flat', 'flatMap', 'at', 'toSorted', 'toReversed', 'toSpliced', 'with', 'findLast', 'findLastIndex']) delete Array.prototype[name]
  for (const name of ['padStart', 'padEnd', 'matchAll', 'replaceAll', 'at', 'trimStart', 'trimEnd']) delete String.prototype[name]
  for (const name of ['entries', 'values', 'fromEntries', 'hasOwn', 'groupBy', 'getOwnPropertyDescriptors']) delete Object[name]
  for (const name of ['allSettled', 'any', 'withResolvers', 'try']) delete Promise[name]
  delete Promise.prototype.finally
  for (const name of ['append', 'prepend', 'replaceChildren', 'toggleAttribute', 'getAttributeNames', 'scrollTo', 'attachShadow']) delete Element.prototype[name]
  delete Node.prototype.getRootNode
  delete NodeList.prototype.forEach
  for (const name of ['queueMicrotask', 'structuredClone', 'requestIdleCallback', 'ResizeObserver', 'IntersectionObserver', 'AbortController', 'AbortSignal', 'customElements']) delete window[name]
}

// PANEL_BROWSER=chrome uses the one installed on this PC.
const browser = await chromium.launch({ channel: process.env.PANEL_BROWSER }), errors = []
const watchdog = setTimeout(() => { console.error('Timed out'); process.exit(1) }, 50_000)
try {
  const p = await browser.newPage({ viewport: { width: 460, height: 800 }, locale })
  p.setDefaultTimeout(6_000)
  p.on('pageerror', (e) => errors.push(e.stack))
  p.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()) })
  p.on('response', (r) => { if (r.status() >= 400) errors.push(`${r.status()} ${r.url()}`) })
  await p.addInitScript(age)
  await p.addInitScript(() => { const look = document.createElement('style'); look.textContent = 'html, body { height: 100%; margin: 0 } ingame-ui { display: block; height: 100% }'; document.addEventListener('DOMContentLoaded', () => document.head.appendChild(look)) })
  const shot = async (name) => {
    const over = await p.evaluate(() => { const r = document.querySelector('.open-notam'); return [document.documentElement.scrollWidth - innerWidth, r.scrollWidth - r.clientWidth, ...[...r.querySelectorAll('.scroll')].map((x) => x.scrollWidth - x.clientWidth)] })
    assert.ok(over.every((x) => x <= 0), `${name} is wider than the panel: ${over}`)
    if (shots) await p.screenshot({ path: join(shots, `panel-${name}.png`) })
  }
  const world = () => p.evaluate(() => ({ objects: window.pretend.titles().length, x: window.pretend.titles().filter((t) => t === 'OpenNOTAM_RunwayX').length, calls: window.pretend.calls }))
  const settled = (how) => p.waitForFunction(how)
  const tab = (name) => p.getByRole('tab', { name }).click(), card = (title) => p.locator('.notice', { hasText: title })

  await p.goto(`http://127.0.0.1:${site.address().port}/InGamePanels/OpenNOTAM/OpenNOTAM.html#empty`)
  await p.locator('.link.connected').waitFor()
  await shot('1-first')

  // While somebody types, the keys are not for the aircraft.
  await p.locator('#notam-user').fill('nobody')
  assert.equal((await world()).calls.at(-1)[0], 'FOCUS_INPUT_FIELD')
  await p.locator('#notam-user').press('Enter')
  await p.getByText(say('does not know this user', 'não conhece este usuário')).waitFor()
  assert.equal((await world()).calls.at(-1)[0], 'UNFOCUS_INPUT_FIELD')

  // The plan opens its origin, and the notices put their things there.
  await p.locator('#notam-user').fill('pilot')
  await p.locator('#notam-user').press('Enter')
  const runway = card(say('Runway 10R/28L closed · resurfacing', 'Pista 10R/28L fechada · recapeamento'))
  await runway.waitFor()
  assert.deepEqual(await p.locator('.post').allTextContents(), ['SBGR', 'SBGL'])
  await settled(() => window.pretend.titles().length > 100)
  await p.getByText(say('objects in the simulator', 'objetos no simulador')).waitFor()
  const full = await world()
  assert.equal(full.x, 2)
  assert.equal(await p.locator('.lit-x').count(), 2)
  assert.ok(await card('K').getByText(say('This scenery has no taxiway K.', 'Este cenário não tem a taxiway K.')).isVisible())
  await shot('2-notices')

  // Opening one shows its text and goes to it on the map.
  const view = () => p.locator('.map svg').getAttribute('viewBox')
  const before = await view(), crane = card(say('Tower crane', 'Grua de torre'))
  await crane.locator('.title').click()
  await crane.getByText('TOWER CRANE ERECTED').waitFor()
  await p.waitForFunction((was) => document.querySelector('.map svg').getAttribute('viewBox') !== was, before)
  await crane.scrollIntoViewIfNeeded()
  await shot('3-open')
  await crane.locator('.title').click()
  await p.waitForFunction((was) => document.querySelector('.map svg').getAttribute('viewBox') === was, before)

  // Turning one off takes its things away, and only its things.
  await runway.scrollIntoViewIfNeeded()
  await runway.getByRole('switch').click()
  await settled(() => !window.pretend.titles().includes('OpenNOTAM_RunwayX'))
  assert.ok((await world()).objects > 20)
  await runway.getByRole('switch').click()
  await p.waitForFunction((n) => window.pretend.titles().length === n, full.objects)

  await tab(say('Settings', 'Ajustes'))
  await shot('4-settings')
  await p.getByRole('switch', { name: say('Works', 'Obras') }).click()
  await p.getByRole('button', { name: say('Few', 'Poucos') }).click()
  await settled(() => window.pretend.titles().length < 61 && !window.pretend.titles().some((t) => /Workers|Excavator|Paver/.test(t)))
  await p.getByRole('button', { name: say('Huge text', 'Texto enorme') }).click()
  await shot('5-huge')
  await tab(say('Notices', 'Avisos'))
  await shot('6-huge-notices')
  await tab(say('About', 'Sobre'))
  assert.ok(await p.getByText('notamo.flyingart.dev').isVisible())
  await p.evaluate(() => { const s = JSON.parse(window.GetStoredData('OPEN_NOTAM')); if (s.user !== 'pilot' || s.show.works || s.amount !== 'few' || s.text !== 'huge') throw new Error(JSON.stringify(s)) })
  await shot('7-about')

  // Another flight: the simulator took everything away, and the panel puts it back by itself.
  await p.evaluate(() => { window.pretend.newFlight() })
  await p.waitForFunction(() => window.pretend.titles().length > 20, null, { timeout: 9_000 })

  await tab(say('Notices', 'Avisos'))
  await p.locator('.post', { hasText: 'SBGL' }).click()
  await card(say('Runway 15/33 closed', 'Pista 15/33 fechada')).waitFor()
  await p.setViewportSize({ width: 1400, height: 700 })
  await shot('8-wide')
  assert.deepEqual(errors, [])
  const real = await p.evaluate(() => window.pretend.real)
  assert.equal(real, existsSync('.module/OpenNOTAM.wasm'), 'The module is there and was not used')
  console.log(`The panel works, ${real ? 'with the real module' : 'without the module, which was not built'}`)
} finally {
  clearTimeout(watchdog)
  await browser.close()
  site.close()
}
