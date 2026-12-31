// Window and lifecycle. The Engine is the one deciding what goes in the simulator.
import { appendFileSync, mkdirSync, renameSync, statSync } from 'node:fs'
import { join } from 'node:path'
import { app, BrowserWindow, ipcMain, net, safeStorage, session } from 'electron'
import type { AppState } from '../shared/types.ts'
import { loadAisweb } from './aisweb.ts'
import { Engine } from './engine.ts'
import { MsfsLink } from './msfs/link.ts'
import { KeyStore } from './store.ts'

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
  const keys = new KeyStore(join(data, 'aisweb.key'), {
    encrypt: (s) => (safeStorage.isEncryptionAvailable() ? safeStorage.encryptString(s).toString('base64') : null),
    decrypt: (s) => { try { return safeStorage.decryptString(Buffer.from(s, 'base64')) } catch { return null } },
  })
  const engine = new Engine({
    link, version: app.getVersion(), note,
    aisweb: () => { const key = keys.get(); return key && ((icao) => loadAisweb(icao, key, (url, init) => net.fetch(url, init))) },
    ...(process.env.OPEN_NOTAM_NOW && { now: () => Date.parse(process.env.OPEN_NOTAM_NOW!) }),
  })

  const win = new BrowserWindow({
    width: 980, height: 680, minWidth: 640, minHeight: 480, show: false, title: NAME, backgroundColor: '#17191c', icon: join(resources, 'icon.png'), autoHideMenuBar: true,
    webPreferences: { preload: join(import.meta.dirname, '../preload/index.cjs'), contextIsolation: true, sandbox: true, nodeIntegration: false, spellcheck: false },
  })
  win.setMenu(null)
  win.once('ready-to-show', () => win.show())
  // The window only shows its own interface.
  win.webContents.setWindowOpenHandler(() => ({ action: 'deny' }))
  win.webContents.on('will-navigate', (e) => e.preventDefault())
  win.webContents.session.setPermissionRequestHandler((_, __, done) => done(false))

  engine.on('state', (s: AppState) => { if (!win.isDestroyed()) win.webContents.send('state', s) })
  link.on('state', () => note(`simulator ${link.state} ${link.simulator}`))

  const trusted = (e: Electron.IpcMainInvokeEvent) => { if (e.senderFrame !== win.webContents.mainFrame) throw new Error('Origin not allowed') }
  ipcMain.on('portuguese', (e) => { e.returnValue = portuguese })
  ipcMain.handle('state', (e) => { trusted(e); return engine.state })
  ipcMain.handle('readAirport', (e, icao: unknown) => { trusted(e); return engine.readAirport(String(icao)) })
  ipcMain.handle('paste', (e, text: unknown) => { trusted(e); return engine.paste(String(text).slice(0, 200_000)) })
  // The key goes in and never comes back out to the window.
  ipcMain.handle('setKey', (e, apiKey: unknown, apiPass: unknown) => { trusted(e); keys.set(String(apiKey), String(apiPass)); return engine.fetch() })

  app.on('second-instance', () => { if (win.isMinimized()) win.restore(); win.focus() })
  app.on('before-quit', () => engine.stop())
  app.on('window-all-closed', () => app.quit())
  if (process.env.ELECTRON_RENDERER_URL) void win.loadURL(process.env.ELECTRON_RENDERER_URL)
  else void win.loadFile(join(import.meta.dirname, '../renderer/index.html'))
  engine.start()
}
