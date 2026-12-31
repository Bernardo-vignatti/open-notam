import { readFileSync, renameSync, rmSync, writeFileSync } from 'node:fs'
import type { Key } from './aisweb.ts'

export interface Cipher { encrypt: (text: string) => string | null; decrypt: (text: string) => string | null }

/** The AISWEB key, encrypted by Windows. Without encryption it is only kept until the app closes. */
export class KeyStore {
  private key: Key | null = null
  private readonly file: string
  private readonly cipher: Cipher

  constructor(file: string, cipher: Cipher) {
    this.file = file
    this.cipher = cipher
    try {
      const saved = JSON.parse(cipher.decrypt(readFileSync(file, 'utf8')) ?? 'null') as Partial<Key> | null
      if (saved?.apiKey && saved.apiPass) this.key = { apiKey: String(saved.apiKey), apiPass: String(saved.apiPass) }
    } catch { /* none yet, or from another PC */ }
  }

  get(): Key | null { return this.key }

  /** Empty values forget the key. */
  set(apiKey: string, apiPass: string) {
    this.key = apiKey.trim() && apiPass.trim() ? { apiKey: apiKey.trim(), apiPass: apiPass.trim() } : null
    const secret = this.key && this.cipher.encrypt(JSON.stringify(this.key))
    if (!secret) return rmSync(this.file, { force: true })
    writeFileSync(`${this.file}.tmp`, secret)
    renameSync(`${this.file}.tmp`, this.file)
  }
}
