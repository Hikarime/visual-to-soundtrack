// Shown at the top of the page while a required API key is empty: where to get it and where to put it.

import { useEffect, useState } from 'react'
import { api } from './api'

const KEY_PAGES: Record<string, { label: string; url: string }> = {
  GEMINI_API_KEY: { label: 'Google AI Studio (free)', url: 'https://aistudio.google.com/apikey' },
  DEEPSEEK_API_KEY: { label: 'DeepSeek', url: 'https://platform.deepseek.com/api_keys' },
  OPENROUTER_API_KEY: { label: 'OpenRouter', url: 'https://openrouter.ai/keys' },
}

export function KeyGuide() {
  const [missing, setMissing] = useState<string[]>([])
  useEffect(() => { api.health().then((h) => setMissing(h.missing_keys ?? [])).catch(() => setMissing([])) }, [])
  if (!missing.length) return null

  return (
    <section className="key-guide" role="status" aria-label="API key set-up">
      <h2>One step left: add your API key</h2>
      <p>The app is running, but reading images and answering questions need a key.</p>
      <ol>
        <li>Open the <code>.env</code> file next to <code>docker-compose.yml</code>.</li>
        {missing.map((name) => (
          <li key={name}>Get a key from <a href={KEY_PAGES[name]?.url} target="_blank" rel="noreferrer">{KEY_PAGES[name]?.label ?? name}</a> and paste it after <code>{name}=</code></li>
        ))}
        <li>Save the file, run <code>docker compose up -d</code> again in that folder, then reload this page.</li>
      </ol>
    </section>
  )
}
