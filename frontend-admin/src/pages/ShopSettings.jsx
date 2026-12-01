import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api.js'

const defaults = {
  whatsapp_number: null,
  whatsapp_enabled: false,
  shop_address: '',
  maps_url: '',
  address_enabled: false,
  map_enabled: false,
}

function Toggle({ label, checked, onChange, help }) {
  return (
    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 14, margin: '12px 0' }}>
      <div>
        <div style={{ fontSize: 14, fontWeight: 600 }}>{label}</div>
        {help && <div style={{ color: 'var(--muted)', fontSize: 12, marginTop: 3 }}>{help}</div>}
      </div>
      <label className="toggle">
        <input type="checkbox" checked={checked} onChange={e => onChange(e.target.checked)} />
        <span className="slider" />
      </label>
    </div>
  )
}

export default function ShopSettings() {
  const [settings, setSettings] = useState(defaults)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [success, setSuccess] = useState('')
  const [error, setError] = useState('')

  useEffect(() => {
    api.shopSettings().then(data => setSettings({ ...defaults, ...data }))
      .catch(e => setError(e.message)).finally(() => setLoading(false))
  }, [])

  const change = (key, value) => setSettings(s => ({ ...s, [key]: value }))

  async function save(e) {
    e.preventDefault()
    setError('')
    setSuccess('')
    setSaving(true)
    const payload = {
      ...settings,
      whatsapp_number: settings.whatsapp_number?.trim() || null,
      shop_address: settings.shop_address.trim() || null,
      maps_url: settings.maps_url.trim() || null,
    }
    try {
      const updated = await api.updateShopSettings(payload)
      setSettings({ ...defaults, ...updated })
      setSuccess('Shop settings saved successfully.')
    } catch (err) {
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  if (loading) return <div className="page-pad"><div className="loading"><div className="spinner" />Loading shop settings…</div></div>

  return (
    <div className="page-pad">
      <Link to="/" className="back-btn">← Dashboard</Link>
      <h2 className="page-title">Shop Settings</h2>
      <p style={{ color: 'var(--muted)', fontSize: 13, margin: '0 0 14px' }}>
        Configure contact information and which shop details appear publicly.
      </p>
      {success && <div className="msg-ok" style={{ marginBottom: 12 }}>{success}</div>}
      {error && <div className="msg-err" style={{ marginBottom: 12 }}>{error}</div>}
      <form onSubmit={save}>
        <div className="form-card" style={{ marginBottom: 14 }}>
          <h3 style={{ fontFamily: 'var(--serif)', margin: '0 0 14px', fontSize: 17 }}>WhatsApp Contact</h3>
          <div className="field">
            <label>WhatsApp number (country code included, digits only preferred)</label>
            <input
              value={settings.whatsapp_number || ''}
              onChange={e => change('whatsapp_number', e.target.value)}
              placeholder="e.g. 918XXXXXXXXX"
              maxLength={20}
            />
            <small style={{ color: 'var(--muted)' }}>Clear this field to store null and remove the WhatsApp contact.</small>
          </div>
          <Toggle label="Show WhatsApp on website" checked={settings.whatsapp_enabled} onChange={v => change('whatsapp_enabled', v)} help="Disabled hides the WhatsApp shortcut without deleting the number." />
        </div>

        <div className="form-card" style={{ marginBottom: 14 }}>
          <h3 style={{ fontFamily: 'var(--serif)', margin: '0 0 14px', fontSize: 17 }}>Shop Location</h3>
          <div className="field">
            <label>Full address</label>
            <textarea
              value={settings.shop_address || ''}
              onChange={e => change('shop_address', e.target.value)}
              placeholder="Enter complete shop address"
              maxLength={1000}
            />
          </div>
          <div className="field">
            <label>Google Maps link (optional)</label>
            <input
              value={settings.maps_url || ''}
              onChange={e => change('maps_url', e.target.value)}
              placeholder="https://maps.google.com/..."
              maxLength={1000}
            />
          </div>
          <Toggle label="Show address on website" checked={settings.address_enabled} onChange={v => change('address_enabled', v)} />
          <Toggle label="Show map/directions link" checked={settings.map_enabled} onChange={v => change('map_enabled', v)} help="The directions link is shown only if a valid Maps URL is saved." />
        </div>
        <button className="btn-primary" type="submit" disabled={saving}>{saving ? 'Saving…' : 'Save Shop Settings'}</button>
      </form>
    </div>
  )
}
