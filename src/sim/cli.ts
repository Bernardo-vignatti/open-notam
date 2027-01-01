// npm run sim: a make-believe MSFS on port 5010. Open the app with OPEN_NOTAM_SIM=5010 to use it.
import { TITLES } from '../shared/engine.ts'
import { FakeMsfs } from './server.ts'

const port = await new FakeMsfs({ titles: Object.values(TITLES) }).listen(Number(process.env.PORT ?? 5010))
console.log(`Fake MSFS on 127.0.0.1:${port}. Airport: SBGR.`)
