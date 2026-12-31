// Window and lifecycle. MsfsLink is the one talking to the simulator.
import { appendFileSync, mkdirSync, renameSync, statSync } from 'node:fs'
import { join } from 'node:path'
import { app, BrowserWindow, ipcMain, session } from 'electron'
import { setLanguage, t } from '../shared/i18n.ts'
import type { AppState } from '../shared/types.ts'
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
  setLanguage(portuguese ? 'pt' : 'en')
  session.defaultSession.setSpellCheckerLanguages([])

  // npm run sim: a make-believe MSFS on this PC.
  const fake = Number(process.env.OPEN_NOTAM_SIM)
  const link = new MsfsLink(fake ? { remote: { host: '127.0.0.1', port: fake }, retryMs: 500 } : {})
  const state: AppState = { version: app.getVersion(), link: link.state, simulator: '', airport: null, loading: false, error: '' }

  const win = new BrowserWindow({
    width: 980, height: 680, minWidth: 640, minHeight: 480, show: false, title: NAME, backgroundColor: '#17191c', icon: join(resources, 'icon.png'), autoHideMenuBar: true,
    webPreferences: { preload: join(import.meta.dirname, '../preload/index.cjs'), contextIsolation: true, sandbox: true, nodeIntegration: false, spellcheck: false },
  })
  const update = (s: Partial<AppState>) => { Object.assign(state, s); if (!win.isDestroyed()) win.webContents.send('state', state) }
  win.setMenu(null)
  win.once('ready-to-show', () => win.show())
  // The window only shows its own interface.
  win.webContents.setWindowOpenHandler(() => ({ action: 'deny' }))
  win.webContents.on('will-navigate', (e) => e.preventDefault())
  win.webContents.session.setPermissionRequestHandler((_, __, done) => done(false))

  link.on('state', () => { note(`simulator ${link.state} ${link.simulator}`); update({ link: link.state, simulator: link.simulator, ...(link.state === 'searching' && { airport: null, loading: false, error: '' }) }) })

  const trusted = (e: Electron.IpcMainInvokeEvent) => { if (e.senderFrame !== win.webContents.mainFrame) throw new Error('Origin not allowed') }
  ipcMain.on('portuguese', (e) => { e.returnValue = portuguese })
  ipcMain.handle('state', (e) => { trusted(e); return state })
  ipcMain.handle('readAirport', async (e, typed: unknown) => {
    trusted(e)
    const icao = String(typed).trim().toUpperCase()
    if (!/^[A-Z0-9]{3,4}$/.test(icao) || state.loading) return
    update({ loading: true, error: '' })
    try {
      const airport = await link.airport(icao)
      update({ loading: false, airport, error: airport ? '' : t('The simulator has no airport {icao}.', { icao }) })
    } catch (problem) {
      note(problem)
      update({ loading: false, error: link.state === 'connected' ? t('Could not read {icao}. Try again.', { icao }) : '' })
    }
  })

  app.on('second-instance', () => { if (win.isMinimized()) win.restore(); win.focus() })
  app.on('before-quit', () => link.stop())
  app.on('window-all-closed', () => app.quit())
  if (process.env.ELECTRON_RENDERER_URL) void win.loadURL(process.env.ELECTRON_RENDERER_URL)
  else void win.loadFile(join(import.meta.dirname, '../renderer/index.html'))
  link.start()
}
