// Draws the icons from resources/logo.svg. Needs Playwright with Chromium.
import { mkdir, readFile, writeFile } from 'node:fs/promises'
import { createRequire } from 'node:module'
import { execSync } from 'node:child_process'

let chromium
try { ({ chromium } = await import('playwright')) } catch { ({ chromium } = createRequire(execSync('npm root -g').toString().trim() + '/')('playwright')) }
const svg = await readFile('resources/logo.svg', 'utf8')
const browser = await chromium.launch()
const draw = async (size) => {
  const p = await browser.newPage({ viewport: { width: size, height: size } })
  await p.setContent(`<style>*{margin:0}svg{display:block;width:${size}px;height:${size}px}</style>${svg}`)
  const png = await p.screenshot({ omitBackground: true })
  await p.close()
  return png
}
await mkdir('build', { recursive: true })
await writeFile('resources/icon.png', await draw(256))
await writeFile('build/icon.png', await draw(512))

// An .ico is just an index followed by the PNGs.
const sizes = [16, 24, 32, 48, 64, 128, 256]
const pngs = await Promise.all(sizes.map(draw))
const head = Buffer.alloc(6 + 16 * pngs.length)
head.writeUInt16LE(1, 2)
head.writeUInt16LE(pngs.length, 4)
let offset = head.length
pngs.forEach((png, i) => {
  const o = 6 + i * 16
  head[o] = head[o + 1] = sizes[i] % 256
  head.writeUInt16LE(1, o + 4)
  head.writeUInt16LE(32, o + 6)
  head.writeUInt32LE(png.length, o + 8)
  head.writeUInt32LE(offset, o + 12)
  offset += png.length
})
await writeFile('build/icon.ico', Buffer.concat([head, ...pngs]))

await browser.close()
