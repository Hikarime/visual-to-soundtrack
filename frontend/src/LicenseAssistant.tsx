// License Q&A over the Creative Commons documents (RAG): answer, numbered sources, retrieved passages.

import { useState } from 'react'
import { api, APP_RULES, explain, type QAResult } from './api'
import { Markdown } from './Markdown'

const EXAMPLES = [
  'Can I use a CC BY-NC song in a monetized YouTube video?',
  'What do I have to include when I credit a CC BY 4.0 track?',
  'Can I put a CC BY-ND song in my video?',
]

export function LicenseAssistant() {
  const [question, setQuestion] = useState(EXAMPLES[0])
  const [result, setResult] = useState<(QAResult & { question: string }) | null>(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const ask = async (q: string) => {
    if (q.trim().length < 3) return
    setBusy(true); setError(null); setResult(null)
    try {
      setResult({ ...(await api.qa(q.trim())), question: q.trim() })
    } catch (e) {
      setError(explain(e))
    }
    setBusy(false)
  }

  return (
    <main className="page license">
      <h1>Ask about a music license</h1>
      <p className="lede">Answers are drawn from 14 official Creative Commons documents and this app’s export rules, with numbered sources you can open. They are an aid, not legal advice.</p>
      <form className="ask big" onSubmit={(e) => { e.preventDefault(); void ask(question) }}>
        <label htmlFor="question">Your question</label>
        <div className="row">
          <input id="question" value={question} maxLength={1000} onChange={(e) => setQuestion(e.target.value)} />
          <button className="primary" type="submit" disabled={busy}>{busy ? 'Searching…' : 'Ask'}</button>
        </div>
        <div className="chips">
          {EXAMPLES.map((q) => (
            <button key={q} type="button" onClick={() => { setQuestion(q); void ask(q) }} disabled={busy}>{q}</button>
          ))}
        </div>
      </form>
      {error && <p className="error" role="alert">{error}</p>}
      {result && (
        <section className="answer" aria-live="polite">
          <p className="hint">Answer to: {result.question}</p>
          {result.insufficient_context && <p className="warning">The documents do not fully answer this question, so parts of the answer are not confirmed.</p>}
          <Markdown text={result.answer} sourcesId="qa-sources" />
          <ul id="qa-sources" className="sources">
            {result.citations.map((c) => (
              <li key={c.ref}>[{c.ref}] <a href={c.url} target="_blank" rel="noreferrer">{c.title}</a>, {c.section}</li>
            ))}
            {result.answer.includes('[APP RULES]') && <li>[APP RULES] {APP_RULES}</li>}
          </ul>
          <details className="retrieved">
            <summary>Passages the answer was drawn from ({result.retrieved.length})</summary>
            <ol>
              {result.retrieved.map((r, i) => (
                <li key={i}><a href={r.url} target="_blank" rel="noreferrer">{r.title}</a>, {r.section} <span className="num hint">similarity {r.score.toFixed(3)}</span></li>
              ))}
            </ol>
          </details>
        </section>
      )}
    </main>
  )
}
