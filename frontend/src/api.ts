// Typed client for the Visual-to-Soundtrack API (FastAPI, see backend/app/api).

export type Use = 'personal' | 'noncommercial' | 'commercial'
export type VA = { valence: number; arousal: number }
export type License = { code: string; name: string; url: string }

export type Track = {
  track_id: string
  title: string
  artist: string
  source_page: string
  license: License
  attribution: string
  source_tags: string[]
  duration_s: number
  segment_start_s: number
  segment_seconds: number
}

export type MoodChoice = { word: string; weight: number }

export type Analysis = {
  scene_description: string
  visual_style: string
  colors_and_lighting: string
  image_moods: MoodChoice[]
  intent_moods: MoodChoice[]
  reasoning: string
  image_target: VA | null
  intent_target: VA | null
  target: VA
  target_source: 'intent' | 'image' | 'neutral' | 'adjusted'
  user_target?: VA | null
}

export type Rec = Track & {
  predicted_valence: number
  predicted_arousal: number
  distance: number
  emotion_proximity: number
}

export type Recommendation = {
  target: VA
  use: Use
  recommendations: Rec[]
  excluded: { track_id: string; title: string; license: string; reason: string }[]
  eligible_count: number
}

export type Citation = { ref: number; title: string; section: string; url: string }

export type Video = {
  track_id: string
  title: string
  duration_s: number
  video_url: string
  attribution_url: string
  license: string
  credit_on_screen?: boolean
  created_at?: string
}

/** A video file URL that changes with every export, so a re-export of the same track is never served from cache. */
export const exportUrl = (url: string, v: Video) =>
  `${url}?v=${encodeURIComponent(v.created_at ?? `${v.track_id}-${v.duration_s}`)}`

export type Health = { chat_provider: string; chat_model: string; chat_fallbacks?: string[]; missing_keys?: string[]; video_credit: boolean }

export type Step = { tool: string; args: Record<string, unknown>; ok: boolean; ms: number; error?: string
  start_ms?: number  // since the run began; missing in records saved before it was kept
}

export type LicenseAnswer = { answer: string; citations: Citation[]; licenses: string[]; insufficient_context: boolean }

export type AgentResult = {
  run_id: string
  reply: string
  trace: Step[]
  recommendations: Recommendation | null
  license_answers: LicenseAnswer[]
  video: Video | null
  model: string
  saved?: boolean  // this run's recommendation is saved to the project and still current, so it can be exported
}

export type Project = {
  project_id: string
  created_at: string
  intent: string
  use: Use
  image: string
  image_credit?: string
  analysis: Analysis
  recommendation?: {
    summary: string
    track_ids: string[]
    highlighted: string[]
    recommendations: Recommendation
    license_evidence: Record<string, string>
    // the full explanation of the run that saved it (records saved before it was kept have only the summary)
    reply?: string
    trace?: Step[]
    license_answers?: LicenseAnswer[]
    model?: string
  }
  video?: Video
}

export type QAResult = {
  answer: string
  citations: Citation[]
  insufficient_context: boolean
  retrieved: { title: string; section: string; url: string; score: number; text?: string }[]
}

export class ApiError extends Error {
  status: number
  constructor(status: number, message: string) {
    super(message)
    this.status = status
  }
}

/** A message a person can act on: what happened and what to do. */
export function explain(e: unknown): string {
  if (e instanceof ApiError) {
    if (e.message.startsWith('API key ')) return e.message  // missing or refused: waiting would not help
    if (e.status === 413) return 'The image is larger than 10 MB. Choose a smaller one.'
    if (e.status === 502) return 'The language model did not answer (it may be busy or over its free quota). Wait a minute and try again.'
    if (e.status === 503) return 'The license knowledge base is not reachable. Check that Qdrant is running, then try again.'
    if (e.status === 422) return e.message
    if (e.status === 404) return 'That item no longer exists.'
    return `The server returned an error (${e.status}): ${e.message}`
  }
  return 'The API could not be reached. Check that the backend is running, then try again.'
}

let healthOnce: Promise<Health> | null = null

async function call<T>(path: string, init?: RequestInit): Promise<T> {
  let resp: Response
  try {
    resp = await fetch(path, init)
  } catch {
    throw new Error('network')
  }
  if (!resp.ok) {
    let detail = resp.statusText
    try {
      const body = await resp.json()
      detail = typeof body.detail === 'string' ? body.detail : JSON.stringify(body.detail)
    } catch {
      /* keep the status text */
    }
    throw new ApiError(resp.status, detail)
  }
  return resp.json() as Promise<T>
}

const json = (body: unknown): RequestInit => ({
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify(body),
})

export const api = {
  tracks: () => call<Track[]>('/api/tracks'),
  health: () => (healthOnce ??= call<Health>('/api/health').catch((e) => { healthOnce = null; throw e })),
  moods: () => call<Record<string, VA>>('/api/moods'),
  predict: (track_ids: string[]) =>
    call<{ predictions: (VA & { track_id: string })[] }>('/api/predict', json({ track_ids })),
  createProject: (image: File, intent: string, use: Use, imageCredit: string) => {
    const form = new FormData()
    form.append('image', image)
    form.append('intent', intent)
    form.append('use', use)
    form.append('image_credit', imageCredit)
    return call<Project>('/api/projects', { method: 'POST', body: form })
  },
  project: (id: string) => call<Project>(`/api/projects/${encodeURIComponent(id)}`),
  setTarget: (id: string, va: VA) =>
    call<Project>(`/api/projects/${encodeURIComponent(id)}/target`, { ...json(va), method: 'PUT' }),
  resetTarget: (id: string) => call<Project>(`/api/projects/${encodeURIComponent(id)}/target`, { method: 'DELETE' }),
  projects: () => call<Project[]>('/api/projects?limit=30'),
  agent: (message: string, project_id: string | null, image_rights_confirmed = false) =>
    call<AgentResult>('/api/agent', json({ message, project_id, image_rights_confirmed })),
  qa: (question: string) => call<QAResult>('/api/qa', json({ question })),
  audioUrl: (trackId: string) => `/api/tracks/${encodeURIComponent(trackId)}/audio`,
}

export const USES: { id: Use; label: string }[] = [
  { id: 'personal', label: 'Personal' },
  { id: 'noncommercial', label: 'Non-commercial' },
  { id: 'commercial', label: 'Commercial' },
]

/** The app's export rules (backend licensing.py), shown as the source behind [APP RULES]. */
export const APP_RULES = 'This app’s own export rules: CC BY and CC0 tracks for any use; CC BY-NC tracks for personal or non-commercial use only, personal use counting as non-commercial. CC BY and CC BY-NC tracks need attribution, and CC0 tracks are credited too. Tracks under other licenses are explained but not exported. Setting music to a still image is treated as making an adaptation.'

export const licenseLabel = (code: string) =>
  ({ 'CC-BY-4.0': 'CC BY 4.0', 'CC-BY-NC-4.0': 'CC BY-NC 4.0', 'CC0-1.0': 'CC0 1.0' })[code] ?? code

export const signed = (x: number) => (x < 0 ? '−' : '+') + Math.abs(x).toFixed(2)
