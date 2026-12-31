// Opens the app next to a make-believe MSFS: connects, reads an airport, loses the simulator and finds it again.
// Usage: npm run test:e2e     (SHOTS=folder keeps the screens; APP=path tests the installed app)
import assert from 'node:assert/strict'
import { execSync, spawn } from 'node:child_process'
import { mkdirSync, mkdtempSync } from 'node:fs'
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
const flags = [...(process.platform === 'linux' ? ['--no-sandbox'] : []), ...process.argv.slice(2)]
const app = await electron.launch({
  ...(process.env.APP ? { executablePath: process.env.APP, args: flags } : { executablePath: createRequire(import.meta.url)('electron'), args: ['.', ...flags] }),
  env: { ...process.env, OPEN_NOTAM_DATA: mkdtempSync(join(tmpdir(), 'open-notam-')), OPEN_NOTAM_SIM: PORT, OPEN_NOTAM_LANGUAGE: process.env.OPEN_NOTAM_LANGUAGE ?? 'en' },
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
  const read = p.getByRole('button'), box = p.getByRole('textbox')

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

  await box.fill('ZZZZ')
  await box.press('Enter')
  await p.getByText('ZZZZ').waitFor()

  sim.kill()
  await waiting.waitFor()
  sim = await startSim()
  await connected.waitFor()
  await box.fill('SBGR')
  await box.press('Enter')
  await p.getByRole('img').waitFor()
  assert.deepEqual(errors, [])
  console.log('The app works')
} finally {
  clearTimeout(watchdog)
  sim?.kill()
  await app.close()
}
