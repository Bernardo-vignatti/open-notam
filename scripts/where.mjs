// Where the tools that make the models and the module are: where the variable says, or where `npm run tools` put them.
import { existsSync } from 'node:fs'
import { join, resolve } from 'node:path'

const windows = process.platform === 'win32', first = (...files) => files.map((f) => f && resolve(f)).find((f) => f && existsSync(f))
/** What `npm run tools` installs. The models are made again when these change. */
export const VERSIONS = { bpy: '4.5.18', exporter: 'b3c2f174776ad9119999ce5b73106333a24bfeee' /* v3.3.2 */, wasi: '29' }
export const TOOLS = '.tools'
export const PYTHON = process.env.PYTHON ?? first(join(TOOLS, windows ? 'python/Scripts/python.exe' : 'python/bin/python'))
export const MSFS_EXPORTER = process.env.MSFS_EXPORTER ?? first(join(TOOLS, 'exporter/addons'))
export const CLANG = process.env.CLANG ?? first(join(TOOLS, windows ? 'wasi-sdk/bin/clang++.exe' : 'wasi-sdk/bin/clang++')) ?? 'clang++'
