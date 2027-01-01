// Everything, from the code to the simulator: makes again only what changed, tests it, builds the package with the MSFS SDK and puts it in the Community folder.
// Usage: npm run play [-- -Sdk "D:\MSFS SDK" -Community "D:\...\Community"], or double-click play.cmd. What comes after -- goes to build.ps1.
// The first time it takes the finished models from the latest good run on GitHub, when `gh` is there, as making all of them takes a while.
import { execFileSync, spawn } from 'node:child_process'
import { existsSync, readdirSync, renameSync, rmSync } from 'node:fs'

const windows = process.platform === 'win32', pt = Intl.DateTimeFormat().resolvedOptions().locale.startsWith('pt'), say = (en, inPt) => console.log(`\n== ${pt ? inPt : en}`)
const began = Date.now(), node = (file, ...args) => ['node', '--experimental-strip-types', '--no-warnings', file, ...args]
/** Runs something and waits. What it says is shown at once, or, when quiet, only if it fails. */
const run = ([command, ...args], quiet = false) => new Promise((done, fail) => {
  const child = spawn(command === 'node' ? process.execPath : command, args, { stdio: quiet ? ['ignore', 'pipe', 'pipe'] : 'inherit' })
  let text = ''
  for (const stream of [child.stdout, child.stderr]) stream?.on('data', (part) => { text += part })
  child.once('error', fail).once('close', (code) => (code ? fail(new Error(quiet ? text : `${args[0]}: ${code}`)) : done()))
})
const ask = (command, ...args) => { try { return execFileSync(command, args, { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim() } catch { return '' } }

/** Takes something that GitHub made from the latest version of the code. */
let latest
async function fromGitHub(name, folder) {
  latest ??= ask('gh', 'run', 'list', '--workflow', 'tests.yml', '--branch', 'main', '--status', 'success', '--limit', '1', '--json', 'databaseId', '--jq', '.[0].databaseId')
  if (!latest) return false
  const fresh = `${folder}-new`
  rmSync(fresh, { recursive: true, force: true })
  try { await run(['gh', 'run', 'download', latest, '--name', name, '--dir', fresh]) } catch { return false }
  // What was there goes away only once the other is here.
  rmSync(folder, { recursive: true, force: true })
  renameSync(fresh, folder)
  return true
}

try {
  say('The module', 'O módulo')
  const module = () => run(node('scripts/build-module.mjs', '--changed'), true)
  await module().catch(async (e) => {
    // Without a compiler, the one from GitHub is as good while nobody changes the C++.
    if (!/ENOENT/.test(e.message)) throw e
    if (!await fromGitHub('module', '.module')) throw new Error(`${pt ? 'Falta o compilador do módulo (npm run tools -- module), ou o gh do GitHub para baixar o pronto (winget install GitHub.cli, e depois gh auth login).' : 'There is no compiler for the module (npm run tools -- module), and no gh to get the finished one from GitHub (winget install GitHub.cli, then gh auth login).'}`)
    await module()
  })

  say('The models that changed', 'Os modelos que mudaram')
  if (!existsSync('.models/msfs') || !readdirSync('.models/msfs').length) await fromGitHub('models', '.models/msfs')
  await run(node('scripts/build-models.mjs', '--changed'))

  say('Tests', 'Testes')
  await Promise.all([run(['node', 'node_modules/typescript/bin/tsc', '--noEmit'], true), run(['node', 'node_modules/typescript/bin/tsc', '--noEmit', '-p', 'tsconfig.panel.json'], true), run(['node', 'node_modules/vitest/vitest.mjs', 'run'], true)])

  say('The package', 'O pacote')
  await run(node('scripts/build-panel.mjs', '--changed'))
  await run(node('scripts/build-objects.mjs', '--changed'))
  await run([windows ? 'powershell' : 'pwsh', '-NoProfile', ...(windows ? ['-ExecutionPolicy', 'Bypass'] : []), '-File', '.package/build.ps1', ...process.argv.slice(2)])
  say(`Ready in ${Math.round((Date.now() - began) / 1000)} s`, `Pronto em ${Math.round((Date.now() - began) / 1000)} s`)
} catch (e) {
  console.error(`\n${e.message}`)
  process.exit(1)
}
