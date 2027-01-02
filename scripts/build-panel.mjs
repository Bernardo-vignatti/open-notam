// Puts the panel together in .package/, as a project for the package tool of the MSFS SDK. Usage: npm run panel [-- --changed]
// Also writes .package/demo.html: the panel with a make-believe simulator, in a single file that opens in any browser.
import { cpSync, existsSync, readdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { join, resolve } from 'node:path'
import { parse } from 'acorn'
import { build } from 'vite'

const OUT = '.package', PAGES = join(OUT, 'PackageSources/html_ui/InGamePanels/OpenNOTAM')
const { version } = JSON.parse(readFileSync('package.json', 'utf8'))
const MODULE = '.module/OpenNOTAM.wasm', compiled = existsSync(MODULE)

/** With --changed the objects stay, as they take longer to put in, and so does what the package tool keeps for itself between two runs. */
const clear = (folder, stay) => readdirSync(folder).filter((name) => !stay.includes(name)).forEach((name) => rmSync(join(folder, name), { recursive: true, force: true }))
if (process.argv.includes('--changed') && existsSync(join(OUT, 'PackageSources'))) { clear(OUT, ['PackageSources', '_PackageInt']); clear(join(OUT, 'PackageSources'), ['SimObjects']) } else rmSync(OUT, { recursive: true, force: true })
cpSync('package', OUT, { recursive: true })
// The version is written only in package.json. The simulator takes numbers alone.
const rewrite = (file, from, to) => { const text = readFileSync(join(OUT, file), 'utf8'); if (!text.includes(from)) throw new Error(`${file} has no ${from}`); writeFileSync(join(OUT, file), text.replaceAll(from, to)) }
writeFileSync(join(OUT, 'VERSION'), version)
rewrite('PackageDefinitions/open-notam.xml', 'AssetPackage Version="0.0.0"', `AssetPackage Version="${version.split('-')[0]}"`)
// What goes next to the add-on in the file that people download.
rewrite('zip/INSTALL.txt', '{version}', version)
for (const [from, to] of [['LICENSE', 'LICENSE.txt'], ['models/LICENSE.md', 'LICENSE-3D-MODELS.txt'], ['THIRD_PARTY_NOTICES.md', 'THIRD-PARTY-NOTICES.txt']]) cpSync(from, join(OUT, 'zip', to))
if (compiled) cpSync(MODULE, join(OUT, 'PackageSources/modules/OpenNOTAM.wasm'))

/** One plain script, as the browser inside MSFS is from before modules: as Chrome 49. */
async function bundle(entry, name, outDir, inline = false) {
  await build({
    configFile: false, logLevel: 'warn', base: './', define: { VERSION: JSON.stringify(version), MODULE: JSON.stringify(compiled ? readFileSync(MODULE, 'base64') : ''), 'process.env.NODE_ENV': '"production"' },
    oxc: { jsx: { runtime: 'automatic', importSource: 'preact' } },
    build: {
      target: 'chrome49', cssTarget: 'chrome49', cssCodeSplit: false, outDir, emptyOutDir: false, assetsInlineLimit: inline ? 1e8 : 0, modulePreload: false,
      rollupOptions: { input: { [name]: resolve(entry) }, output: { format: 'iife', name, entryFileNames: '[name].js', assetFileNames: (a) => (/\.css$/.test(a.names?.[0] ?? '') ? `${name}.css` : 'fonts/[name][extname]') } },
    },
  })
  const code = readFileSync(join(outDir, `${name}.js`), 'utf8')
  // Nothing newer than 2015 may be left, not even inside an expression for searching text.
  parse(code, { ecmaVersion: 2015 })
  return code
}

await bundle('src/panel/game.tsx', 'OpenNOTAM', PAGES)
// Their licences go with them, and the ones of what the module has inside.
writeFileSync(join(PAGES, 'LICENSES.txt'), [readFileSync('src/module/LICENSES.txt', 'utf8'), ...['@fontsource/b612', '@fontsource/b612-mono', 'preact'].map((name) => `${name}\n\n${readFileSync(join('node_modules', name, 'LICENSE'), 'utf8').trim()}\n`)].join('\n----------\n\n'))
const demo = join(OUT, 'demo')
const pretend = await bundle('src/panel/pretend.ts', 'Pretend', demo), panel = await bundle('src/panel/game.tsx', 'OpenNOTAM', demo, true)
const css = readFileSync(join(demo, 'OpenNOTAM.css'), 'utf8'), safe = (code) => code.replace(/<\/script/g, '<\\/script')
writeFileSync(join(OUT, 'demo.html'), `<!DOCTYPE html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Open-NOTAM panel demo</title>
<meta name="claude:search" content="Working demonstration of the in-game panel of Open-NOTAM, an add-on for Microsoft Flight Simulator 2020. It shows a dark airport map with closed runways and works, a list of notices as airport signs with switches, settings and an about page. The simulator and the notices are made up.">
<style>${css}</style>
<style>
html, body { height: 100%; margin: 0; background: #14171a }
body { display: flex; flex-direction: column }
#open-notam { flex: 1; min-height: 0; height: auto }
.open-notam input, .open-notam textarea { font-size: 16px }
.demo { flex: none; margin: 0; padding: 8px 16px; background: #14171a; color: #a9b1b7; font: 13px/1.4 B612, sans-serif }
html[lang=en] .demo [lang=pt], html[lang=pt-BR] .demo [lang=en] { display: none }
</style></head>
<body><div id="open-notam"></div>
<p class="demo"><span lang="pt">Demonstração: o simulador e os avisos são de mentira.</span><span lang="en">Demonstration: the simulator and the notices are made up.</span></p>
<script>${safe(pretend)}</script><script>${safe(panel)}</script></body></html>
`)
if (!existsSync(join(PAGES, 'OpenNOTAM.css'))) throw new Error('The panel has no style')
console.log(`Panel ${version}: ${Math.round(panel.length / 1024)} KB of script, for the browser of MSFS 2020, ${compiled ? 'and the module next to it' : 'but without the module: run npm run module before'}`)
