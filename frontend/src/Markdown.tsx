// Renders the agent's reply: paragraphs, numbered and bulleted lists, **bold**, *italic*, and
// citation markers ([1], [1, 2], [APP RULES]) as links to the source list. No HTML is interpreted.

import type { MouseEvent, ReactNode } from 'react'

const INLINE = /(\*\*[^*]+\*\*|\*[^*\s][^*]*\*|\[(?:\d+(?:\s*,\s*\d+)*|APP RULES)\])/g

function inline(text: string, sourcesId: string): ReactNode[] {
  return text.split(INLINE).filter(Boolean).map((part, i) => {
    if (part.startsWith('**')) return <strong key={i}>{part.slice(2, -2)}</strong>
    if (part.startsWith('[')) {
      // The app uses hash routes, so jump to the sources without changing the URL.
      const jump = (e: MouseEvent) => { e.preventDefault(); document.getElementById(sourcesId)?.scrollIntoView({ block: 'nearest' }) }
      return <a key={i} className="cite" href={`#${sourcesId}`} onClick={jump}>{part}</a>
    }
    if (part.startsWith('*') && part.endsWith('*')) return <em key={i}>{part.slice(1, -1)}</em>
    return part
  })
}

export function Markdown({ text, sourcesId }: { text: string; sourcesId: string }) {
  const blocks: ReactNode[] = []
  let list: { ordered: boolean; start: number; items: string[] } | null = null
  const flush = () => {
    if (!list) return
    const items = list.items.map((it, i) => <li key={i}>{inline(it, sourcesId)}</li>)
    blocks.push(list.ordered ? <ol key={blocks.length} start={list.start}>{items}</ol> : <ul key={blocks.length}>{items}</ul>)
    list = null
  }
  for (const raw of text.split('\n')) {
    const line = raw.trim()
    const ordered = /^(\d+)[.)]\s+/.exec(line)
    const bullet = /^[-*•]\s+/.exec(line)
    if (ordered || bullet) {
      const isOrdered = Boolean(ordered)
      if (!list || list.ordered !== isOrdered) {
        flush()
        // A list interrupted by bullets or a blank line goes on with the number in the text.
        list = { ordered: isOrdered, start: Number(ordered?.[1] ?? 1), items: [] }
      }
      list.items.push(line.slice((ordered ?? bullet)![0].length))
    } else if (!line) {
      flush()
    } else {
      flush()
      blocks.push(<p key={blocks.length}>{inline(line.replace(/^#+\s*/, ''), sourcesId)}</p>)
    }
  }
  flush()
  return <div className="prose">{blocks}</div>
}
