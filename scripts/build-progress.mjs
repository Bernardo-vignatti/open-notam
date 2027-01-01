// Draws the picture at the top of the roadmap, in both languages. Change NOW when a step is done. Needs Playwright with Chromium.
import { readFile } from 'node:fs/promises'
import { createRequire } from 'node:module'
import { execSync } from 'node:child_process'

/** The step being worked on. The ones before it are done. */
const NOW = 4
const TEXTS = {
  'docs/progress.png': { title: ['Beta in', 'January 2027'], note: 'Expected in the second half of the month', steps: ['NOTAMs', 'Scenes', 'Models', 'Panel', 'Testing', 'Beta'] },
  'docs/progress.pt-BR.png': { title: ['Beta em', 'janeiro de 2027'], note: 'Previsão: segunda quinzena do mês', steps: ['NOTAMs', 'Cenas', 'Modelos', 'Painel', 'Testes', 'Beta'] },
}

let chromium
try { ({ chromium } = await import('playwright')) } catch { ({ chromium } = createRequire(execSync('npm root -g').toString().trim() + '/')('playwright')) }
const font = async (weight) => `@font-face{font-family:B612;font-weight:${weight};src:url(data:font/woff2;base64,${(await readFile(`node_modules/@fontsource/b612/files/b612-latin-${weight}-normal.woff2`)).toString('base64')})}`
const fonts = (await font(400)) + (await font(700)), logo = (await readFile('resources/logo.svg', 'utf8')).replace('<svg ', '<svg x="62" y="44" width="62" height="62" ')

const W = 1200, H = 560, TOP = 388, LOW = 500, MIDDLE = (TOP + LOW) / 2
const list = (n, draw) => Array.from({ length: n }, (_, i) => draw(i)).join('')
/** An airliner from above, its nose at 0,0 and flying to the right. */
const plane = `<path d="M0 0c-6-7-18-9-30-9h-38L-100-62h-13l17 53h-33l-13-19h-10l8 28-8 28h10l13-19h33l-17 53h13L-68 9h38C-18 9-6 7 0 0Z"/><rect x="-94" y="-41" width="23" height="11" rx="5"/><rect x="-94" y="30" width="23" height="11" rx="5"/>`

function picture({ title, note, steps }) {
  const gap = (W - 128) / steps.length, at = (i) => 64 + gap * (i + 0.5), here = at(NOW) + 52
  const sign = (name, i) => {
    const done = i < NOW, now = i === NOW, last = i === steps.length - 1, x = at(i), wide = gap - 22
    // Like the signs beside a taxiway: black on yellow for the way there, yellow on black for where you are.
    const [back, ink, rim] = done ? ['#f5b81f', '#16181b', '#f5b81f'] : now ? ['#0d0e10', '#f5b81f', '#f5b81f'] : ['#22252a', last ? '#fff6dc' : '#9aa0a8', last ? '#fff6dc' : '#3b4047']
    return `<g><path d="M${x - wide / 3} 334v24M${x + wide / 3} 334v24" stroke="#4a4f57" stroke-width="5"/>
      <rect x="${x - wide / 2}" y="276" width="${wide}" height="60" rx="6" fill="${back}" stroke="${rim}" stroke-width="3"/>
      <text x="${x}" y="316" text-anchor="middle" font-size="28" font-weight="700" fill="${ink}">${name}</text>
      ${done ? `<circle cx="${x + wide / 2 - 5}" cy="278" r="17" fill="#16181b" stroke="#f5b81f" stroke-width="3"/><path d="M${x + wide / 2 - 12} 278l5 6 9-11" fill="none" stroke="#f5b81f" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>` : ''}</g>`
  }
  const lights = (y) => list(25, (i) => { const x = 24 + i * 48, lit = x < here; return `<circle cx="${x}" cy="${y}" r="${lit ? 5 : 4}" fill="${lit ? '#ffd873' : '#3b4047'}" ${lit ? 'filter="url(#glow)"' : ''}/>` })
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" font-family="B612">
    <defs><filter id="glow" x="-3" y="-3" width="7" height="7"><feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
      <linearGradient id="sky" x2="0" y2="1"><stop stop-color="#24272c"/><stop offset="1" stop-color="#16181b"/></linearGradient><clipPath id="card"><rect width="${W}" height="${H}" rx="20"/></clipPath></defs>
    <g clip-path="url(#card)"><rect width="${W}" height="${H}" fill="url(#sky)"/>
      ${logo}
      <text x="142" y="85" font-size="28" fill="#c9cdd2">Open-NOTAM</text><text x="64" y="226" font-size="26" fill="#9aa0a8">${note}</text>
      <text x="61" y="180" font-size="66" font-weight="700" fill="#f4f5f6">${title[0]} <tspan fill="#f5b81f">${title[1]}</tspan></text>
      ${steps.map(sign).join('')}
      <rect y="${TOP - 18}" width="${W}" height="${LOW - TOP + 36}" fill="#1d2024"/><rect y="${TOP}" width="${W}" height="${LOW - TOP}" fill="#2f3338"/>
      <path d="M0 ${TOP + 7}H${W}M0 ${LOW - 7}H${W}" stroke="#e9eaec" stroke-width="4"/>
      ${list(6, (i) => `<rect x="26" y="${TOP + 17 + i * 13.4}" width="74" height="7.5" fill="#e9eaec"/>`)}
      ${list(14, (i) => `<rect x="${136 + i * 78}" y="${MIDDLE - 2.5}" width="42" height="5" fill="#e9eaec"/>`)}
      ${lights(TOP - 9)}${lights(LOW + 9)}
      <g transform="translate(${here} ${MIDDLE})"><g transform="translate(6 9) scale(.76)" fill="#000" opacity=".35">${plane}</g><g transform="scale(.76)" fill="#f4f5f6">${plane}</g></g></g></svg>`
}

const browser = await chromium.launch()
for (const [path, texts] of Object.entries(TEXTS)) {
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 2 })
  await page.setContent(`<style>${fonts}*{margin:0}svg{display:block}</style>${picture(texts)}`)
  await page.evaluate(() => document.fonts.ready)
  await page.screenshot({ path, omitBackground: true })
  await page.close()
}
await browser.close()
