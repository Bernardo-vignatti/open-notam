// Opens the app next to a make-believe MSFS: connects, reads an airport, loses the simulator and finds it again.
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
const watchdog = setTimeout(() => { console.error('Timed out'); app.process().kill('SIGKILL'); process.exit(1) }, 50_000)
const errors = []
let sim
try {
  const p = await app.firstWindow()
  p.setDefaultTimeout(8_000)
  p.on('pageerror', (e) => errors.push(e.message))
  p.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()) })
  const shot = async (name) => {
    const [width, height] = await p.evaluate(() => [document.documentElement.scrollWidth - innerWidth, document.documentElement.scrollHeight - innerHeight])
    assert.ok(width <= 0 && height <= 0, `${name} does not fit the window: ${width} × ${height} px too big`)
    if (shots) await p.screenshot({ path: join(shots, `${name}.png`) })
  }
  const pt = process.env.OPEN_NOTAM_LANGUAGE === 'pt'
  const waiting = p.getByText(pt ? 'Esperando o simulador' : 'Waiting for the simulator'), connected = p.getByText(pt ? 'Conectado ao simulador' : 'Connected to the simulator')
  const read = p.locator('header button'), box = p.locator('#icao')

  await waiting.waitFor()
  await box.fill('sbgr')
  assert.equal(await read.isDisabled(), true, 'Nothing to read without the simulator')
  await shot('01-waiting')

  sim = await startSim()
  await connected.waitFor()
  await read.click()
  await p.getByRole('img').waitFor()
  assert.deepEqual(await p.locator('svg text').allTextContents(), ['10L', '28R', '10R', '28L'])
  await shot('02-airport')

  await p.locator('#user').fill('nobody')
  await p.locator('.plan .row button').click()
  await p.getByText(pt ? 'não conhece este usuário' : 'does not know this user').waitFor()

  // A real closure pattern: every night from 0200 to 0900 UTC. The app's clock says 0300.
  await p.locator('#user').fill('pilot')
  await p.locator('#user').press('Enter')
  await p.locator('.notam.active').first().waitFor()
  assert.deepEqual(await p.locator('.stops button').allTextContents(), ['SBGR', 'SBRJ', 'SBGL'])
  assert.equal(await p.locator('svg .closed-x').count(), 2)
  await p.getByText(pt ? '65 de 65 objetos' : '65 of 65 objects').waitFor()
  assert.ok(await p.locator('svg .works').count() > 20, 'Closed for works: there are machines on it')
  await p.locator('summary').click()
  await p.locator('textarea').fill('(F0003/26 NOTAMN\nA) SBGR B) 2612010000 C) PERM\nE) TWY K WEST OF RWY 10L/28R CLSD)\n\n(F0004/26 NOTAMN\nA) SBGR B) 2612010000 C) PERM\nE) CRANE PSN 232520S0462900W HGT 45M AGL)')
  await p.locator('.paste button').click()
  await p.waitForFunction(() => document.querySelectorAll('.notam').length === 4)
  assert.deepEqual(await p.locator('.notam').evaluateAll((all) => all.map((n) => n.className)), ['notam active', 'notam active', 'notam active', 'notam later'])
  await p.locator('summary').click()
  assert.equal(await p.locator('svg .crane').count(), 1)
  await shot('03-closed')

  await box.fill('ZZZZ')
  await box.press('Enter')
  await p.getByText('ZZZZ').waitFor()

  sim.kill()
  await waiting.waitFor()
  sim = await startSim()
  await connected.waitFor()
  // The origin of the plan opens by itself.
  await p.locator('svg .closed-x').first().waitFor()
  assert.equal(await p.locator('svg .closed-x').count(), 2, 'The closure comes back with the airport')
  assert.deepEqual(errors, [])
  console.log('The app works')
} finally {
  clearTimeout(watchdog)
  sim?.kill()
  simbrief.close()
  await app.close()
}
