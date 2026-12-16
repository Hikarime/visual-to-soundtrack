// The page takes its colours from the user's image: K-Means (k = 4) over a downsampled copy of its pixels.
// The darkest cluster becomes the ground, the most saturated one the accent. Text stays off-white, so the
// ground is always kept dark enough for contrast.

type RGB = [number, number, number]

export type Theme = { ground: string; raised: string; line: string; accent: string; accentInk: string }

export const DEFAULT_THEME: Theme = {
  ground: '#121A29', raised: '#1B263A', line: '#303E62', accent: '#B9C8FF', accentInk: '#121A29',
}

function toHsl([r, g, b]: RGB): [number, number, number] {
  r /= 255; g /= 255; b /= 255
  const max = Math.max(r, g, b), min = Math.min(r, g, b), l = (max + min) / 2
  if (max === min) return [0, 0, l]
  const d = max - min, s = l > 0.5 ? d / (2 - max - min) : d / (max + min)
  const h = max === r ? (g - b) / d + (g < b ? 6 : 0) : max === g ? (b - r) / d + 2 : (r - g) / d + 4
  return [h * 60, s, l]
}

const hsl = (h: number, s: number, l: number) => `hsl(${h.toFixed(0)} ${(s * 100).toFixed(0)}% ${(l * 100).toFixed(0)}%)`

function kmeans(pixels: RGB[], k: number, iterations = 10): { centre: RGB; count: number }[] {
  // Deterministic start: pixels spread evenly across the brightness order.
  const sorted = [...pixels].sort((p, q) => p[0] + p[1] + p[2] - (q[0] + q[1] + q[2]))
  let centres: RGB[] = Array.from({ length: k }, (_, i) => sorted[Math.floor(((i + 0.5) / k) * sorted.length)])
  let labels = new Array<number>(pixels.length).fill(0)
  for (let it = 0; it < iterations; it++) {
    labels = pixels.map((p) => {
      let best = 0, bestD = Infinity
      centres.forEach((c, j) => {
        const d = (p[0] - c[0]) ** 2 + (p[1] - c[1]) ** 2 + (p[2] - c[2]) ** 2
        if (d < bestD) { bestD = d; best = j }
      })
      return best
    })
    centres = centres.map((c, j) => {
      const members = pixels.filter((_, i) => labels[i] === j)
      if (!members.length) return c
      return [0, 1, 2].map((ch) => members.reduce((s, m) => s + m[ch], 0) / members.length) as RGB
    })
  }
  return centres.map((centre, j) => ({ centre, count: labels.filter((l) => l === j).length }))
}

export async function themeFromImage(url: string): Promise<Theme> {
  const img = new Image()
  img.src = url
  await img.decode()
  const canvas = document.createElement('canvas')
  canvas.width = 48
  canvas.height = 27
  const ctx = canvas.getContext('2d', { willReadFrequently: true })
  if (!ctx) return DEFAULT_THEME
  ctx.drawImage(img, 0, 0, canvas.width, canvas.height)
  const data = ctx.getImageData(0, 0, canvas.width, canvas.height).data
  const pixels: RGB[] = []
  for (let i = 0; i < data.length; i += 4) pixels.push([data[i], data[i + 1], data[i + 2]])

  const clusters = kmeans(pixels, 4).filter((c) => c.count > pixels.length * 0.04).map((c) => ({ ...c, hsl: toHsl(c.centre) }))
  if (!clusters.length) return DEFAULT_THEME
  const darkest = clusters.reduce((a, b) => (b.hsl[2] < a.hsl[2] ? b : a))
  const vivid = clusters.reduce((a, b) => (b.hsl[1] * Math.min(b.count, 400) > a.hsl[1] * Math.min(a.count, 400) ? b : a))

  const [gh, gs] = darkest.hsl
  const groundSat = Math.min(gs, 0.42)
  const [ah, as] = vivid.hsl[1] > 0.12 ? vivid.hsl : [gh, 0.5]
  return {
    ground: hsl(gh, groundSat, 0.11),
    raised: hsl(gh, groundSat, 0.16),
    line: hsl(gh, Math.min(groundSat, 0.35), 0.27),
    accent: hsl(ah, Math.min(Math.max(as, 0.55), 0.85), 0.8),
    accentInk: hsl(gh, groundSat, 0.11),
  }
}

export function applyTheme(t: Theme) {
  const root = document.documentElement.style
  root.setProperty('--ground', t.ground)
  root.setProperty('--raised', t.raised)
  root.setProperty('--line', t.line)
  root.setProperty('--accent', t.accent)
  root.setProperty('--accent-ink', t.accentInk)
}
