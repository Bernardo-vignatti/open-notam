// npm run sim: a make-believe MSFS on port 5010. Open the app with OPEN_NOTAM_SIM=5010 to use it.
import { MODELS } from '../shared/engine.ts'
import { FakeMsfs } from './server.ts'

const port = await new FakeMsfs({ titles: MODELS }).listen(Number(process.env.PORT ?? 5010))
console.log(`Fake MSFS on 127.0.0.1:${port}. Airport: SBGR.`)
