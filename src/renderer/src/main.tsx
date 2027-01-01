// The panel in a window of its own, for development. What it asks goes to the simulator through SimConnect, from outside the game.
import '../../panel/panel.css'
import { startPanel } from '../../panel/start.tsx'
import type { Link, LinkState } from '../../shared/types.ts'

const { notam } = window, { setup } = notam

class OutsideLink implements Link {
  state: LinkState = 'searching'
  simulator = ''
  private readonly tell: (() => void)[] = []
  on(_: 'state', listener: () => void) { this.tell.push(listener) }
  start() {
    const hear = (about: { state: LinkState; simulator: string }) => {
      if (about.state === this.state) return
      Object.assign(this, about)
      for (const tell of this.tell) tell()
    }
    notam.onLink(hear)
    void notam.link().then(hear)
  }
  stop() { /* the window takes its objects with it */ }
  airport = notam.airport
  place = notam.place
  remove(object: number) { void notam.remove(object) }
}

startPanel({
  root: document.getElementById('root')!, link: new OutsideLink(), simbrief: notam.simbrief, version: setup.version, language: setup.portuguese ? 'pt' : 'en',
  store: { read: () => localStorage.getItem('open-notam'), write: (text) => localStorage.setItem('open-notam', text) },
  note: (problem) => void notam.note(problem instanceof Error ? String(problem.stack) : String(problem)),
  ...(setup.now !== null && { now: () => setup.now! }),
})
