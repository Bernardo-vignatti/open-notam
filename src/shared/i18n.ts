import { pt } from './pt.ts'

export type Language = 'en' | 'pt'

let language: Language = 'en'
export const setLanguage = (l: Language) => { language = l === 'pt' ? 'pt' : 'en' }
export const isPortuguese = () => language === 'pt'

/** English is the source text. Portuguese comes from the dictionary, and a test makes sure nothing is missing. */
export function t(text: string, vars: Record<string, string | number> = {}): string {
  const base = language === 'pt' ? (pt[text] ?? text) : text
  return base.replace(/\{(\w+)\}/g, (all, name: string) => (name in vars ? String(vars[name]) : all))
}
