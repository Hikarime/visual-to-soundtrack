// The Studio: image + brief -> image analysis -> agent recommendation with license notes -> preview -> video.

import { useEffect, useMemo, useRef, useState, type ChangeEvent, type DragEvent } from 'react'
import {
  api, APP_RULES, explain, exportUrl, licenseLabel, signed, USES,
  type AgentResult, type Citation, type Project, type Rec, type Track, type Use, type VA, type Video,
} from './api'
import { excerptPeaks } from './audio'
import { EmotionMap } from './EmotionMap'
import { Markdown } from './Markdown'
import { applyTheme, DEFAULT_THEME, themeFromImage } from './palette'

type Phase = 'idle' | 'reading' | 'choosing' | 'done' | 'rendering'

// Two paintings and a photograph, public domain, CC0 or CC BY (credits in public/samples/sources.json and
// ATTRIBUTION.md). Their moods lie where the catalog's predicted emotions agree with the publishers' tags.
const SAMPLES = [
  { file: 'melancholy.jpg', label: 'Melancholy (Munch)', credit: 'Edvard Munch, Melancholy, 1892. Painting: public domain. Photograph: Nasjonalmuseet, Oslo, CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Source: https://commons.wikimedia.org/wiki/File:Edvard_Munch_-_Melancholy_-_NG.M.02813_-_National_Museum_of_Art,_Architecture_and_Design.jpg' },
  { file: 'moulin-de-la-galette.jpg', label: 'Dance at the Moulin (Renoir)', credit: "Pierre-Auguste Renoir, Bal du moulin de la Galette, 1876. Musée d'Orsay, Paris. Public domain. Source: https://commons.wikimedia.org/wiki/File:Auguste_Renoir_-_Dance_at_Le_Moulin_de_la_Galette_-_Google_Art_Project.jpg" },
  { file: 'fireworks.jpg', label: 'Fireworks (photo)', credit: 'IIP Photo Archive, Fireworks display at night. CC0 1.0. Source: https://commons.wikimedia.org/wiki/File:Fireworks_display_at_night.jpg' },
]

const RECOMMEND = 'Please recommend a soundtrack for this image and explain the license conditions of your picks.'
const RIGHTS_NEEDED = 'Confirm that you have the right to use this image before exporting.'

/** Whole seconds since `since` while running (shown during the slow model calls). */
function useElapsed(running: boolean, since: number) {
  const [now, setNow] = useState(() => Date.now())
  useEffect(() => {
    if (!running) return
    const t = setInterval(() => setNow(Date.now()), 1000)
    return () => clearInterval(t)
  }, [running])
  return running ? Math.max(0, Math.round((now - since) / 1000)) : 0
}

export function Studio({ projectId, onProject }: { projectId?: string; onProject: (id: string) => void }) {
  const [videoCredit, setVideoCredit] = useState<boolean | null>(null)
  useEffect(() => { api.health().then((h) => setVideoCredit(h.video_credit)).catch(() => setVideoCredit(null)) }, [])
  // The project this page was opened for; later address updates (onProject) do not reload it.
  const [openedProject] = useState(projectId)
  // Catalog, its predicted emotions (from the prediction API) and the mood vocabulary.
  const [tracks, setTracks] = useState<Track[]>([])
  const [preds, setPreds] = useState<Record<string, VA>>({})
  const [moods, setMoods] = useState<Record<string, VA>>({})

  const [file, setFile] = useState<File | null>(null)
  const [imageUrl, setImageUrl] = useState<string | null>(null)
  const [imageCredit, setImageCredit] = useState('')  // known for the samples; written into the credits file
  const [intent, setIntent] = useState('')
  const [use, setUse] = useState<Use>('noncommercial')

  const [phase, setPhaseState] = useState<Phase>('idle')
  const [since, setSince] = useState(0)
  const setPhase = (p: Phase) => { setPhaseState(p); setSince(Date.now()) }
  const [error, setError] = useState<string | null>(null)
  const [project, setProject] = useState<Project | null>(null)
  const [run, setRun] = useState<AgentResult | null>(null)
  const [exportRun, setExportRun] = useState<AgentResult | null>(null)  // the export request's own note and trace
  const [answer, setAnswer] = useState<{ question: string; run: AgentResult } | null>(null)  // the last follow-up
  const [saved, setSaved] = useState(false)  // the shown matches are saved to the project, so they can be exported
  const [recs, setRecs] = useState<Rec[]>([])
  const [excluded, setExcluded] = useState<string[]>([])
  const [selected, setSelected] = useState<string | null>(null)
  const [video, setVideo] = useState<Video | null>(null)
  const [duration, setDuration] = useState(20)
  const [rights, setRights] = useState(false)
  const [question, setQuestion] = useState('')
  const [pending, setPending] = useState<VA | null>(null)  // a target proposed on the map, not applied yet

  const elapsed = useElapsed(phase === 'reading' || phase === 'choosing' || phase === 'rendering', since)
  // Each new image or request bumps this; a response from an older one is ignored.
  const generation = useRef(0)

  useEffect(() => {
    Promise.all([api.tracks(), api.moods()])
      .then(async ([t, m]) => {
        setTracks(t)
        setMoods(m)
        const p = await api.predict(t.map((x) => x.track_id))
        setPreds(Object.fromEntries(p.predictions.map((x) => [x.track_id, { valence: x.valence, arousal: x.arousal }])))
      })
      .catch((e) => setError(explain(e)))
  }, [])

  // Re-open a saved project.
  useEffect(() => {
    if (!openedProject) return
    const gen = ++generation.current
    api.project(openedProject).then(async (p) => {
      const blob = await (await fetch(p.image)).blob()
      if (gen !== generation.current) return
      setFile(new File([blob], 'image.jpg', { type: 'image/jpeg' }))
      setProject(p)
      setImageUrl(p.image)
      setImageCredit(p.image_credit ?? '')
      setIntent(p.intent)
      setUse(p.use)
      const r = p.recommendation
      if (r) {
        setRecs(r.recommendations.recommendations)
        setExcluded(r.recommendations.excluded.map((x) => x.track_id))
        const shown = r.recommendations.recommendations.map((x) => x.track_id)
        const inResults = (id?: string | null) => (id && shown.includes(id) ? id : null)
        setSelected(inResults(p.video?.track_id) ?? inResults(r.highlighted[0]) ?? shown[0] ?? null)
        setRun({ run_id: '', reply: r.reply ?? r.summary, trace: r.trace ?? [], recommendations: r.recommendations,
          license_answers: r.license_answers ?? [], video: null, model: r.model ?? '' })
        setSaved(true)
      }
      setVideo(p.video ?? null)
      if (p.video) setDuration(Math.round(p.video.duration_s))
      setPhase('done')
    }).catch((e) => setError(explain(e)))
  }, [openedProject])

  // The page takes its colours from the image.
  useEffect(() => {
    if (!imageUrl) { applyTheme(DEFAULT_THEME); return }
    themeFromImage(imageUrl).then(applyTheme).catch(() => applyTheme(DEFAULT_THEME))
  }, [imageUrl])
  useEffect(() => {
    const gen = generation
    return () => { gen.current += 1; applyTheme(DEFAULT_THEME) }  // leaving the page drops pending responses
  }, [])
  useEffect(() => () => { if (imageUrl?.startsWith('blob:')) URL.revokeObjectURL(imageUrl) }, [imageUrl])

  const busy = phase === 'reading' || phase === 'choosing' || phase === 'rendering'

  const choose = (f: File, credit = '') => {
    if (busy) return
    const problem = imageProblem(f)
    if (problem) { setError(problem); return }  // the current image and its matches stay
    generation.current += 1
    setFile(f)
    setRights(false)
    setImageUrl(URL.createObjectURL(f))
    setImageCredit(credit)
    setProject(null); setRun(null); setRecs([]); setExcluded([]); setSelected(null); setVideo(null); setError(null)
    setExportRun(null); setAnswer(null); setSaved(false); setPending(null)
    setPhase('idle')
  }

  const loadSample = async (s: (typeof SAMPLES)[number]) => {
    if (busy) return
    const gen = ++generation.current
    try {
      const resp = await fetch(`/samples/${s.file}`)
      if (!resp.ok) throw new Error('sample missing')
      const blob = await resp.blob()
      if (!blob.type.startsWith('image/')) throw new Error('not an image')  // the web server answers unknown paths with the page itself
      if (gen !== generation.current) return
      choose(new File([blob], s.file, { type: 'image/jpeg' }), s.credit)  // the mood is read from the image itself
    } catch {
      if (gen === generation.current) setError('The sample image could not be loaded. Try again, or choose your own image.')
    }
  }

  const takeRun = (r: AgentResult) => {
    setRun(r)
    if (r.recommendations?.recommendations.length) {
      setRecs(r.recommendations.recommendations)
      setExcluded(r.recommendations.excluded.map((x) => x.track_id))
      setSelected(r.recommendations.recommendations[0].track_id)
      // export accepts only saved matches that are still current for the project's target
      setSaved(r.saved ?? false)
      setExportRun(null)
      setAnswer(null)
    }
    if (r.video) setVideo(r.video)
  }

  const findSoundtrack = async () => {
    if (!file) { setError('Choose an image first: drop one on the left, or try a sample.'); return }
    const gen = ++generation.current
    setError(null); setProject(null); setRun(null); setRecs([]); setExcluded([]); setSelected(null); setVideo(null)
    setExportRun(null); setAnswer(null); setSaved(false); setPending(null)
    try {
      setPhase('reading')
      const p = await api.createProject(file, intent.trim(), use, imageCredit)
      if (gen !== generation.current) return
      setProject(p)
      onProject(p.project_id)  // the address now names this project, so a reload reopens it
      setPhase('choosing')
      const r = await api.agent(RECOMMEND, p.project_id)
      if (gen !== generation.current) return
      takeRun(r)
      setPhase('done')
    } catch (e) {
      if (gen !== generation.current) return
      setError(explain(e))
      setPhase('done')
    }
  }

  /** Recommend again for this project, after applying `change` (a target moved on the map, or restored). */
  const rerun = async (change?: (id: string) => Promise<Project>) => {
    if (!project) return
    const gen = ++generation.current
    setError(null)
    try {
      setPhase('choosing')
      // the project as stored now: its target may have been moved elsewhere since this page loaded it
      const p = change ? await change(project.project_id) : await api.project(project.project_id)
      if (gen !== generation.current) return
      // the old matches are dropped (the server drops them when the target changes) until new ones arrive
      setRun(null); setRecs([]); setExcluded([]); setSelected(null); setExportRun(null); setAnswer(null); setSaved(false)
      setProject(p); setPending(null)
      const r = await api.agent(RECOMMEND, p.project_id)
      if (gen !== generation.current) return
      takeRun(r)
      setPhase('done')
    } catch (e) {
      if (gen !== generation.current) return
      setError(explain(e))
      setPhase('done')
    }
  }
  const retarget = (va: VA | null) => rerun((id) => (va ? api.setTarget(id, va) : api.resetTarget(id)))
  const nudge = (dv: number, da: number) => {
    const base = pending ?? analysis?.target
    if (!base) return
    const c = (x: number) => Math.round(Math.max(-1, Math.min(1, x)) * 100) / 100
    setPending({ valence: c(base.valence + dv), arousal: c(base.arousal + da) })
  }

  const selectedRec = recs.find((r) => r.track_id === selected) ?? null
  // Matches and exports follow the saved brief; after the brief changes they must be found again.
  // A form upload sends line breaks as CRLF, so they are compared in one form.
  const text = (s: string) => s.replace(/\r\n?/g, '\n').trim()
  const stale = Boolean(project && (use !== project.use || text(intent) !== text(project.intent)))

  const createVideo = async () => {
    if (!project || !selectedRec || stale || !saved) return
    if (!rights) { setError(RIGHTS_NEEDED); return }
    const gen = generation.current
    setError(null)
    setPhase('rendering')
    try {
      const r = await api.agent(`I choose "${selectedRec.title}" (track_id ${selectedRec.track_id}). Please create a ${duration}-second video.`, project.project_id, rights)
      if (gen !== generation.current) return
      setExportRun(r)  // the recommendation's explanation stays in place
      if (r.video) { setVideo(r.video); setAnswer((a) => (a?.run.video ? null : a)) }
      else setError('The video was not created. The agent’s note below says why.')
    } catch (e) {
      setError(explain(e))
    }
    setPhase('done')
  }

  const askAgent = async () => {
    if (question.trim().length < 2 || stale) return
    const gen = generation.current
    setError(null)
    setPhase('choosing')
    try {
      const r = await api.agent(question.trim(), project?.project_id ?? null, rights)
      if (gen !== generation.current) return
      if (r.recommendations?.recommendations.length) takeRun(r)
      else {  // an answer is shown under the recommendation's explanation, which stays in place
        setAnswer({ question: question.trim(), run: r })
        if (r.video) { setVideo(r.video); setExportRun(null) }  // the earlier export was replaced
      }
      setQuestion('')
    } catch (e) {
      setError(explain(e))
    }
    setPhase('done')
  }

  const analysis = project?.analysis ?? null
  const ranked = recs.map((r) => r.track_id)
  const dots = useMemo(() => tracks.filter((t) => preds[t.track_id]).map((t) => ({
    id: t.track_id, title: t.title, va: preds[t.track_id], allowed: !excluded.includes(t.track_id),
  })), [tracks, preds, excluded])


  const status = phase === 'reading' ? 'Reading the image and your words'
    : phase === 'choosing' ? 'The agent is predicting, ranking and checking licenses'
    : phase === 'rendering' ? 'Rendering the video with FFmpeg' : ''

  return (
    <main id="studio" className="studio">
      <section className="hero" aria-label="Your image and brief">
        <Stage imageUrl={imageUrl} video={video} track={selectedRec} busy={busy} status={status} elapsed={elapsed}
          onFile={choose} onSample={loadSample} />

        <form className="brief" onSubmit={(e) => { e.preventDefault(); void findSoundtrack() }}>
          <h1>What should it feel like?</h1>
          <label className="field">
            <span>In your own words (optional)</span>
            <textarea id="intent" rows={3} maxLength={500} value={intent} onChange={(e) => setIntent(e.target.value)}
              placeholder="For example: calm and a little sad, like the end of a long day." />
          </label>
          <fieldset className="field">
            <legend>Where the video will be used</legend>
            <div className="segmented">
              {USES.map((u) => (
                <button key={u.id} type="button" aria-pressed={use === u.id} onClick={() => setUse(u.id)}>{u.label}</button>
              ))}
            </div>
            <span className="hint">{use === 'commercial' ? 'Only tracks whose license allows commercial use are considered.' : 'Non-commercial tracks are included.'}</span>
          </fieldset>
          <button className="primary" type="submit" disabled={busy || !file}>
            {busy && phase !== 'rendering' ? `Working… ${elapsed} s` : project ? 'Find again' : 'Find a soundtrack'}
          </button>
          {stale && !busy && <p className="hint">You changed the brief. Press Find again to update the matches; export uses the brief they were found for.</p>}
          {error && <p className="error" role="alert">{error}</p>}
          {analysis && <MoodReading analysis={analysis} />}
        </form>
      </section>

      <section className="matches" aria-label="Emotion map and matches">
        <div className="map-col">
          <h2>{analysis ? headlineFor(analysis.target) : `${tracks.length || 'The'} licensed tracks, placed by the emotion model`}</h2>
          <p className="lede">Each dot is a catalog track, placed where the emotion model predicts it from the audio. The faint words are the mood vocabulary that both the image and your text are mapped through.</p>
          {dots.length > 0 ? (
            <EmotionMap moods={moods} dots={dots} ranked={ranked} selected={selected}
              target={analysis?.target ?? null} imageTarget={analysis?.image_target ?? null}
              highlight={{ yours: analysis?.intent_moods.map((m) => m.word) ?? [], image: analysis?.image_moods.map((m) => m.word) ?? [] }}
              onPick={setSelected} onTarget={project && !busy && !stale ? setPending : undefined} pending={stale ? null : pending} />
          ) : <div className="map placeholder">Loading predictions…</div>}
          {project && analysis && !stale && (
            <div className="target-bar" aria-label="Adjust the target">
              {pending ? <>
                <span className="hint" aria-live="polite">New target: valence {signed(pending.valence)}, arousal {signed(pending.arousal)}</span>
                <button type="button" className="primary" disabled={busy} onClick={() => void retarget(pending)}>Find matches here</button>
                <button type="button" className="secondary" disabled={busy} onClick={() => setPending(null)}>Cancel</button>
              </> : recs.length === 0 && !busy ? <>
                <span className="hint" aria-live="polite">No matches are shown for this target.</span>
                <button type="button" className="primary" onClick={() => void rerun()}>Find matches</button>
                {analysis.target_source === 'adjusted' &&
                  <button type="button" className="secondary" onClick={() => void retarget(null)}>Restore original target</button>}
              </> : analysis.target_source === 'adjusted' ? <>
                <span className="hint" aria-live="polite">You moved the target on the map.</span>
                <button type="button" className="secondary" disabled={busy} onClick={() => void retarget(null)}>Restore original target</button>
              </> : <span className="hint">Click the map to move your target, or nudge it:</span>}
              <span className="nudges">
                <button type="button" className="secondary" disabled={busy} onClick={() => nudge(0, -0.15)}>Calmer</button>
                <button type="button" className="secondary" disabled={busy} onClick={() => nudge(0, 0.15)}>More energetic</button>
                <button type="button" className="secondary" disabled={busy} onClick={() => nudge(0.15, 0)}>Brighter</button>
                <button type="button" className="secondary" disabled={busy} onClick={() => nudge(-0.15, 0)}>More melancholic</button>
              </span>
            </div>
          )}
        </div>
        <div className="list-col">
          <div className="list-head">
            <h2 className="h3">Closest matches</h2>
            {excluded.length > 0 && <span className="hint">{excluded.length} set aside for this use</span>}
          </div>
          {recs.length > 0 && recs[0].distance > FAR &&
            <p className="hint">Few catalog tracks are predicted near this target, so even the closest differ noticeably. Listen before choosing.</p>}
          {recs.length === 0 && <p className="empty">{busy ? 'The ranked tracks appear here.' : 'Choose an image and press Find a soundtrack. The five tracks nearest your target appear here.'}</p>}
          <ol className="tracklist">
            {recs.map((r, i) => (
              <li key={r.track_id}>
                <button type="button" aria-pressed={r.track_id === selected} onClick={() => setSelected(r.track_id)}>
                  <span className="rank">{i + 1}</span>
                  <span className="track">
                    <span className="title">{r.title}</span>
                    <span className="artist">{r.artist}</span>
                    <span className="va">valence {signed(r.predicted_valence)}, arousal {signed(r.predicted_arousal)}</span>
                  </span>
                  <span className="side">
                    <span className="match">{Math.round(r.emotion_proximity * 100)}%</span>
                    <span className={`badge ${r.license.code === 'CC-BY-NC-4.0' ? 'nc' : ''}`}>{licenseLabel(r.license.code)}</span>
                  </span>
                </button>
              </li>
            ))}
          </ol>
          {recs.length > 0 && <p className="hint">Match is 100% at the target and falls with distance on the map.</p>}
        </div>
      </section>

      {(run || project) && (
        <section className="agent" aria-label="Agent and export">
          <div className="note">
            <h2>The agent’s note</h2>
            {run ? <RunNote run={run} id="sources" /> : <p className="empty">The agent’s explanation appears here.</p>}
            {exportRun && (
              <div className="export-note">
                <span className="label">Export</span>
                <RunNote run={exportRun} id="export-sources" />
              </div>
            )}
            {answer && (
              <div className="export-note" aria-live="polite">
                <span className="label">You asked: {answer.question}</span>
                <RunNote run={answer.run} id="answer-sources" />
              </div>
            )}
            <form className="ask" onSubmit={(e) => { e.preventDefault(); void askAgent() }}>
              <label htmlFor="ask">Ask the agent about this project</label>
              <div className="row">
                <input id="ask" value={question} onChange={(e) => setQuestion(e.target.value)} maxLength={1000}
                  placeholder="Which of these suits a slower edit?" />
                <button type="submit" disabled={busy || stale || question.trim().length < 2}>Ask</button>
              </div>
            </form>
          </div>

          <aside className="export" aria-label="Export the video">
            <h2 className="h3">Export the video</h2>
            {selectedRec ? <>
              <p>Your image with the analysed excerpt of <strong>{selectedRec.title}</strong>,{' '}
                {videoCredit === true ? 'credited at the end of the video and in a text file.' : 'with a credits file to publish alongside it.'}
                {imageCredit && ' The image’s own credit is written into the file too.'}</p>
              <label className="field">
                <span>Length: {duration} seconds</span>
                <input id="duration" type="range" min={5} max={45} step={5} value={duration} onChange={(e) => setDuration(Number(e.target.value))} />
              </label>
              <label className="check">
                <input id="rights" type="checkbox" checked={rights} onChange={(e) => setRights(e.target.checked)} />
                <span>I own this image or have the right to use it.</span>
              </label>
              {/* repeated next to the tick box: the message at the top of the page is out of sight from here */}
              {error === RIGHTS_NEEDED && !rights && <p className="error">{error}</p>}
              <button className="primary" type="button" onClick={() => void createVideo()} disabled={busy || stale || !saved}>
                {phase === 'rendering' ? `Rendering… ${elapsed} s` : 'Create video'}
              </button>
              {!saved && !busy && <>
                <span className="hint" role="status">These matches were not saved to the project, so they cannot be exported yet.</span>
                <button type="button" className="secondary" disabled={stale} onClick={() => void rerun()}>Find and save the matches again</button>
              </>}
              <span className="hint">MP4, 1920 × 1080, H.264 and AAC</span>
            </> : <p className="empty">Pick one of the matches to export it.</p>}
            {video && (
              <div className="downloads">
                <span className="hint">Exported: {video.title}, {Math.round(video.duration_s)} s</span>
                {video.credit_on_screen === false &&
                  <span className="hint">This video has no on-screen credit: publish the credits file with it.</span>}
                <a className="secondary" href={exportUrl(video.video_url, video)} download>Download video</a>
                <a className="secondary" href={exportUrl(video.attribution_url, video)} target="_blank" rel="noreferrer">Credits file</a>
              </div>
            )}
          </aside>
        </section>
      )}
    </main>
  )
}

function citationsOf(run: AgentResult | null): Citation[] {
  const seen = new Map<number, Citation>()
  for (const a of run?.license_answers ?? []) for (const c of a.citations) seen.set(c.ref, c)
  return [...seen.values()].sort((a, b) => a.ref - b.ref)
}

/** One agent reply with its sources and tool calls. Citation numbers are per run, so each has its own list. */
function RunNote({ run, id }: { run: AgentResult; id: string }) {
  const citations = useMemo(() => citationsOf(run), [run])
  const rules = run.reply.includes('[APP RULES]')
  return (
    <>
      <Markdown text={run.reply} sourcesId={id} />
      {(citations.length > 0 || rules) && <Sources id={id} citations={citations} rules={rules} />}
      {run.trace.length > 0 && <Trace steps={run.trace} />}
    </>
  )
}

function Sources({ id, citations, rules }: { id: string; citations: Citation[]; rules: boolean }) {
  return (
    <ul id={id} className="sources">
      {citations.map((c) => (
        <li key={c.ref}>[{c.ref}] <a href={c.url} target="_blank" rel="noreferrer">{c.title}</a>, {c.section}</li>
      ))}
      {rules && <li>[APP RULES] {APP_RULES}</li>}
      <li>License checks are an aid, not legal advice.</li>
    </ul>
  )
}

/** Nearest match farther than this (on the [-1, 1] map) means the catalog has little near the target. */
const FAR = 0.4

function headlineFor(t: VA) {
  const feel = t.arousal < -0.2 ? (t.valence < 0.1 ? 'quiet and sad' : 'calm and gentle') : t.arousal > 0.2 ? (t.valence > 0.1 ? 'bright and energetic' : 'tense and dark') : 'even-tempered'
  return `Your target feels ${feel}`
}

function MoodReading({ analysis }: { analysis: NonNullable<Project['analysis']> }) {
  const rows = [
    ...analysis.intent_moods.map((m) => ({ src: 'Your words', ...m, yours: true })),
    ...analysis.image_moods.map((m) => ({ src: 'Image', ...m, yours: false })),
  ]
  return (
    <div className="reading">
      <span className="label">How the mood was read</span>
      <p className="scene">{analysis.scene_description}</p>
      {rows.map((m, i) => (
        <div className="mood-row" key={i}>
          <span className={m.yours ? 'src yours' : 'src'}>{m.src}</span>
          <span className="word">{m.word}</span>
          <span className="bar"><span style={{ width: `${Math.round(m.weight * 100)}%` }} className={m.yours ? 'yours' : ''} /></span>
          <span className="num">{m.weight.toFixed(2)}</span>
        </div>
      ))}
      <p className="hint">
        Target: valence {signed(analysis.target.valence)}, arousal {signed(analysis.target.arousal)}, from {analysis.target_source === 'adjusted' ? 'your adjustment on the map' : analysis.target_source === 'intent' ? 'your words (they take priority over the image)' : analysis.target_source === 'image' ? 'the image' : 'a neutral default'}.
      </p>
    </div>
  )
}

function Trace({ steps }: { steps: AgentResult['trace'] }) {
  // Calls can overlap (two licence lookups at once), so each bar starts when its call did. Older records have no
  // start times: their calls are shown one after another.
  const timed = steps.every((s) => s.start_ms !== undefined)
  const raw = steps.map((s, i) => (timed ? s.start_ms! : steps.slice(0, i).reduce((sum, x) => sum + x.ms, 0)))
  const first = Math.min(...raw)
  const starts = raw.map((s) => s - first)
  const total = Math.max(...steps.map((s, i) => starts[i] + s.ms)) || 1
  return (
    <div className="trace">
      <span className="label">How it got there: {steps.length} tool {steps.length === 1 ? 'call' : 'calls'}{timed ? ` in ${(total / 1000).toFixed(1)} s` : ''}</span>
      {steps.map((s, i) => {
        const left = (starts[i] / total) * 100
        return (
          <div className="step" key={i}>
            <span className="tool"><b>{s.tool}</b>{!s.ok && <span className="failed">{s.error}</span>}</span>
            <span className="lane"><span style={{ marginLeft: `${left}%`, width: `${Math.max((s.ms / total) * 100, 1.5)}%` }} className={s.ok ? '' : 'failed'} /></span>
            <span className="num">{(s.ms / 1000).toFixed(1)} s</span>
          </div>
        )
      })}
    </div>
  )
}

/** Why a chosen file cannot be used, checked before it is shown or uploaded; null when it can. */
function imageProblem(f: File): string | null {
  if (/\.hei[cf]$/i.test(f.name)) return 'HEIC photos are not supported. Save the photo as a JPG first, then choose it again.'
  // some systems give no type for a file: its name is checked then, and its content by the server
  if (f.type ? !IMAGE_TYPES.includes(f.type) : !/\.(jpe?g|png|webp)$/i.test(f.name)) return 'This file type is not supported. Use a JPG, PNG or WebP image.'
  if (f.size > 10 * 1024 * 1024) return 'The image is larger than 10 MB. Choose a smaller one.'
  return null
}
const IMAGE_TYPES = ['image/jpeg', 'image/png', 'image/webp']

type StageProps = {
  imageUrl: string | null
  video: Video | null
  track: Rec | null
  busy: boolean
  status: string
  elapsed: number
  onFile: (f: File) => void
  onSample: (s: (typeof SAMPLES)[number]) => void
}

/** The image is the preview of the finished video: track title and the excerpt's waveform over it. */
function Stage({ imageUrl, video, track, busy, status, elapsed, onFile, onSample }: StageProps) {
  const input = useRef<HTMLInputElement>(null)
  const [dragging, setDragging] = useState(false)
  const [llm, setLlm] = useState<string | null>(null)
  useEffect(() => {
    api.health().then((h) => {
      const fallbacks = h.chat_fallbacks?.length ? `, or to ${h.chat_fallbacks.join(' or ')} if that is unavailable` : ''
      setLlm(`${h.chat_provider} (${h.chat_model}) to read its mood${fallbacks}`)
    }).catch(() => setLlm(null))
  }, [])
  const drop = (e: DragEvent) => {
    e.preventDefault()
    setDragging(false)
    const f = e.dataTransfer.files[0]
    if (f) onFile(f)
  }
  const pick = (e: ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0]
    e.target.value = ''  // so the same file can be chosen again
    if (f) onFile(f)
  }
  const showVideo = video && track && video.track_id === track.track_id

  if (!imageUrl) {
    return (
      <div className={`stage empty-stage ${dragging ? 'dragging' : ''}`} onDragOver={(e) => { e.preventDefault(); setDragging(true) }}
        onDragLeave={() => setDragging(false)} onDrop={drop}>
        <p className="stage-title">Start with an image</p>
        <p>Drop a JPG, PNG or WebP here (up to 10 MB). It is sent to {llm ?? 'the hosted language model to read its mood'}.</p>
        <button type="button" className="primary" onClick={() => input.current?.click()}>Choose an image</button>
        <div className="samples">
          <span>Or try a sample</span>
          {SAMPLES.map((s) => (
            <button key={s.file} type="button" title={s.credit} onClick={() => void onSample(s)}>
              <img src={`/samples/${s.file}`} alt="" />{s.label}
            </button>
          ))}
        </div>
        <input ref={input} type="file" accept={IMAGE_TYPES.join(',')} hidden onChange={pick} />
      </div>
    )
  }
  return (
    <div className="stage" onDragOver={(e) => e.preventDefault()} onDrop={(e) => { if (busy) e.preventDefault(); else drop(e) }}>
      {showVideo
        ? <video key={exportUrl(video.video_url, video)} src={exportUrl(video.video_url, video)} controls poster={imageUrl} />
        : <img src={imageUrl} alt="Your image" />}
      {!busy && <button type="button" className="replace" onClick={() => input.current?.click()}>Replace image</button>}
      <input ref={input} type="file" accept={IMAGE_TYPES.join(',')} hidden onChange={pick} />
      {busy && <div className="caption"><span className="status">{status} <span className="num">({elapsed} s)</span></span></div>}
      {!busy && track && !showVideo && <Caption key={track.track_id} track={track} />}
    </div>
  )
}

function Caption({ track }: { track: Rec }) {
  const audio = useRef<HTMLAudioElement>(null)
  const [peaks, setPeaks] = useState<number[]>([])
  const [playing, setPlaying] = useState(false)
  const [pos, setPos] = useState(0)
  const url = api.audioUrl(track.track_id)

  useEffect(() => {
    excerptPeaks(url, track.segment_start_s, track.segment_seconds).then(setPeaks).catch(() => setPeaks([]))
  }, [url, track.segment_start_s, track.segment_seconds])
  useEffect(() => {
    const a = audio.current
    if (!a) return
    a.src = url  // set here, not as a prop, so the cleanup below can release it (and StrictMode can re-run)
    return () => { a.pause(); a.removeAttribute('src'); a.load() }
  }, [url])

  const toggle = () => {
    const a = audio.current
    if (!a) return
    if (playing) { a.pause(); return }
    if (a.currentTime < track.segment_start_s || a.currentTime >= track.segment_start_s + track.segment_seconds) a.currentTime = track.segment_start_s
    void a.play()
  }
  const onTime = () => {
    const a = audio.current
    if (!a) return
    const p = (a.currentTime - track.segment_start_s) / track.segment_seconds
    if (p >= 1) { a.pause(); a.currentTime = track.segment_start_s; setPos(0); return }
    setPos(Math.max(0, p))
  }
  const seek = (to: number) => {  // to: share of the excerpt, 0 to 1
    const a = audio.current
    if (!a) return
    a.currentTime = track.segment_start_s + to * track.segment_seconds
    setPos(to)
  }
  const fmt = (s: number) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`

  return (
    <div className="caption">
      <span className="caption-title">{track.title}</span>
      <span className="caption-meta">{track.artist}, {licenseLabel(track.license.code)}</span>
      <div className="player">
        <button type="button" className="play" aria-label={playing ? 'Pause preview' : 'Play preview'} onClick={toggle}>
          {playing
            ? <svg viewBox="0 0 14 14" aria-hidden="true"><path d="M3 2h3v10H3zM8 2h3v10H8z" /></svg>
            : <svg viewBox="0 0 14 14" aria-hidden="true"><path d="M3 1.5v11l9.5-5.5z" /></svg>}
        </button>
        <div className="wave" aria-hidden="true">
          {(peaks.length ? peaks : Array.from({ length: 96 }, () => 0.08)).map((p, i, all) => (
            <span key={i} onClick={() => seek(i / all.length)} className={i / all.length < pos ? 'played' : ''} style={{ height: `${Math.round(10 + p * 90)}%` }} />
          ))}
        </div>
        <span className="num time">{fmt(pos * track.segment_seconds)} / {fmt(track.segment_seconds)}</span>
      </div>
      <audio ref={audio} preload="none" onPlay={() => setPlaying(true)} onPause={() => setPlaying(false)} onTimeUpdate={onTime} />
    </div>
  )
}
