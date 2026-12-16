// Saved projects from MongoDB: image, brief, chosen tracks and video.

import { useEffect, useState } from 'react'
import { api, explain, USES, type Project } from './api'

export function SavedProjects() {
  const [projects, setProjects] = useState<Project[] | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    api.projects().then(setProjects).catch((e) => setError(explain(e)))
  }, [])

  return (
    <main className="page saved">
      <h1>Saved projects</h1>
      {error && <p className="error" role="alert">{error}</p>}
      {projects?.length === 0 && <p className="empty">No projects yet. Find a soundtrack in the Studio and it is saved here.</p>}
      <ul className="project-grid">
        {projects?.map((p) => {
          const top = p.recommendation?.recommendations.recommendations[0]
          return (
            <li key={p.project_id}>
              <a href={`#/project/${p.project_id}`}>
                <img src={p.image} alt="" loading="lazy" />
                <span className="title">{p.video?.title ?? top?.title ?? 'No soundtrack yet'}</span>
                <span className="intent">{p.intent || p.analysis.scene_description}</span>
                <span className="hint">
                  {USES.find((u) => u.id === p.use)?.label} use, {new Date(p.created_at).toLocaleDateString()}
                  {p.video ? ', video exported' : ''}
                </span>
              </a>
            </li>
          )
        })}
      </ul>
    </main>
  )
}
