// Compiles the module that lives inside MSFS (src/module/) into .module/OpenNOTAM.wasm. Usage: npm run module
// Needs clang with its WebAssembly library: on Ubuntu, `apt install clang lld wasi-libc libc++-dev-wasm32 libclang-rt-dev-wasm32`. Elsewhere `npm run tools -- module` gets it, and CLANG points to any other one.
// With --changed it does nothing when it is already made from the same files.
// With MSFS_SDK (the folder of the MSFS 2020 SDK) it uses the headers and the library of the SDK instead.
import { execFileSync } from 'node:child_process'
import { existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import { stampOf } from './stamp.mjs'
import { CLANG } from './where.mjs'

const { MSFS_SDK } = process.env, OUT = '.module/OpenNOTAM.wasm', STAMP = '.module/STAMP.txt', stamp = stampOf(['src/module', 'scripts/build-module.mjs'])
if (process.argv.includes('--changed') && existsSync(OUT) && existsSync(STAMP) && readFileSync(STAMP, 'utf8') === stamp) { console.log('The module is up to date'); process.exit() }
mkdirSync('.module', { recursive: true })
rmSync(STAMP, { force: true })
const EXPORTS = ['__wasm_call_ctors', 'malloc', 'free', 'module_init', 'module_deinit']
const SDK = MSFS_SDK ? [
  '-DWITH_MSFS_SDK', '-D_MSFS_WASM=1', '-D_LIBCPP_HAS_NO_THREADS', '-D_WINDLL', '-D_MBCS', '-fms-extensions', `--sysroot=${join(MSFS_SDK, 'WASM/wasi-sysroot')}`,
  '-I', join(MSFS_SDK, 'WASM/include'), '-I', join(MSFS_SDK, 'SimConnect SDK/include'), '-Wl,--allow-undefined',
] : ['src/module/alone.cpp', '-Wall', '-Wextra', '-Werror']
// The code of 2017, without what came later to WebAssembly: the simulator compiles it again with a tool of its own.
execFileSync(CLANG, [
  '--target=wasm32-wasi', '-mcpu=mvp', '-std=c++17', '-Oz', '-fno-exceptions', '-fno-rtti', '-fvisibility=hidden', '-Wno-invalid-offsetof', 'src/module/module.cpp', ...SDK,
  '-nostartfiles', `-Wl,--no-entry,--gc-sections,--strip-all,--export-table,${EXPORTS.map((name) => `--export=${name}`).join(',')}`, '-o', OUT,
], { stdio: 'inherit' })

const bytes = readFileSync(OUT), module = new WebAssembly.Module(bytes)
const asks = WebAssembly.Module.imports(module).map((i) => `${i.module}.${i.name}`), strange = asks.filter((name) => !/^env\.(SimConnect_|fsCommBus)/.test(name))
if (strange.length && !MSFS_SDK) throw new Error(`The module asks for what it should not need: ${strange.join(', ')}`)
console.log(`Module: ${Math.round(bytes.length / 1024)} KB, ${asks.length} functions of the simulator`)
writeFileSync(STAMP, stamp)
