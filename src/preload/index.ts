import { contextBridge, ipcRenderer } from 'electron'
import type { AppState } from '../shared/types.ts'

const api = {
  portuguese: ipcRenderer.sendSync('portuguese') as boolean,
  state: (): Promise<AppState> => ipcRenderer.invoke('state'),
  onState: (fn: (s: AppState) => void) => {
    const listener = (_: unknown, s: AppState) => fn(s)
    ipcRenderer.on('state', listener)
    return () => { ipcRenderer.off('state', listener) }
  },
  readAirport: (icao: string): Promise<void> => ipcRenderer.invoke('readAirport', icao),
  paste: (text: string): Promise<void> => ipcRenderer.invoke('paste', text),
  setKey: (apiKey: string, apiPass: string): Promise<void> => ipcRenderer.invoke('setKey', apiKey, apiPass),
}

export type Api = typeof api
contextBridge.exposeInMainWorld('notam', api)
