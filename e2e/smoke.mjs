// Opens the panel in the window used for development, next to a make-believe MSFS: connects, reads an airport, loses the simulator and finds it again.
// What the panel itself does is in panel.mjs.
// Usage: npm run test:e2e     (SHOTS=folder keeps the screens; APP=path tests the installed app)
import assert from 'node:assert/strict'
import { execSync, spawn } from 'node:child_process'
import { mkdirSync, mkdtempSync } from 'node:fs'
import { createServer } from 'node:http'
import { createRequire } from 'node:module'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

let electron
try { ({ _electron: electron } = await import('playwright')) } catch { ({ _electron: electron } = createRequire(execSync('npm root -g').toString().trim() + '/')('playwright')) }
const shots = process.env.SHOTS
if (shots) mkdirSync(shots, { recursive: true })
const PORT = '5099'
const startSim = () => new Promise((done, fail) => {
  const sim = spawn(process.execPath, ['--experimental-strip-types', 'src/sim/cli.ts'], { env: { ...process.env, PORT }, stdio: ['ignore', 'pipe', 'inherit'] })
  sim.stdout.once('data', () => done(sim))
  sim.once('exit', (code) => fail(new Error(`The fake MSFS closed (${code})`)))
})
// A make-believe SimBrief, with one plan.
const plan = {
  origin: { icao_code: 'SBGR', notam: [
    { notam_id: 'F6028/26', location_icao: 'SBGR', notam_raw: '(F6028/26 NOTAMN\nA) SBGR B) 2612240000 C) 2702150900\nD) DLY 0200-0900\nE) RWY 10R/28L CLSD DUE WIP)' },
    { notam_id: 'F0002/26', location_icao: 'SBGR', notam_text: 'TWY C CLSD', date_effective: '2027-01-10T00:00:00Z', date_expire: '2027-02-10T00:00:00Z' }] },
  destination: { icao_code: 'SBRJ' }, alternate: { icao_code: 'SBGL' },
}
const simbrief = createServer((q, a) => {
  const known = new URL(q.url, 'http://x').searchParams.get('username') === 'pilot'
  a.writeHead(known ? 200 : 400, { 'content-type': 'application/json' }).end(JSON.stringify(known ? plan : { fetch: { status: 'Error: Unknown UserID' } }))
})
await new Promise((done) => simbrief.listen(0, '127.0.0.1', done))
const flags = [...(process.platform === 'linux' ? ['--no-sandbox'] : []), ...process.argv.slice(2)]
const app = await electron.launch({
  ...(process.env.APP ? { executablePath: process.env.APP, args: flags } : { executablePath: createRequire(import.meta.url)('electron'), args: ['.', ...flags] }),
  env: { ...process.env, OPEN_NOTAM_DATA: mkdtempSync(join(tmpdir(), 'open-notam-')), OPEN_NOTAM_SIM: PORT, OPEN_NOTAM_SIMBRIEF: `http://127.0.0.1:${simbrief.address().port}`, OPEN_NOTAM_NOW: '2026-12-31T03:00Z', OPEN_NOTAM_LANGUAGE: process.env.OPEN_NOTAM_LANGUAGE ?? 'en' },
})
const watchdog = setTimeout(() => { console.error('Timed out'); app.process().kill('SIGKILL'); process.exit(1) }, 100_000)
const errors = []
let sim
try {
  const p = await app.firstWindow()
  // The machines of GitHub are slow at times.
  p.setDefaultTimeout(20_000)
  p.on('pageerror', (e) => errors.push(e.message))
  p.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()) })
  const shot = async (name) => {
    const [width, height] = await p.evaluate(() => [document.documentElement.scrollWidth - innerWidth, document.documentElement.scrollHeight - innerHeight])
    assert.ok(width <= 0 && height <= 0, `${name} does not fit the window: ${width} × ${height} px too big`)
    if (shots) await p.screenshot({ path: join(shots, `${name}.png`) })
  }
  const pt = process.env.OPEN_NOTAM_LANGUAGE === 'pt', say = (en, br) => (pt ? br : en)
  const waiting = p.locator('.link.searching'), connected = p.locator('.link.connected')
  const box = p.locator('.other input'), read = p.locator('.other button'), tab = (name) => p.getByRole('tab', { name }).click()
  const paste = async (text) => { await p.locator('#notam-text').fill(text); await p.locator('.paste .go').click() }

  await waiting.waitFor()
  await box.fill('sbgr')
  assert.equal(await read.isDisabled(), true, 'Nothing to read without the simulator')
  await shot('01-waiting')

  sim = await startSim()
  await connected.waitFor()
  await read.click()
  await p.getByRole('img').waitFor()
  assert.deepEqual(await p.locator('svg .runway-name').allTextContents(), ['10L', '28R', '10R', '28L'])

  await p.locator('#notam-user').fill('nobody')
  await p.locator('.plan .go').click()
  await p.getByText(say('does not know this user', 'não conhece este usuário')).waitFor()

  // A real closure pattern: every night from 0200 to 0900 UTC. The clock of the panel says 0300.
  await p.locator('#notam-user').fill('pilot')
  await p.locator('#notam-user').press('Enter')
  await p.locator('.notice[data-status=active]').first().waitFor()
  assert.deepEqual(await p.locator('.post').allTextContents(), ['SBGR', 'SBRJ', 'SBGL'])
  await p.getByText(say('Until 09:00 UTC, 6 h left', 'Até 09:00 UTC, faltam 6 h')).waitFor()
  // How many there are changes with the way the sites are laid out.
  const placed = p.getByText(say(/^\d+ objects in the simulator/, /^\d+ objetos no simulador/))
  await placed.waitFor()
  assert.ok(parseInt(await placed.textContent()) > 50, `A closed runway and its works, and not only ${await placed.textContent()}`)
  assert.equal(await p.locator('svg .lit-x').count(), 2)
  const busy = await p.locator('svg .machine, svg .crew, svg .dug').count()
  assert.ok(busy > 10, `Closed for works: there are machines on it, not only ${busy}`)

  await tab(say('Settings', 'Ajustes'))
  await paste('(F0003/26 NOTAMN\nA) SBGR B) 2612010000 C) PERM\nE) TWY K WEST OF RWY 10L/28R CLSD)\n\n(F0004/26 NOTAMN\nA) SBGR B) 2612010000 C) PERM\nE) CRANE PSN 232520S0462900W HGT 45M AGL)')
  await tab(say('Notices', 'Avisos'))
  await p.waitForFunction(() => document.querySelectorAll('.notice').length === 4)
  assert.deepEqual(await p.locator('.notice').evaluateAll((all) => all.map((n) => n.dataset.status)), ['active', 'active', 'active', 'later'])
  await p.locator('svg .jib').waitFor()
  await shot('02-closed')

  await box.fill('ZZZZ')
  await box.press('Enter')
  await p.getByText('ZZZZ').waitFor()

  sim.kill()
  await waiting.waitFor()
  sim = await startSim()
  await connected.waitFor()
  // The origin of the plan opens by itself.
  await p.locator('svg .lit-x').first().waitFor()
  assert.equal(await p.locator('svg .lit-x').count(), 2, 'The closure comes back with the airport')

  // What was typed is there the next time.
  await p.reload()
  await p.locator('svg .jib').waitFor()
  assert.equal(await p.locator('.notice').count(), 4)
  assert.deepEqual(errors, [])
  console.log('The app works')
} finally {
  clearTimeout(watchdog)
  sim?.kill()
  simbrief.close()
  await app.close()
}
