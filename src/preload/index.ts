import { contextBridge, ipcRenderer } from 'electron'
import type { Airport, LinkState, Placement } from '../shared/types.ts'

type About = { state: LinkState; simulator: string }

const api = {
  setup: ipcRenderer.sendSync('setup') as { portuguese: boolean; version: string; now: number | null },
  link: (): Promise<About> => ipcRenderer.invoke('link'),
  onLink: (tell: (about: About) => void) => { ipcRenderer.on('link', (_: unknown, about: About) => tell(about)) },
  airport: (icao: string): Promise<Airport | null> => ipcRenderer.invoke('airport', icao),
  place: (title: string, at: Placement): Promise<number> => ipcRenderer.invoke('place', title, at),
  remove: (object: number): Promise<void> => ipcRenderer.invoke('remove', object),
  simbrief: (user: string): Promise<Record<string, unknown>> => ipcRenderer.invoke('simbrief', user),
  note: (problem: string): Promise<void> => ipcRenderer.invoke('note', problem),
}

export type Api = typeof api
contextBridge.exposeInMainWorld('notam', api)
