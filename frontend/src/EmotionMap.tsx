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

export function EmotionMap({ moods, dots, ranked, selected, target, imageTarget, highlight, onPick, onTarget, pending }: Props) {
  const sel = dots.find((d) => d.id === selected)
  const place = (e: MouseEvent<SVGSVGElement>) => {
    const ctm = e.currentTarget.getScreenCTM()
    if (!onTarget || !ctm) return
    const p = new DOMPoint(e.clientX, e.clientY).matrixTransform(ctm.inverse())
    onTarget({ valence: clamp(((p.x - 24) / (W - 48)) * 2 - 1), arousal: clamp(1 - ((p.y - 12) / (H - 24)) * 2) })
  }
  const showImage = imageTarget && target && Math.hypot(imageTarget.valence - target.valence, imageTarget.arousal - target.arousal) > 0.03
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

      {Object.entries(moods).map(([word, va]) => {
        const kind = highlight.yours.includes(word) ? 'yours' : highlight.image.includes(word) ? 'image' : ''
        return <text key={word} x={X(va.valence)} y={Y(va.arousal) + 5 + (NUDGE[word] ?? 0)} textAnchor="middle" className={`map-word ${kind}`}>{word}</text>
      })}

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
          <text x={X(imageTarget.valence) - 12} y={Y(imageTarget.arousal) - 12} textAnchor="end" className="map-label">image reading</text>
        </g>
      )}
      {target && (
        <g>
          {sel && <line x1={X(target.valence)} y1={Y(target.arousal)} x2={X(sel.va.valence)} y2={Y(sel.va.arousal)} className="map-pick" />}
          <circle cx={X(target.valence)} cy={Y(target.arousal)} r="30" className="map-glow" />
          <circle cx={X(target.valence)} cy={Y(target.arousal)} r="11" className="map-target" />
          <text x={X(target.valence) + 18} y={Y(target.arousal) + 30} className="map-label strong">your target</text>
        </g>
      )}
      {pending && (
        <g className="map-pending">
          {target && <line x1={X(target.valence)} y1={Y(target.arousal)} x2={X(pending.valence)} y2={Y(pending.arousal)} className="map-link" />}
          <circle cx={X(pending.valence)} cy={Y(pending.arousal)} r="11" className="map-target pending" />
          <text x={X(pending.valence) + 18} y={Y(pending.arousal) - 14} className="map-label strong">new target</text>
        </g>
      )}
      {ranked.map((id, i) => {
        const d = dots.find((x) => x.id === id)
        if (!d) return null
        return <text key={id} x={X(d.va.valence) + (i % 2 ? -18 : 10)} y={Y(d.va.arousal) + (i % 2 ? 14 : -8)} className="map-rank">{i + 1}</text>
      })}
    </svg>
  )
}
