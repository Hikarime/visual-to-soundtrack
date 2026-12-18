// Valence/arousal plane: the mood vocabulary, every catalog track at its predicted emotion,
// how the image reads, the target, and the ranked matches.

import type { MouseEvent } from 'react'
import type { VA } from './api'

type Dot = { id: string; title: string; va: VA; allowed: boolean }

type Props = {
  moods: Record<string, VA>
  dots: Dot[]
  ranked: string[]
  selected: string | null
  target: VA | null
  imageTarget: VA | null
  highlight: { yours: string[]; image: string[] }
  onPick: (id: string) => void
  /** When set, clicking the map proposes a new target there. */
  onTarget?: (va: VA) => void
  pending?: VA | null
}

const W = 640, H = 580
// A few anchors sit close together; nudge their labels apart (pixels, vertical).
const NUDGE: Record<string, number> = { excited: -8, energetic: 4, triumphant: 14, relaxed: -8, peaceful: 8, lonely: 6, sad: -4 }
const X = (v: number) => 24 + ((v + 1) / 2) * (W - 48)
const Y = (a: number) => 12 + ((1 - a) / 2) * (H - 24)

const clamp = (x: number) => Math.round(Math.max(-1, Math.min(1, x)) * 100) / 100

// ---- label placement: keep labels off the words, the dots and each other ----------------------------
type Box = { x: number; y: number; w: number; h: number }
const hits = (a: Box, b: Box) => a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h
/** Box of a text drawn with its baseline at y (approximate glyph widths for the fonts used here). */
const textBox = (x: number, y: number, text: string, size: number, anchor: 'start' | 'middle' | 'end', perChar = 0.55): Box => {
  const w = text.length * size * perChar
  return { x: anchor === 'start' ? x : anchor === 'end' ? x - w : x - w / 2, y: y - size * 0.8, w, h: size }
}
const wordSize = (kind: string) => (kind === 'yours' ? 19 : kind === 'image' ? 17 : 15)
const OFFSETS = [[1, -1], [1, 1], [-1, -1], [-1, 1], [1, 0], [-1, 0], [0, -1], [0, 1]]

/** Place each label next to its point: the first spot (two rings of eight directions) that overlaps nothing,
 * else the one that overlaps least. */
function placeLabels(labels: { key: string; x: number; y: number; r: number; text: string; size: number }[], obstacles: Box[]) {
  const placed: Box[] = []
  const pad = (b: Box): Box => ({ x: b.x - 4, y: b.y - 2, w: b.w + 8, h: b.h + 4 })  // labels keep a little apart
  const out: Record<string, { x: number; y: number; anchor: 'start' | 'middle' | 'end'; far: boolean }> = {}
  for (const l of labels) {
    let best: { score: number; x: number; y: number; anchor: 'start' | 'middle' | 'end'; box: Box; far: boolean } | null = null
    for (const ring of [1, 2.2]) {
      for (const [dx, dy] of OFFSETS) {
        const gap = (l.r + 4) * ring
        const anchor = dx > 0 ? 'start' : dx < 0 ? 'end' : 'middle'
        const x = l.x + dx * gap
        const y = l.y + (dy > 0 ? gap + l.size * 0.8 : dy < 0 ? -gap : l.size * 0.35)
        const box = textBox(x, y, l.text, l.size, anchor, 0.6)
        const inside = box.x >= 2 && box.y >= 2 && box.x + box.w <= W - 2 && box.y + box.h <= H - 2
        const score = obstacles.filter((o) => hits(box, o)).length + 3 * placed.filter((o) => hits(box, o)).length
          + (inside ? 0 : 100) + (ring > 1 ? 0.5 : 0)
        if (!best || score < best.score) best = { score, x, y, anchor, box, far: ring > 1 }
        if (score === 0) break
      }
      if (best && best.score === 0) break
    }
    if (best) { placed.push(pad(best.box)); out[l.key] = { x: best.x, y: best.y, anchor: best.anchor, far: best.far } }
  }
  return out
}

export function EmotionMap({ moods, dots, ranked, selected, target, imageTarget, highlight, onPick, onTarget, pending }: Props) {
  const sel = dots.find((d) => d.id === selected)
  const place = (e: MouseEvent<SVGSVGElement>) => {
    const ctm = e.currentTarget.getScreenCTM()
    if (!onTarget || !ctm) return
    const p = new DOMPoint(e.clientX, e.clientY).matrixTransform(ctm.inverse())
    onTarget({ valence: clamp(((p.x - 24) / (W - 48)) * 2 - 1), arousal: clamp(1 - ((p.y - 12) / (H - 24)) * 2) })
  }
  const showImage = imageTarget && target && Math.hypot(imageTarget.valence - target.valence, imageTarget.arousal - target.arousal) > 0.03
  const kindOf = (word: string) => (highlight.yours.includes(word) ? 'yours' : highlight.image.includes(word) ? 'image' : '')
  const wordBoxes = Object.entries(moods).map(([word, va]) => ({
    word, kind: kindOf(word),
    box: textBox(X(va.valence), Y(va.arousal) + 5 + (NUDGE[word] ?? 0), word, wordSize(kindOf(word)), 'middle'),
  }))
  // a plain word under a highlighted one (yours or the image's) is left out
  const hidden = new Set(wordBoxes.filter((w) => !w.kind && wordBoxes.some((o) => o.kind && hits(w.box, o.box))).map((w) => w.word))
  const shownWords = wordBoxes.filter((w) => !hidden.has(w.word))
  const dotBoxes = dots.map((d) => ({ x: X(d.va.valence) - 7, y: Y(d.va.arousal) - 7, w: 14, h: 14 }))
  const marks: Box[] = [
    ...(target ? [{ x: X(target.valence) - 13, y: Y(target.arousal) - 13, w: 26, h: 26 }] : []),
    ...(showImage && imageTarget ? [{ x: X(imageTarget.valence) - 8, y: Y(imageTarget.arousal) - 8, w: 16, h: 16 }] : []),
  ]
  const axisLabels: Box[] = [
    textBox(W - 10, Y(0) - 8, 'pleasant →', 12, 'end'), textBox(10, Y(0) - 8, '← unpleasant', 12, 'start'),
    textBox(X(0) + 8, 26, 'energetic ↑', 12, 'start'), textBox(X(0) + 8, H - 12, 'calm ↓', 12, 'start'),
  ]
  const labels = placeLabels([
    ...(pending ? [{ key: 'pending', x: X(pending.valence), y: Y(pending.arousal), r: 11, text: 'new target', size: 13 }] : []),
    ...(target ? [{ key: 'target', x: X(target.valence), y: Y(target.arousal), r: 11, text: 'your target', size: 13 }] : []),
    ...(showImage && imageTarget ? [{ key: 'image', x: X(imageTarget.valence), y: Y(imageTarget.arousal), r: 6, text: 'image reading', size: 12 }] : []),
    ...ranked.flatMap((id, i) => {
      const d = dots.find((x) => x.id === id)
      return d ? [{ key: `rank-${id}`, x: X(d.va.valence), y: Y(d.va.arousal), r: 6.5, text: String(i + 1), size: 12 }] : []
    }),
  ], [...shownWords.map((w) => w.box), ...dotBoxes, ...marks, ...axisLabels,
    ...(pending ? [{ x: X(pending.valence) - 13, y: Y(pending.arousal) - 13, w: 26, h: 26 }] : [])])
  return (
    <svg className={onTarget ? 'map editable' : 'map'} viewBox={`0 0 ${W} ${H}`} role="img" onClick={place}
      aria-label={'Valence and arousal map with the mood vocabulary, the catalog tracks at their predicted emotion, and your target'
        + (onTarget ? '. Click to move the target.' : '')}>
      <rect x="0" y="0" width={W} height={H} rx="6" className="map-ground" />
      <line x1="0" y1={Y(0)} x2={W} y2={Y(0)} className="map-axis" />
      <line x1={X(0)} y1="0" x2={X(0)} y2={H} className="map-axis" />
      <text x={W - 10} y={Y(0) - 8} textAnchor="end" className="map-axis-label">pleasant →</text>
      <text x="10" y={Y(0) - 8} className="map-axis-label">← unpleasant</text>
      <text x={X(0) + 8} y="26" className="map-axis-label">energetic ↑</text>
      <text x={X(0) + 8} y={H - 12} className="map-axis-label">calm ↓</text>

      {shownWords.map(({ word, kind }) => (
        <text key={word} x={X(moods[word].valence)} y={Y(moods[word].arousal) + 5 + (NUDGE[word] ?? 0)} textAnchor="middle" className={`map-word ${kind}`}>{word}</text>
      ))}

      {dots.map((d) => {
        const rank = ranked.indexOf(d.id)
        const isSel = d.id === selected
        const cls = !d.allowed ? 'dot excluded' : isSel ? 'dot selected' : rank >= 0 ? 'dot top' : 'dot'
        return (
          <circle key={d.id} cx={X(d.va.valence)} cy={Y(d.va.arousal)} r={isSel ? 8.5 : rank >= 0 ? 6.5 : 4.5} className={cls}
            onClick={rank >= 0 ? (e) => { e.stopPropagation(); onPick(d.id) } : undefined}>
            <title>{`${d.title}: valence ${d.va.valence.toFixed(2)}, arousal ${d.va.arousal.toFixed(2)}${d.allowed ? '' : ' (not allowed for this use)'}`}</title>
          </circle>
        )
      })}

      {showImage && target && imageTarget && (
        <g>
          <line x1={X(imageTarget.valence)} y1={Y(imageTarget.arousal)} x2={X(target.valence)} y2={Y(target.arousal)} className="map-link" />
          <rect x={X(imageTarget.valence) - 5} y={Y(imageTarget.arousal) - 5} width="10" height="10" className="map-image"
            transform={`rotate(45 ${X(imageTarget.valence)} ${Y(imageTarget.arousal)})`} />
          {labels.image && <>
            {labels.image.far && <line x1={X(imageTarget.valence)} y1={Y(imageTarget.arousal)} x2={labels.image.x} y2={labels.image.y - 4} className="map-leader" />}
            <text x={labels.image.x} y={labels.image.y} textAnchor={labels.image.anchor} className="map-label">image reading</text>
          </>}
        </g>
      )}
      {target && (
        <g>
          {sel && <line x1={X(target.valence)} y1={Y(target.arousal)} x2={X(sel.va.valence)} y2={Y(sel.va.arousal)} className="map-pick" />}
          <circle cx={X(target.valence)} cy={Y(target.arousal)} r="30" className="map-glow" />
          <circle cx={X(target.valence)} cy={Y(target.arousal)} r="11" className="map-target" />
          {labels.target && <>
            {labels.target.far && <line x1={X(target.valence)} y1={Y(target.arousal)} x2={labels.target.x} y2={labels.target.y - 4} className="map-leader" />}
            <text x={labels.target.x} y={labels.target.y} textAnchor={labels.target.anchor} className="map-label strong">your target</text>
          </>}
        </g>
      )}
      {pending && (
        <g className="map-pending">
          {target && <line x1={X(target.valence)} y1={Y(target.arousal)} x2={X(pending.valence)} y2={Y(pending.arousal)} className="map-link" />}
          <circle cx={X(pending.valence)} cy={Y(pending.arousal)} r="11" className="map-target pending" />
          {labels.pending && <>
            {labels.pending.far && <line x1={X(pending.valence)} y1={Y(pending.arousal)} x2={labels.pending.x} y2={labels.pending.y - 4} className="map-leader" />}
            <text x={labels.pending.x} y={labels.pending.y} textAnchor={labels.pending.anchor} className="map-label strong">new target</text>
          </>}
        </g>
      )}
      {ranked.map((id, i) => {
        const l = labels[`rank-${id}`]
        const d = dots.find((x) => x.id === id)
        return l && d ? <g key={id}>
          {l.far && <line x1={X(d.va.valence)} y1={Y(d.va.arousal)} x2={l.x} y2={l.y - 4} className="map-leader" />}
          <text x={l.x} y={l.y} textAnchor={l.anchor} className="map-rank">{i + 1}</text>
        </g> : null
      })}
    </svg>
  )
}
