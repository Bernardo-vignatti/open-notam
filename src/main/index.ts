// Only for development: shows the panel of the game in a window, and talks to the simulator from outside it.
import { appendFileSync, mkdirSync, renameSync, statSync } from 'node:fs'
import { join } from 'node:path'
import { app, BrowserWindow, ipcMain, net, session } from 'electron'
import { planAddress } from '../shared/notam/simbrief.ts'
import type { Placement } from '../shared/types.ts'
import { MsfsLink } from './msfs/link.ts'

const NAME = 'Open-NOTAM'

app.setName(NAME)
app.setAppUserModelId('br.vignatti.opennotam')
if (process.env.OPEN_NOTAM_DATA) app.setPath('userData', process.env.OPEN_NOTAM_DATA)
if (!app.requestSingleInstanceLock()) app.quit()
else void app.whenReady().then(main)

function main() {
  const resources = app.isPackaged ? join(process.resourcesPath, 'resources') : join(app.getAppPath(), 'resources')
  const data = app.getPath('userData')
  const log = join(data, 'open-notam.log')
  mkdirSync(data, { recursive: true })
  try { if (statSync(log).size > 1e6) renameSync(log, `${log}.old`) } catch { /* not there yet */ }
  const note = (e: unknown) => { try { appendFileSync(log, `${new Date().toISOString()} ${e instanceof Error ? e.stack : String(e)}\n`) } catch { /* disk full */ } }
  process.on('uncaughtException', note)
  process.on('unhandledRejection', note)
  const portuguese = (process.env.OPEN_NOTAM_LANGUAGE ?? app.getLocale()).startsWith('pt')
  session.defaultSession.setSpellCheckerLanguages([])

  // npm run sim: a make-believe MSFS on this PC.
  const fake = Number(process.env.OPEN_NOTAM_SIM)
  const link = new MsfsLink(fake ? { remote: { host: '127.0.0.1', port: fake }, retryMs: 500 } : {})

  const win = new BrowserWindow({
    width: 520, height: 860, minWidth: 340, minHeight: 420, show: false, title: NAME, backgroundColor: '#1e2226', icon: join(resources, 'icon.png'), autoHideMenuBar: true,
    webPreferences: { preload: join(import.meta.dirname, '../preload/index.cjs'), contextIsolation: true, sandbox: true, nodeIntegration: false, spellcheck: false },
  })
  win.setMenu(null)
  win.once('ready-to-show', () => win.show())
  // The window only shows its own interface.
  win.webContents.setWindowOpenHandler(() => ({ action: 'deny' }))
  win.webContents.on('will-navigate', (e) => e.preventDefault())
  win.webContents.session.setPermissionRequestHandler((_, __, done) => done(false))

  const about = () => ({ state: link.state, simulator: link.simulator })
  link.on('state', () => {
    note(`simulator ${link.state} ${link.simulator}`)
    if (!win.isDestroyed()) win.webContents.send('link', about())
  })

  const handle = (channel: string, work: (...given: unknown[]) => unknown) => ipcMain.handle(channel, (e, ...given: unknown[]) => {
    if (e.senderFrame !== win.webContents.mainFrame) throw new Error('Origin not allowed')
    return work(...given)
  })
  const now = process.env.OPEN_NOTAM_NOW
  ipcMain.on('setup', (e) => { e.returnValue = { portuguese, version: app.getVersion(), now: now ? Date.parse(now) : null } })
  handle('link', about)
  handle('airport', (icao) => link.airport(String(icao)))
  handle('place', (title, at) => link.place(String(title), at as Placement))
  handle('remove', (object) => link.remove(Number(object)))
  handle('note', (problem) => note(String(problem).slice(0, 2_000)))
  handle('simbrief', async (user) => {
    const reply = await net.fetch(planAddress(String(user).slice(0, 60), process.env.OPEN_NOTAM_SIMBRIEF), { signal: AbortSignal.timeout(20_000), headers: { 'user-agent': 'Open-NOTAM' } })
    return reply.json() as unknown
  })

  app.on('second-instance', () => { if (win.isMinimized()) win.restore(); win.focus() })
  app.on('before-quit', () => link.stop())
  app.on('window-all-closed', () => app.quit())
  if (process.env.ELECTRON_RENDERER_URL) void win.loadURL(process.env.ELECTRON_RENDERER_URL)
  else void win.loadFile(join(import.meta.dirname, '../renderer/index.html'))
  link.start()
}
