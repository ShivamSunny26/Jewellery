import { useEffect, useState } from 'react'

export default function InstallApp() {
  const [installPrompt, setInstallPrompt] = useState(null)
  const [installed, setInstalled] = useState(false)
  const [showHelp, setShowHelp] = useState(false)

  useEffect(() => {
    const standalone = window.matchMedia('(display-mode: standalone)').matches || window.navigator.standalone === true
    setInstalled(standalone)

    const onBeforeInstall = (event) => {
      event.preventDefault()
      setInstallPrompt(event)
    }
    const onInstalled = () => {
      setInstalled(true)
      setInstallPrompt(null)
      setShowHelp(false)
    }

    window.addEventListener('beforeinstallprompt', onBeforeInstall)
    window.addEventListener('appinstalled', onInstalled)
    return () => {
      window.removeEventListener('beforeinstallprompt', onBeforeInstall)
      window.removeEventListener('appinstalled', onInstalled)
    }
  }, [])

  async function install() {
    if (!installPrompt) {
      setShowHelp(value => !value)
      return
    }
    installPrompt.prompt()
    const choice = await installPrompt.userChoice
    if (choice?.outcome === 'accepted') setInstallPrompt(null)
  }

  if (installed) return <span className="install-status">App installed</span>

  return (
    <div className="install-area">
      <button type="button" className="install-btn" onClick={install}>
        <span aria-hidden="true">↓</span> Install App
      </button>
      {showHelp && (
        <div className="install-help" role="status">
          <strong>Install Shree Om Admin</strong>
          <p><b>Android / Chrome:</b> Open the browser menu (⋮) and choose “Install app” or “Add to Home screen”.</p>
          <p><b>iPhone / iPad:</b> Tap Share in Safari, then choose “Add to Home Screen”.</p>
          <button type="button" onClick={() => setShowHelp(false)}>Got it</button>
        </div>
      )}
    </div>
  )
}
