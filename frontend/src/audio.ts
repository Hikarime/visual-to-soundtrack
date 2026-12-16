// Waveform of the analysed excerpt: peak amplitude per bar, from the decoded audio.

const cache = new Map<string, Promise<number[]>>()

export function excerptPeaks(url: string, start: number, seconds: number, bars = 96): Promise<number[]> {
  const key = `${url}|${start}|${seconds}|${bars}`
  let job = cache.get(key)
  if (!job) {
    job = (async () => {
      const buffer = await (await fetch(url)).arrayBuffer()
      const ctx = new AudioContext()
      try {
        const audio = await ctx.decodeAudioData(buffer)
        const channel = audio.getChannelData(0)
        const from = Math.floor(start * audio.sampleRate)
        const to = Math.min(channel.length, Math.floor((start + seconds) * audio.sampleRate))
        const step = Math.max(1, Math.floor((to - from) / bars))
        const peaks = Array.from({ length: bars }, (_, i) => {
          let peak = 0
          for (let j = from + i * step; j < Math.min(to, from + (i + 1) * step); j += 8) peak = Math.max(peak, Math.abs(channel[j]))
          return peak
        })
        const max = Math.max(...peaks, 1e-6)
        return peaks.map((p) => p / max)
      } finally {
        void ctx.close()
      }
    })()
    job.catch(() => cache.delete(key))
    cache.set(key, job)
  }
  return job
}
