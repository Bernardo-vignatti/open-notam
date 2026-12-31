import '@fontsource/b612-mono/400.css'
import '@fontsource/b612-mono/700.css'
import '@fontsource/b612/400.css'
import '@fontsource/b612/700.css'
import { createRoot } from 'react-dom/client'
import { setLanguage } from '../../shared/i18n.ts'
import { App } from './App.tsx'
import './styles.css'

setLanguage(window.notam.portuguese ? 'pt' : 'en')
document.documentElement.lang = window.notam.portuguese ? 'pt-BR' : 'en'
createRoot(document.getElementById('root')!).render(<App />)
