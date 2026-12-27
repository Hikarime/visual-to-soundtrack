import { useEffect, useState } from 'react'
import { KeyGuide } from './KeyGuide'
import { LicenseAssistant } from './LicenseAssistant'
import { SavedProjects } from './SavedProjects'
import { Studio } from './Studio'

/** The route, plus a key that changes only when the person navigates (a new page mounts then).
 *  `replace` updates the address in place, e.g. once a new project exists, without remounting. */
function useRoute() {
  const [route, setRoute] = useState({ hash: window.location.hash, key: 0 })
  useEffect(() => {
    const update = () => { setRoute((r) => ({ hash: window.location.hash, key: r.key + 1 })); window.scrollTo(0, 0) }
    window.addEventListener('hashchange', update)
    return () => window.removeEventListener('hashchange', update)
  }, [])
  const replace = (hash: string) => {
    window.history.replaceState(null, '', hash)
    setRoute((r) => ({ hash, key: r.key }))
  }
  return { ...route, replace }
}

export default function App() {
  const { hash, key, replace } = useRoute()
  const projectId = /^#\/project\/([\w-]+)$/.exec(hash)?.[1]
  const view = hash === '#/license' ? 'license' : hash === '#/saved' ? 'saved' : 'studio'
  const nav = [['studio', '#/', 'Studio'], ['license', '#/license', 'License assistant'], ['saved', '#/saved', 'Saved projects']]

  return (
    <>
      <header className="topbar">
        <a className="wordmark" href="#/">Visual-to-Soundtrack</a>
        <nav>
          {nav.map(([id, href, label]) => (
            <a key={id} href={href} aria-current={view === id ? 'page' : undefined}>{label}</a>
          ))}
        </nav>
      </header>
      {view !== 'saved' && <KeyGuide />}
      {view === 'license' ? <LicenseAssistant /> : view === 'saved' ? <SavedProjects /> : <Studio key={key} projectId={projectId} onProject={(id) => replace(`#/project/${id}`)} />}
    </>
  )
}
