// Compiles the module that lives inside MSFS (src/module/) into .module/OpenNOTAM.wasm. Usage: npm run module
// Needs clang with its WebAssembly library: on Ubuntu, `apt install clang lld wasi-libc libc++-dev-wasm32 libclang-rt-dev-wasm32`. CLANG points to another one, as the clang++ of wasi-sdk.
// With MSFS_SDK (the folder of the MSFS 2020 SDK) it uses the headers and the library of the SDK instead.
import { execFileSync } from 'node:child_process'
import { mkdirSync, readFileSync } from 'node:fs'
import { join } from 'node:path'

const { CLANG = 'clang++', MSFS_SDK } = process.env, OUT = '.module/OpenNOTAM.wasm'
mkdirSync('.module', { recursive: true })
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
